"""Conferência de cadastro e mercado da EAP (R65.6, tasks/montar-eap.md) — a parte que se faz sem ler projeto.

Lê a aba LISTA GLOBAL de uma «EAP - *.xlsx» (ou a lista de material consolidada de um «Levantamento - *.xlsx») e marca:
  K1 genérico ......... medida em aberto, quadro sem invólucro, peça sem medida ou sem material (sanidade-texto T9, T10, T1, T2)
  K2 série ............ diâmetro fora da série comercial da família (data/catalogo-series-comerciais.yaml) → «não existe»
  K3 descontinuada .... peça que o fabricante tirou de linha → substituto com a fonte
  K4 combinação ....... redução/derivação que nenhum fabricante faz (junção 100 x 40) ou medida fora do catálogo de qualquer
                        família (corrugado de PVC de 2", fusível HH 32 A, caixa de alumínio de 15 cm de fundo) → peça certa
  K5 origem ........... linha sem «Ref. Origem» (prancha, lista ou modelo) → decisão de confiança baixa
  K6 cliente .......... com --base: linha sem código na base de insumos do cliente (coluna «Correlação com a base»)
O que precisa de projeto (quantidade EAP × lista do projetista × modelo, peça que o desenho não mostra, origem certa) fica
com as frentes; este script só tira da frente o trabalho mecânico. Cada marca diz se sobe ao operador (a–d da R65.6).

Uso: python scripts/conferir-cadastro.py ARQUIVO.xlsx [--json saida.json] [--estrito]
     --estrito: sai com 1 se houver K2, K3, K4 ou K1 de medida em aberto/quadro sem invólucro.
"""
import argparse
import importlib.util
import json
import os
import re
import sys

import openpyxl
import yaml

SQ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_sp = importlib.util.spec_from_file_location('sanidade', os.path.join(SQ, 'scripts', 'sanidade-texto.py'))
SAN = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(SAN)
CAT = yaml.safe_load(open(os.path.join(SQ, 'data', 'catalogo-series-comerciais.yaml'), encoding='utf-8'))
SERIE = {f['chave']: f for f in CAT['familias']}


def familia(desc, cat):
    """Família comercial da linha pela descrição e pela categoria (None quando a linha não é de uma família conferida)."""
    d, c = desc.lower(), (cat or '').lower()
    if re.search(r'eletroduto|eletrocalha|perfilado|cabo|condulete|caixa|aspira|adesivo|cola|lixa|anel|abra[çc]', d):
        return None
    if re.search(r'cpvc|aquatherm', d):
        return 'cpvc'
    if re.search(r'pex|pe-rt|ppr|cobre|a[çc]o|ferro|lat[ãa]o|bronze|pead|gaspex', d):
        return None
    if re.search(r'sold[áa]vel', d) and not re.search(r'esgoto', d):
        return 'soldavel'
    esg = re.search(r'esgoto|s[ée]rie normal|s[ée]rie refor|\bsr\b', d) or ('esgoto' in c and not re.search(r'sold[áa]vel', d))
    if esg and re.search(r'^(tubo|joelho|curva|luva|t[êe]e?\b|jun[çc][ãa]o|redu[çc][ãa]o|bucha|cap\b|plug)', d):
        return 'esgoto_sr' if re.search(r's[ée]rie refor|\bsr\b|refor[çc]ad', d) else 'esgoto_sn'
    return None


def diametros(desc):
    d = desc.lower()
    ds = [int(x) for par in re.findall(r'(\d+)\s*[x×]\s*(\d+)', d) for x in par]
    ds += [int(x) for x in re.findall(r'(?:dn|ø)\s?(\d+)', d)]
    ds += [int(x) for x in re.findall(r'(?<![x×\d,.])(\d+)\s?mm\b', d)]
    return sorted(set(x for x in ds if 10 <= x <= 400))


