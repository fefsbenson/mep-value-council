"""C8 — ocupação do eletroduto: nº de condutores × seção × Ø do eletroduto, trecho a trecho.

Regra usada (sem adotar diâmetro interno): tabela do fabricante "diâmetro mínimo do eletroduto por seção e nº de
condutores no mesmo eletroduto", referência NBR 5410 (ficha técnica Wavin, eletroduto corrugado; `tabela_dn` abaixo).
  - EXCEDE   = passa do máximo do DN mesmo contando todos os condutores com a MENOR seção do trecho;
  - ATENÇÃO  = só passa se contar todos com a MAIOR seção (trecho com seções misturadas);
  - OK       = cabe contando todos com a maior seção.
Ø do eletroduto: atributo do trecho, se houver; senão `--dn` com a fonte declarada (ObraM: nota "eletroduto não
cotado DN 20"). Sem Ø com fonte, o trecho sai "Ø não lido" (não adota).

Fiação: fiacao_*.yaml do motor (circuitos_por_trecho: "<Q>:<n>[/x]: F,F,T,R(x) #2.5"). O mesmo circuito anotado
duas vezes no mesmo trecho (trecho emendado "D0000+D0001") conta UMA vez, pela anotação com mais condutores.

Uso: python c8_ocupacao.py fiacao_obram016.yaml --dn 20 --fonte-dn 'nota ObraM: eletroduto não cotado DN 20' --saida c8_ocupacao_obram016.json
"""
import argparse
import json
import re
from collections import Counter

import yaml

# Wavin, Ficha Técnica Eletroduto Corrugado (FTC000076), tabela "Número de condutores no mesmo eletroduto"
# (ref. NBR 5410): seção mm² → DN mínimo para 1..9 condutores. Máximo de condutores por DN derivado dela.
TABELA = {1.5: [20, 20, 20, 20, 25, 25, 25, 25, 32], 2.5: [20, 20, 20, 25, 25, 25, 32, 32, 32],
          4: [20, 25, 25, 25, 25, 32, 32, 32, 32], 6: [20, 25, 25, 25, 32, 32, 32, 32, None],
          10: [20, 32, 32, 32, 32, None, None, None, None], 16: [20, 32, 32, None, None, None, None, None, None]}
FONTE_TABELA = "Wavin FTC000076 (eletroduto corrugado), tabela de nº de condutores × seção, ref. NBR 5410"


def max_cond(secao, dn):
    linha = TABELA.get(secao)
    if not linha:
        return None
    ok = [i + 1 for i, d in enumerate(linha) if d is not None and d <= dn]
    return max(ok) if ok else 0


ap = argparse.ArgumentParser()
ap.add_argument("fiacao")
ap.add_argument("--dn", type=int, default=None)
ap.add_argument("--fonte-dn", default="não informado")
ap.add_argument("--saida", required=True)
a = ap.parse_args()

F = yaml.safe_load(open(a.fiacao))
res, cont = [], Counter()
for tr, anot in (F.get("circuitos_por_trecho") or {}).items():
    por_circ = {}
    for s in anot:
        m = re.match(r"^(.+?:[^:]+):\s*(.+?)\s*#\s*([\d.,]+)\s*$", s)     # "<quadro>:<circuito>: <condutores> #<seção>"
        if not m:
            continue
        circ, cond, sec = m.group(1), m.group(2), float(m.group(3).replace(",", "."))
        n = len([c for c in cond.split(",") if c.strip()])
        if circ not in por_circ or n > por_circ[circ][0]:
            por_circ[circ] = (n, sec)
    if not por_circ:
        continue
    total = sum(n for n, _ in por_circ.values())
    secoes = sorted({s for _, s in por_circ.values()})
    dn = a.dn
    if dn is None:
        cls = "Ø não lido"
    else:
        lim_menor, lim_maior = max_cond(secoes[0], dn), max_cond(secoes[-1], dn)
        if lim_menor is None or lim_maior is None:
            cls = "seção fora da tabela"
        elif total > lim_menor:
            cls = "EXCEDE"
        elif total > lim_maior:
            cls = "ATENÇÃO"
        else:
            cls = "OK"
    cont[cls] += 1
    res.append({"trecho": tr, "condutores": total, "secoes_mm2": secoes, "circuitos": {k: v[0] for k, v in por_circ.items()},
                "dn": dn, "classe": cls,
                "max_pela_tabela": {str(s): max_cond(s, dn) for s in secoes} if dn else None})
saida = {"fonte_regra": FONTE_TABELA, "dn": a.dn, "fonte_dn": a.fonte_dn, "contagem": dict(cont),
         "piores": sorted([r for r in res if r["classe"] in ("EXCEDE", "ATENÇÃO")], key=lambda r: -r["condutores"])[:40],
         "trechos": res}
json.dump(saida, open(a.saida, "w"), indent=1, ensure_ascii=False)
print(f"trechos com fiação: {len(res)} · DN {a.dn} ({a.fonte_dn}) · {dict(cont)}")
dist = Counter(r["condutores"] for r in res)
print("condutores por trecho:", dict(sorted(dist.items())))
for r in saida["piores"][:12]:
    print(f"   {r['classe']:<8} {r['trecho']:<14} {r['condutores']:>2} condutores {r['secoes_mm2']} máx {r['max_pela_tabela']} ← {r['circuitos']}")
