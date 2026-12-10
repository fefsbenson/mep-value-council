"""Tubo vendido em barra: a linha em metros vira unidade «br» e a quantidade da linha da aba é ROUNDUP(m ÷ comprimento × (1 + perda)),
como a fórmula que o preenchedor de planilha-base escreve (`calc: barra`). O arredondamento é POR LINHA DA ABA (seção × descrição ×
zona), não sobre o total da descrição.

Configuração da obra (`motor.barra`):
  {comprimento_m: 6, perda: 0.05, prefixo: '^tubo', inclui: [pvc, esgoto, soldável], exclui: [cpvc, pex, ...], unid: br}
Liga-se com a etapa `tubo_barra` (depois da unidade única por descrição) e o gancho `tubo_barra` (ponto pos_linha)."""
import math
import re

from motor.registro import etapa, gancho


def _cfg(ctx):
    B = ctx.m.get('barra')
    if not B:
        raise SystemExit('PARADO: tubo_barra ligado sem `motor.barra` na configuração da obra')
    return B


def em_barra(B, desc, unid):
    d = desc.lower()
    return (unid == 'm' and re.search(B.get('prefixo', '^tubo'), d) is not None and any(k in d for k in B['inclui'])
            and not any(k in d for k in B.get('exclui') or []))


@etapa('tubo_barra')
def tubo_barra(ctx):
    B = _cfg(ctx); n = 0
    for x in ctx.linhas:
        if em_barra(B, x['item'], x['unid']):
            x['unid'] = B.get('unid', 'br'); x['barra'] = True; n += 1
    ctx.correcoes.append({'id': 'tubo_barra', 'acao': f"tubo em metros → barra de {B['comprimento_m']:g} m", 'linhas': n, 'delta': 0})


@gancho('pos_linha', 'tubo_barra')
def tubo_barra_linha(ctx, A, local, la):
    B = _cfg(ctx)
    if la['unid'] != B.get('unid', 'br'):
        return
    for c, v in list(la['valores'].items()):
        la['valores'][c] = math.ceil(round(v / B['comprimento_m'] * (1 + B['perda']), 9)) if v else 0
