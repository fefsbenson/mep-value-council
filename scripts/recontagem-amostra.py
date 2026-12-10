"""Sorteia a amostra da recontagem às cegas antes de entregar o levantamento (R59.1, Obra P2, 27/11/2026).

"Trava confere consistência, não verdade": no Obra P2 todos os ciclos davam CICLO OK e o barrilete tinha 10 registros de 3"
por torre onde há 4 (R$ 63 mil). A recontagem às cegas é o que pega erro de quantidade:
  - sorteio: N itens por planilha com semente fixa (acha o erro comum: subida contada duas vezes, luminárias fora);
  - valor: os K itens de maior valor de cada planilha (acha o erro caro: gavetas da EEE 6 → 2, composição das tomadas).

Gera dois arquivos separados:
  amostra_cega.json  → vai para o verificador: planilha, linha, descrição e unidade, SEM quantidade nem preço;
  gabarito.json      → fica com o coordenador: quantidade, preço e total da planilha.
O verificador conta na prancha e grava a contagem ANTES de abrir o gabarito. O coordenador confere toda divergência antes
de repeti-la ao operador (no Obra P2, um verificador contou 11 extintores onde há 267, porque procurou pelo nome do bloco).

Uso: python scripts/recontagem-amostra.py PASTA_PLANILHAS SAIDA_DIR [--sorteio 3] [--valor 5] [--semente 20261127]"""
import argparse
import glob
import json
import os
import random

import openpyxl


def itens(arq):
    wb = openpyxl.load_workbook(arq, read_only=True, data_only=True)
    for ws in wb.worksheets:
        if not ws.title.lower().startswith('lista de material'):
            continue
        cab = None
        for n, row in enumerate(ws.iter_rows(values_only=True), 1):
            if cab is None:
                if any(isinstance(c, str) and c.strip().lower().startswith('descri') for c in row):
                    cab = [str(c or '').strip().lower() for c in row]
                    ix = {k: next((i for i, c in enumerate(cab) if c.startswith(p)), None)
                          for k, p in (('d', 'descri'), ('u', 'unid'), ('q', 'qtde. total'), ('p', 'preço unit'), ('t', 'preço total'))}
                    if ix['q'] is None:
                        ix['q'] = next((i for i, c in enumerate(cab) if c.startswith('qt')), None)
                continue
            d = row[ix['d']]
            if not isinstance(d, str) or ix['u'] is None or row[ix['u']] in (None, ''):
                continue
            num = lambda k: row[ix[k]] if ix[k] is not None and isinstance(row[ix[k]], (int, float)) else None
            yield {'planilha': os.path.basename(arq), 'aba': ws.title, 'linha': n, 'desc': d.strip(), 'unid': row[ix['u']],
                   'qtd': num('q'), 'preco': num('p'), 'total': num('t')}
        return


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('pasta'); ap.add_argument('saida')
    ap.add_argument('--sorteio', type=int, default=3); ap.add_argument('--valor', type=int, default=5)
    ap.add_argument('--semente', type=int, default=20261127)
    a = ap.parse_args()
    rnd = random.Random(a.semente)
    amostra, gabarito = [], []
    for arq in sorted(glob.glob(os.path.join(a.pasta, 'Levantamento - *.xlsx'))):
        L = [x for x in itens(arq) if x['qtd']]
        top = sorted(L, key=lambda x: -(x['total'] or 0))[:a.valor]
        resto = [x for x in L if x not in top]
        sort = rnd.sample(resto, min(a.sorteio, len(resto)))
        for origem, grupo in (('valor', top), ('sorteio', sort)):
            for x in grupo:
                k = f"{len(amostra) + 1:02d}"
                amostra.append({'id': k, 'origem': origem, 'planilha': x['planilha'], 'aba': x['aba'], 'linha': x['linha'],
                                'desc': x['desc'], 'unid': x['unid']})
                gabarito.append({'id': k, **x})
    os.makedirs(a.saida, exist_ok=True)
    json.dump(amostra, open(os.path.join(a.saida, 'amostra_cega.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(gabarito, open(os.path.join(a.saida, 'gabarito.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    v = sum(1 for x in amostra if x['origem'] == 'valor')
    print(f"{len(amostra)} itens ({v} por valor, {len(amostra) - v} por sorteio, semente {a.semente}) → "
          f"{a.saida}/amostra_cega.json (sem quantidade) e gabarito.json (só o coordenador abre)")


if __name__ == '__main__':
    main()
