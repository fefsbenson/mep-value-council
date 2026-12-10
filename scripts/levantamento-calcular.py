"""C6 — Motor de cálculo determinístico de cabos: grafo (C2) + leitura do agente (rótulos, condutores por trecho) →
metros por circuito, por trecho e por condutor, com as verticais pela regra do operador.

O agente LÊ (o que cada nó é, quais condutores passam em cada trecho); este motor CALCULA. Nenhuma aritmética no LLM.

Regras (operador, Obra T — AUDITORIA-VERTICAIS):
- horizontal = comprimento da linha + extensão da borda do símbolo até o centro da caixa (0 no quadro).
- trecho de TETO (linha cheia):  vertical em cada ponta = H_teto − altura do ponto  (luz no teto: 0).
- trecho de PISO (tracejada):    vertical em cada ponta = altura do ponto + contrapiso.
- QUADRO: teto → H_teto − topo do QD; piso → base do QD + contrapiso.
- caixa atravessada: cada trecho conta sua própria descida/subida (desce e sobe).
- terra: no mesmo trecho conta UMA vez (fica no primeiro circuito que o declara; os demais recebem o aviso).
- sobra: nº de pontas de condutor em caixa × sobra_caixa + condutores no quadro × sobra_quadro (relatada à parte).

Uso: python levantamento-calcular.py LEITURA.yaml SAIDA.json
LEITURA.yaml:
  grafo: g011.json            vista: planta
  local: "Apartamento tipo A"  repeticoes: 68   prancha: "011"   origem: QD-TIPO-1
  alturas: {H_teto: 2.60, contrapiso: 0.05, qd_topo: 1.80, qd_base: 1.40}
  sobra: {caixa_m: 0.15, quadro_m: 0.50}
  nos: {S25: {rotulo: QD-TIPO-1, tipo: qd}, S04: {rotulo: 1A, tipo: luz},
        S21: {rotulo: "cx S_P^ABC", tipo: interruptor, altura: 1.05, altura_por_circuito: {"4": 0.25}}}
  excluir: {R050: "alimentador (vide pavimento tipo)"}
  extras:  [{id: X01, de: S16, para: S15, comprimento_m: 0.24, plano: parede, nota: "..."}]
  circuitos:
    "1": {descricao: Iluminação, especificacao: circuito_450/750V, bitola: {F: 1.5, N: 1.5, T: 1.5, R: 1.5},
          trechos: {R044: "F N T", R046: "F N T R3", X01: "F R1"},
          ajustes: {R061: {vert_de: 0}}}       # opcional: sobrepõe vertical de uma ponta / plano
  Opcionais (caminho DWG, levantamento-dwg-leitura.py): metodo (texto da coluna método, global ou por circuito) e
  avisos_leitura (lista: anotação ambígua, circuito sem QD, quadro decidido pelo QD…), impressos como aviso.
"""
import json, re, sys, collections
import yaml

import os
L = yaml.safe_load(open(sys.argv[1]))
BASE = os.path.dirname(os.path.abspath(sys.argv[1]))          # caminhos do YAML relativos a ele
P = lambda x: x if os.path.isabs(x) else os.path.join(BASE, x)
G = json.load(open(P(L["grafo"])))[L["vista"]]
H = L["alturas"]; SOB = L.get("sobra", {"caixa_m": 0.15, "quadro_m": 0.50})
NOS = L.get("nos", {})
EXC = L.get("excluir", {}) or {}
A = {e["id"]: dict(e) for e in G["arestas"]}
for x in L.get("extras", []) or []:
    A[x["id"]] = {"id": x["id"], "de": x["de"], "para": x["para"], "linha": x.get("plano", "parede"),
                  "comprimento_m": x["comprimento_m"], "ext_de_m": 0, "ext_para_m": 0, "extra": True,
                  "nota": x.get("nota", ""), "vert_de": x.get("vert_de"), "vert_para": x.get("vert_para")}


def plano(e, aj):
    p = aj.get("plano") or e["linha"]
    return {"cheia": "teto", "tracejada": "piso"}.get(p, p)


