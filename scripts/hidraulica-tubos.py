"""H1/H2 — Tubo hidráulico por sistema × material × diâmetro: horizontal pela planta, vertical pelas peças e pelo isométrico.

Subcomandos:
  planta      PRANCHA.pdf --saida T.json [--projetista pja-altoqi] [--sistemas AF,AL]
              H1. Traço do tubo pela CAMADA do CAD (data/hidraulica-sistemas.yaml; C1 levantamento-vetor.py) → grafo
              (pontas coladas, derivação em T, corte nos tiques de fim de conduto) → diâmetro pelo rótulo ("ø20",
              "PVC Ø25") mais próximo e PARALELO ao trecho → herança pelo grafo onde não há rótulo: (1) continuidade
              por nó de grau 2, (2) na junção, o MENOR diâmetro rotulado que chega nela. Cada metro sai com o método.
              Tabelas/legendas (camadas_tabela) ficam fora. Imagem de auditoria: --png.
  isometrico  DETALHES.pdf --saida I.json [--projetista pja-altoqi]
              H2 medido. Nos isométricos do AltoQi (008/014/020) o tubo é desenhado com DUAS linhas (contorno); o par
              vertical dá o comprimento vertical (escala do detalhe) e o espaçamento dá o diâmetro externo. Soma por
              detalhe ("DETALHE Hn") × diâmetro. O isométrico do AltoQi não encurta a vertical (conferido nas cotas).
  vertical    PLANTA.pdf --saida V.json [--alturas data/hidraulica-alturas-pecas.yaml] [--building building.yaml | --unidades 9]
              H2 por tabela. Vertical = Σ peças × (cota do tubo − altura da peça), peças contadas pelos rótulos de peça
              da planta (camada `rotulos_peca`) — a contagem fina é da frente hid-pecas; aqui só a necessária.
  placar      --tubos T.json [--vertical V.json] [--iso I.json] --lista lista.json --prancha PJA-HID-PE-004
              Compara por material × diâmetro (horizontal, vertical, total) com a lista do projetista (REFERÊNCIA,
              R27.20). Nunca ajusta nada para bater; diferença se investiga dos dois lados.

Regras (R27.17): tolerâncias em pt de PAPEL. Nenhum número sai de "lista − planta".
"""
import argparse, collections, importlib.util, json, math, os, re, sys
import pymupdf, yaml
import networkx as nx
from shapely.geometry import LineString, Point, Polygon

AQUI = os.path.dirname(os.path.abspath(__file__))
SQUAD = os.path.dirname(AQUI)
PT_M = 0.0254 / 72
_spec = importlib.util.spec_from_file_location("c1", os.path.join(AQUI, "levantamento-vetor.py"))
C1 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(C1)


def cfg_projetista(nome, page=None):
    cfg = yaml.safe_load(open(os.path.join(SQUAD, "data", "hidraulica-sistemas.yaml")))
    if nome: return nome, cfg["projetistas"][nome]
    camadas = {g.get("layer") for g in page.get_drawings()}
    for k, p in cfg["projetistas"].items():
        if p["reconhecer"]["camada"] in camadas: return k, p
    sys.exit("projetista não reconhecido: passe --projetista")


def cor_ok(c, ref, tol=0.03):
    return c is not None and len(c) == 3 and all(abs(a - b) <= tol for a, b in zip(c, ref))


def retangulos_tabela(drawings, camadas, folga=12.0):
    """Molduras de tabela/legenda (camadas_tabela) agrupadas por proximidade → retângulos a excluir. Folga 12 pt: a
    "Legenda de condutos" do AltoQi tem linhas soltas (amostra de 2 m do tubo!) — com 4 pt ela escapava (14/10)."""
    rs = [pymupdf.Rect(g["rect"]) + (-folga, -folga, folga, folga) for g in drawings if g.get("layer") in camadas]
    # união por contato (o `u |= r` dentro de um for NÃO altera a lista — bug da rev. anterior, que deixava a
    # legenda de condutos fora da exclusão e media a amostra de 2 m do tubo)
    U = []
    for r in rs:
        r = pymupdf.Rect(r)
        hit = [u for u in U if u.intersects(r)]
        for u in hit: r |= u; U.remove(u)
        U.append(r)
    mudou = True
    while mudou:
        mudou = False
        for i_ in range(len(U)):
            for j_ in range(i_ + 1, len(U)):
                if U[i_].intersects(U[j_]): U[i_] = U[i_] | U.pop(j_); mudou = True; break
            if mudou: break
    U = [u + (folga, folga, -folga, -folga) for u in U]
    return [u for u in U if u.width > 30 and u.height > 8]


def dentro(pts, rects):
    x = sum(p[0] for p in pts) / len(pts); y = sum(p[1] for p in pts) / len(pts)
    return any(r.contains(pymupdf.Point(x, y)) for r in rects)


# ------------------------------------------------------------------------------------------------ extração por camada
NAO_TUBO = re.compile(r"(Indicação coluna|Sentido conduto|Colunas|Textos|TXT|PRUMADA)", re.I)


def tubos_da_camada(drawings, tubo, excl, tique_max_pt=4.0):
    """Polilinhas do tubo e tiques (traços curtos da mesma camada) — representação 'linha', 'faixa' ou 'misto'.
    Camadas de indicação de coluna, sentido do conduto, colunas (prumada) e texto NUNCA são tubo (asserção)."""
    ruins = [c for c in tubo["camadas"] if NAO_TUBO.search(c)]
    assert not ruins, f"camada que não é tubo configurada como tubo: {ruins}"
    linhas, tiques = [], []
    for g in drawings:
        if g.get("layer") not in tubo["camadas"]: continue
        rep = tubo.get("representacao", "linha")
        # por ITEM, não por camada (Obra P2 0202: a mesma camada tem faixa preenchida E linha/curva do tubo):
        # faixa → lado longo; linha/curva da cor e espessura do tubo → comprimento; outras cores (cinza, preto) não
        if rep in ("faixa", "misto") and g["type"] in ("f", "fs") and cor_ok(g.get("fill"), tubo["cor"]):
            pts = [(it[1].x, it[1].y) for it in g["items"] if it[0] == "l"]
            if len(pts) < 3: continue
            mrr = Polygon(pts).minimum_rotated_rectangle
            if mrr.geom_type != "Polygon": continue
            c = list(mrr.exterior.coords)[:4]
            lados = [(math.dist(c[i], c[(i + 1) % 4]), i) for i in range(4)]
            curto = min(lados)[1]
            larg = min(lados)[0]; comp = max(lados)[0]
            if larg > 3.0 or comp < 1.0: continue                      # faixa de tubo é estreita
            m1 = ((c[curto][0] + c[(curto + 1) % 4][0]) / 2, (c[curto][1] + c[(curto + 1) % 4][1]) / 2)
            m2 = ((c[(curto + 2) % 4][0] + c[(curto + 3) % 4][0]) / 2, (c[(curto + 2) % 4][1] + c[(curto + 3) % 4][1]) / 2)
            if not dentro([m1, m2], excl): linhas.append([m1, m2])
            continue
        if rep == "faixa" or g["type"] == "f": continue
        if not cor_ok(g.get("color"), tubo["cor"]): continue
        if tubo.get("largura") is not None and abs((g.get("width") or 0) - tubo["largura"]) > 0.05: continue
        for pts in C1.paths_of(g):
            if dentro(pts, excl): continue
            L = C1.plen(pts)
            if L <= tique_max_pt:
                # Obra P2 (misto): o tique de ponta/curva é um traço RETO de ~2,3 pt; os pedacinhos de curva (≤ 1 pt,
                # desenhados um por objeto) são tubo da curva e contam
                reto = len(pts) == 2 or C1.plen(pts) - math.dist(pts[0], pts[-1]) < 0.05
                if rep == "misto" and not (reto and 2.0 <= L <= 2.6): linhas.append(pts)
                else: tiques.append(pts)
            else: linhas.append(pts)
    return linhas, tiques


# ------------------------------------------------------------------------------------------------ grafo
def _tan(pts, fim):
    """Direção unitária saindo pela ponta (fim=0 início, 1 fim)."""
    a, b = (pts[min(1, len(pts) - 1)], pts[0]) if fim == 0 else (pts[max(-2, -len(pts))], pts[-1])
    n = math.dist(a, b) or 1e-9
    return ((b[0] - a[0]) / n, (b[1] - a[1]) / n)


def conexoes(drawings, camada, excl):
    """Centros e bocas das conexões desenhadas na camada própria (AltoQi: AF-Conexões) — decodificador da frente
    hid-pecas (`conexoes_simbolo` em hidraulica-pecas.py, importado sem cópia). Cada centro vira nó EXATO do grafo."""
    if not camada: return []
    sp = importlib.util.spec_from_file_location("hpecas", os.path.join(AQUI, "hidraulica-pecas.py"))
    hp = importlib.util.module_from_spec(sp); sys.path.insert(0, AQUI); sp.loader.exec_module(hp)
    D = [dict(g, R=g["rect"]) for g in drawings if g.get("layer") == camada]
    return [c for c in hp.conexoes_simbolo(D, camada, None) if not dentro([c["c"]], excl)]


