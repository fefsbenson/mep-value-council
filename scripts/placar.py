"""Placar de qualidade por entrega: a métrica que diz se a squad melhorou (Onda 4.1 do PLANO-SQUAD-10X, 30/11/2026).

O que se mede: as correções do operador em cada entrega (anotações no PDF, extraídas por `scripts/pdf-anotacoes-extrair.py`, e
comentários ou edições nas planilhas), normalizadas pelo tamanho:
  - taxa da planilha = correções na planilha por 100 itens da lista consolidada;
  - taxa da análise  = correções na análise por 100 cartões do documento.
E separadas por tipo (proposta da sessão do Obra U, aceita):
  erro_nosso         a squad errou o que sabia ou devia saber ............................ COBRADO
  criterio_novo      o operador ensinou uma régua nova (vira regra) ......................... cobrado só se repetir
  repetido           critério já registrado em regra e violado de novo ...................... COBRADO (é erro_nosso)
  decisao_produto    escolha dele de produto ou escopo ("quiosque fora") .................... não é erro
  preferencia_texto  forma de escrever ............................................................... não é erro
  nao_classificado   ainda sem tipo (a linha de base de 30/11 entrou assim; classificar depois)
A taxa cobrada usa só erro_nosso + repetido, separada por área (cobradas na planilha por 100 itens; cobradas na análise por
100 cartões), porque somar as duas misturava denominadores (contestação da sessão do Obra U, 30/11). As anotações do relatório
de reengenharias entram à parte (reeng, por 100 reengenharias). Meta inicial: cair pela metade a cada obra até < 5 por 100.

Comandos:
  itens PASTA                       conta os itens das listas consolidadas das planilhas "Levantamento - *.xlsx"
  registrar --obra --entrega --data --itens --cartoes --planilha N --analise N [--tipos erro_nosso=3,criterio_novo=5 ...]
            [--cob-planilha N --cob-analise N] [--reeng N --reeng-base N] [--fonte ...]
  classificar --obra --entrega [--tipos ...] [--cob-planilha N --cob-analise N] [--reeng N --reeng-base N]
            (substitui o que for passado numa entrega já registrada)
  ver                               tabela por entrega, com as taxas e a tendência
Arquivo: data/placar-qualidade.csv (uma linha por entrega; editar só por este script)."""
import argparse
import csv
import glob
import os
import sys

SQUAD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV = os.path.join(SQUAD, 'data', 'placar-qualidade.csv')
TIPOS = ['erro_nosso', 'criterio_novo', 'repetido', 'decisao_produto', 'preferencia_texto', 'nao_classificado']
CAMPOS = ['data', 'obra', 'entrega', 'itens', 'cartoes', 'planilha', 'analise'] + TIPOS + ['fonte', 'cob_planilha', 'cob_analise',
                                                                                    'reeng', 'reeng_base']
EXTRAS = {'cob_planilha': '--cob-planilha', 'cob_analise': '--cob-analise', 'reeng': '--reeng', 'reeng_base': '--reeng-base'}


def ler():
    if not os.path.exists(CSV):
        return []
    return list(csv.DictReader(open(CSV, encoding='utf-8')))


def gravar(linhas):
    tmp = CSV + '.tmp'
    with open(tmp, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS); w.writeheader(); w.writerows(linhas)
    os.replace(tmp, CSV)


def tipos(txt):
    out = {t: 0 for t in TIPOS}
    for par in filter(None, (txt or '').split(',')):
        k, v = par.split('='); k = k.strip()
        if k not in out: sys.exit(f'tipo «{k}» desconhecido; use {TIPOS}')
        out[k] = int(v)
    return out