def altura(nid, circ):
    n = NOS.get(nid, {})
    return (n.get("altura_por_circuito") or {}).get(str(circ), n.get("altura"))


def vertical(nid, pl, circ):
    n = NOS.get(nid, {}); t = n.get("tipo")
    if t == "qd":
        return {"teto": H["H_teto"] - H["qd_topo"], "piso": H["qd_base"] + H["contrapiso"]}.get(pl, 0.0)
    if t == "luz" and pl == "teto": return 0.0
    if t == "passagem": return 0.0           # caixa de passagem no plano do eletroduto (laje/piso): sem descida
    h = altura(nid, circ)
    if h is None: raise SystemExit(f"nó {nid} ({n.get('rotulo')}) sem altura para o circuito {circ}")
    if pl == "teto": return round(H["H_teto"] - h, 3)
    if pl == "piso": return round(h + H["contrapiso"], 3)
    return 0.0  # parede / forro: o agente informa vert_de/vert_para


def grupos_por_aresta(T):
    """Grupos de tracinhos por trecho; a MESMA anotação repetida no mesmo trecho (duas chamadas iguais) conta uma vez."""
    lim = 0.05 * G["m_por_pt"] / (0.0254 / 72 * 25)
    vistos, out = collections.defaultdict(set), collections.defaultdict(list)
    for an in sorted(T["anotacoes"], key=lambda x: x["id"]):
        if not an.get("aresta") or (an.get("dist_m") or 0) > lim: continue
        chave = tuple(an["grupos"])
        if chave in vistos[an["aresta"]]: continue
        vistos[an["aresta"]].add(chave); out[an["aresta"]].extend(an["grupos"])
    return out


def cond(s):
    out = collections.Counter()
    for tok in s.split():
        m = re.fullmatch(r"([FNTR])(\d*)", tok)
        if not m: raise SystemExit(f"condutor inválido: {tok}")
        out[m.group(1)] += int(m.group(2) or 1)
    return out


# modo tracinhos: o agente só diz de qual circuito é cada grupo de tiques (por aresta, na ordem do desenho);
# os condutores vêm da geometria (C3). "-" = grupo ignorado (variante, outro sistema).
if L.get("circuitos_por_tracinho"):
    T_ = json.load(open(P(L["tracinhos"])))[L["vista"]]
    grupos_da = grupos_por_aresta(T_)
    for aid, nomes in L["circuitos_por_tracinho"].items():
        gs = grupos_da.get(aid, [])
        if len(gs) != len(nomes): raise SystemExit(f"{aid}: {len(gs)} grupo(s) de tracinhos {gs}, {len(nomes)} nome(s) {nomes}")
        for nome, g_ in zip(nomes, gs):
            if nome == "-": L.setdefault("ignorar_grupos", {}).setdefault(aid, []).append(g_); continue
            # grupo com mais de um circuito sem espaço entre eles: "3: N F | MLS: F F T" (tem de somar o grupo)
            partes = [x.split(":", 1) for x in str(nome).split("|")] if ":" in str(nome) else [[str(nome), g_]]
            soma = collections.Counter()
            for c_, cs_ in partes: soma.update(cs_.split())
            if soma != collections.Counter(g_.split()): raise SystemExit(f"{aid}: divisão {nome} ≠ grupo lido '{g_}'")
            for c_, cs_ in partes:
                tr_ = L["circuitos"].setdefault(c_.strip(), {}).setdefault("trechos", {})
                tr_[aid] = (tr_.get(aid, "") + " " + cs_.strip()).strip()   # mesmo circuito em 2 grupos: soma

