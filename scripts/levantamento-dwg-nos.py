"""Blocos do DWG → nós do grafo (rascunho de tipo/altura) e fiação → circuitos por trecho.

Entrada: a saída do levantamento-dwg-c1.py (blocos com nome, atributos e posição no PDF; chamadas de fiação) e o
grafo (C2) feito sobre ela. Saída:
- rascunho de nós no formato do `levantamento-simbolos.py --rascunho` ({Sxx: {tipo, altura, simbolos}});
- circuitos por trecho (`circuitos_por_trecho`, `detalhe`) para o levantamento-dwg-leitura.py;
- placar: nós com tipo, pontas livres que viram ponto, fiação ligada a trecho.

Duas fontes de fiação (--fonte):
- `chamadas` (padrão quando o C1 traz chamadas): cada MULTILEADER de fiação liga-se ao trecho pela SETA (a ponta da
  linha de chamada encosta no eletroduto). Os condutores saem dos TIQUES do bloco-conteúdo, pela forma, conforme a
  legenda do ObraM ("eletroduto com indicação de fio — retorno, fase, neutro e terra"): tique inteiro (cruza a
  linha-base) = fase; inteiro com gancho no lado da letra = neutro; inteiro com barra no lado do número = terra;
  meio tique do lado do número = retorno (letra de comando embaixo). Cada tique fica com o número de circuito mais
  perto ao longo da linha-base. Quadro, seção e descrição vêm do bloco de anotação EIL_*_LINK_* mais próximo com o
  MESMO número (os números 1–8 se repetem em cada apartamento).
- `links` (como na origem): o ponto de inserção do bloco EIL_*_LINK_* vai para o trecho mais próximo (≤ --raio-m).
  Atenção: o bloco LINK NÃO tem tique (só atributos); no ObraM ele é o rótulo do circuito junto ao ponto.

Alturas (legenda da prancha ObraM 016): BAIXA = 0,40 m · MÉDIA = 1,00 m · ALTA = 2,10 m · QD base 1,20 m.

Uso: python levantamento-dwg-nos.py c1.json grafo.json --saida-nos rascunho.yaml --saida-fiacao fiacao.yaml
       [--fonte chamadas|links] [--raio-m 0.40] [--seta-m 0.05] [--quadro-raio-m 6]
"""
import argparse
import json
import math
import re
from collections import Counter, defaultdict

import yaml

ap = argparse.ArgumentParser()
ap.add_argument("c1")
ap.add_argument("grafo")
ap.add_argument("--vista", default="planta")
ap.add_argument("--raio-m", type=float, default=0.40, help="distância máx. (m reais) do bloco à caixa do nó ou ao trecho; o "
                "ponto de inserção do bloco fica na parede/etiqueta, não sobre o eletroduto (ObraM: 98 % a ≤ 0,4 m)")
ap.add_argument("--baixa", type=float, default=0.40)
ap.add_argument("--media", type=float, default=1.00)
ap.add_argument("--alta", type=float, default=2.10)
ap.add_argument("--fonte", choices=["chamadas", "links"], default=None,
                help="de onde vem a fiação por trecho; padrão: chamadas se o C1 as trouxer, senão links")
ap.add_argument("--seta-m", type=float, default=0.05, help="distância máx. (m) da seta da chamada ao eixo do trecho")
ap.add_argument("--quadro-raio-m", type=float, default=6.0,
                help="raio (m) para achar o bloco LINK com o mesmo número de circuito (quadro, seção, descrição)")
ap.add_argument("--saida-nos", required=True)
ap.add_argument("--saida-fiacao", required=True)
a = ap.parse_args()

V = json.load(open(a.c1))[a.vista]
G = json.load(open(a.grafo))[a.vista]
mpt = V["m_por_pt"]
raio = a.raio_m / mpt


def nome_curto(n):
    return n.split("$")[-1]


def altura_do_nome(n):
    u = n.upper()
    if "BAIX" in u: return a.baixa
    if "MEDI" in u: return a.media
    if "ALTA" in u: return a.alta
    return None


