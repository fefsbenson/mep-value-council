"""C8 — "todo circuito do unifilar tem linha na planta" (e o contrário), por quadro e por INSTÂNCIA do quadro.

Unifilar: arquivos `quadros-motor/1` da squad (q0xx.json: quadros[].circuitos[] com n, descrição, seção, reserva).
Planta: a leitura do motor (leitura_*.yaml: circuitos "<QUADRO>:<n>@<nó do QD>" com os trechos que levam fio).

Para quadro cujas cargas estão TODAS no pavimento (ex.: QLN-TIPA/TIPB de cada apartamento), todo circuito não
reserva do unifilar tem de aparecer em cada instância do quadro com pelo menos um trecho. Para quadro de área
comum que só PASSA pelo pavimento (QLNE-…), só vale o contrário: o que está na planta tem de existir no unifilar.
Bitola da planta × seção do unifilar sai junto, por circuito.

Uso: python c8_circuitos.py --quadros q025.json q026.json --leitura leitura_obram016.yaml \
        --completos QLN-TIPA,QLN-TIPB --saida c8_circuitos_obram016.json
"""
import argparse
import json
import re
from collections import defaultdict

import yaml

ap = argparse.ArgumentParser()
ap.add_argument("--quadros", nargs="+", required=True)
ap.add_argument("--leitura", required=True)
ap.add_argument("--completos", default="", help="quadros cujas cargas estão todas no pavimento (exige 100%% dos circuitos)")
ap.add_argument("--calc", help="calc_*.json do motor (modo circuitos por tracinho: a presença vem de trechos_fase)")
ap.add_argument("--saida", required=True)
a = ap.parse_args()

norm = lambda n: re.sub(r"\s+", "", str(n)).upper()
uni = {}
for f in a.quadros:
    for Q in json.load(open(f))["quadros"]:
        uni[Q["quadro"]] = {norm(c["n"]): c for c in Q.get("circuitos", [])}

L = yaml.safe_load(open(a.leitura))
planta = defaultdict(lambda: defaultdict(dict))    # quadro → instância → n → registro
soltos = defaultdict(lambda: defaultdict(list))     # quadro → n → chaves de pedaços sem quadro
for chave, c in L["circuitos"].items():
    # "<Q>:<n>@<nó do QD>" = circuito ligado àquele quadro; "<Q>:<n>#<k>" = pedaço do circuito SEM quadro associado
    if ":" not in str(chave):          # leitura de UM quadro (TAG): o quadro é a `origem`, a instância é o nó QD
        qd_no = next((k for k, v in L["nos"].items() if v.get("tipo") == "qd"), "-")
        chave = f"{L.get('origem')}:{chave}@{qd_no}"
    m = re.match(r"^(.+?):([^@#]+)(?:@([^#]+))?(?:#(\d+))?$", chave)
    if not m:
        continue
    q, n = m.group(1), norm(m.group(2))
    if m.group(3):
        planta[q][m.group(3)][n] = c
    else:
        soltos[q][n].append(chave)

if a.calc:   # no modo "circuitos por tracinho" os trechos de cada circuito estão no cálculo, não na leitura
    for e in json.load(open(a.calc)):
        q, n = e.get("origem"), norm(e.get("circ"))
        qd_no = next((k for k, v in L["nos"].items() if v.get("tipo") == "qd"), "-")
        reg = planta[q][qd_no].setdefault(n, {"descricao": e.get("descricao"), "bitola": {"F": e.get("fase_mm2")}})
        reg["trechos"] = reg.get("trechos") or ({f"fase{i}": m for i, m in enumerate(e.get("trechos_fase") or [])} or None)
        reg.setdefault("bitola", {"F": e.get("fase_mm2")})

# subcircuito "1E" (parte do circuito 1) conta como o circuito-base quando o unifilar não tem o "1E"
for q, insts_ in planta.items():
    U = uni.get(q, {})
    for inst, cs in insts_.items():
        for n in list(cs):
            base = re.match(r"^(\d+)[A-Z]$", n)
            if U and n not in U and base and base.group(1) in U and base.group(1) not in cs:
                cs[base.group(1)] = dict(cs[n], subcircuito=n)