terra_dona = {}
linhas, avisos, sobras = [], [], collections.Counter()
for cid, C in L["circuitos"].items():
    aj_all = C.get("ajustes", {}) or {}
    t = {"F": [], "N": [], "T": [], "R": []}
    desc = {}
    for aid, cs in C["trechos"].items():
        if aid in EXC: raise SystemExit(f"circuito {cid} usa trecho excluído {aid}")
        e = A[aid]; aj = aj_all.get(aid, {}); pl = plano(e, aj)
        ext_u = 0 if NOS.get(e["de"], {}).get("tipo") == "qd" else e.get("ext_de_m", 0)
        ext_v = 0 if NOS.get(e["para"], {}).get("tipo") == "qd" else e.get("ext_para_m", 0)
        hz = round(e["comprimento_m"] + ext_u + ext_v, 3)
        vu = aj.get("vert_de", e.get("vert_de"));  vu = vertical(e["de"], pl, cid) if vu is None else vu
        vv = aj.get("vert_para", e.get("vert_para")); vv = vertical(e["para"], pl, cid) if vv is None else vv
        tr = round(hz + vu + vv, 3)
        k = cond(cs)
        if k["T"]:
            dono = terra_dona.setdefault(aid, cid)
            if dono != cid:
                avisos.append(f"terra do trecho {aid} já contado no circuito {dono}; não somado no {cid}")
                k["T"] = 0
        for f in "FNT":
            for _ in range(k[f]): t[f].append(tr)
        for _ in range(k["R"]): t["R"].append(tr)
        nome = lambda n: NOS.get(n, {}).get("rotulo", n)
        desc[aid] = (f"{nome(e['de'])}→{nome(e['para'])} ({pl}) | horiz {hz:.2f} + vert {vu:.2f}+{vv:.2f} = {tr:.2f} m"
                     f" | {cs}" + (f" | {e['nota']}" if e.get("nota") else ""))
        # sobra: pontas em caixa (cada condutor deixa sobra nas duas caixas do trecho; no QD, sobra de quadro)
        for nid in (e["de"], e["para"]):
            q = sum(k.values())
            sobras["quadro" if NOS.get(nid, {}).get("tipo") == "qd" else "caixa"] += q
    b = C["bitola"]
    linhas.append({
        "grupo": L.get("grupo", "MOTOR"), "prancha": L.get("prancha", ""), "local": L["local"],
        "repeticoes": C.get("repeticoes", L["repeticoes"]), "origem": C.get("origem", L.get("origem")), "tipo": "Circuito",
        "especificacao": C.get("especificacao", "circuito_450/750V"), "circ": cid, "descricao": C["descricao"],
        "n_fases": 1, "fase_mm2": b["F"], "neutro_mm2": b.get("N", 0) if t["N"] else 0,
        "terra_mm2": b.get("T", 0) if t["T"] else 0, "retorno_mm2": b.get("R", b["F"]),
        "trechos_fase": t["F"], "trechos_neutro": t["N"], "trechos_terra": t["T"],
        "retornos": [[x] for x in t["R"]] if t["R"] else None,
        "trechos_desc": desc, "obs": C.get("obs", ""), "metodo": C.get("metodo", L.get("metodo", "motor C6 (grafo vetorial + regra de verticais)"))})

# conferência com os tracinhos lidos pela geometria (C3): por trecho, F/N/R iguais e terra presente
divergencias = []
if L.get("tracinhos"):
    T = json.load(open(P(L["tracinhos"])))[L["vista"]]
    ign = L.get("ignorar_grupos", {}) or {}
    lido = collections.defaultdict(collections.Counter)
    for aid_, gs_ in grupos_por_aresta(T).items():
        for g_ in gs_:
            if g_ in (ign.get(aid_) or []): continue
            lido[aid_].update(g_.split())
    decl = collections.defaultdict(collections.Counter)
    for cid, C in L["circuitos"].items():
        for aid, cs in C["trechos"].items(): decl[aid].update(cond(cs))
    for aid in sorted(set(lido) | {k for k in decl if k in A and not A[k].get("extra")}):
        x, y = lido.get(aid, collections.Counter()), decl.get(aid, collections.Counter())
        ok = all(x[f] == y[f] for f in "FNR") and (x["T"] > 0) == (y["T"] > 0)
        if aid in EXC: continue
        if not ok: divergencias.append(f"{aid}: tracinhos {dict(x)} × leitura {dict(y)}")
    print(f"conferência com tracinhos: {len(set(lido) - set(EXC))} trechos anotados, {len(divergencias)} divergência(s)")
    for d_ in divergencias: print("  DIVERGE", d_)

