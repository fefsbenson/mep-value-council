"""C2 — Grafo de eletrodutos: corridas (C1) + símbolos da prancha → nós (caixas/pontos/quadro) e arestas (trechos).

Regras:
- Corrida curta (< min_m) é traço de letra/símbolo, não eletroduto.
- Nó de SÍMBOLO = forma fechada ou preenchida da cor do sistema (luminária, tomada, interruptor, quadro);
  formas que se tocam viram um símbolo só.
- Extremidade de corrida a até `snap_m` da caixa de um símbolo liga nesse símbolo; senão, extremidades soltas
  próximas (até `junta_m`) formam uma JUNÇÃO; senão ficam como PONTA LIVRE (alerta).
- Cruzamento no meio de duas corridas NÃO é ligação (teto × piso podem se cruzar em planta).
- Rótulo do nó: OCR (tesseract) num recorte em volta do símbolo; o agente revisa e corrige via rotulos.yaml.

Uso: python levantamento-grafo.py PRANCHA.pdf VETOR.json VISTA SAIDA.json [--estilo eletrica] [--rotulos R.yaml] [--ocr]
     C1 vindo do DWG (levantamento-dwg-c1.py --bbox-blocos ...): acrescente --blocos-como-simbolo --min-m 0
"""
import argparse, json, math, subprocess, tempfile, os
import pymupdf, yaml

ap = argparse.ArgumentParser()
ap.add_argument("pdf"); ap.add_argument("vetor"); ap.add_argument("vista"); ap.add_argument("saida")
ap.add_argument("--estilo", default="eletrica")
ap.add_argument("--cor", default="0,0,1")
ap.add_argument("--min-m", type=float, default=0.17)
ap.add_argument("--snap-m", type=float, default=0.05)
ap.add_argument("--junta-m", type=float, default=0.08)
ap.add_argument("--ponte-m", type=float, default=0.25)
ap.add_argument("--cor-simbolo", default="")
ap.add_argument("--cor-simbolo-livre", default="",
                help='cores de símbolo aceitas em QUALQUER forma fechada/retângulo (ex.: AltoQi: caixas 4x2 cinza, luminária preta) "0,0,0;0.46,0.46,0.46"')
ap.add_argument("--tam-simbolo-livre-pt", type=float, default=14.0, help="tamanho máx. (papel) das formas aceitas só pela cor livre")
ap.add_argument("--cor-caixa", default="",
                help='cores de CAIXA DE PASSAGEM (qualquer forma, até --tam-caixa-pt): vira nó e o eletroduto que chega nela liga '
                     'ali. AltoQi: caixa 400x400 azul-escura "0,0,0.72" — sem isso o feixe parava na borda e dois ramais se fundiam')
ap.add_argument("--tam-caixa-pt", type=float, default=40.0)
ap.add_argument("--tam-max-grupo-pt", type=float, default=0.0,
                help="não une símbolos se o grupo passar deste tamanho (papel); 0 = sem limite (ex.: AltoQi 32: luminária × interruptor vizinho)")
ap.add_argument("--ext-max-m", type=float, default=0.15,
                help="extensão máx. (m reais) da ponta da linha até o centro do símbolo; acima disso fica 0. AltoQi 1:50: "
                     "luminária r=0,177 m — com 0,15 o condutor parava na borda do círculo (Obra A: −54 m de 2,5 F/pav.)")
ap.add_argument("--cor-terminal", default="",
                help='cores dos pontos terminais que NÃO viram nó de símbolo (AltoQi: tomada azul + caixa 4x2 amarela, '
                     '"0,0.5,1;0.72,0.54,0"). Ponta solta encostada em um deles é ponto terminal: não se junta com a '
                     'ponta de OUTRO terminal (tomadas dos dois lados da parede) nem deriva em T no eletroduto que passa ao lado')
