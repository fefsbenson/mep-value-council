"""Confere uma página de validação para o operador ANTES de mandar o link (R61.4, Obra P2, 27/11/2026).

A primeira página do Obra P2 tinha 37 decisões e 36 delas sem nenhum recorte do projeto. O operador: "não tem nenhum print do
trecho do projeto ou referência do projeto... está uma merda para eu validar". Ninguém valida "concordo" sem ver o desenho.

Cada cartão de decisão (elemento com class "dec" e id) precisa ter:
  1. pelo menos 1 <img> dentro do cartão;
  2. toda imagem existente na pasta de imagens, com o lado maior >= --lado px (texto do desenho legível sem zoom);
  3. a referência do projeto com o código completo da prancha (regex --codigo);
  4. o antes × depois (uma <table> dentro do cartão).
Cartões de processo (sem prancha) entram em --processo e ficam fora das regras 1, 3 e 4.

Uso: python scripts/pagina-validacao-conferir.py index.html PASTA_IMAGENS [--processo s04,s22] [--lado 1600]
                                                 [--codigo '\\d{4}\\.[A-Z]{2,4}\\.[A-Z]{2}\\.\\d{4}']
     Rodar sobre o index.html BAIXADO da página publicada (Artifact read path=index.html), não sobre a cópia local.
     Sai com código 1 se algum cartão falhar; imprime a tabela cartão a cartão para colar no relatório.
Implementação de origem: data/projects/construtora-i-obra-p/reports/prova-conectores-r01/scripts/conferir_pagina.py."""
import argparse
import html
import os
import re
import sys

from PIL import Image


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('html')
    ap.add_argument('imagens')
    ap.add_argument('--processo', default='')
    ap.add_argument('--lado', type=int, default=1600)
    ap.add_argument('--codigo', default=r'\d{4}\.[A-Z]{2,4}\.[A-Z]{2}\.\d{4}')
    a = ap.parse_args()
    s = open(a.html, encoding='utf-8').read()
    processo = {x.strip() for x in a.processo.split(',') if x.strip()}
    cod = re.compile(a.codigo)
    cartoes = re.findall(r'<(article|fieldset|section|div)\s+class="dec[^"]*"\s+id="([\w-]+)"[^>]*>(.*?)</\1>', s, re.S)
    if not cartoes:
        sys.exit('nenhum cartão com class="dec" e id: confira a marcação da página (uma aprovação com 0 cartões não vale)')
    ruins = []
    print(f'| Cartão | Imagens (px) | Código de prancha | Antes × depois | Resultado |\n|---|---|---|---|---|')
    for _, cid, corpo in cartoes:
        imgs = re.findall(r'<img[^>]+src="([^"]+)"', corpo)
        codigos = sorted(set(cod.findall(html.unescape(corpo))))
        tabela = '<table' in corpo
        falta, dims = [], []
        for src in imgs:
            p = os.path.join(a.imagens, os.path.basename(src))
            if not os.path.exists(p):
                falta.append(f'imagem ausente {src}')
                continue
            w, h = Image.open(p).size
            dims.append(f'{w}×{h}')
            if max(w, h) < a.lado:
                falta.append(f'baixa resolução {os.path.basename(src)} ({w}×{h})')
        if cid not in processo:
            if not imgs: falta.append('sem recorte do projeto')
            if not codigos: falta.append('sem código de prancha')
            if not tabela: falta.append('sem antes × depois')
        if falta:
            ruins.append(cid)
        print(f"| {cid}{' (processo)' if cid in processo else ''} | {len(imgs)}: {', '.join(dims) or '—'} | "
              f"{', '.join(codigos[:3]) or '—'} | {'sim' if tabela else 'não'} | {'; '.join(falta) or 'OK'} |")
    print(f'\n{len(cartoes)} cartões · {len(cartoes) - len(ruins)} OK · {len(ruins)} com problema' + (f": {', '.join(ruins)}" if ruins else ''))
    sys.exit(1 if ruins else 0)


if __name__ == '__main__':
    main()
