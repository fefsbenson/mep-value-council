"""Prumada — trechos VERTICAIS entre pavimentos (alimentadores e circuitos do condomínio) + horizontal do alimentador.

Diretriz do operador (2026-10-13): levantar o horizontal E a prumada pela documentação; a lista do projetista só confere.

Entrada: building.yaml do projeto, seção `modelo_vertical` (níveis com fonte, caixa de prumada, regra do nome do QD,
pranchas por torre) + saídas do motor por prancha (`g.json` do C2, `est.json` do estudo) + o PDF (rótulos e símbolo
"Direta"). Nada de lista na medição; a lista entra só no bloco `comparacao_lista`.

O que calcula, por torre:
- horizontal de cada alimentador no pavimento: caminho mínimo no grafo da caixa de prumada até o QD (trechos sem
  alimentador/hall pesam `penalidade`×; pontas a ≤ `gap_pt` emendadas pela distância real — a caixa 400×400 do
  corredor quebra o grafo) + descida/subida em cada ponta pelo estilo do trecho (teto: H_teto − altura da ponta);
- vertical: um trecho por travessia de pavimento, da caixa do pavimento de origem até a do destino (Δ cota);
- circuitos do condomínio que saem da caixa de prumada (dono HALL no est.json) sobem do pavimento de origem até o
  mais alto onde aparecem;
- medição → caixa do térreo (`medicao` por torre, medido na implantação): fora das listas por pavimento;
- comparacao_lista: física × lista e reconstrução pela convenção do software (altura de pavimento da lista, média
  por repetição no tipo), por planta e por edifício.

Uso: python levantamento-prumada.py BUILDING.yaml SAIDA_DIR [--torres A,B,C] [--gap-pt 30] [--penalidade 3]
Saída: SAIDA_DIR/prumada_<proj>.json e SAIDA_DIR/cabos_<PROJ>_<torre>_prumada.json (formato cabos_*.json)
"""
import argparse, collections, glob, heapq, json, math, os, re
import pymupdf, yaml

ap = argparse.ArgumentParser()
ap.add_argument("building"); ap.add_argument("saida")
ap.add_argument("--torres", default=None)
ap.add_argument("--gap-pt", type=float, default=30.0, help="emenda pontas a até X pt (caixa de passagem quebra o grafo)")
ap.add_argument("--penalidade", type=float, default=3.0, help="peso de trecho sem alimentador/hall no caminho mínimo")
a = ap.parse_args()

B = yaml.safe_load(open(a.building)); BASE = os.path.dirname(os.path.abspath(a.building))
MV = B["modelo_vertical"]; PROJ = B.get("projeto", "proj")
NIV = MV["niveis"]; ORD = [n["pav"] for n in NIV]; COTA = {n["pav"]: n["cota_m"] for n in NIV}
PLANTA = MV["planta_por_pavimento"]                       # pav -> papel da planta (terreo/tipo/cobertura)
CX_H, H_TETO, QD_H = MV["caixa_prumada_m"], MV["H_teto_m"], MV["qd_topo_m"]
ALT_ESTILO = {"teto": H_TETO, "direta": H_TETO, "alta": 2.20, "media": 1.20, "baixa": 0.30}
ALT_ESTILO.update(MV.get("altura_estilo_m", {}))
QD_RE = re.compile(MV["qd_regex"]); PAV_DIG = MV["pav_por_digito"]
ALIM = MV["alimentador"]; DIRETA = B["estilos_pdf"]["direta"]["cor"]
DIRP = os.path.join(BASE, MV["dir_pranchas"])
ORIGEM = MV.get("pavimento_origem", ORD[0])
IGN = MV.get("ignorar_circuitos_na_caixa", {}) or {}
torres = a.torres.split(",") if a.torres else list(MV["torres"])
eq = lambda c, r: c is not None and len(c) == 3 and all(abs(x - y) < 0.03 for x, y in zip(c, r))
TOK = re.compile(r"([FNTR])([^@\s]*)@([^/\s]+)/([\d.]+)")
BIT = lambda b: "%g" % float(b)                                  # 10 -> "10", 2.5 -> "2.5" (chave da lista.json)


def travessias(de, para):
    """[(pav_de, pav_para, metros)] entre a caixa de `de` e a de `para` (pavimentos consecutivos da lista de níveis)."""
    i, j = ORD.index(de), ORD.index(para)
    return [(ORD[k], ORD[k + 1], round(COTA[ORD[k + 1]] - COTA[ORD[k]], 3)) for k in range(i, j)]