ap.add_argument("--blocos-como-simbolo", action="store_true",
                help="C1 do DWG: a caixa (bbox_pt) de cada bloco de ponto vira forma de símbolo. No padrão SPHE (ObraM) o "
                     "símbolo é preto, não da cor do eletroduto, e 95,7 %% das 605 pontas livres caíam dentro de um bloco")
ap.add_argument("--curta-ligada-m", type=float, default=0.0,
                help="corrida mais curta que --min-m mas ≥ este valor (m em 1:25), que SAI de um símbolo (as duas pontas não "
                     "estão no mesmo símbolo), vira trecho marcado \"curta\" se uma ponta liga num símbolo ou numa junção. "
                     "AltoQi (Obra A): luminária → sensor (0,11 m), luminária → ventokit (0,23 m), QD → cigarra; 0 = desligado")
ap.add_argument("--curta-estilos", default="",
                help='estilos em que vale --curta-ligada-m (vazio = todos). Obra A: "teto,alta,media,baixa,piso" — o "direta" '
                     'curto é a seta de subida (par de traços vermelhos), não ramal')
ap.add_argument("--rotulos")
ap.add_argument("--ocr", action="store_true")
a = ap.parse_args()

V = json.load(open(a.vetor))[a.vista]
mpt = V["m_por_pt"]; clip = pymupdf.Rect(*V["clip"])
# tolerâncias são de PAPEL (símbolos e traços têm o mesmo tamanho no papel em qualquer escala): os valores em metro
# dos argumentos valem para 1:25 e são convertidos para a escala da vista
_k = V["escala"] / 25.0
a.min_m *= _k; a.snap_m *= _k; a.junta_m *= _k; a.ponte_m *= _k; a.curta_ligada_m *= _k
page = pymupdf.open(a.pdf)[0]
# várias redes no mesmo grafo: --estilo eletrica,essencial --cor "0,0,1;0,1,1"
ESTILOS = set(a.estilo.split(","))
CORES = [[float(x) for x in c.split(",")] for c in a.cor.split(";")]
eq = lambda c: c is not None and len(c) == 3 and any(all(abs(x - y) < 0.03 for x, y in zip(c, C_)) for C_ in CORES)
# cores extras só para SÍMBOLOS (ex.: luminárias laranja no subsolo do TAG): --cor-simbolo "1,0.5,0"
CORES_SIMB = CORES + ([[float(x) for x in c.split(",")] for c in a.cor_simbolo.split(";")] if a.cor_simbolo else [])
eq_s = lambda c: c is not None and len(c) == 3 and any(all(abs(x - y) < 0.03 for x, y in zip(c, C_)) for C_ in CORES_SIMB)

CORES_LIVRE = [[float(x) for x in c.split(",")] for c in a.cor_simbolo_livre.split(";")] if a.cor_simbolo_livre else []
eq_f = lambda c: c is not None and len(c) == 3 and any(all(abs(x - y) < 0.03 for x, y in zip(c, C_)) for C_ in CORES_LIVRE)
CORES_CX = [[float(x) for x in c.split(",")] for c in a.cor_caixa.split(";")] if a.cor_caixa else []
eq_cx = lambda c: c is not None and len(c) == 3 and any(all(abs(x - y) < 0.03 for x, y in zip(c, C_)) for C_ in CORES_CX)