def tipo_do_bloco(n):
    """Tipo de ponto pelo nome do bloco (padrão SPHE do ObraM); None = não é ponto elétrico desta prancha."""
    u = nome_curto(n).upper()
    if not u.startswith("SPHE-"):
        return None
    if re.search(r"-E(IT|TE|TV)-|RJ11|ANTENA|EB30", u): return "sistemas"
    if "QD" in u: return "qd"
    if "CAMPAINHA" in u: return "campainha"
    if "INTCAMP" in u: return "interruptor_campainha"
    if "ALIM-" in u or "MEC-" in u: return None                     # anotação de alimentador / furo de laje
    if "SENSORPRESENCA" in u: return "sensor_presenca"
    if "BLAUTO" in u: return "bloco_autonomo"
    if "232PAREDE" in u: return "luz_parede"
    if "232EM" in u or "232TETO" in u: return "luz_teto"
    if "CABO_FLEX" in u: return "caixa"
    if "ACIONINC" in u: return "sistemas"
    if "LUMIN" in u or "ARAND" in u or "PLAFON" in u: return "luz_parede" if "ARAND" in u else "luz_teto"
    if "INT" in u and "TOM" in u: return "tomada_interruptor"
    if re.search(r"-EIL-INT|INTSIMP|INTPAR|INTBIP", u): return "interruptor"
    if "TOM" in u or re.search(r"2PL|PL_GER", u): return "tomada"
    if "AQUEC" in u: return "ponto_aquecedor"
    if "CXP" in u or "LOGCXP" in u: return "caixa"
    if "MEDREMOTA" in u: return "medidor"
    return "outro_eletrico"


PRIORIDADE = ["qd", "tomada_interruptor", "tomada", "interruptor", "interruptor_campainha", "campainha", "ponto_aquecedor",
              "luz_parede", "luz_teto", "sensor_presenca", "bloco_autonomo", "medidor", "caixa", "outro_eletrico", "sistemas"]


def dist_caixa(p, b):
    dx = max(b[0] - p[0], p[0] - b[2], 0)
    dy = max(b[1] - p[1], p[1] - b[3], 0)
    return math.hypot(dx, dy)


pontos = []
anotacoes = []
vistos = set()
duplicados = 0
for b in V["blocos"]:
    chave = (b["nome"], round(b["xy_pt"][0], 1), round(b["xy_pt"][1], 1))
    if chave in vistos:  # o mesmo bloco aninhado em dois níveis (xref + bloco do apto) aparece duas vezes
        duplicados += 1
        continue
    vistos.add(chave)
    n = nome_curto(b["nome"])
    if re.match(r"EIL_.*LINK", n, re.I):
        anotacoes.append(b)
        continue
    t = tipo_do_bloco(b["nome"])
    if t:
        pontos.append({**b, "tipo": t, "altura": altura_do_nome(n) if t not in ("luz_teto", "qd") else None})

# ---------------------------------------------------------------- nós: bloco mais próximo da caixa de cada nó
nos = G["nos"]
por_no = defaultdict(list)
usados = set()
for k, p in enumerate(pontos):
    d, nid = min((dist_caixa(p["xy_pt"], n["bbox_pt"]), n["id"]) for n in nos)
    if d <= raio:
        por_no[nid].append(p)
        usados.add(k)
tipo_no = {n["id"]: n["tipo"] for n in nos}
rascunho = {}
for nid, ps in sorted(por_no.items()):
    # o conjunto (interruptor + tomada) e a tomada mais alta definem a altura do nó; luminária = teto
    eletricos = [p for p in ps if p["tipo"] != "sistemas"]   # telecom/incêndio tem rede própria: só tipa se não há elétrico
    ps_ = eletricos or ps
    tipos = Counter(p["tipo"] for p in ps_)
    # QD manda no nó: o símbolo do QD encosta no interruptor ao lado e o grafo une os dois (ObraM: 6 aptos espelhados)
    # empate: o ponto com altura (desce até ele) antes de luz/caixa — determinístico (R27.21)
    principal = "qd" if "qd" in tipos else min(tipos.items(), key=lambda kv: (-kv[1], PRIORIDADE.index(kv[0])
                                                                                if kv[0] in PRIORIDADE else 99, kv[0]))[0]
    ps = ps_
    alturas = sorted({p["altura"] for p in ps if p["altura"] is not None})
    rascunho[nid] = {"tipo": principal, "altura": alturas[-1] if alturas else None,
                     "simbolos": sorted({nome_curto(p["nome"]) for p in ps}),
                     "tipo_grafo": tipo_no[nid]}

# ---------------------------------------------------------------- geometria comum
def dseg(p, a_, b_):
    ax, ay = a_; bx, by = b_; px, py = p
    dx, dy = bx - ax, by - ay
    L2 = dx * dx + dy * dy or 1e-9
    t = max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L2))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def dpoli(p, pts):
    return min(dseg(p, pts[i], pts[i + 1]) for i in range(len(pts) - 1))