def linhas(arq):
    wb = openpyxl.load_workbook(arq, read_only=True, data_only=True)
    for ws in wb.worksheets:
        lg = ws.title.upper() == 'LISTA GLOBAL'
        if not (lg or ws.title.lower().startswith('lista de material')):
            continue
        cab = None
        for r, row in enumerate(ws.iter_rows(values_only=True), 1):
            if cab is None:
                txt = [str(c or '').strip().lower() for c in row]
                if any(t.startswith('descri') for t in txt) and any(t.startswith('unid') for t in txt):
                    cab = txt
                    ix = lambda pref: next((i for i, t in enumerate(cab) if t.startswith(pref)), None)
                    i_d, i_u, i_c, i_r, i_k = ix('descri'), ix('unid'), ix('categoria'), ix('ref'), ix('correla')
                continue
            d = row[i_d] if i_d is not None and i_d < len(row) else None
            u = row[i_u] if i_u is not None and i_u < len(row) else None
            if not (isinstance(d, str) and u not in (None, '')):
                continue
            yield dict(aba=ws.title, linha=r, desc=d.strip(), unid=str(u), cat=row[i_c] if i_c is not None else None,
                       ref=row[i_r] if i_r is not None else None, corr=row[i_k] if i_k is not None and i_k < len(row) else None)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('arquivo')
    ap.add_argument('--json')
    ap.add_argument('--estrito', action='store_true')
    a = ap.parse_args()
    M = []
    n = 0
    for x in linhas(a.arquivo):
        n += 1
        d = x['desc']
        if re.match(r'(?i)verba', d):
            continue
        base = dict(aba=x['aba'], linha=x['linha'], desc=d)
        if SAN.ABERTO.search(d):
            M.append(dict(base, k='K1', o_que='medida em aberto', sobe='d'))
        if SAN.QUADRO.search(d) and not SAN.INVOLUCRO.search(d):
            M.append(dict(base, k='K1', o_que='quadro sem invólucro (A×L×P ou módulos)', sobe='a'))
        if not SAN.MED.search(d) and x['unid'].lower() not in ('vb', 'verba', 'cj'):
            M.append(dict(base, k='K1', o_que='sem medida (bitola, seção, dimensão)', sobe='', nivel='aviso'))
        if SAN.PECA.search(d) and not SAN.MAT.search(d):
            M.append(dict(base, k='K1', o_que='peça sem material', sobe='', nivel='aviso'))
        f = familia(d, x['cat'])
        if f:
            fora = [z for z in diametros(d) if z not in SERIE[f]['diametros_mm']]
            if fora:
                M.append(dict(base, k='K2', o_que=f"diâmetro {fora} fora da série comercial ({SERIE[f]['nome']}: {SERIE[f]['diametros_mm']})",
                              fonte=SERIE[f]['fonte'], sobe='c'))
        for z in CAT['descontinuadas']:
            if re.search(z['reconhece'], d):
                M.append(dict(base, k='K3', o_que=f"descontinuada ({z['codigo_fabricante']})", substituto=z['substituto'], fonte=z['fonte'], sobe='c'))
        for z in CAT['combinacoes_inexistentes']:          # só em peça de esgoto (tê de gás 32x20x32 e parafuso 4,2x32 não contam)
            if f in ('esgoto_sn', 'esgoto_sr') and re.search(z['reconhece'], d):
                M.append(dict(base, k='K4', o_que=z['peca'], substituto=z['substituto'], fonte=z['fonte'], sobe='c'))
        for z in CAT.get('medidas_inexistentes', []):      # medida que não existe no catálogo, de qualquer família (R65.12)
            if re.search(z['reconhece'], d):
                M.append(dict(base, k='K4', o_que=z['peca'], substituto=z['substituto'], fonte=z['fonte'], sobe='c'))
        if x['aba'].upper() == 'LISTA GLOBAL' and not (x['ref'] or '').strip():
            M.append(dict(base, k='K5', o_que='sem origem (Ref. Origem vazia)', sobe='b'))
        if x['corr'] and str(x['corr']).startswith('Não consta'):
            M.append(dict(base, k='K6', o_que='não consta na base do cliente — cadastrar', sobe='', nivel='aviso'))
    from collections import Counter
    c = Counter(m['k'] + ('·aviso' if m.get('nivel') == 'aviso' else '') for m in M)
    duro = [m for m in M if m['k'] in ('K2', 'K3', 'K4') or (m['k'] == 'K1' and m.get('nivel') != 'aviso')]
    print(f"{os.path.basename(a.arquivo)}: {n} linhas · " + ' · '.join(f'{k} {v}' for k, v in sorted(c.items())) +
          f" · {len(duro)} para corrigir")
    for m in duro[:60]:
        print(m['k'], f"{m['aba']}!{m['linha']}", '|', m['desc'][:90], '|', m['o_que'][:120], ('→ ' + m['substituto']) if m.get('substituto') else '')
    if a.json:
        json.dump(M, open(a.json, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    sys.exit(1 if a.estrito and duro else 0)


if __name__ == '__main__':
    main()
