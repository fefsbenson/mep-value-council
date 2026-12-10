"""Candidatos da base de insumos do cliente para cada material (apoio à correlação da R65.1 — a escolha é da frente).

Para cada descrição, devolve os 5 itens da base do cliente mais parecidos por palavras e medidas (o diâmetro/bitola tem de
bater quando a descrição traz medida). É só busca: quem decide se é a mesma peça é a frente que conhece o material.

Uso: python scripts/candidatos-cadastro.py BASE.json ITENS.json SAIDA.json
     BASE.json  = lista {codigo, descricao, unid} (ex.: revisao-construtorac-cadastros/entrada/insumos_construtorac.json)
     ITENS.json = lista de objetos com «desc» (e «unid»); a saída repete cada objeto com «candidatos_construtorac».
"""
import json
import re
import sys
import unicodedata

PARADA = set('de da do das dos e com para p/ c/ em a o no na x mm cm m un pc pç tipo ref conforme projeto'.split())


def norm(s):
    s = unicodedata.normalize('NFKD', str(s or '')).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[|/()\[\],;:"—–-]', ' ', s)


def medidas(s):
    t = norm(s)
    ms = set(re.findall(r'\d+(?:[.,]\d+)?\s?x\s?\d+(?:[.,]\d+)?', t))
    ms |= {re.sub(r'\s', '', m) for m in re.findall(r'\d+\s?(?:mm|")', str(s).lower())}
    ms |= set(re.findall(r'\d+[.,]?\d*\s?mm2|\d+[.,]?\d*\s?mm²', str(s).lower()))
    return {re.sub(r'\s', '', m).replace(',', '.') for m in ms}


def toks(s):
    return {w for w in norm(s).split() if w not in PARADA and not w.isdigit() and len(w) > 2}


def main():
    base = json.load(open(sys.argv[1], encoding='utf-8'))
    itens = json.load(open(sys.argv[2], encoding='utf-8'))
    B = [(c, toks(c['descricao']), medidas(c['descricao'])) for c in base if c.get('descricao')]
    for it in itens:
        t, m = toks(it['desc']), medidas(it['desc'])
        cand = []
        for c, tc, mc in B:
            com = len(t & tc)
            if not com:
                continue
            nota = com / (len(t | tc) ** 0.5)
            if m:
                nota *= 1.6 if (m & mc) else (0.5 if mc else 0.8)
            if it.get('unid') and c.get('unid') and str(it['unid']).lower() == str(c['unid']).lower():
                nota *= 1.1
            cand.append((nota, c))
        cand.sort(key=lambda x: -x[0])
        it['candidatos_construtorac'] = [{'codigo': c['codigo'], 'descricao': c['descricao'], 'unid': c['unid'], 'nota': round(n, 2)} for n, c in cand[:5]]
    json.dump(itens, open(sys.argv[3], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(len(itens), 'itens com candidatos')


if __name__ == '__main__':
    main()