def norm_circ(c):
    return str(c or "").replace("\xa0", "").strip()


arestas = [e for e in G["arestas"] if len(e["pts_pt"]) >= 2]
A_ = {e["id"]: e for e in arestas}
no_por_id = {n["id"]: n for n in nos}
incid = defaultdict(list)
for e in arestas:
    incid[e["de"]].append(e["id"]); incid[e["para"]].append(e["id"])


def trechos_proximos(p):
    """[(dist_pt, id)] ordenado; desempate por id (R27.21)."""
    return sorted((dpoli(p, e["pts_pt"]), e["id"]) for e in arestas)


fonte = a.fonte or ("chamadas" if V.get("chamadas") else "links")
por_aresta = defaultdict(list)
sem_trecho = []
placar_ch = Counter()

# ---------------------------------------------------------------- fonte "links": inserção do bloco LINK → trecho mais próximo
if fonte == "links":
    for b in anotacoes:
        at = b["atributos"]
        ds = trechos_proximos(b["xy_pt"])
        d, aid = ds[0]
        ambigua = len(ds) > 1 and (ds[1][0] - d) * mpt < 0.05
        reg = {"circuito": at.get("CIRCUITO"), "comando": at.get("COMANDO") or None, "condutores": at.get("FNT"),
               "bitola": at.get("SECCAO"), "quadro": at.get("QUADRO"), "descricao": (at.get("DESCRICAO") or "").strip(),
               "dist_m": round(d * mpt, 3), "ambigua_com": ds[1][1] if ambigua else None}
        if d * mpt <= a.raio_m:
            por_aresta[aid].append(reg)
        else:
            sem_trecho.append(reg)


