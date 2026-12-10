"""Coluna variante: no arquivo com `coluna_variante_regex`, a linha cujo título de folha casa com a regex ganha coluna própria
(chave da coluna = prancha × multiplicador × grupo 1 da regex), em vez de somar na coluna da folha de mesmo código. Uso no Obra U:
pavimento sem planta no Projeto Legal de PCI lançado com a prancha do pavimento-tipo. Nos arquivos sem a chave, a coluna é a padrão.
Liga-se com o gancho `coluna_variante` (ponto chave_folha)."""
import re

from motor.registro import gancho


@gancho('chave_folha', 'coluna_variante')
def coluna_variante(ctx, x, local):
    rx = (ctx.cfg['arquivos'].get(x['arq']) or {}).get('coluna_variante_regex')
    if not rx:
        return None
    m = re.search(rx, str(x.get('folha_titulo') or ''))
    return (x['prancha'], x['mult'], m.group(1) if m else '')