# ---------------------------------------------------------------- símbolos (formas fechadas/preenchidas)
formas = []
for g in page.get_drawings():
    r = g["rect"]
    if not (r.x0 <= clip.x1 and r.x1 >= clip.x0 and r.y0 <= clip.y1 and r.y1 >= clip.y0): continue
    # cor extra só vale para forma circular: 4+ curvas, ou polígono fechado de 12+ lados quase quadrado
    _nl = sum(1 for i in g["items"] if i[0] == "l")
    _circ = sum(1 for i in g["items"] if i[0] == "c") >= 4 or (
        _nl >= 12 and min(r.width, r.height) / max(r.width, r.height, 1e-6) > 0.8 and
        all(i[0] in ("l", "c") for i in g["items"]) and abs(g["items"][0][1].x - g["items"][-1][-1].x) < 0.5 and abs(g["items"][0][1].y - g["items"][-1][-1].y) < 0.5)
    _livre = max(r.width, r.height) <= a.tam_simbolo_livre_pt
    _ok = lambda c: eq(c) or (_circ and eq_s(c)) or (_livre and eq_f(c)) or (max(r.width, r.height) <= a.tam_caixa_pt and eq_cx(c))
    cheio = _ok(g.get("fill"))
    fechado = False
    if _ok(g.get("color")) and len(g["items"]) >= 3 and all(i[0] in ("l", "c") for i in g["items"]):
        p0 = g["items"][0][1]; pn = g["items"][-1][-1]
        fechado = abs(p0.x - pn.x) < 0.5 and abs(p0.y - pn.y) < 0.5
    if (cheio or fechado or any(i[0] in ("re", "qu") for i in g["items"]) and _ok(g.get("color"))) and 2 < max(r.width, r.height) < 60:
        formas.append(pymupdf.Rect(r))
if a.blocos_como_simbolo:
    for b in V.get("blocos", []):
        bb = b.get("bbox_pt")
        if bb and 2 < max(bb[2] - bb[0], bb[3] - bb[1]) < 60 and min(bb[2] - bb[0], bb[3] - bb[1]) > 0:
            formas.append(pymupdf.Rect(*bb))
formas_reais = list(formas)
def _dbb(p, r):
    return math.hypot(max(r.x0 - p[0], 0, p[0] - r.x1), max(r.y0 - p[1], 0, p[1] - r.y1))
def ligada(c):
    """corrida curta candidata a trecho: comprimento na faixa e as pontas não ficam no MESMO símbolo (traço interno)"""
    if not a.curta_ligada_m or not (a.curta_ligada_m <= c["comprimento_m"] < a.min_m): return False
    if a.curta_estilos and c["estilo"] not in a.curta_estilos.split(","): return False
    p0, p1 = c["pts_pt"][0], c["pts_pt"][-1]
    return not any(_dbb(p0, r) <= 1.0 and _dbb(p1, r) <= 1.0 for r in formas_reais)
# letras e tiques do símbolo (corridas curtas, ex.: "S" do interruptor) também ancoram o símbolo
_V = json.load(open(a.vetor))[a.vista]
for c in _V["corridas"]:
    if c["estilo"] in ESTILOS and c["comprimento_m"] < a.min_m and not ligada(c):
        xs = [p[0] for p in c["pts_pt"]]; ys = [p[1] for p in c["pts_pt"]]
        formas.append(pymupdf.Rect(min(xs), min(ys), max(xs), max(ys)))
# une formas que se tocam
_cabe = lambda r: not a.tam_max_grupo_pt or max(r.width, r.height) <= a.tam_max_grupo_pt
grupos = []
for r in formas:
    rr = pymupdf.Rect(r.x0 - 1, r.y0 - 1, r.x1 + 1, r.y1 + 1)
    hit = [g for g in grupos if g.intersects(rr)]
    for g in hit:
        u_ = pymupdf.Rect(rr); u_ |= g
        if _cabe(u_): rr = u_; grupos.remove(g)
    grupos.append(rr)
mudou = True
while mudou:
    mudou = False
    for i in range(len(grupos)):
        for j in range(i + 1, len(grupos)):
            if grupos[i].intersects(grupos[j]):
                u_ = pymupdf.Rect(grupos[i]); u_ |= grupos[j]
                if not _cabe(u_): continue
                grupos[i] = u_; del grupos[j]; mudou = True; break
        if mudou: break

nos = []
for k, g in enumerate(grupos):
    nos.append({"id": f"S{k:02d}", "tipo": "simbolo", "bbox_pt": [round(v, 1) for v in (g.x0, g.y0, g.x1, g.y1)],
                "xy_pt": [round((g.x0 + g.x1) / 2, 1), round((g.y0 + g.y1) / 2, 1)],
                "tam_m": round(max(g.width, g.height) * mpt, 2)})