# ---------------------------------------------------------------- fonte "chamadas": seta → trecho; tiques → condutores
def ler_tiques(ch):
    """Condutores por circuito a partir da forma dos tiques (ver docstring). Devolve [{circuito, conds, comandos}] e avisos."""
    avisos_ = []
    base = [t for t in ch["tiques_pt"] if "LCH" in t["camada"].upper()]
    if not base:
        return None, ["sem linha-base"]
    comp = lambda pts: sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))
    bl = max(base, key=lambda t: comp(t["pts_pt"]))["pts_pt"]
    p0, p1 = bl[0], bl[-1]
    L = math.dist(p0, p1) or 1e-9
    u = ((p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L)
    n = (-u[1], u[0])
    U = lambda q: (q[0] - p0[0]) * u[0] + (q[1] - p0[1]) * u[1]
    Vn = lambda q: (q[0] - p0[0]) * n[0] + (q[1] - p0[1]) * n[1]
    circs = [t for t in ch["textos"] if re.fullmatch(r"\d+[A-Z]?", norm_circ(t["texto"]))]
    letras = [t for t in ch["textos"] if re.fullmatch(r"[a-z]{1,2}", t["texto"].strip())]
    bitolas = [t for t in ch["textos"] if re.fullmatch(r"\d+[.,]\d+", t["texto"].strip())]   # "g / 1.5": bitola do retorno
    if not circs:
        return None, ["sem número de circuito"]
    sv = 1.0 if sum(Vn(t["xy_pt"]) for t in circs) >= 0 else -1.0     # lado do número = +v
    Vs = lambda q: sv * Vn(q)
    tiques, barras = [], []
    for t in ch["tiques_pt"]:
        if t["pts_pt"] is bl:
            continue
        pts = t["pts_pt"]
        perp, par = [], []
        for i in range(len(pts) - 1):
            a0, a1 = pts[i], pts[i + 1]
            d = math.dist(a0, a1)
            if d < 1e-6:
                continue
            cosu = abs((a1[0] - a0[0]) * u[0] + (a1[1] - a0[1]) * u[1]) / d
            (perp if cosu < 0.5 else par).append((a0, a1))
        if perp:
            for a0, a1 in perp:
                tiques.append({"u": (U(a0) + U(a1)) / 2, "vmin": min(Vs(a0), Vs(a1)), "vmax": max(Vs(a0), Vs(a1)),
                               "anexos": [Vs(((b0[0] + b1[0]) / 2, (b0[1] + b1[1]) / 2)) for b0, b1 in par]})
        else:
            for b0, b1 in par:
                barras.append({"u0": min(U(b0), U(b1)), "u1": max(U(b0), U(b1)), "v": (Vs(b0) + Vs(b1)) / 2})
    if not tiques:
        return None, ["sem tique"]
    h = max(max(abs(t["vmin"]), abs(t["vmax"])) for t in tiques)
    eps = 0.25 * h
    for b in barras:                                    # barra solta do terra: no topo de um tique, centrada nele
        cand = [t for t in tiques if b["u0"] - eps <= t["u"] <= b["u1"] + eps
                and min(abs(b["v"] - t["vmax"]), abs(b["v"] - t["vmin"])) <= eps]   # traço de fração ("g/1.5") fica longe
        if cand:
            t = min(cand, key=lambda t: (abs(t["u"] - (b["u0"] + b["u1"]) / 2), t["u"]))
            t["anexos"].append(b["v"])
        else:
            avisos_.append("barra sem tique (traço de fração da bitola)")
    for t in tiques:
        cruza = t["vmin"] < -eps and t["vmax"] > eps
        pos = any(v > eps for v in t["anexos"]); neg = any(v < -eps for v in t["anexos"])
        if cruza and pos and not neg: t["c"] = "T"
        elif cruza and neg and not pos: t["c"] = "N"
        elif cruza and not t["anexos"]: t["c"] = "F"
        elif not cruza and t["vmin"] >= -eps and t["vmax"] > eps and not t["anexos"]: t["c"] = "R"
        else:
            t["c"] = "?"; avisos_.append(f"tique de forma desconhecida (v {t['vmin']:.1f}..{t['vmax']:.1f}, anexos {len(t['anexos'])})")
    cu = sorted((U(t["xy_pt"]), norm_circ(t["texto"])) for t in circs)
    grupos = defaultdict(lambda: {"conds": Counter(), "comandos": [], "bitola_R": None})
    for t in tiques:
        _, c = min((abs(t["u"] - uc), c) for uc, c in cu)
        t["circ"] = c
        grupos[c]["conds"][t["c"]] += 1
    rs = [t for t in tiques if t["c"] == "R"]
    for l in letras:
        if rs:
            t = min(rs, key=lambda t: (abs(t["u"] - U(l["xy_pt"])), t["u"]))
            grupos[t["circ"]]["comandos"].append(l["texto"].strip())
    for b in bitolas:
        if rs:
            t = min(rs, key=lambda t: (abs(t["u"] - U(b["xy_pt"])), t["u"]))
            grupos[t["circ"]]["bitola_R"] = float(b["texto"].strip().replace(",", "."))
    return [{"circuito": c, **g} for c, g in grupos.items()], avisos_


links_por_circ = defaultdict(list)
for b in anotacoes:
    links_por_circ[norm_circ(b["atributos"].get("CIRCUITO"))].append(b)


def link_do_circuito(c, p):
    """Bloco LINK mais próximo com o mesmo número; ambíguo se outro quadro está quase à mesma distância."""
    cand = sorted((math.dist(p, b["xy_pt"]) * mpt, i, b) for i, b in enumerate(links_por_circ.get(c, [])))
    cand = [x for x in cand if x[0] <= a.quadro_raio_m]
    if not cand:
        return None, None
    d0, _, b0 = cand[0]
    q0 = b0["atributos"].get("QUADRO")
    outro = next((b for d, _, b in cand[1:] if b["atributos"].get("QUADRO") != q0 and d <= 1.3 * d0 + 0.5), None)
    return b0, (outro["atributos"].get("QUADRO") if outro else None)


chamadas_lidas = []
if fonte == "chamadas":
    tol = a.seta_m / mpt
    for ch in V.get("chamadas", []):
        placar_ch["chamadas"] += 1
        grupos, av = ler_tiques(ch)
        if grupos is None:
            placar_ch["chamadas sem leitura: " + av[0]] += 1
            continue
        placar_ch["tiques ?"] += sum(1 for x in av if x.startswith("tique"))
        for s_ in ch["setas_pt"]:
            placar_ch["setas"] += 1
            ds = trechos_proximos(s_)
            d, aid = ds[0]
            via = "eixo"
            if d > tol:
                # seta dentro do símbolo do ponto: o trecho é um dos que chegam nele (o mais próximo da seta)
                dentro = [nid for nid, nn in no_por_id.items() if nn.get("bbox_pt") and dist_caixa(s_, nn["bbox_pt"]) <= tol]
                cand = sorted((dpoli(s_, A_[x]["pts_pt"]), x) for nid in dentro for x in incid[nid])
                if cand:
                    d, aid = cand[0]; via = "no"
                else:
                    placar_ch["setas sem trecho"] += 1
                    sem_trecho.append({"chamada": ch["id"], "seta_pt": s_, "dist_m": round(d * mpt, 3),
                                       "circuitos": [g["circuito"] for g in grupos]})
                    continue
            placar_ch["setas no " + via] += 1
            amb = next((x for dd, x in ds[1:] if (dd - d) * mpt < 0.02 and x != aid), None) if via == "eixo" else None
            placar_ch["setas ambíguas (2º trecho a < 2 cm)"] += amb is not None
            for g in grupos:
                lk, outro_q = link_do_circuito(g["circuito"], s_)
                at = lk["atributos"] if lk else {}
                if not lk: placar_ch["circuitos sem LINK no raio"] += 1
                if outro_q: placar_ch["circuitos com quadro ambíguo"] += 1
                lista = [f"R({c})" for c in g["comandos"]] + ["R"] * max(0, g["conds"]["R"] - len(g["comandos"]))
                lista += [k for k in "FNT" for _ in range(g["conds"][k])] + ["?"] * g["conds"]["?"]
                por_aresta[aid].append({
                    "circuito": g["circuito"], "comando": ",".join(g["comandos"]) or None, "condutores": ",".join(lista),
                    "bitola": at.get("SECCAO"), "quadro": at.get("QUADRO") if lk else "?",
                    "descricao": (at.get("DESCRICAO") or "").strip(), "dist_m": round(d * mpt, 3),
                    "bitola_retorno": g["bitola_R"], "ambigua_com": amb, "quadro_ambiguo_com": outro_q, "chamada": ch["id"], "via": via,
                    "link_dist_m": round(math.dist(s_, lk["xy_pt"]) * mpt, 2) if lk else None})
                placar_ch["circuitos ligados"] += 1

# ---------------------------------------------------------------- placar
livres = [n for n in nos if n["tipo"] == "ponta_livre"]
livres_com_ponto = [n["id"] for n in livres if n["id"] in por_no]
com_tipo = len(rascunho)
fia = {aid: [f"{r['quadro']}:{r['circuito']}{('/' + r['comando']) if r['comando'] else ''}: {r['condutores']} #{r['bitola']}"
             for r in rs] for aid, rs in sorted(por_aresta.items())}
sem_fia = [e for e in arestas if e["id"] not in por_aresta]
yaml.safe_dump(rascunho, open(a.saida_nos, "w"), allow_unicode=True, sort_keys=True)
yaml.safe_dump({"fonte": ("chamadas MULTILEADER do DWG (seta → trecho; tiques → condutores; quadro/seção do bloco LINK)"
                          if fonte == "chamadas" else
                          "blocos EIL_*_LINK_* do DWG (atributos CIRCUITO, COMANDO, FNT, SECCAO, QUADRO)"),
                "placar": dict(placar_ch),
                "circuitos_por_trecho": fia, "detalhe": dict(por_aresta), "sem_trecho": sem_trecho,
                "trechos_sem_fiacao": [e["id"] for e in sem_fia]},
               open(a.saida_fiacao, "w"), allow_unicode=True, sort_keys=False)

print(f"blocos duplicados descartados: {duplicados}")
print(f"pontos elétricos no DWG (janela): {len(pontos)} · por tipo: {dict(Counter(p['tipo'] for p in pontos))}")
print(f"nós do grafo: {len(nos)} ({dict(Counter(tipo_no.values()))}) · nós com tipo pelo bloco: {com_tipo}")
print(f"  por tipo do grafo: {dict(Counter(r['tipo_grafo'] for r in rascunho.values()))}")
print(f"  pontas livres que ganham ponto: {len(livres_com_ponto)} de {len(livres)}")
print(f"  pontos sem nó a ≤ {a.raio_m} m: {len(pontos) - len(usados)} · por tipo: {dict(Counter(p['tipo'] for k, p in enumerate(pontos) if k not in usados))}")
print(f"fonte da fiação: {fonte}")
if fonte == "links":
    print(f"anotações ambíguas (2º trecho a < 5 cm do 1º, feixe): {sum(1 for rs in por_aresta.values() for r in rs if r['ambigua_com'])}")
    print(f"anotações de fiação: {len(anotacoes)} · ligadas a trecho (≤ {a.raio_m} m): {sum(len(v) for v in por_aresta.values())} "
          f"em {len(por_aresta)} trechos · sem trecho: {len(sem_trecho)}")
else:
    print("chamadas:", dict(placar_ch))
print(f"trechos com fiação: {len(por_aresta)} de {len(arestas)} · sem fiação: {len(sem_fia)} "
      f"({sum(e['comprimento_m'] for e in sem_fia):.1f} m)")