def taxa(n, base):
    n, base = float(n or 0), float(base or 0)
    return f'{100 * n / base:.1f}' if base else '—'


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    i = sub.add_parser('itens'); i.add_argument('pasta')
    r = sub.add_parser('registrar')
    for k in ('obra', 'entrega', 'data'): r.add_argument(f'--{k}', required=True)
    for k in ('itens', 'cartoes', 'planilha', 'analise'): r.add_argument(f'--{k}', type=int, default=0)
    r.add_argument('--tipos', default=''); r.add_argument('--fonte', default='')
    c = sub.add_parser('classificar'); c.add_argument('--obra', required=True); c.add_argument('--entrega', required=True); c.add_argument('--tipos', default='')
    for x in (r, c):
        for campo, opt in EXTRAS.items(): x.add_argument(opt, dest=campo, type=int, default=None)
    sub.add_parser('ver')
    a = ap.parse_args()

    if a.cmd == 'itens':
        import openpyxl
        tot = 0
        for f in sorted(glob.glob(os.path.join(a.pasta, 'Levantamento - *.xlsx'))):
            wb = openpyxl.load_workbook(f, read_only=True, data_only=True); n = 0
            for ws in wb.worksheets:
                if not ws.title.lower().startswith('lista de material'): continue
                cab = None
                for row in ws.iter_rows(values_only=True):
                    if cab is None:
                        if any(isinstance(x, str) and x.strip().lower().startswith('descri') for x in row):
                            cab = [str(x or '').strip().lower() for x in row]
                            d = next(k for k, x in enumerate(cab) if x.startswith('descri')); u = next((k for k, x in enumerate(cab) if x.startswith('unid')), None)
                        continue
                    if isinstance(row[d], str) and u is not None and row[u] not in (None, ''): n += 1
                break
            print(f'{n:5d}  {os.path.basename(f)}'); tot += n
        print(f'{tot:5d}  itens no total')
        return
    linhas = ler()
    if a.cmd == 'registrar':
        if any(l['obra'] == a.obra and l['entrega'] == a.entrega for l in linhas):
            sys.exit(f'{a.obra} {a.entrega} já está no placar; use classificar para mudar os tipos')
        t = tipos(a.tipos)
        soma = sum(t.values()); total = a.planilha + a.analise
        if soma < total: t['nao_classificado'] += total - soma
        linhas.append({'data': a.data, 'obra': a.obra, 'entrega': a.entrega, 'itens': a.itens, 'cartoes': a.cartoes,
                       'planilha': a.planilha, 'analise': a.analise, **t, 'fonte': a.fonte,
                       **{k: ('' if getattr(a, k) is None else getattr(a, k)) for k in EXTRAS}})
        gravar(linhas); print(f'registrado: {a.obra} {a.entrega}')
    elif a.cmd == 'classificar':
        for l in linhas:
            if l['obra'] == a.obra and l['entrega'] == a.entrega:
                if a.tipos:
                    t = tipos(a.tipos); total = int(l['planilha']) + int(l['analise'])
                    t['nao_classificado'] = max(0, total - sum(v for k, v in t.items() if k != 'nao_classificado'))
                    l.update({k: str(v) for k, v in t.items()})
                l.update({k: str(getattr(a, k)) for k in EXTRAS if getattr(a, k) is not None})
                cob = int(l['erro_nosso'] or 0) + int(l['repetido'] or 0)
                if l.get('cob_planilha') not in (None, '') and l.get('cob_analise') not in (None, '') \
                        and int(l['cob_planilha']) + int(l['cob_analise']) != cob:
                    sys.exit(f"cobradas por área ({l['cob_planilha']} + {l['cob_analise']}) não somam erro_nosso + repetido ({cob})")
                gravar(linhas); print('classificado'); return
        sys.exit('entrega não encontrada')
    elif a.cmd == 'ver':
        if not linhas:
            print('placar vazio'); return
        print('| Data | Obra | Entrega | Correções planilha / 100 itens | Correções análise / 100 cartões | Cobradas na planilha / 100 itens | Cobradas na análise / 100 cartões | Reengenharias / 100 | Não classificadas |')
        print('|---|---|---|---:|---:|---:|---:|---:|---:|')
        for l in sorted(linhas, key=lambda l: l['data']):
            cob = int(l['erro_nosso'] or 0) + int(l['repetido'] or 0)
            cp, ca = l.get('cob_planilha') or '', l.get('cob_analise') or ''
            col_p = f"{cp} = {taxa(cp, l['itens'])}" if cp != '' else f'— (total {cob}, sem área)'
            col_a = f"{ca} = {taxa(ca, l['cartoes'])}" if ca != '' else '—'
            rg, rb = l.get('reeng') or '', l.get('reeng_base') or ''
            col_r = f"{rg} / {rb} = {taxa(rg, rb)}" if rg != '' and rb != '' else (rg or '—')
            print(f"| {l['data']} | {l['obra']} | {l['entrega']} | {l['planilha']} / {l['itens'] or '?'} = {taxa(l['planilha'], l['itens'])} | "
                  f"{l['analise']} / {l['cartoes'] or '?'} = {taxa(l['analise'], l['cartoes'])} | {col_p} | {col_a} | {col_r} | {l['nao_classificado']} |")


if __name__ == '__main__':
    main()