def dist_bbox(p, b):
    dx = max(b[0] - p[0], 0, p[0] - b[2]); dy = max(b[1] - p[1], 0, p[1] - b[3]); return math.hypot(dx, dy)

# pontos terminais (opcional): triângulo + haste + caixa na parede formam UM ponto. Os desenhos da 1ª cor (símbolo)
# se juntam entre si (2 pt); cada caixa (demais cores) vai para o símbolo mais perto (≤ 4 pt) — duas caixas coladas
# nos dois lados de uma parede fina continuam pontos distintos
TERM = []
if a.cor_terminal:
    _ct = [[float(x) for x in c.split(",")] for c in a.cor_terminal.split(";")]
    _cor = lambda c, refs: c is not None and len(c) == 3 and any(all(abs(x - y) < 0.03 for x, y in zip(c, C_)) for C_ in refs)
    def _une(rects, tol):
        out = []
        for r in rects:
            rr = pymupdf.Rect(r.x0 - tol, r.y0 - tol, r.x1 + tol, r.y1 + tol)
            for t in [t for t in out if t.intersects(rr)]: rr |= t; out.remove(t)
            out.append(rr)
        return out
    _simb, _cx = [], []
    for g in page.get_drawings():
        r = g["rect"]
        if max(r.width, r.height) > 16 or not r.intersects(clip): continue
        if _cor(g.get("color"), _ct[:1]) or _cor(g.get("fill"), _ct[:1]): _simb.append(r)
        elif _cor(g.get("color"), _ct[1:]): _cx.append(r)
    TERM = _une(_simb, 2.0)
    for b in _une(_cx, 0.8):
        d = min(((dist_bbox(((b.x0 + b.x1) / 2, (b.y0 + b.y1) / 2), (t.x0, t.y0, t.x1, t.y1)), i) for i, t in enumerate(TERM)),
                default=(1e9, None))
        if d[0] <= 4 + max(b.width, b.height) / 2: TERM[d[1]] |= b
        else: TERM.append(b)
def terminal(p):
    """índice do ponto terminal encostado na ponta p (≤ 1,5 pt), ou None"""
    d = min(((dist_bbox(p, (t.x0, t.y0, t.x1, t.y1)), i) for i, t in enumerate(TERM)), default=(1e9, None))
    return d[1] if d[0] <= 1.5 else None

# ---------------------------------------------------------------- arestas
corr = [c for c in V["corridas"] if c["estilo"] in ESTILOS]
CURTA_LIG = {c["id"] for c in corr if ligada(c)}
curtas = [c for c in corr if c["comprimento_m"] < a.min_m and c["id"] not in CURTA_LIG]
corr = [c for c in corr if c["comprimento_m"] >= a.min_m or c["id"] in CURTA_LIG]
# ponte colinear: tracejado que só "quebrou" ao passar perto de um símbolo/cruzamento (pontas frente a frente,
# alinhadas, vão ≤ ponte_m e SEM símbolo dentro do vão) é a mesma corrida — não liga no símbolo vizinho.
def _tan(pts, fim):
    a_, b_ = (pts[-min(4, len(pts))], pts[-1]) if fim else (pts[min(3, len(pts) - 1)], pts[0])
    d = math.dist(a_, b_) or 1e-9
    return ((b_[0] - a_[0]) / d, (b_[1] - a_[1]) / d)
def _seg_toca_bbox(p, q, b, n=12):
    return any(b[0] <= p[0] + (q[0] - p[0]) * i / n <= b[2] and b[1] <= p[1] + (q[1] - p[1]) * i / n <= b[3] for i in range(1, n))