# conferência com os símbolos reconhecidos pela legenda (C4): família do nó (luz/interruptor/tomada/qd) e altura
if L.get("simbolos"):
    SB = json.load(open(P(L["simbolos"])))[L["vista"]]["nos"]
    fam = lambda t: "qd" if t.startswith("quadro") else "luz" if t.startswith(("luz", "luminaria", "arandela")) else \
        "interruptor" if t.startswith("interruptor") else "tomada" if t.startswith("tomada") else None
    avisos_s = []
    mesma_caixa = collections.defaultdict(set)      # extra de 0 m = mesma caixa (ex.: ponta livre na moldura do conjunto)
    for e in L.get("extras", []) or []:
        if not e.get("comprimento_m"): mesma_caixa[e["de"]].add(e["para"]); mesma_caixa[e["para"]].add(e["de"])
    for nid, n in NOS.items():
        if nid.startswith("X") or not n.get("tipo"): continue
        achados = [x for x in SB.get(nid, []) if x.get("tipo")]
        if not achados: achados = [x for m in sorted(mesma_caixa[nid]) for x in SB.get(m, []) if x.get("tipo")]
        fams = {fam(x["tipo"]) for x in achados} - {None}
        if not fams: avisos_s.append(f"{nid} ({n.get('rotulo')}): nenhum símbolo da legenda reconhecido"); continue
        if n["tipo"] not in fams: avisos_s.append(f"{nid} ({n.get('rotulo')}): leitura '{n['tipo']}' × legenda {sorted(fams)}")
        alts = {x.get("altura") for x in achados if fam(x["tipo"]) == n["tipo"] and x.get("altura") is not None}
        h = n.get("altura")
        if h is not None and alts and h not in alts:
            avisos_s.append(f"{nid} ({n.get('rotulo')}): altura {h} × padrão da legenda {sorted(alts)} (conferir tabela de uso)")
    print(f"conferência com símbolos da legenda: {len(avisos_s)} aviso(s)")
    for x in avisos_s: print("  SÍMBOLO", x)

tot = collections.Counter()
for ln in linhas:
    for f, k in (("F", "trechos_fase"), ("N", "trechos_neutro"), ("T", "trechos_terra")):
        tot[f] += sum(ln[k])
    tot["R"] += sum(x[0] for x in (ln["retornos"] or []))
json.dump(linhas, open(sys.argv[2], "w"), ensure_ascii=False, indent=1)
print("por unidade:", {k: round(v, 2) for k, v in tot.items()}, "| total", round(sum(tot.values()), 2), "m")
for ln in linhas:
    s = sum(ln["trechos_fase"]) + sum(ln["trechos_neutro"]) + sum(ln["trechos_terra"]) + sum(x[0] for x in (ln["retornos"] or []))
    print(f"  circ {ln['circ']:5s} {s:7.2f} m/unid  F {sum(ln['trechos_fase']):6.2f} N {sum(ln['trechos_neutro']):6.2f}"
          f" T {sum(ln['trechos_terra']):6.2f} R {sum(x[0] for x in (ln['retornos'] or [])):6.2f}")
print("sobra estimada (não somada):", f"{sobras['caixa']} pontas em caixa × {SOB['caixa_m']} m + {sobras['quadro']} no quadro × {SOB['quadro_m']} m"
      f" = {sobras['caixa'] * SOB['caixa_m'] + sobras['quadro'] * SOB['quadro_m']:.1f} m/unid")
for a_ in avisos: print("  aviso:", a_)
if L.get("avisos_leitura"):
    print(f"avisos da leitura: {len(L['avisos_leitura'])}")
    for a_ in L["avisos_leitura"]: print("  aviso (leitura):", a_)