def ponta(estilo, h):
    return abs(ALT_ESTILO.get(estilo, H_TETO) - h)


def ler_planta(cod, papel, extras):
    pdf = glob.glob(os.path.join(MV["pdf_dir"], MV["pdf_padrao"].format(cod=cod)))[0]
    pg = pymupdf.open(pdf)[0]; RM = pg.rotation_matrix
    d = os.path.join(DIRP, cod)
    G = json.load(open(f"{d}/g.json"))["planta"]; E = json.load(open(f"{d}/est.json")); mpp = G["m_por_pt"]
    rot = lambda xy: (lambda q: (q.x, q.y))(pymupdf.Point(*xy) * RM)
    XY = {n["id"]: rot(n["xy_pt"]) for n in G["nos"]}
    fia = {}
    for k, v in E["fiacao_por_trecho"].items():
        for r in k.split("+"): fia[r] = v
    fi = lambda aid: fia.get(aid) or fia.get(aid.rstrip("ab")) or ""
    EST = {e["id"]: e["estilo"] for e in G["arestas"]}
    adj = collections.defaultdict(list)
    for e in G["arestas"]:
        f = fi(e["id"]); w = e["comprimento_m"]; pen = 1.0 if ("ALIM" in f or "HALL" in f) else a.penalidade
        adj[e["de"]].append((e["para"], w, w * pen, e["id"])); adj[e["para"]].append((e["de"], w, w * pen, e["id"]))
    ids = sorted(XY)
    for i, u in enumerate(ids):
        for v in ids[i + 1:]:
            dd = math.dist(XY[u], XY[v])
            if dd <= a.gap_pt:
                w = dd * mpp; adj[u].append((v, w, w * a.penalidade, "gap")); adj[v].append((u, w, w * a.penalidade, "gap"))
    WORDS = []
    for w in pg.get_text("words"):
        r = pymupdf.Rect(w[:4]) * RM; r.normalize(); WORDS.append((((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2), w[4]))
    # caixa de prumada = símbolo "Direta" (sobe/desce, vermelho) sobre o bloco da caixa (2 triângulos cheios, `caixa_cor`)
    reds, gravatas = [], []
    for g in pg.get_drawings():
        r = g["rect"] * RM; r.normalize()
        if r.width > 40 or r.height > 40: continue                      # amostra da legenda
        c = ((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2)
        if eq(g.get("color"), DIRETA) and all(math.dist(c, q) > 15 for q in reds): reds.append(c)
        if eq(g.get("fill"), MV["caixa_prumada_cor"]) and len(g["items"]) == 3: gravatas.append(c)
    caixas = [c for c in reds if sum(1 for q in gravatas if math.dist(c, q) <= 12) >= 2]
    n_alim = lambda n: len({m for _, _, _, aid in adj[n] if aid != "gap" for m in re.findall(r"@ALIM:(\S+?)/", fi(aid))})
    aviso = []
    if caixas:
        perto = lambda c: min(ids, key=lambda n: (math.dist(XY[n], c), n))
        cx = max(caixas, key=lambda c: (n_alim(perto(c)), -c[0], -c[1]))
        src = perto(cx); como = f"Direta sobre o bloco da caixa ({len(caixas)} na planta); {n_alim(src)} alimentadores no nó"
        if math.dist(XY[src], cx) > 15: aviso.append(f"nó da caixa a {math.dist(XY[src], cx):.0f} pt do símbolo")
    else:
        cand = sorted(ids, key=lambda n: (-n_alim(n), n))
        if n_alim(cand[0]) < 2: return {"codigo": cod, "papel": papel, "erro": "caixa de prumada não achada"}
        src, como = cand[0], f"sem bloco da caixa: nó com {n_alim(cand[0])} alimentadores incidentes"
    dist, real, prev, pq = {src: 0}, {src: 0}, {}, [(0, src)]
    while pq:
        dd, u = heapq.heappop(pq)
        if dd > dist[u]: continue
        for v, w, wf, aid in adj[u]:
            if dd + wf < dist.get(v, 1e18): dist[v] = dd + wf; real[v] = real[u] + w; prev[v] = (u, aid); heapq.heappush(pq, (dd + wf, v))

    def caminho(n):
        p, u = [], n
        while u != src: u, aid = prev[u]; p.append(aid)
        return p[::-1]

    def resultado(n, h_fim, rotulo):
        p = caminho(n); reais = [x for x in p if x != "gap"]
        e0 = EST.get(reais[0], "teto") if reais else "teto"; e1 = EST.get(reais[-1], "teto") if reais else "teto"
        return {"no": n, "rotulo": rotulo, "horizontal_m": round(real[n], 2), "ponta_caixa_m": round(ponta(e0, CX_H), 2),
                "ponta_quadro_m": round(ponta(e1, h_fim), 2), "estilos_pontas": [e0, e1], "trechos": p,
                "emendas": p.count("gap")}
    # QDs: rótulo QDxxx a ≤ 40 pt de nó com 2+ trechos de circuito do próprio QD (o painel, não o tique do corredor)
    LAB = collections.defaultdict(list)
    for xy, t in WORDS:
        if QD_RE.fullmatch(t): LAB[t].append(xy)
    qds = {}
    for n in ids:
        if n not in real: continue
        c = collections.Counter(q for _, _, _, aid in adj[n] if aid != "gap" for q in re.findall(r"@(QD\d+)/", fi(aid)))
        for q, k in c.items():
            if k < 2 or not LAB.get(q): continue
            dl = min(math.dist(XY[n], l) for l in LAB[q])
            if dl <= 40 and (q not in qds or (dl, n) < qds[q][0]): qds[q] = ((dl, n), n)
    QD = {q: resultado(n, QD_H, q) for q, (_, n) in sorted(qds.items())}
    faltam = sorted(set(E.get("qds_reconhecidos", [])) - set(QD))
    if faltam: aviso.append(f"QD do motor sem caminho até a caixa: {faltam}")
    # pontas dos alimentadores extras (QD COND no térreo, QD do barrilete na cobertura)
    EXT = {}
    for x in extras:
        for lado in ("de", "para"):
            if x[f"{lado}_planta"] != papel: continue
            alvo = [xy for xy, t in WORDS if x[f"rotulo_{lado}"] in t]
            if not alvo: aviso.append(f"rótulo '{x[f'rotulo_{lado}']}' não achado"); continue
            ok = [n for n in ids if n in real and n != src and n[0] in "SJ" and min(math.dist(XY[n], q) for q in alvo) <= 60]
            if ok:
                n = min(ok, key=lambda n: (min(math.dist(XY[n], q) for q in alvo), n))
                EXT[(x["nome"], lado)] = resultado(n, QD_H, x[f"rotulo_{lado}"])
            else:                                                       # quadro fora do grafo: reta rótulo → caixa (aviso)
                q = min(alvo, key=lambda q: math.dist(q, XY[src]))
                aviso.append(f"'{x[f'rotulo_{lado}']}' sem nó no grafo: horizontal = reta até a caixa (estimativa)")
                EXT[(x["nome"], lado)] = {"no": None, "rotulo": x[f"rotulo_{lado}"], "horizontal_m": round(math.dist(q, XY[src]) * mpp, 2),
                                          "ponta_caixa_m": 0.0, "ponta_quadro_m": 0.0, "estilos_pontas": None, "trechos": [],
                                          "emendas": 0, "estimativa": "reta rótulo → caixa"}
    # circuitos do condomínio na caixa: maior contagem por (circuito, bitola, função) entre os trechos que saem dela
    hall = collections.defaultdict(lambda: collections.Counter())
    for _, _, _, aid in adj[src]:
        if aid == "gap": continue
        c = collections.Counter((m.group(2), m.group(4), m.group(1)) for m in TOK.finditer(fi(aid)) if m.group(3) == "HALL")
        for k, v in c.items():
            if k[0] in IGN.get(papel, []) or not k[0].isdigit(): continue   # "luz"/"?" = retorno sem nº de circuito
            hall[k[0]][(k[1], k[2])] = max(hall[k[0]][(k[1], k[2])], v)
    return {"codigo": cod, "papel": papel, "caixa_no": src, "caixa_xy_pt": [round(v, 1) for v in XY[src]], "caixa_como": como,
            "qds": QD, "extras": {f"{k[0]}|{k[1]}": v for k, v in EXT.items()},
            "hall_na_caixa": {c: {f"{b}|{f}": n for (b, f), n in sorted(v.items())} for c, v in sorted(hall.items())},
            "avisos": aviso}


def lista_cor(cod):
    p = os.path.join(DIRP, cod, "lista.json")
    return json.load(open(p))["cabos"] if os.path.exists(p) else {}


saida, todas_linhas = {"modelo": {k: MV[k] for k in ("fonte_niveis", "niveis", "caixa_prumada_m", "H_teto_m", "qd_topo_m")},
                       "parametros": vars(a), "torres": {}}, {}
for T in torres:
    cfg = MV["torres"][T]; PR = cfg["pranchas"]
    extras = [dict(x, de_planta=PLANTA[x["de"]], para_planta=PLANTA[x["para"]]) for x in MV.get("extras", [])]
    plantas = {papel: ler_planta(cod, papel, extras) for papel, cod in PR.items()}
    nalim = sum(ALIM["condutores"].values())
    alims, linhas = [], []
    pav_planta = collections.defaultdict(list)
    for pav in ORD: pav_planta[PLANTA.get(pav)].append(pav)
    for papel, P in plantas.items():
        for q, r in P.get("qds", {}).items():
            m = QD_RE.fullmatch(q)
            destinos = pav_planta[papel] if papel == "tipo" else [PAV_DIG[m.group(1)]]
            for pav in destinos:
                nome = q if papel != "tipo" else f"QD{[d for d, p in PAV_DIG.items() if p == pav][0]}{m.group(2)}"
                tv = travessias(ORIGEM, pav)
                hz = r["horizontal_m"] + r["ponta_caixa_m"] + r["ponta_quadro_m"]
                alims.append({"alimentador": nome, "pavimento": pav, "planta": P["codigo"], "isolacao": ALIM["isolacao"],
                              "bitola": ALIM["bitola"], "condutores": ALIM["condutores"],
                              "horizontal_m": r["horizontal_m"], "pontas_m": round(r["ponta_caixa_m"] + r["ponta_quadro_m"], 2),
                              "vertical_m": round(sum(t[2] for t in tv), 2), "travessias": tv,
                              "total_por_condutor_m": round(hz + sum(t[2] for t in tv), 2)})
    for x in MV.get("extras", []):
        rd = plantas.get(PLANTA[x["de"]], {}).get("extras", {}).get(f"{x['nome']}|de")
        rp = plantas.get(PLANTA[x["para"]], {}).get("extras", {}).get(f"{x['nome']}|para")
        tv = travessias(x["de"], x["para"])
        h = sum(r["horizontal_m"] + r["ponta_caixa_m"] + r["ponta_quadro_m"] for r in (rd, rp) if r)
        alims.append({"alimentador": x["nome"], "pavimento": x["para"], "planta": [PR.get(PLANTA[x["de"]]), PR.get(PLANTA[x["para"]])],
                      "isolacao": x["isolacao"], "bitola": x["bitola"], "condutores": x["condutores"],
                      "horizontal_m": round(sum(r["horizontal_m"] for r in (rd, rp) if r), 2),
                      "pontas_m": round(sum(r["ponta_caixa_m"] + r["ponta_quadro_m"] for r in (rd, rp) if r), 2),
                      "vertical_m": round(sum(t[2] for t in tv), 2), "travessias": tv,
                      "total_por_condutor_m": round(h + sum(t[2] for t in tv), 2),
                      "obs": None if rd and rp else "ponta horizontal não achada (ver avisos da planta)"})
    # circuitos do condomínio pela caixa: sobem do pavimento de origem até o mais alto em que saem da caixa
    cond = {}
    for papel, P in plantas.items():
        if papel == PLANTA[ORIGEM]: continue
        topo = max(pav_planta[papel], key=ORD.index)
        for c, comp in P.get("hall_na_caixa", {}).items():
            cur = cond.setdefault(c, {"ate": topo, "composicao": collections.Counter(), "plantas": []})
            if ORD.index(topo) > ORD.index(cur["ate"]): cur["ate"] = topo
            for k, n in comp.items(): cur["composicao"][k] = max(cur["composicao"][k], n)
            cur["plantas"].append(P["codigo"])
    circ = []
    for c, v in sorted(cond.items(), key=lambda kv: kv[0]):
        tv = travessias(ORIGEM, v["ate"]); vm = round(sum(t[2] for t in tv), 2)
        circ.append({"circuito": c, "de": ORIGEM, "ate": v["ate"], "plantas": v["plantas"], "vertical_m": vm,
                     "condutores": {k: n for k, n in sorted(v["composicao"].items())},
                     "metros": {k: round(n * vm, 2) for k, n in sorted(v["composicao"].items())}, "travessias": tv,
                     "obs": "composição = tiques lidos pelo motor nos trechos que saem da caixa (conferir no unifilar do QD COND)"})
    # por pavimento (física): horizontal dos QDs do pavimento + travessias que SAEM dele (convenção da lista)
    porpav = {}
    for pav in ORD:
        hz = sum(x["horizontal_m"] + x["pontas_m"] for x in alims if x["pavimento"] == pav and x["bitola"] == ALIM["bitola"])
        sai = [(x["alimentador"], t[2]) for x in alims if x["bitola"] == ALIM["bitola"] for t in x["travessias"] if t[0] == pav]
        if hz or sai:
            porpav[pav] = {"horizontal_e_pontas_m": round(hz, 2), "n_travessias_saindo": len(sai),
                           "vertical_saindo_m": round(sum(s[1] for s in sai), 2), "total_por_condutor_m": round(hz + sum(s[1] for s in sai), 2)}
    # medição -> caixa do térreo (implantação): fora das listas por pavimento
    med = None
    if cfg.get("medicao"):
        n_al = sum(1 for x in alims if x["bitola"] == ALIM["bitola"])
        hs = [m["horizontal_m"] + CX_H for m in cfg["medicao"]]
        ne = [m.get("n_eletrodutos") for m in cfg["medicao"]]
        prop = (sum(n * h for n, h in zip(ne, hs)) / sum(ne) * n_al) if all(ne) else None
        med = {"origens": cfg["medicao"], "n_alimentadores": n_al, "subida_piso_caixa_m": CX_H,
               "por_condutor_min_m": round(min(hs) * n_al, 1), "por_condutor_max_m": round(max(hs) * n_al, 1),
               "por_condutor_prop_eletrodutos_m": round(prop, 1) if prop else None,
               "obs": cfg.get("medicao_obs", "")}
    # comparação com a lista (só agora)
    LC = MV.get("lista_convencao", {}); hA = cfg.get("altura_pavimento_lista_m"); qdA = LC.get("qd_altura_m")
    comp = {}
    if hA and qdA:
        tipo_pav = pav_planta["tipo"]
        for papel, cod in PR.items():
            L = lista_cor(cod).get(ALIM["isolacao"], {}); cor = {k.split("|")[1]: v for k, v in L.items() if k.split("|")[0] == BIT(ALIM["bitola"])}
            if not cor: continue
            pavs = pav_planta[papel]; nq = len(plantas[papel].get("qds", {}))
            hz = sum(r["horizontal_m"] for r in plantas[papel]["qds"].values())
            tr = sum(1 for x in alims if x["bitola"] == ALIM["bitola"] for t in x["travessias"] if t[0] in pavs) / len(pavs)
            rec = hz + nq * ((hA - CX_H) + (hA - qdA)) + tr * hA
            fis = sum(porpav[p]["total_por_condutor_m"] for p in pavs if p in porpav) / len(pavs)
            comp[papel] = {"codigo": cod, "lista_por_cor_m": cor, "fisica_media_por_pavimento_m": round(fis, 2),
                           "travessias_media": round(tr, 2), "reconstrucao_convencao_lista_m": round(rec, 2),
                           "reconstrucao_sobre_lista": round(rec / max(cor.values()), 3) if cor else None}
        lt = sum(max(v["lista_por_cor_m"].values()) * len(pav_planta[p]) for p, v in comp.items())
        ft = sum(v["total_por_condutor_m"] for v in porpav.values())
        ntr = sum(len(x["travessias"]) for x in alims if x["bitola"] == ALIM["bitola"])
        d_alt = sum(hA - t[2] for x in alims if x["bitola"] == ALIM["bitola"] for t in x["travessias"])
        d_pon = sum(((hA - CX_H) + (hA - qdA)) - x["pontas_m"] for x in alims if x["bitola"] == ALIM["bitola"])
        comp["edificio"] = {"lista_por_condutor_m": round(lt, 2), "fisica_por_condutor_m": round(ft, 2),
                            "fisica_sobre_lista": round(ft / lt, 3) if lt else None, "travessias": ntr,
                            "efeito_altura_pavimento_lista_m": round(d_alt, 2), "efeito_pontas_lista_m": round(d_pon, 2),
                            "residuo_m": round(lt - ft - d_alt - d_pon, 2)}
        # alimentador extra (barrilete): lista somada nas plantas
        for x in MV.get("extras", []):
            b = BIT(x["bitola"]); lx = 0
            for papel, cod in PR.items():
                L = lista_cor(cod).get(x["isolacao"], {}); v = [vv for k, vv in L.items() if k.split("|")[0] == b]
                if v: lx += max(v) * len(pav_planta[papel])
            fx = next(y["total_por_condutor_m"] for y in alims if y["alimentador"] == x["nome"])
            comp[x["nome"]] = {"lista_por_condutor_m": round(lx, 2), "fisica_por_condutor_m": fx}
    tot = collections.Counter()
    for x in alims:
        for f, n in x["condutores"].items(): tot[f"{x['isolacao']}|{x['bitola']}|{f}"] += n * x["total_por_condutor_m"]
    totv = collections.Counter()
    for x in alims:
        for f, n in x["condutores"].items(): totv[f"{x['isolacao']}|{x['bitola']}|{f}"] += n * x["vertical_m"]
    saida["torres"][T] = {"plantas": plantas, "alimentadores": alims, "por_pavimento": porpav, "condominio_pela_caixa": circ,
                          "medicao_ate_caixa": med, "totais_alimentador_m": {k: round(v, 1) for k, v in sorted(tot.items())},
                          "totais_so_vertical_m": {k: round(v, 1) for k, v in sorted(totv.items())},
                          "comparacao_lista": comp}
    for x in alims:
        n = x["condutores"]; vm = x["vertical_m"]
        if not vm: continue
        linhas.append({"grupo": f"{PROJ.upper()}-{T}-prumada", "prancha": "vertical", "local": f"Torre {T} · prumada",
                       "repeticoes": 1, "origem": "PRUMADA", "tipo": "Alimentador", "especificacao": "alimentador_0,6/1kV",
                       "circ": x["alimentador"], "descricao": f"prumada {x['alimentador']} · {ORIGEM} → {x['pavimento']}",
                       "n_fases": n.get("F", 0), "fase_mm2": float(x["bitola"]), "neutro_mm2": float(x["bitola"]) if n.get("N") else 0,
                       "terra_mm2": float(x["bitola"]) if n.get("T") else 0, "retorno_mm2": 0,
                       "trechos_fase": [round(vm * n.get("F", 0), 2)], "trechos_neutro": [round(vm * n.get("N", 0), 2)] if n.get("N") else [],
                       "trechos_terra": [round(vm * n.get("T", 0), 2)] if n.get("T") else [], "retornos": None,
                       "obs": f"só vertical: {len(x['travessias'])} travessias (níveis do modelo_vertical). Horizontal no pavimento: "
                              f"{x['horizontal_m']} + pontas {x['pontas_m']} m por condutor (já no cabos_<torre>_<pav> como ALIM)."})
    for c in circ:
        if not c["vertical_m"]: continue
        for b in sorted({k.split("|")[0] for k in c["condutores"]}):
            fs = {k.split("|")[1]: v for k, v in c["metros"].items() if k.split("|")[0] == b}
            linhas.append({"grupo": f"{PROJ.upper()}-{T}-prumada", "prancha": "vertical", "local": f"Torre {T} · prumada",
                           "repeticoes": 1, "origem": "PRUMADA", "tipo": "Circuito", "especificacao": "circuito_450/750V",
                           "circ": c["circuito"], "descricao": f"prumada circuito {c['circuito']} (condomínio) · {c['de']} → {c['ate']}",
                           "n_fases": 1, "fase_mm2": float(b), "neutro_mm2": float(b) if fs.get("N") else 0,
                           "terra_mm2": float(b) if fs.get("T") else 0, "retorno_mm2": float(b) if fs.get("R") else 0,
                           "trechos_fase": [fs["F"]] if fs.get("F") else [], "trechos_neutro": [fs["N"]] if fs.get("N") else [],
                           "trechos_terra": [fs["T"]] if fs.get("T") else [], "retornos": [[fs["R"]]] if fs.get("R") else None,
                           "obs": c["obs"]})
    os.makedirs(a.saida, exist_ok=True)
    json.dump(linhas, open(os.path.join(a.saida, f"cabos_{PROJ.upper().split('-')[0]}_{T}_prumada.json"), "w"), ensure_ascii=False, indent=1)
    e = saida["torres"][T]["comparacao_lista"].get("edificio", {})
    print(f"Torre {T}: {len([x for x in alims if x['bitola'] == ALIM['bitola']])} alimentadores; "
          f"{ALIM['isolacao']} {ALIM['bitola']} por condutor: física {e.get('fisica_por_condutor_m')} × lista {e.get('lista_por_condutor_m')}; "
          f"avisos: {[w for P in plantas.values() for w in P.get('avisos', [])]}")
json.dump(saida, open(os.path.join(a.saida, f"prumada_{PROJ}.json"), "w"), ensure_ascii=False, indent=1)
print("ok", os.path.join(a.saida, f"prumada_{PROJ}.json"))