mudou = True
while mudou:
    mudou = False
    tr = [c for c in corr if c["linha"] == "tracejada"]
    for i, c1 in enumerate(tr):
        for c2 in tr[i + 1:]:
            if c1["estilo"] != c2["estilo"]: continue
            for f1 in (0, 1):
                for f2 in (0, 1):
                    p1 = tuple(c1["pts_pt"][-1 if f1 else 0]); p2 = tuple(c2["pts_pt"][-1 if f2 else 0])
                    g_ = math.dist(p1, p2)
                    if g_ * mpt > a.ponte_m or g_ < 1e-6: continue
                    t1, t2 = _tan(c1["pts_pt"], f1), _tan(c2["pts_pt"], f2)
                    v = ((p2[0] - p1[0]) / g_, (p2[1] - p1[1]) / g_)
                    if t1[0] * v[0] + t1[1] * v[1] < 0.985 or -(t2[0] * v[0] + t2[1] * v[1]) < 0.985: continue
                    if any(_seg_toca_bbox(p1, p2, n["bbox_pt"]) for n in nos): continue
                    a1 = c1["pts_pt"] if f1 else c1["pts_pt"][::-1]
                    a2 = c2["pts_pt"][::-1] if f2 else c2["pts_pt"]
                    c1["pts_pt"] = a1 + a2; c1["id"] = c1["id"] + "+" + c2["id"]
                    c1["comprimento_m"] = round(c1["comprimento_m"] + c2["comprimento_m"] + g_ * mpt, 3)
                    corr.remove(c2); mudou = True; break
                if mudou: break
            if mudou: break
        if mudou: break

ends = []  # (corrida, lado, ponto)
for c in corr:
    ends += [(c, 0, tuple(c["pts_pt"][0])), (c, 1, tuple(c["pts_pt"][-1]))]
liga = {}
soltas = []
for c, lado, p in ends:
    best = min(((dist_bbox(p, n["bbox_pt"]), n["id"]) for n in nos), default=(1e9, None))
    if best[0] * mpt <= a.snap_m: liga[(c["id"], lado)] = best[1]
    else: soltas.append((c, lado, p))
# junções entre pontas soltas
par = list(range(len(soltas)))
def f(i):
    while par[i] != i: par[i] = par[par[i]]; i = par[i]
    return i
for i in range(len(soltas)):
    for j in range(i + 1, len(soltas)):
        ti, tj = terminal(soltas[i][2]), terminal(soltas[j][2])
        if ti is not None and tj is not None and ti != tj: continue   # dois pontos distintos (ex.: lados da parede)
        if soltas[i][0]["id"] != soltas[j][0]["id"] and soltas[i][0]["estilo"] == soltas[j][0]["estilo"] \
                and math.dist(soltas[i][2], soltas[j][2]) * mpt <= a.junta_m:
            par[f(i)] = f(j)
cl = {}
for i in range(len(soltas)): cl.setdefault(f(i), []).append(i)
for k, membros in enumerate(cl.values()):
    xs = [soltas[i][2][0] for i in membros]; ys = [soltas[i][2][1] for i in membros]
    tipo = "juncao" if len(membros) > 1 else "ponta_livre"
    nid = f"{'J' if tipo == 'juncao' else 'L'}{k:02d}"
    nos.append({"id": nid, "tipo": tipo, "xy_pt": [round(sum(xs) / len(xs), 1), round(sum(ys) / len(ys), 1)],
                "bbox_pt": [min(xs), min(ys), max(xs), max(ys)], "tam_m": 0})
    for i in membros: liga[(soltas[i][0]["id"], soltas[i][1])] = nid