completos = set(filter(None, a.completos.split(",")))
res = {"faltando_na_planta": [], "fora_do_unifilar": [], "bitola_diferente": [], "descricao_diferente": [], "por_quadro": {},
       "pedacos_sem_quadro": {q: {n: len(v) for n, v in d.items()} for q, d in soltos.items()}}
for q in sorted(set(uni) | set(planta)):
    U = uni.get(q, {})
    ativos = {n for n, c in U.items() if not c.get("reserva")}
    insts = planta.get(q, {})
    reg = {"no_unifilar": len(ativos), "instancias_na_planta": len(insts), "completo_exigido": q in completos}
    if q in completos:
        for inst, cs in sorted(insts.items()):
            # o mesmo circuito pode vir em vários pedaços (#1, #2…) — conta presença
            presentes = {n for n, c in cs.items() if c.get("trechos")}
            for n in sorted(ativos - presentes):
                res["faltando_na_planta"].append({"quadro": q, "instancia": inst, "circuito": n,
                                                  "descricao": U[n].get("descricao"), "secao_mm2": U[n].get("secao_mm2"),
                                                  "existe_pedaco_sem_quadro": n in soltos.get(q, {})})
        reg["instancias_com_tudo"] = sum(1 for cs in insts.values() if ativos <= {n for n, c in cs.items() if c.get("trechos")})
    for inst, cs in insts.items():
        for n, c in cs.items():
            if U and n not in U and re.match(r"^(\d+)[A-Z]$", n) and re.match(r"^(\d+)", n).group(1) in U:
                continue
            if U and n not in U:
                res["fora_do_unifilar"].append({"quadro": q, "instancia": inst, "circuito": n, "descricao": c.get("descricao")})
            elif U:
                sec = U[n].get("secao_mm2")
                bf = (c.get("bitola") or {}).get("F")
                if sec and bf and abs(float(sec) - float(bf)) > 1e-6:
                    res["bitola_diferente"].append({"quadro": q, "instancia": inst, "circuito": n, "planta_F": bf, "unifilar": sec})
                import unicodedata
                sem = lambda x: "".join(ch for ch in unicodedata.normalize("NFD", norm(x or "")) if ch.isalpha())
                dp, du = sem(c.get("descricao")), sem(U[n].get("descricao"))
                if dp and du and dp[:3] != du[:3]:
                    res["descricao_diferente"].append({"quadro": q, "instancia": inst, "circuito": n,
                                                       "planta": c.get("descricao"), "unifilar": U[n].get("descricao"),
                                                       "leitura": "provável associação errada do circuito na leitura (não é erro do projeto)"})
    if not U:
        reg["aviso"] = "quadro sem unifilar extraído"
    res["por_quadro"][q] = reg

# agrega para leitura humana
def agrupa(lst, chaves):
    g = defaultdict(list)
    for x in lst:
        g[tuple(x[k] for k in chaves)].append(x["instancia"])
    return [{**dict(zip(chaves, k)), "instancias": len(v)} for k, v in sorted(g.items())]

res["resumo"] = {"faltando_na_planta": agrupa(res["faltando_na_planta"], ["quadro", "circuito", "descricao", "existe_pedaco_sem_quadro"]),
                 "fora_do_unifilar": agrupa(res["fora_do_unifilar"], ["quadro", "circuito"]),
                 "bitola_diferente": agrupa(res["bitola_diferente"], ["quadro", "circuito", "planta_F", "unifilar"]),
                 "descricao_diferente": agrupa(res["descricao_diferente"], ["quadro", "circuito", "planta", "unifilar"])}
json.dump(res, open(a.saida, "w"), indent=1, ensure_ascii=False)
for q, r in res["por_quadro"].items():
    print(f"{q:<10} unifilar {r['no_unifilar']:>3} · instâncias na planta {r['instancias_na_planta']:>3}"
          + (f" · com todos os circuitos {r['instancias_com_tudo']}/{r['instancias_na_planta']}" if r["completo_exigido"] else "")
          + (f" · {r['aviso']}" if r.get("aviso") else ""))
print("pedaços de circuito sem quadro associado:", res["pedacos_sem_quadro"])
for k, v in res["resumo"].items():
    print(f"{k}:")
    for x in v:
        print("   ", x)