def montar_grafo(linhas, tiques, snap_pt=5.5, centros=None, boca_tol=1.0):
    """Nós: pontas próximas (≤ snap — o AltoQi deixa 2–5 pt de vão na conexão), derivação em T (ponta que CHEGA
    perpendicular ao meio de outra linha) e tiques sobre a linha. Dois tubos paralelos que terminam lado a lado não se
    juntam. O vão fechado em cada nó é somado à parte (`ponte_pt`): é comprimento de conexão, não traço medido."""
    from shapely.strtree import STRtree
    geoms = [LineString(p) for p in linhas]
    arv = STRtree(geoms)
    cortes = collections.defaultdict(list)                    # índice da linha → distâncias ao longo onde cortar
    for i, p in enumerate(linhas):
        for fim in (0, 1):
            P = Point(p[0] if fim == 0 else p[-1]); t = _tan(p, fim)
            for j in arv.query(P.buffer(snap_pt)):
                j = int(j); G = geoms[j]
                if j == i: continue
                dist = G.distance(P)
                if dist > snap_pt: continue
                d = G.project(P)
                if not (snap_pt < d < G.length - snap_pt): continue
                tl = direcao_local(linhas[j], G.interpolate(d))
                if dist > 1.5 and abs(t[0] * tl[0] + t[1] * tl[1]) > 0.5: continue     # corre ao lado: não é T
                cortes[j].append(d)
    for t in tiques:
        m = Point((t[0][0] + t[-1][0]) / 2, (t[0][1] + t[-1][1]) / 2)
        for j in arv.query(m.buffer(0.8)):
            j = int(j); G = geoms[j]
            if G.distance(m) <= 0.8:
                d = G.project(m)
                if 1.0 < d < G.length - 1.0: cortes[j].append(d)
    for c in centros or []:                                   # tubo que ATRAVESSA o centro de uma conexão (tê): corta ali
        P = Point(c["c"])
        for j in arv.query(P.buffer(0.8)):
            j = int(j); G = geoms[j]
            if G.distance(P) <= 0.8:
                d = G.project(P)
                if 1.0 < d < G.length - 1.0: cortes[j].append(d)
    pedacos = []
    for j, G in enumerate(geoms):
        ds = sorted(set(round(d, 2) for d in cortes[j]))
        ini = 0.0
        for d in ds + [G.length]:
            if d - ini > 0.3: pedacos.append(_sub(G, ini, d))
            ini = d
    # nós: cortes primeiro (posição exata), depois pontas; ponta junta-se a um nó a ≤ snap salvo lado a lado
    nos, tan_no = [], []
    grade = collections.defaultdict(list)
    bocas = []                                                # (ponto, índice do nó do centro)
    for c in centros or []:
        nos.append(tuple(c["c"])); tan_no.append([])
        k_ = len(nos) - 1
        grade[(int(c["c"][0] // snap_pt), int(c["c"][1] // snap_pt))].append(k_)
        bocas += [(tuple(c["c"]), k_)] + [(tuple(b), k_) for b in c["bocas"]]
    def no(p, t):
        for b, k_ in bocas:                                   # ponta na boca (ou no centro) de uma conexão: nó exato
            if math.dist(p, b) <= boca_tol: tan_no[k_].append(t); return k_, math.dist(p, nos[k_])
        melhor = None
        gx, gy = int(p[0] // snap_pt), int(p[1] // snap_pt)
        for k in [k for dx in (-1, 0, 1) for dy in (-1, 0, 1) for k in grade[(gx + dx, gy + dy)]]:
            q = nos[k]
            d = math.dist(p, q)
            if d > snap_pt: continue
            if d > 1.5:
                g = ((q[0] - p[0]) / d, (q[1] - p[1]) / d)
                lado = abs(g[0] * t[0] + g[1] * t[1]) < 0.3 and any(abs(g[0] * u[0] + g[1] * u[1]) < 0.3 and abs(u[0] * t[0] + u[1] * t[1]) > 0.9 for u in tan_no[k])
                if lado: continue
            if melhor is None or d < melhor[0]: melhor = (d, k)
        if melhor: tan_no[melhor[1]].append(t); return melhor[1], melhor[0]
        nos.append(p); tan_no.append([t]); grade[(gx, gy)].append(len(nos) - 1); return len(nos) - 1, 0.0
    Gr = nx.MultiGraph()
    for k, pts in enumerate(pedacos):
        (a, pa), (b, pb) = no(pts[0], _tan(pts, 0)), no(pts[-1], _tan(pts, 1))
        # pedaço curto com as duas pontas no MESMO nó (curva desenhada em pedacinhos, Obra P2): fica como laço — o
        # comprimento conta, mas o laço não entra no grau do nó nem na topologia
        Gr.add_edge(a, b, key=k, pts=pts, L=C1.plen(pts), ponte=pa + pb, laco=(a == b))
    return Gr, nos


def _sub(G, d0, d1):
    pts = [G.interpolate(d0).coords[0]]
    acc = 0.0
    cs = list(G.coords)
    for i in range(len(cs) - 1):
        acc += math.dist(cs[i], cs[i + 1])
        if d0 < acc < d1: pts.append(cs[i + 1])
    pts.append(G.interpolate(d1).coords[0])
    return pts


# ------------------------------------------------------------------------------------------------ rótulos
def rotulos(page, proj, sis, excl):
    rd = re.compile(proj["rotulo_diametro"]); rm = re.compile(proj["rotulo_material"])
    camadas = set(sis.get("rotulos") or [])
    diam, mats, soltos = [], [], []
    for s in page.get_texttrace():
        t = "".join(chr(c[0]) for c in s["chars"]).strip()
        if not t: continue
        x0, y0, x1, y1 = s["bbox"]
        c = ((x0 + x1) / 2, (y0 + y1) / 2)
        if dentro([c], excl): continue
        d = s.get("dir", (1, 0))
        if camadas and s.get("layer") not in camadas:
            if rm.match(t): soltos.append({"t": t, "c": c, "camada": s.get("layer")})   # "PVC" sozinho junto do shaft
            continue
        for m in rd.finditer(t):
            diam.append({"t": t, "d": int(m.group(1)), "c": c, "dir": d, "mat": (re.match(r"\s*([A-Za-zº]+)", t[:m.start()] or "") or [None, None])[1]})
        if rm.match(t): mats.append({"t": t, "c": c, "dir": d})
    for r in diam:                                   # material escrito em palavra separada ao lado ("PEX ø20")
        if r["mat"]: continue
        cand = [m for m in mats if math.dist(m["c"], r["c"]) <= 30 and abs(m["dir"][0] * r["dir"][0] + m["dir"][1] * r["dir"][1]) > 0.9]
        if cand: r["mat"] = min(cand, key=lambda m: math.dist(m["c"], r["c"]))["t"]
    return diam, soltos


def grau(Gr, n):
    """Grau do nó sem contar laços (pedaços curtos com as duas pontas no mesmo nó)."""
    return sum(1 for a, b in Gr.edges(n) if a != b)


def topologia(Gr, soltos, zona_pt, regra, colunas=None, pecas=None, nos_pt=None, peca_pt=20.0, mpt_=1.0, ponta_max_m=1.0):
    """Diâmetro pela TOPOLOGIA onde a planta não tem rótulo (Obra A B/C R02: zero rótulos). Regra (ajustada na Torre A,
    em que os rótulos existem, e medida contra eles): o shaft é a zona da palavra "PVC" sozinha; do shaft sai um TRONCO
    por unidade (ø tronco) que segue por nós de grau 2 até a primeira derivação (grau ≥ 3) ou ponta; todo o resto é
    RAMAL (ø ramal). Grava `diam_topo` em todo trecho (para medir a regra) e preenche só os que ficaram sem diâmetro."""
    if not regra: return 0
    sementes = [w["c"] for w in soltos if w["t"] == regra.get("palavra_shaft", "PVC")] + list(colunas or [])
    zona = set()
    for u, v, k, dd in Gr.edges(keys=True, data=True):
        # trecho INTEIRO dentro do raio (um tronco longo que só passa ao lado do shaft não é shaft)
        if any(max(math.dist(p, c) for p in dd["pts"]) <= zona_pt for c in sementes):
            zona.add((u, v, k))
    # trecho que chega no SÍMBOLO de uma peça nunca é shaft nem tronco: a ponta de peça é sempre ramal (Obra A B/C: CH
    # encostado no shaft herdava PVC ø25 do shaft)
    na_peca = lambda n: bool(pecas) and min(math.dist(nos_pt[n], p) for p in pecas) <= peca_pt
    ponta_peca = {(u, v, k) for u, v, k in Gr.edges(keys=True) if na_peca(u) or na_peca(v)}
    zona -= ponta_peca
    for u, v, k, dd in Gr.edges(keys=True, data=True): dd["diam_topo"] = regra["ramal"]
    tronco = set(zona)
    nos_zona = {n for u, v, k in zona for n in (u, v)}
    fila = [(n, e) for e in zona for n in e[:2]]
    vistos = set(zona)
    while fila:
        n, e_ant = fila.pop()
        viz = [(a_, b_, kk) for a_, b_, kk in Gr.edges(n, keys=True) if (a_, b_, kk) not in vistos and (b_, a_, kk) not in vistos]
        if n not in nos_zona and grau(Gr, n) >= 3: continue          # primeira derivação fora do shaft: acaba o tronco
        if n not in nos_zona and pecas and min(math.dist(nos_pt[n], p) for p in pecas) <= peca_pt: continue   # chegou na peça
        for e in viz:
            vistos.add(e); tronco.add(e)
            outro = e[1] if e[0] == n else e[0]
            fila.append((outro, e))
    # a PONTA de peça é sempre ramal: trecho do tronco que termina em ponta solta (grau 1) fora do shaft volta a ramal —
    # o tronco vai só até a última derivação (Obra A B/C: CH saindo do fim do tronco herdava ø25)
    # poda: ponta do tronco que termina numa PEÇA (rótulo a ≤ peca_pt) ou em ponta solta volta a ramal, recuando até a
    # última derivação (nó de grau ≥ 3) — nunca entra no shaft
    tronco -= ponta_peca
    tr_grau = lambda n: sum(1 for x in tronco if n in x[:2])
    pontas = {n for e in tronco if e not in zona for n in e[:2]
              if n not in nos_zona and tr_grau(n) == 1 and (grau(Gr, n) == 1 or na_peca(n))}
    for n in pontas:                                      # só o trecho FINAL (a ponta que liga a peça), sem recuar no tronco:
        for e in [x for x in tronco if n in x[:2] and x not in zona]:      # o tronco rotulado chega até a peça (Torre A)
            if Gr.edges[e]["L"] * mpt_ <= ponta_max_m: tronco.discard(e)
    n_ = 0
    for u, v, k, dd in Gr.edges(keys=True, data=True):
        if (u, v, k) in tronco or (v, u, k) in tronco: dd["diam_topo"] = regra["tronco"]
        if (u, v, k) in zona:
            dd["zona_shaft"] = True
            if regra.get("material_shaft") and not (dd["metodo"] == "rotulado" and any(r["mat"] for r in dd["rot"])):
                dd["mat"] = regra["material_shaft"]; dd["mat_zona"] = True
        if dd["diam"] is None:
            dd["diam"] = dd["diam_topo"]; dd["metodo"] = "topologia"; n_ += 1
            if not dd["mat"]: dd["mat"] = regra.get("material")
    return n_


def zona_material(Gr, soltos, zona_pt):
    """Palavra de material SOZINHA (sem diâmetro, fora da camada de rótulos — Obra A: "PVC" sob o shaft do hidrômetro)
    vale para os trechos a ≤ zona_pt dela que não têm material escrito no próprio rótulo."""
    n = 0
    for u, v, k, dd in Gr.edges(keys=True, data=True):
        if dd["metodo"] == "rotulado" and any(r["mat"] for r in dd["rot"]): continue
        perto = [w for w in soltos if max(math.dist(p, w["c"]) for p in dd["pts"]) <= zona_pt]
        if perto:
            dd["mat"] = perto[0]["t"]; dd["mat_zona"] = True; n += 1
    return n


def direcao_local(pts, P):
    G = LineString(pts); d = G.project(P)
    a = G.interpolate(max(0, d - 1)); b = G.interpolate(min(G.length, d + 1))
    n = math.dist(a.coords[0], b.coords[0]) or 1e-9
    return ((b.x - a.x) / n, (b.y - a.y) / n)


def atribuir(Gr, rots, max_pt):
    """Cada rótulo vai para o trecho mais próximo PARALELO a ele (≤ max_pt); sem paralelo, o mais próximo a ≤ max/2."""
    arestas = [(u, v, k, dd) for u, v, k, dd in Gr.edges(keys=True, data=True)]
    for u, v, k, dd in arestas: dd["rot"] = []
    # pares (rótulo, trecho) candidatos; casamento guloso pela distância: um rótulo por trecho na 1ª passada (dois tubos
    # paralelos com dois rótulos empilhados ficam um com cada), depois os rótulos que sobraram vão ao melhor trecho
    from shapely.strtree import STRtree
    geo = [LineString(dd["pts"]) for u, v, k, dd in arestas]
    arv = STRtree(geo) if geo else None
    pares = []
    for i, r in enumerate(rots):
        P = Point(r["c"])
        for j in (arv.query(P.buffer(max_pt)) if arv is not None else []):
            j = int(j); u, v, k, dd = arestas[j]
            dist = geo[j].distance(P)
            if dist > max_pt: continue
            t = direcao_local(dd["pts"], P)
            par = abs(t[0] * r["dir"][0] + t[1] * r["dir"][1]) > 0.9
            if not par and dist > max_pt / 2: continue
            pares.append(((0 if par else 1, dist), i, j))
    pares.sort()
    feito, ocupado = set(), set()
    for passada in (1, 2):
        for _, i, j in pares:
            if i in feito or (passada == 1 and j in ocupado): continue
            arestas[j][3]["rot"].append(rots[i]); feito.add(i); ocupado.add(j)
    return len(rots) - len(feito)


def propagar(Gr, prox_pt=12.0):
    for u, v, k, dd in Gr.edges(keys=True, data=True):
        if dd["rot"]:
            ds = collections.Counter(r["d"] for r in dd["rot"])
            dd["diam"] = ds.most_common(1)[0][0]
            ms = [r["mat"] for r in dd["rot"] if r["mat"]]
            dd["mat"] = collections.Counter(ms).most_common(1)[0][0] if ms else None
            dd["metodo"] = "rotulado"
            dd["conflito"] = len(ds) > 1
        else:
            dd["diam"] = None; dd["mat"] = None; dd["metodo"] = None
    def vizinhos(n, excluir):
        return [(a, b, kk, d) for a, b, kk, d in Gr.edges(n, keys=True, data=True)
                if (a, b, kk) != excluir and (b, a, kk) != excluir and a != b]
    for metodo in ("continuidade", "juncao"):
        mudou = True
        while mudou:
            mudou = False
            for u, v, k, dd in sorted(Gr.edges(keys=True, data=True), key=lambda e: e[2]):
                if dd["diam"] is not None: continue
                cands = []
                for n in (u, v):
                    viz = vizinhos(n, (u, v, k))
                    rot = [d for *_, d in viz if d["diam"] is not None]
                    if metodo == "continuidade" and len(viz) == 1 and rot: cands += rot
                    if metodo == "juncao" and len(viz) >= 2 and rot: cands += rot
                if cands:
                    esc = min(cands, key=lambda d: (d["diam"], d["mat"] or ""))
                    dd["diam"], dd["mat"], dd["metodo"] = esc["diam"], esc["mat"], metodo
                    mudou = True
    # (3) ponta solta perto (≤ prox_pt) de um trecho com diâmetro: ramal cuja conexão (tê/registro) deixou vão maior
    # que o snap — herda o MENOR diâmetro entre os trechos próximos
    mudou = True
    while mudou and prox_pt:
        mudou = False
        com = [d for *_, d in Gr.edges(keys=True, data=True) if d["diam"] is not None]
        for u, v, k, dd in sorted(Gr.edges(keys=True, data=True), key=lambda e: e[2]):
            if dd["diam"] is not None: continue
            P = [Point(dd["pts"][0]), Point(dd["pts"][-1])]
            cands = [d for d in com if min(LineString(d["pts"]).distance(p) for p in P) <= prox_pt]
            if cands:
                esc = min(cands, key=lambda d: (d["diam"], d["mat"] or ""))
                dd["diam"], dd["mat"], dd["metodo"] = esc["diam"], esc["mat"], "proximidade"
                mudou = True


def cmd_planta(a):
    page = pymupdf.open(a.pdf)[0]
    nome, proj = cfg_projetista(a.projetista, page)
    esc = a.escala or proj["escala_planta"]; mpt = PT_M * esc
    dr = page.get_drawings()
    excl = retangulos_tabela(dr, proj.get("camadas_tabela", [])) + [pymupdf.Rect(*r) for r in (a.excluir or [])]
    # vistas de detalhe/corte dentro da planta (reservatório: cortes do barrilete na moldura DI-Área do detalhe) — o
    # tubo ali é outra vista do mesmo tubo, não entra na planta
    excl += retangulos_tabela(dr, proj.get("camadas_vista_detalhe", []), folga=2.0)
    sis_lista = a.sistemas.split(",") if a.sistemas else list(proj["sistemas"])
    out = {"prancha": os.path.basename(a.pdf), "projetista": nome, "escala": esc, "m_por_pt": mpt, "sistemas": {}}
    for s in sis_lista:
        sis = proj["sistemas"][s]
        tubo = sis.get("tubo") or {}
        if not tubo.get("camadas"): continue
        if sis.get("nao_medido"):                         # declarado não medido: não sai metro (nunca 2×)
            out["sistemas"][s] = {"nao_medido": sis["nao_medido"]}
            print(f"{s}: NÃO MEDIDO — {sis['nao_medido']}"); continue
        linhas, tiques = tubos_da_camada(dr, tubo, excl)
        if not linhas: continue
        cxs = conexoes(dr, (sis.get("simbolos") or {}).get("conexao", [None])[0], excl) if not a.sem_conexoes else []
        Gr, nos = montar_grafo(linhas, tiques, a.snap_pt, cxs)
        rots, soltos = rotulos(page, proj, sis, excl)
        sem = atribuir(Gr, rots, a.rotulo_max_pt)
        propagar(Gr)
        cols = []
        for g in dr:                                      # centro dos símbolos de coluna (prumada) = semente do shaft
            if g.get("layer") in (sis.get("colunas") or [])[:1] and g["rect"].width < 30:
                c = ((g["rect"].x0 + g["rect"].x1) / 2, (g["rect"].y0 + g["rect"].y1) / 2)
                if not dentro([c], excl) and all(math.dist(c, q) > 5 for q in cols): cols.append(c)
        # peças: o SÍMBOLO na camada de peça de utilização (Obra A: AF-Peça de utilização), agrupado por contato; o
        # tronco não passa da peça e a ponta que liga a peça é ramal
        pecas_pt = []
        cam_p = set((sis.get("simbolos") or {}).get("peca_utilizacao", []))
        rs = []
        for g in dr:
            if g.get("layer") in cam_p and not dentro([((g["rect"].x0 + g["rect"].x1) / 2, (g["rect"].y0 + g["rect"].y1) / 2)], excl):
                r = pymupdf.Rect(g["rect"]) + (-0.5, -0.5, 0.5, 0.5)
                for q in [q for q in rs if q.intersects(r)]: r |= q; rs.remove(q)
                rs.append(r)
        pecas_pt = [((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2) for r in rs if r.width < 25 and r.height < 25]
        regra_t = proj.get("diametro_sem_rotulo")
        # a regra tronco/ramal é da DISTRIBUIÇÃO aos apartamentos: só no sistema declarado e só em planta com peças
        if a.sem_topologia or not regra_t or s not in regra_t.get("sistemas", ["AF"]) or not pecas_pt: regra_t = None
        n_topo = topologia(Gr, soltos, a.zona_shaft_pt, regra_t, cols, pecas_pt, nos, a.peca_pt, mpt, a.ponta_max_m)
        n_zona = zona_material(Gr, soltos, a.zona_material_pt)
        # medida da regra topológica contra os rótulos (só onde há rótulo)
        conf = collections.Counter()
        for u, v, k, dd in Gr.edges(keys=True, data=True):
            if dd["metodo"] == "rotulado" and dd.get("diam_topo"):
                conf["igual" if dd["diam_topo"] == dd["diam"] else f"rótulo {dd['diam']} × regra {dd['diam_topo']}"] += dd["L"] * mpt
        res = collections.defaultdict(lambda: collections.defaultdict(float))
        trechos = []
        for u, v, k, dd in Gr.edges(keys=True, data=True):
            m = dd["L"] * mpt
            chave = f"{dd['mat'] or '?'} ø{dd['diam']}" if dd["diam"] else "sem diâmetro"
            res[chave][dd["metodo"] or "sem"] += m
            trechos.append({"id": f"{s}{k:04d}", "pts_pt": [(round(x, 2), round(y, 2)) for x, y in dd["pts"]],
                            "m": round(m, 3), "diam": dd["diam"], "mat": dd["mat"], "metodo": dd["metodo"],
                            "rotulos": [r["t"] for r in dd["rot"]], "conflito": dd.get("conflito", False), "mat_zona": dd.get("mat_zona", False),
                            "diam_topo": dd.get("diam_topo"), "shaft": dd.get("zona_shaft", False),
                            "nos": [u, v], "ponte_m": round(dd.get("ponte", 0) * mpt, 3)})
        graus = {n: grau(Gr, n) for n in Gr.nodes}
        out["sistemas"][s] = {
            "por_diametro": {k: {**{mm: round(x, 2) for mm, x in v.items()}, "total": round(sum(v.values()), 2)} for k, v in sorted(res.items())},
            "total_m": round(sum(t["m"] for t in trechos), 2),
            "ponte_conexoes_m": round(sum(t["ponte_m"] for t in trechos), 2),
            "n_trechos": len(trechos), "n_rotulos": len(rots), "rotulos_sem_trecho": sem,
            "conexoes": {"n_centros": len(cxs), "tes_simbolo": sum(len(c["bocas"]) == 3 for c in cxs),
                         "tes_simbolo_com_no_grau3": sum(len(c["bocas"]) == 3 and graus.get(i, 0) >= 3 for i, c in enumerate(cxs)),
                         "nos_grau3_mais": sum(g >= 3 for g in graus.values())},
            "conflitos": sum(t["conflito"] for t in trechos), "material_por_zona": n_zona, "por_topologia": n_topo,
            "regra_topologica_x_rotulos_m": {k: round(v, 2) for k, v in conf.items()},
            "nos": [{"id": i, "pt": (round(p[0], 2), round(p[1], 2)), "grau": graus.get(i, 0)} for i, p in enumerate(nos)],
            "trechos": trechos}
        print(f"{s}: {out['sistemas'][s]['total_m']} m em {len(trechos)} trechos (+ vãos de conexão {out['sistemas'][s]['ponte_conexoes_m']} m) | rótulos {len(rots)} (sem trecho {sem}) | conflitos {out['sistemas'][s]['conflitos']}")
        if conf: print("   regra topológica × rótulos (m):", {k: round(v, 1) for k, v in conf.items()})
        print("   conexões:", out["sistemas"][s]["conexoes"])
        tot = out["sistemas"][s]["total_m"] or 1
        for k, v in out["sistemas"][s]["por_diametro"].items():
            det = " · ".join(f"{mm} {x:.1f}" for mm, x in v.items() if mm != "total")
            print(f"   {k:14s} {v['total']:8.2f} m ({100 * v['total'] / tot:4.1f} %)  [{det}]")
    json.dump(out, open(a.saida, "w"), ensure_ascii=False)
    if a.png: auditoria(page, out, a.png)


def auditoria(page, out, png):
    """Imagem de auditoria: trecho na cor do diâmetro; tracejado = herdado; vermelho = sem diâmetro."""
    cores = {20: (0, 0.6, 0), 25: (0, 0, 1), 32: (0.6, 0, 0.6), 40: (0.9, 0.5, 0), 50: (0.8, 0, 0.4), 85: (0, 0.6, 0.6),
             110: (0.4, 0.2, 0), 75: (0.5, 0.5, 0), 100: (0.3, 0.3, 0.3)}
    doc = pymupdf.open(); doc.insert_pdf(page.parent, from_page=page.number, to_page=page.number)
    p = doc[0]
    for s in out["sistemas"].values():
        for t in s.get("trechos", []):
            c = (1, 0, 0) if not t["diam"] else cores.get(t["diam"], (0, 0, 0))
            sh = p.new_shape()
            pts = [pymupdf.Point(x, y) for x, y in t["pts_pt"]]
            for a_, b_ in zip(pts, pts[1:]): sh.draw_line(a_, b_)
            sh.finish(color=c, width=2.2 if t["metodo"] == "rotulado" else 1.2, closePath=False,
                      dashes=None if t["metodo"] in ("rotulado", None) else "[3 2] 0")
            sh.commit()
    R = None
    for s in out["sistemas"].values():
        for t in s.get("trechos", []):
            for x, y in t["pts_pt"]:
                R = pymupdf.Rect(x, y, x, y) if R is None else R | pymupdf.Point(x, y)
    R = (R + (-30, -30, 30, 30)) * p.rotation_matrix
    p.get_pixmap(dpi=110, clip=R).save(png)


# ------------------------------------------------------------------------------------------------ ocorrências dos detalhes
def _linhas_tracejadas(segs, eixo, tol=0.6, vao=6.0):
    """Junta traços colineares de linha tracejada (eixo 0 = horizontal, 1 = vertical) em linhas longas."""
    k = 1 - eixo
    gr = collections.defaultdict(list)
    for p, q in segs:
        if abs(p[k] - q[k]) > tol: continue
        gr[round((p[k] + q[k]) / 2 / tol)].append((min(p[eixo], q[eixo]), max(p[eixo], q[eixo]), (p[k] + q[k]) / 2))
    out = []
    for v in gr.values():
        v.sort(); a0, a1, c = v[0]
        for b0, b1, cc in v[1:]:
            if b0 - a1 <= vao: a1 = max(a1, b1)
            else: out.append((a0, a1, c)); a0, a1, c = b0, b1, cc
        out.append((a0, a1, c))
    return [o for o in out if o[1] - o[0] > 20]


def caixas_detalhe(page, camada, tol=4.0):
    """Retângulos tracejados que delimitam o ambiente de cada detalhe na planta (Obra A: camada DI-Detalhes). Caixas
    vizinhas se encostam, então o retângulo se monta pelas LINHAS (pares horizontal × vertical que fecham), não por
    união de traços."""
    segs = [((it[1].x, it[1].y), (it[2].x, it[2].y)) for g in page.get_drawings() if g.get("layer") == camada
            for it in g["items"] if it[0] == "l"]
    Hs, Vs = _linhas_tracejadas(segs, 0), _linhas_tracejadas(segs, 1)
    cobre = lambda L, a, b: L[0] <= a + tol and L[1] >= b - tol
    xs = sorted({round(c, 1) for _, _, c in Vs}); ys = sorted({round(c, 1) for _, _, c in Hs})
    rets = []
    for ia, xa in enumerate(xs):
        for xb in xs[ia + 1:]:
            if xb - xa < 20: continue
            for ja, ya in enumerate(ys):
                for yb in ys[ja + 1:]:
                    if yb - ya < 20: continue
                    if (any(abs(c - ya) <= tol and cobre((a0, a1), xa, xb) for a0, a1, c in Hs) and
                        any(abs(c - yb) <= tol and cobre((a0, a1), xa, xb) for a0, a1, c in Hs) and
                        any(abs(c - xa) <= tol and cobre((a0, a1), ya, yb) for a0, a1, c in Vs) and
                        any(abs(c - xb) <= tol and cobre((a0, a1), ya, yb) for a0, a1, c in Vs)):
                        rets.append(pymupdf.Rect(xa, ya, xb, yb))
    # só os retângulos ATÔMICOS (que não contêm outro): caixas vizinhas dividem lados
    return [r for r in rets if not any(q != r and (r + (1, 1, -1, -1)).contains(q.tl + (1.5, 1.5)) and r.contains(q) for q in rets)]


def ocorrencias_planta(page, proj, sis, tol_pt=15.0):
    """Quantas vezes cada detalhe (ambiente-TIPO) aparece na planta. A caixa tracejada com o rótulo "Hn" é a ocorrência
    de referência; o arranjo das peças dentro dela (rótulos CH/LV/VS/PIA/TLR/MLR) é procurado nas peças SEM caixa,
    girado 0/90/180/270° e espelhado, com tolerância de papel. Cada casamento completo = +1 ocorrência."""
    cfg = proj.get("detalhes_na_planta") or {}
    rets = caixas_detalhe(page, cfg.get("camada_caixa", "DI-Detalhes"))
    rx = re.compile(cfg.get("rotulo", r"^H\d+$"))
    rotulos_h = [(w[4], ((w[0] + w[2]) / 2, (w[1] + w[3]) / 2)) for w in page.get_text("words") if rx.match(w[4])]
    # o rótulo "Hn" fica FORA da caixa, encostado num lado e centrado nele (caixas vizinhas dividem lados: decide o
    # lado cujo meio está mais perto do rótulo)
    caixa = {}
    for nome, c in rotulos_h:
        cand = []
        for i, r in enumerate(rets):
            for eixo in (0, 1):
                lo, hi = (r.x0, r.x1) if eixo == 0 else (r.y0, r.y1)
                lo2, hi2 = (r.y0, r.y1) if eixo == 0 else (r.x0, r.x1)
                if not (lo <= c[eixo] <= hi): continue
                perp = min(abs(c[1 - eixo] - lo2), abs(c[1 - eixo] - hi2))
                if perp <= 25: cand.append((perp + abs(c[eixo] - (lo + hi) / 2), i))
        if cand: caixa[nome] = rets[min(cand)[1]]
    rp = sis.get("rotulos_peca") or {}
    P = []
    for sp in page.get_texttrace():
        if rp.get("camada") and sp.get("layer") != rp["camada"]: continue
        t = "".join(chr(ch[0]) for ch in sp["chars"]).strip()
        if t in rp.get("siglas", []):
            x0, y0, x1, y1 = sp["bbox"]; P.append((t, ((x0 + x1) / 2, (y0 + y1) / 2)))
    # peça vai para a MENOR caixa que a contém
    tmpl = collections.defaultdict(list); presas = set()
    for i, p in enumerate(P):
        dentro_ = [(r.width * r.height, n) for n, r in caixa.items() if (r + (-2, -2, 2, 2)).contains(pymupdf.Point(*p[1]))]
        if dentro_: tmpl[min(dentro_)[1]].append(p); presas.add(i)
    livres = [p for i, p in enumerate(P) if i not in presas]
    T8 = []
    for ang in (0, 90, 180, 270):
        c_, s_ = round(math.cos(math.radians(ang))), round(math.sin(math.radians(ang)))
        for esp in (1, -1): T8.append(lambda x, y, c_=c_, s_=s_, esp=esp: (esp * x * c_ - y * s_, esp * x * s_ + y * c_))
    # todos os casamentos possíveis (detalhe × giro/espelho × âncora) com o resíduo médio; aceita do MENOR resíduo para o
    # maior sem reusar peça. Banheiros parecidos de detalhes diferentes disputam pelo resíduo; empate (< 2 pt) = ambíguo
    cands = []
    for n, tp in tmpl.items():
        if len(tp) < 2: continue
        for ti, T in enumerate(T8):
            for iu, u in enumerate(livres):
                if u[0] != tp[0][0]: continue
                ax, ay = T(*tp[0][1]); tx, ty = u[1][0] - ax, u[1][1] - ay
                par, res = [], 0.0
                for p in tp:
                    px, py = T(*p[1]); alvo = (px + tx, py + ty)
                    c = [(math.dist(q[1], alvo), j) for j, q in enumerate(livres) if j not in par and q[0] == p[0] and math.dist(q[1], alvo) <= tol_pt]
                    if not c: par = None; break
                    d, j = min(c); par.append(j); res += d
                if par: cands.append((res / len(tp), -len(tp), n, tuple(sorted(par))))
    cands.sort()
    usado, occ, onde, ambiguos = set(), {n: 1 for n in caixa}, collections.defaultdict(list), []
    for res, _, n, par in cands:
        if usado & set(par): continue
        rivais = [c for c in cands if c[3] == par and c[2] != n and c[0] - res < 2.0]
        if rivais: ambiguos.append({"pecas": [livres[j][0] for j in par], "escolhido": n, "residuo_pt": round(res, 1),
                                    "rivais": sorted({c[2] for c in rivais})})
        usado |= set(par); occ[n] += 1
        onde[n].append({"em": [round(v, 1) for v in livres[par[0]][1]], "residuo_pt": round(res, 1)})
    sobra = collections.Counter(q[0] for j, q in enumerate(livres) if j not in usado)
    return {"ocorrencias": occ, "pecas_por_detalhe": {n: dict(collections.Counter(t for t, _ in v)) for n, v in tmpl.items()},
            "casamentos_fora_da_caixa": dict(onde), "pecas_sem_detalhe": dict(sobra), "ambiguos": ambiguos,
            "fonte": f"caixas tracejadas ({cfg.get('camada_caixa', 'DI-Detalhes')}) + rótulos Hn + arranjo das peças (tol {tol_pt} pt)"}


# ------------------------------------------------------------------------------------------------ isométrico (H2 medido)
def cmd_isometrico(a):
    from shapely.strtree import STRtree
    page = pymupdf.open(a.pdf)[0]
    nome, proj = cfg_projetista(a.projetista, page)
    M = page.rotation_matrix
    sis = proj["sistemas"][a.sistema]; tubo = sis["tubo"]
    # títulos "DETALHE Hn" e a escala escrita logo abaixo ("1:25"; o H8 do Obra A é 1:15) — vista girada
    linhas_txt = []
    for b in page.get_text("dict")["blocks"]:
        for ln in b.get("lines", []):
            t = " ".join(s["text"] for s in ln["spans"]).strip()
            if t: linhas_txt.append((t, pymupdf.Rect(ln["bbox"]) * M))
    tit = []
    for t, r in linhas_txt:
        if re.match(r"DETALHE\s+\S+$", t):
            escs = [(abs(rr.y0 - r.y1) + abs(rr.x0 - r.x0), int(tt[2:])) for tt, rr in linhas_txt
                    if re.match(r"1:\d+$", tt) and abs(rr.x0 - r.x0) < 15 and -2 < rr.y0 - r.y1 < 30]
            tit.append({"nome": t.split()[-1], "pt": (r.x0, r.y1), "escala": min(escs)[1] if escs else (a.escala or proj["escala_detalhe"])})
    # todos os segmentos do contorno do tubo (vista girada)
    segs = []
    for g in page.get_drawings():
        if g.get("layer") not in tubo["camadas"] or not cor_ok(g.get("color"), tubo["cor"]): continue
        if tubo.get("largura") is not None and abs((g.get("width") or 0) - tubo["largura"]) > 0.05: continue
        for it in g["items"]:
            if it[0] == "l":
                p, q = it[1] * M, it[2] * M
                if math.dist(p, q) > 0.2: segs.append(((p.x, p.y), (q.x, q.y)))
    # detalhe de cada segmento: componentes conexos (vão ≤ liga_pt, conexões) → título abaixo e à esquerda mais próximo
    geo = [LineString(sg) for sg in segs]
    arv = STRtree(geo)
    pai = list(range(len(geo)))
    def raiz(i):
        while pai[i] != i: pai[i] = pai[pai[i]]; i = pai[i]
        return i
    for i, g in enumerate(geo):
        for j in arv.query(g.buffer(a.liga_pt)):
            if j != i and geo[j].distance(g) <= a.liga_pt: pai[raiz(i)] = raiz(int(j))
    comp = collections.defaultdict(list)
    for i in range(len(geo)): comp[raiz(i)].append(i)
    det_de = {}
    for c, idx in comp.items():
        xs = [x for i in idx for x in (segs[i][0][0], segs[i][1][0])]; ys = [y for i in idx for y in (segs[i][0][1], segs[i][1][1])]
        x0, y1 = min(xs), max(ys)
        cand = [d for d in tit if d["pt"][1] > y1 - 20 and d["pt"][0] <= x0 + 40] or [d for d in tit if d["pt"][1] > y1 - 20]
        d = min(cand, key=lambda d: math.dist(d["pt"], (x0, y1))) if cand else None
        for i in idx: det_de[i] = d
        if d: d.setdefault("bbox", pymupdf.Rect(x0, min(ys), max(xs), y1)); d["bbox"] |= pymupdf.Rect(x0, min(ys), max(xs), y1)
    # material do detalhe: palavra de material mais frequente dentro da área do detalhe ("PEX ø20"; "PVC" no shaft)
    rm = re.compile(proj["rotulo_material"])
    for d in tit:
        c = collections.Counter()
        for t, r in linhas_txt:
            w = t.split()[0] if t.split() else ""
            if d.get("bbox") and (d["bbox"] + (-45, -45, 45, 45)).contains(pymupdf.Point((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2)) and rm.match(w): c[w] += 1
        d["material"] = c.most_common(1)[0][0] if c else None
    # peças do detalhe (rótulo "CH 20mm x 1/2\"" → sigla) e shaft = detalhe SEM peça (Obra A: H2/H11 na 008, H4 na 014,
    # H8/H15 na 020) — o material do shaft vem da regra do projetista (PVC), não da palavra perto (014/020 não têm)
    siglas = set((sis.get("rotulos_peca") or {}).get("siglas", []))
    regra = proj.get("diametro_sem_rotulo") or {}
    for d in tit:
        d["pecas"] = []
        for t, r in linhas_txt:
            w = t.split()[0] if t.split() else ""
            if w in siglas and d.get("bbox") and (d["bbox"] + (-45, -45, 45, 45)).contains(pymupdf.Point((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2)):
                d["pecas"].append((w, ((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2)))
        d["shaft"] = bool(d.get("bbox")) and not d["pecas"]
        if d["shaft"] and regra.get("material_shaft"): d["material"] = regra["material_shaft"]
    Z = 2.0
    pix = page.get_pixmap(matrix=pymupdf.Matrix(Z, Z))
    tubos, sem_par_m = [], 0.0
    for eixo in (90, 30, 150):
        # eixo 90 = vertical (todo detalhe); 30/150 = eixos horizontais do isométrico, SÓ no shaft (a horizontal dos
        # ambientes já está na planta; a do shaft não — conjunto do hidrômetro). No isométrico do AltoQi o comprimento
        # ao longo do eixo é verdadeiro (H1: "94" → 0,886 m de traço, mesma razão traço/cota da vertical "100" → 0,895)
        fi = math.radians(90 - eixo)
        rot = lambda p, c=math.cos(fi), s_=math.sin(fi): (p[0] * c - p[1] * s_, p[0] * s_ + p[1] * c)
        des = lambda p, c=math.cos(fi), s_=math.sin(fi): (p[0] * c + p[1] * s_, -p[0] * s_ + p[1] * c)
        R = [(rot(p), rot(q), i) for i, (p, q) in enumerate(segs) if eixo == 90 or (det_de.get(i) or {}).get("shaft")]
        brutos = sorted([(round((p[0] + q[0]) / 2, 1), min(p[1], q[1]), max(p[1], q[1]), i) for p, q, i in R
                         if abs(p[0] - q[0]) < 0.15 and abs(p[1] - q[1]) > 1.5])
        # o contorno vem picado onde outro tubo passa NA FRENTE (oclusão) e nas conexões: emenda pedaços colineares
        colunas, vert = [], []
        for b in brutos:
            if colunas and b[0] - colunas[-1][0][0] <= 0.15: colunas[-1].append(b)
            else: colunas.append([b])
        for col in colunas:
            ini = len(vert)
            for x, y0, y1, i in sorted(col, key=lambda b: b[1]):
                if len(vert) > ini and y0 - vert[-1][2] <= a.emenda_pt and det_de.get(vert[-1][3]) is det_de.get(i):
                    vert[-1] = (vert[-1][0], vert[-1][1], max(vert[-1][2], y1), vert[-1][3])
                else: vert.append((x, y0, y1, i))
        vert.sort()
        vert = [v for v in vert if v[2] - v[1] > 2.0]
        # entre os dois contornos do MESMO tubo há o corpo do tubo pintado (azul-claro); entre dois tubos vizinhos não
        def corpo(x, x2, ya, yb):
            ok = 0
            for f_ in (0.25, 0.5, 0.75):
                X, Y = des(((x + x2) / 2, ya + (yb - ya) * f_))
                px, py = int(X * Z), int(Y * Z)
                if 0 <= px < pix.width and 0 <= py < pix.height:
                    r_, g_, b_ = pix.pixel(px, py)[:3]
                    ok += b_ > 200 and r_ < 200 and abs(r_ - g_) > 25
            return ok >= 2
        # passada 1: sobreposição ≥ 60 % do contorno MAIS longo (comprimento = o mais longo); passada 2: ≥ 60 % do
        # mais CURTO (comprimento conservador = o mais curto). Casamento global pelo menor afastamento
        usados = set()
        for passada in (1, 2):
            pares = []
            for i, (x, y0, y1, si) in enumerate(vert):
                for j in range(i + 1, len(vert)):
                    x2, z0, z1, sj = vert[j]
                    if x2 - x > a.od_max_pt: break
                    if x2 - x < 0.8: continue
                    sob = min(y1, z1) - max(y0, z0)
                    ref = max(y1 - y0, z1 - z0) if passada == 1 else min(y1 - y0, z1 - z0)
                    if sob >= 0.6 * ref and corpo(x, x2, max(y0, z0), min(y1, z1)): pares.append((x2 - x, i, j))
            for dx, i, j in sorted(pares):
                if i in usados or j in usados: continue
                usados |= {i, j}
                x, y0, y1, si = vert[i]; x2, z0, z1, sj = vert[j]
                d = det_de.get(si)
                L = max(y1 - y0, z1 - z0) if passada == 1 else min(y1 - y0, z1 - z0)
                cx, cy = des(((x + x2) / 2, (y0 + y1) / 2))
                tubos.append({"eixo": eixo, "c": (round(cx, 2), round(cy, 2)), "x": round(cx, 2),
                              "y0": round(min(y0, z0), 2), "y1": round(max(y1, z1), 2),
                              "od_pt": round(dx, 2), "L_pt": round(L, 2), "passada": passada,
                              "detalhe": d["nome"] if d else "?", "escala": d["escala"] if d else (a.escala or proj["escala_detalhe"]),
                              "mat": d["material"] if d else None, "shaft": bool(d and d.get("shaft"))})
        if eixo == 90:
            sem_par_m = sum((y1 - y0) * PT_M * (a.escala or proj["escala_detalhe"]) for k, (x, y0, y1, si) in enumerate(vert) if k not in usados)
    # ASSERÇÃO: fora do shaft só entra vertical (a horizontal do ambiente está na planta; somá-la seria contar 2×)
    assert all(t["eixo"] == 90 for t in tubos if not t["shaft"]), "horizontal de ambiente entrou no isométrico"
    # diâmetro nominal pelo diâmetro desenhado: o AltoQi desenha o tubo com ~1,15 × DN (conferido: ø20 → 23–25 mm,
    # ø25 → 31, ø50 → 56–62, ø110 → 117 nas escalas 1:25 e 1:15)
    dns = a.dns or [20, 25, 32, 40, 50, 60, 75, 85, 110]
    for t in tubos:
        mpt = PT_M * t["escala"]
        t["od_mm"] = round(t["od_pt"] * mpt * 1000, 1)
        t["dn"] = min(dns, key=lambda d: abs(d * a.fator_od - t["od_mm"]))
        t["m"] = round(t["L_pt"] * mpt, 3)
    # cadeias verticais por detalhe: o vertical vem picado nas conexões (RG, tês, RP) — junta os do mesmo x (≤ 0,6 pt)
    # com vão ≤ 20 pt e mede a cadeia
    def cadeias(det, dn_min=0):
        vs = sorted([t for t in tubos if t["detalhe"] == det and t["eixo"] == 90 and t["dn"] >= dn_min], key=lambda t: (t["x"], t["y0"]))
        out_ = []
        for t in vs:
            k = next((cd for cd in out_ if abs(cd["x"] - t["x"]) <= 0.6 and t["y0"] - cd["y1"] <= 20 and cd["y0"] - t["y1"] <= 20), None)
            if k: k["y0"] = min(k["y0"], t["y0"]); k["y1"] = max(k["y1"], t["y1"]); k["m"] += t["m"]; k["tubos"].append(t)
            else: out_.append({"x": t["x"], "y0": t["y0"], "y1": t["y1"], "m": t["m"], "tubos": [t]})
        return out_
    # TLR/MLR que derivam da DESCIDA do forro (Detalhes H3/H7 do Obra A): a cadeia mais perto do rótulo é longa (≥ 1,8 m).
    # CH na descida (Detalhe H14: tê a 0,90 na descida, RP 1,10, CH 2,10): a cadeia do próprio CH é curta (< 1,6 m);
    # CH alimentado pelo piso tem cadeia de ~2 m (H1: 1,98 m de traço reto)
    for d in tit:
        d["na_descida"] = []
        cds = cadeias(d["nome"])
        for w, c in d.get("pecas", []):
            if w not in ("TLR", "MLR", "CH"): continue
            vs = [cd for cd in cds if cd["y0"] - 35 <= c[1] <= cd["y1"] + 35]   # rótulo pode ficar acima da ponta (014: 25 pt)
            if not vs: continue
            perto = min(vs, key=lambda cd: abs(cd["x"] - c[0]))
            if (w != "CH" and perto["m"] >= a.descida_m) or (w == "CH" and perto["m"] < a.ch_descida_m):
                d["na_descida"].append(w)
    # DESCIDA DO FORRO por unidade, MEDIDA: cadeia vertical que contém trecho do tronco (ø25 PEX, forro → registro);
    # o ø20 da mesma cadeia é o resto da descida. Soma × ocorrências (fato; só trecho reto, sem curva nem conexão)
    descidas = []
    for d in tit:
        if d.get("shaft"): continue
        for cd in cadeias(d["nome"]):
            if any(t["dn"] == regra.get("tronco", 25) for t in cd["tubos"]):
                descidas.append({"detalhe": d["nome"], "m_tronco": round(sum(t["m"] for t in cd["tubos"] if t["dn"] == regra.get("tronco", 25)), 3),
                                 "m_ramal": round(sum(t["m"] for t in cd["tubos"] if t["dn"] == regra.get("ramal", 20)), 3)})
    # shaft: a COLUNA AF (maior cadeia ø ≥ 40 do detalhe, atravessa o pavimento) é da hid-prumada — sai da soma e fica
    # como conferência; a descida coluna → hidrômetros (demais cadeias ø ≥ 40) e o conjunto do hidrômetro são daqui
    coluna_m = collections.defaultdict(float)
    for d in tit:
        if not d.get("shaft"): continue
        cds = cadeias(d["nome"], 40)
        if not cds: continue
        col = max(cds, key=lambda cd: (cd["y1"] - cd["y0"], cd["m"]))
        for t in col["tubos"]: t["coluna"] = True
        coluna_m[d["nome"]] = round(col["m"], 2)
    # ocorrências na planta: cada detalhe é um AMBIENTE-TIPO; multiplica pelo número de vezes que aparece
    occ, occ_info = {}, None
    if a.planta:
        occ_info = ocorrencias_planta(pymupdf.open(a.planta)[0], proj, sis)
        occ = occ_info["ocorrencias"]
    res1 = collections.defaultdict(lambda: collections.defaultdict(float))
    for t in tubos:
        if t.get("coluna"): continue
        chave = f"{t['mat'] or '?'} ø{t['dn']}" + ("" if t["eixo"] == 90 else " (horizontal do shaft)")
        res1[t["detalhe"]][chave] += t["m"]
    avisos = [f"detalhe {d} do isométrico não achado na planta: conta 1×" for d in res1 if a.planta and d not in occ]
    por_dn, shaft_h, desce = collections.defaultdict(float), collections.defaultdict(float), collections.defaultdict(float)
    for d, v in res1.items():
        n = occ.get(d, 1)
        for k, m in v.items():
            if k.endswith("(horizontal do shaft)"): shaft_h[k.replace(" (horizontal do shaft)", "")] += m * n
            else: por_dn[k] += m * n
    for t in tubos:                                       # descida coluna → hidrômetros (ø ≥ 40 no shaft, não coluna)
        if t["shaft"] and t["eixo"] == 90 and t["dn"] >= 40 and not t.get("coluna"):
            desce[f"{t['mat'] or '?'} ø{t['dn']}"] += t["m"] * occ.get(t["detalhe"], 1)
    out = {"prancha": os.path.basename(a.pdf), "planta": os.path.basename(a.planta) if a.planta else None,
           "metodo": "vertical medida no isométrico (par de contornos) × ocorrências do detalhe na planta; no shaft também a horizontal",
           "detalhes": [{"nome": d["nome"], "escala": d["escala"], "material": d.get("material"), "shaft": d.get("shaft"),
                         "pecas": [w for w, _ in d.get("pecas", [])], "tlr_mlr_na_descida": d.get("na_descida", []),
                         "ocorrencias": occ.get(d["nome"], 1)} for d in tit],
           "ocorrencias": occ_info, "avisos": avisos,
           "por_detalhe_uma_vez": {d: {str(k): round(x, 2) for k, x in sorted(v.items())} for d, v in sorted(res1.items())},
           "por_diametro": {str(k): round(x, 2) for k, x in sorted(por_dn.items())},
           "shaft_horizontal": {str(k): round(x, 2) for k, x in sorted(shaft_h.items())},
           "descidas_forro": {"por_detalhe": descidas,
                              "n": sum(occ.get(x["detalhe"], 1) for x in descidas),
                              "tronco_m": round(sum(x["m_tronco"] * occ.get(x["detalhe"], 1) for x in descidas), 2),
                              "ramal_m": round(sum(x["m_ramal"] * occ.get(x["detalhe"], 1) for x in descidas), 2)},
           "shaft_descida_coluna_hidrometros": {str(k): round(x, 2) for k, x in sorted(desce.items())},
           "coluna_no_pavimento_m": {"por_detalhe": dict(coluna_m), "total": round(sum(coluna_m.values()), 2),
                                     "dono": "hid-prumada (nao_entra; só conferência)"},
           "n_tubos": len(tubos), "verticais_sem_par_m": round(sem_par_m, 2), "tubos": tubos}
    json.dump(out, open(a.saida, "w"), ensure_ascii=False)
    print(f"tubos pareados: {len(tubos)} | verticais sem par: {out['verticais_sem_par_m']} m de linha | detalhes: " +
          " ".join(f"{d['nome']}(1:{d['escala']}{', shaft' if d.get('shaft') else ''}{', ×' + str(occ.get(d['nome'], 1)) if a.planta else ''})" for d in tit))
    for d, v in out["por_detalhe_uma_vez"].items(): print(f"   {d:5s} ×{occ.get(d, 1)}", "  ".join(f"{k} {x:.2f}" for k, x in v.items()))
    for d in tit:
        if d.get("na_descida"): print(f"   {d['nome']}: {'/'.join(d['na_descida'])} derivam da descida do forro")
    print("   coluna AF no pavimento (hid-prumada, fora da soma):", dict(coluna_m))
    print("   descida coluna → hidrômetros:", {k: round(v, 2) for k, v in desce.items()})
    for x in avisos: print("   AVISO:", x)
    print("   VERTICAL × ocorrências:", "  ".join(f"{k} {x:.2f} m" for k, x in out["por_diametro"].items()))
    print("   HORIZONTAL do shaft × ocorrências:", "  ".join(f"{k} {x:.2f} m" for k, x in out["shaft_horizontal"].items()))


# ------------------------------------------------------------------------------------------------ vertical por tabela
def cmd_vertical(a):
    page = pymupdf.open(a.pdf)[0]
    if a.building and not a.unidades: a.unidades = yaml.safe_load(open(a.building)).get("aptos_por_andar")
    nome, proj = cfg_projetista(a.projetista, page)
    alt = yaml.safe_load(open(a.alturas))[nome]
    sis = proj["sistemas"][a.sistema]
    rp = sis.get("rotulos_peca") or {}
    pecas = collections.Counter()
    if a.pecas:                                            # contagem informada (por unidade × unidades)
        for item in a.pecas.split(","):
            k, v = item.split("="); pecas[k.strip()] = int(v) * (a.unidades or 1)
        fonte_cont = f"informada: {a.pecas} × {a.unidades or 1} unidades"
    else:
        for s in page.get_texttrace():
            if rp.get("camada") and s.get("layer") != rp["camada"]: continue
            t = "".join(chr(c[0]) for c in s["chars"]).strip()
            if t in rp.get("siglas", []): pecas[t] += 1
        fonte_cont = f"rótulos de peça na camada {rp.get('camada')} da planta"
    linhas, tot = [], collections.defaultdict(float)
    for sig, n in sorted(pecas.items()):
        p = alt["pecas"].get(sig)
        if not p: linhas.append({"peca": sig, "n": n, "aviso": "sem altura na tabela"}); continue
        sub = p.get("subida_m")
        if sub is None and (p.get("excecao") or {}).get("subida_m"): sub = p["excecao"]["subida_m"]   # ex.: CH do Obra P2
        if sub is None:                                    # subida = |cota do tubo − altura do ponto|
            sub = round(abs(alt["cota_tubo"][p["tubo"]]["m"] - p["altura_m"]), 3)
        dn = p.get("diametro", 20); mat = p.get("material", "PEX")
        tot[f"{mat} ø{dn}"] += n * sub
        linhas.append({"peca": sig, "n": n, "subida_m": sub, "m": round(n * sub, 2), "diam": dn, "mat": mat, "fonte": p.get("fonte")})
    DF = None
    if a.iso:                                              # TLR/MLR que derivam da descida do forro: sem subida própria
        I = json.load(open(a.iso))
        prancha_iso = re.search(r"-(\d{3})-", I["prancha"]).group(1) if re.search(r"-(\d{3})-", I["prancha"]) else I["prancha"][1:4]
        for d in I["detalhes"]:
            n = d.get("ocorrencias", 1)
            ja = set()
            for w in d.get("tlr_mlr_na_descida", []):
                p = alt["pecas"].get(w)
                if not p or w in ja: continue
                ja.add(w)
                k_pecas = sum(1 for x in d.get("pecas", []) if x == w) or 1
                sub = p.get("subida_m") or abs(alt["cota_tubo"][p["tubo"]]["m"] - p["altura_m"])
                novo_ = p.get("na_descida_subida_m", 0.0)
                chave_ = f"{p.get('material', 'PEX')} ø{p.get('diametro', 20)}"
                tot[chave_] -= n * k_pecas * (sub - novo_)
                linhas.append({"peca": f"{w} na descida do forro (detalhe {d['nome']} ×{n})", "n": n * k_pecas,
                               "subida_m": f"{sub} → {novo_}", "m": round(-n * k_pecas * (sub - novo_), 2),
                               "fonte": f"isométrico {I['prancha']}: cadeia vertical junto do rótulo; " + (p.get("fonte_descida") or "")})
            # valor do detalhe correspondente (cota lida no detalhe) para a peça que não está na descida
            for w, p in alt["pecas"].items():
                pd = (p.get("por_detalhe_m") or {}).get(f"{prancha_iso}:{d['nome']}")
                if pd is None or w in ja or w not in d.get("pecas", []): continue
                k_pecas = sum(1 for x in d.get("pecas", []) if x == w)
                chave_ = f"{p.get('material', 'PEX')} ø{p.get('diametro', 20)}"
                tot[chave_] += n * k_pecas * (pd - p["subida_m"])
                linhas.append({"peca": f"{w} pela cota do detalhe {d['nome']} ×{n}", "n": n * k_pecas, "subida_m": f"{p['subida_m']} → {pd}",
                               "m": round(n * k_pecas * (pd - p["subida_m"]), 2), "fonte": f"{prancha_iso} Detalhe {d['nome']}"})
    if a.iso:                                              # descida do forro MEDIDA no isométrico substitui a estimativa
        DF = json.load(open(a.iso)).get("descidas_forro")
        if DF and DF["n"]:
            mat = (alt.get("descida_medida") or {}).get("material", "PEX")
            tot[f"{mat} ø25"] += DF["tronco_m"]; tot[f"{mat} ø20"] += DF["ramal_m"]
            linhas.append({"peca": f"descida do forro MEDIDA ({DF['n']} descidas × ocorrências)", "n": DF["n"],
                           "m": round(DF["tronco_m"] + DF["ramal_m"], 2), "diam": "25 + 20",
                           "fonte": "isométrico: cadeia vertical com o tronco ø25 (forro → registro → piso), só trecho reto"})
    for ex in alt.get("extras", []):
        if ex.get("descida") and a.iso and DF and DF["n"]: continue   # estimativa substituída pela medida                       # descidas que não são peça (forro → distribuidor, hidrômetro → forro…)
        if ex.get("n_por") == "unidades":
            if not a.unidades: sys.exit("extra por unidade: passe --unidades N ou --building building.yaml (aptos_por_andar)")
            n = a.unidades
        else: n = ex.get("n") if isinstance(ex.get("n"), (int, float)) else pecas.get(ex.get("n_por"), 0)
        tot[f"{ex['material']} ø{ex['diametro']}"] += n * ex["subida_m"]
        linhas.append({"peca": ex["nome"], "n": n, "subida_m": ex["subida_m"], "m": round(n * ex["subida_m"], 2),
                       "diam": ex["diametro"], "mat": ex["material"], "fonte": ex.get("fonte")})
    out = {"pecas_contadas": dict(pecas), "fonte_contagem": fonte_cont,
           "linhas": linhas, "por_diametro": {k: round(v, 2) for k, v in sorted(tot.items())}}
    json.dump(out, open(a.saida, "w"), ensure_ascii=False, indent=1)
    for l in linhas: print("  ", l)
    print("   TOTAL", out["por_diametro"])


# ------------------------------------------------------------------------------------------------ placar
def cmd_placar(a):
    L = json.load(open(a.lista))
    pr = [p for p in L["pranchas"] if p["prancha"] == a.prancha]
    if not pr: sys.exit(f"prancha {a.prancha} não está na lista")
    lista = collections.defaultdict(float)
    fora = collections.defaultdict(float)
    for t in pr[0]["tubos"]:
        if a.sistema_lista and t["sistema"] != a.sistema_lista:
            if "bainha" not in (t["item"] or "").lower():
                fora[f"{t['sistema']} › {t['material']} ø{t['diametro_mm']:g}"] += t["m"]
            continue
        if t["item"] == "Tubo bainha": continue                     # bainha = mesmo comprimento do monocamada (H6)
        mat = "PEX" if t["material"] == "PEX" else "PVC"
        lista[f"{mat} ø{int(t['diametro_mm'])}"] += t["m"]
    TS = json.load(open(a.tubos))["sistemas"][a.sistema]
    hor = collections.defaultdict(float)
    iso_shaft = json.load(open(a.shaft_iso)) if a.shaft_iso else None
    if iso_shaft:
        # shaft pelo DETALHE (vertical + horizontal do conjunto do hidrômetro); a planta fica só FORA do shaft
        for t in TS["trechos"]:
            if t.get("shaft"): continue
            hor[(f"{t['mat']} ø{t['diam']}" if t["mat"] else f"ø{t['diam']}") if t["diam"] else "sem diâmetro"] += t["m"]
        for k, v in iso_shaft.get("shaft_horizontal", {}).items(): hor[k] += v
    else:
        for k, v in TS["por_diametro"].items():
            hor[k.replace("? ", "")] += v["total"]
    ver = collections.defaultdict(float)
    if a.vertical:
        for k, v in json.load(open(a.vertical))["por_diametro"].items(): ver[k] += v
    if iso_shaft and os.path.abspath(a.vertical or "") != os.path.abspath(a.shaft_iso):
        # vertical pela tabela: a descida coluna → hidrômetros (ø50) não é peça — vem medida do detalhe do shaft
        for k, v in iso_shaft.get("shaft_descida_coluna_hidrometros", {}).items(): ver[k] += v
    chaves = sorted(set(lista) | set(hor) | set(ver), key=lambda k: (k.startswith("sem"), k))
    linhas = []
    print(f"{'material ø':14s} {'horiz.':>8s} {'vert.':>8s} {'total':>8s} {'lista':>8s} {'%':>6s}")
    for k in chaves:
        t = hor[k] + ver[k]
        pc = 100 * t / lista[k] if lista[k] else None
        linhas.append({"chave": k, "horizontal": round(hor[k], 2), "vertical": round(ver[k], 2), "total": round(t, 2),
                       "lista": round(lista[k], 2), "pct": round(pc, 1) if pc else None})
        print(f"{k:14s} {hor[k]:8.2f} {ver[k]:8.2f} {t:8.2f} {lista[k]:8.2f} {('%5.1f' % pc) if pc else '   — '}")
    th = sum(hor.values()); tv = sum(ver.values()); tl = sum(lista.values())
    print(f"{'TOTAL':14s} {th:8.2f} {tv:8.2f} {th + tv:8.2f} {tl:8.2f} {100 * (th + tv) / tl:5.1f}")
    print("(lista = tubulação real: Tubo bainha fora, conta em dobro com o monocamada)")
    if iso_shaft:
        cm = iso_shaft.get("coluna_no_pavimento_m", {}).get("total")
        if cm: print(f"coluna AF dentro do pavimento (hid-prumada, NÃO somada; conferência): {cm:.2f} m")
    for k, v in sorted(fora.items()): print(f"FORA DO PLACAR (outro sistema da lista): {k} = {v:.2f} m")
    if a.saida:
        json.dump({"prancha": a.prancha, "sistema_lista": a.sistema_lista, "linhas": linhas,
                   "total": {"horizontal": round(th, 2), "vertical": round(tv, 2), "lista": round(tl, 2)},
                   "fora_do_placar_m": {k: round(v, 2) for k, v in sorted(fora.items())},
                   "nota": "lista = tubulação real (bainha excluída: conta em dobro com o monocamada)"},
                  open(a.saida, "w"), ensure_ascii=False, indent=1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("planta"); p.add_argument("pdf"); p.add_argument("--saida", required=True)
    p.add_argument("--projetista"); p.add_argument("--sistemas"); p.add_argument("--escala", type=float)
    p.add_argument("--excluir", type=lambda s: [float(x) for x in s.split(",")], action="append")
    p.add_argument("--snap-pt", type=float, default=5.5); p.add_argument("--rotulo-max-pt", type=float, default=14.0)
    p.add_argument("--zona-material-pt", type=float, default=45.0)
    p.add_argument("--zona-shaft-pt", type=float, default=60.0)
    p.add_argument("--sem-conexoes", action="store_true", help="não usar os centros das conexões (camada de conexões) como nós")
    p.add_argument("--peca-pt", type=float, default=6.0, help="nó a ≤ isto do símbolo da peça encerra o tronco")
    p.add_argument("--ponta-max-m", type=float, default=1.0, help="trecho final do tronco até a peça (≤ isto) vira ramal")
    p.add_argument("--sem-topologia", action="store_true", help="não usar a regra tronco/ramal para trechos sem rótulo")
    p.add_argument("--png")
    p = sub.add_parser("isometrico"); p.add_argument("pdf"); p.add_argument("--saida", required=True)
    p.add_argument("--projetista"); p.add_argument("--sistema", default="AF"); p.add_argument("--escala", type=float)
    p.add_argument("--od-max-pt", type=float, default=16.0); p.add_argument("--liga-pt", type=float, default=12.0)
    p.add_argument("--emenda-pt", type=float, default=6.0)
    p.add_argument("--fator-od", type=float, default=1.15, help="diâmetro desenhado ÷ DN (AltoQi ≈ 1,15)")
    p.add_argument("--planta", help="planta do mesmo pavimento: conta as ocorrências de cada detalhe (ambiente-tipo)")
    p.add_argument("--descida-m", type=float, default=1.8, help="vertical ≥ isto junto do TLR/MLR = derivam da descida do forro")
    p.add_argument("--ch-descida-m", type=float, default=1.6, help="cadeia do CH < isto = CH sai da descida (H14)")
    p.add_argument("--dns", type=lambda s: [int(x) for x in s.split(",")])
    p = sub.add_parser("vertical"); p.add_argument("pdf")
    p.add_argument("--unidades", type=int); p.add_argument("--building")
    p.add_argument("--iso", help="isométrico (I.json com --planta): aplica a exceção TLR/MLR na descida do forro")
    p.add_argument("--pecas", help='contagem por unidade quando a planta não rotula as peças: "BS=2,CH=2,LV=2"')
    p.add_argument("--alturas", default=os.path.join(SQUAD, "data", "hidraulica-alturas-pecas.yaml"))
    p.add_argument("--saida", required=True); p.add_argument("--projetista"); p.add_argument("--sistema", default="AF")
    p = sub.add_parser("placar"); p.add_argument("--tubos", required=True); p.add_argument("--vertical")
    p.add_argument("--lista", required=True); p.add_argument("--prancha", required=True)
    p.add_argument("--sistema", default="AF"); p.add_argument("--sistema-lista", default="Água fria"); p.add_argument("--saida")
    p.add_argument("--shaft-iso", help="isométrico (I.json): shaft medido no detalhe, trechos de shaft da planta saem")
    a = ap.parse_args()
    {"planta": cmd_planta, "isometrico": cmd_isometrico, "vertical": cmd_vertical, "placar": cmd_placar}[a.cmd](a)


if __name__ == "__main__":
    main()