# centro da caixa: a linha termina na borda do símbolo; a caixa fica no centro da forma (ex.: luminária r≈0,115 m)
centros = [((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2, r) for r in formas_reais]
def ext(p, nid):
    if not nid.startswith("S"): return 0.0
    best = 1e9
    for cx, cy, r in centros:
        if dist_bbox(p, (r.x0, r.y0, r.x1, r.y1)) * mpt <= a.snap_m: best = min(best, math.dist(p, (cx, cy)) * mpt)
    return round(best, 3) if best <= a.ext_max_m else 0.0

arestas = []
for c in corr:
    u, v = liga[(c["id"], 0)], liga[(c["id"], 1)]
    if u == v: continue     # laço sobre o próprio símbolo (contorno, não eletroduto)
    if c["id"] in CURTA_LIG:
        # curta só fica se ligar em algo (símbolo ou junção com outra corrida); solta nas duas pontas volta a ser descartada
        if not (u[0] in "SJ" or v[0] in "SJ"): curtas.append(c); continue
    arestas.append({"id": c["id"], "de": u, "para": v, "linha": c["linha"], "estilo": c["estilo"],
                    "comprimento_m": c["comprimento_m"], "ext_de_m": ext(tuple(c["pts_pt"][0]), u),
                    "ext_para_m": ext(tuple(c["pts_pt"][-1]), v), "pts_pt": c["pts_pt"],
                    **({"curta": True} if c["id"] in CURTA_LIG else {})})
# funde junções de grau 2 (o tracejado só quebrou ao cruzar outra linha): uma aresta contínua
pular = set()
while True:
    g2 = {}
    for e in arestas:
        for n in (e["de"], e["para"]): g2[n] = g2.get(n, 0) + 1
    alvo = next((n for n, k in g2.items() if k == 2 and n.startswith("J") and n not in pular), None)
    if not alvo: break
    par_ = [e for e in arestas if alvo in (e["de"], e["para"])]
    if len(par_) != 2 or par_[0]["estilo"] != par_[1]["estilo"]: pular.add(alvo); continue   # laço ou redes diferentes
    e1, e2 = par_
    p1 = e1["pts_pt"] if e1["para"] == alvo else e1["pts_pt"][::-1]
    p2 = e2["pts_pt"] if e2["de"] == alvo else e2["pts_pt"][::-1]
    u = e1["de"] if e1["para"] == alvo else e1["para"]; v = e2["para"] if e2["de"] == alvo else e2["de"]
    x_u = e1["ext_de_m"] if e1["para"] == alvo else e1["ext_para_m"]
    x_v = e2["ext_para_m"] if e2["de"] == alvo else e2["ext_de_m"]
    novo = dict(e1, id=e1["id"] + "+" + e2["id"], de=u, para=v, pts_pt=p1 + p2[1:], ext_de_m=x_u, ext_para_m=x_v,
                comprimento_m=round(e1["comprimento_m"] + e2["comprimento_m"] + math.dist(p1[-1], p2[0]) * mpt, 3),
                linha=e1["linha"] if e1["linha"] == e2["linha"] else "mista")
    arestas = [e for e in arestas if e not in (e1, e2)] + [novo]
# derivação em T: ponta livre que termina NO MEIO de outro eletroduto da mesma rede e do mesmo plano é ligação
# (cruzamento não tem ponta ali; derivação tem). Divide o trecho atravessado no ponto de encontro.
def _proj(p, pts):
    best = (1e9, None, None)
    for i in range(len(pts) - 1):
        (ax, ay), (bx, by) = pts[i], pts[i + 1]; dx, dy = bx - ax, by - ay; L2 = dx * dx + dy * dy or 1e-9
        t = max(0, min(1, ((p[0] - ax) * dx + (p[1] - ay) * dy) / L2))
        q = (ax + t * dx, ay + t * dy); d = math.dist(p, q)
        if d < best[0]: best = (d, i, q)
    return best
_plen = lambda pts: sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))
_nn = {n["id"]: n for n in nos}
for n in list(nos):
    if n["tipo"] != "ponta_livre": continue
    inc = [e for e in arestas if n["id"] in (e["de"], e["para"])]
    if len(inc) != 1: continue
    e0 = inc[0]; p = tuple(n["xy_pt"]); melhor = None
    if terminal(p) is not None: continue     # o eletroduto termina na caixa do ponto; o que passa ao lado não deriva
    for e in arestas:
        if e is e0 or e["estilo"] != e0["estilo"] or e["linha"] != e0["linha"]: continue
        d, i, q = _proj(p, e["pts_pt"])
        if d * mpt > a.junta_m: continue
        if min(math.dist(q, e["pts_pt"][0]), math.dist(q, e["pts_pt"][-1])) * mpt < a.junta_m: continue   # é ponta: já tratado
        if melhor is None or d < melhor[0]: melhor = (d, e, i, q)
    if not melhor: continue
    d, e, i, q = melhor
    pa = e["pts_pt"][:i + 1] + [list(q)]; pb = [list(q)] + e["pts_pt"][i + 1:]
    La, Lb = _plen(pa), _plen(pb); Lt = La + Lb or 1e-9
    ea = dict(e, id=e["id"] + "a", para=n["id"], pts_pt=pa, ext_para_m=0.0, comprimento_m=round(e["comprimento_m"] * La / Lt, 3))
    eb = dict(e, id=e["id"] + "b", de=n["id"], pts_pt=pb, ext_de_m=0.0, comprimento_m=round(e["comprimento_m"] * Lb / Lt, 3))
    arestas = [x for x in arestas if x is not e] + [ea, eb]
    n["tipo"] = "juncao"; n["derivacao_em_T"] = True
usados = {e["de"] for e in arestas} | {e["para"] for e in arestas}
nos = [n for n in nos if n["id"] in usados]

# ---------------------------------------------------------------- rótulos: OCR opcional + revisão do agente
if a.ocr:
    for n in nos:
        if n["tipo"] != "simbolo": continue
        b = n["bbox_pt"]; m = 0.30 / mpt
        r = pymupdf.Rect(b[0] - m, b[1] - m, b[2] + m, b[3] + m)
        with tempfile.TemporaryDirectory() as td:
            fp = os.path.join(td, "c.png"); page.get_pixmap(dpi=400, clip=r).save(fp)
            out = subprocess.run(["tesseract", fp, "-", "--psm", "11"], capture_output=True, text=True).stdout
        n["ocr"] = " ".join(out.split())[:60]
if a.rotulos and os.path.exists(a.rotulos):
    R = yaml.safe_load(open(a.rotulos)) or {}
    for n in nos:
        if n["id"] in R: n["rotulo"] = R[n["id"]]

grau = {}
for e in arestas:
    grau[e["de"]] = grau.get(e["de"], 0) + 1; grau[e["para"]] = grau.get(e["para"], 0) + 1
for n in nos: n["grau"] = grau.get(n["id"], 0)
res = {a.vista: {"clip": V["clip"], "m_por_pt": mpt, "nos": nos, "arestas": arestas,
                 "descartadas_curtas": [c["id"] for c in curtas]}}
if CURTA_LIG:
    res[a.vista]["curtas_ligadas"] = sorted(e["id"] for e in arestas if any(x in CURTA_LIG for x in e["id"].replace("a", "").replace("b", "").split("+")))
json.dump(res, open(a.saida, "w"), ensure_ascii=False, indent=0)
tot = {}
for e in arestas: tot[e["linha"]] = tot.get(e["linha"], 0) + e["comprimento_m"]
print(f"nós {len(nos)} (símbolos {sum(n['tipo']=='simbolo' for n in nos)}, junções {sum(n['tipo']=='juncao' for n in nos)},"
      f" pontas livres {sum(n['tipo']=='ponta_livre' for n in nos)}) | arestas {len(arestas)} |",
      {k: round(v, 2) for k, v in tot.items()}, "| curtas descartadas", len(curtas),
      *(["| curtas ligadas (aviso)", len(res[a.vista]["curtas_ligadas"])] if CURTA_LIG else []))
for n in nos:
    if n["tipo"] == "ponta_livre": print("  PONTA LIVRE", n["id"], n["xy_pt"])
