"""C1 — Extrator vetorial padrão: PDF → trechos de eletroduto em metros.

Lê os desenhos de uma região da prancha (PyMuPDF get_drawings), separa por estilo (cor + espessura) e devolve
"corridas" (polilinhas contínuas) com o tipo de linha: CHEIA ou TRACEJADA. O tracejado vem explodido em traços
soltos no PDF; aqui os traços são encadeados por proximidade e direção.

Uso:
  python levantamento-vetor.py PRANCHA.pdf CONFIG.yaml SAIDA.json
CONFIG (um item por vista):
  pagina: 0
  vistas:
    - nome: planta
      clip: [150, 30, 800, 800]          # pt (PDF)
      excluir: [[x0, y0, x1, y1]]         # opcional: ampliações/detalhes em outra escala dentro do clip
      escala: 25                          # 1:25
      estilos:                            # cor RGB 0-1 e espessura em pt
        - {nome: eletrica, cor: [0, 0, 1], largura: 0.85}
        - {nome: sistemas, cor: [0, 1, 0], largura: 0.85}
Saída: {vista: {escala, m_por_pt, corridas: [{id, estilo, linha, pts_pt, comprimento_m}], conferencia_escala}}
"""
import collections, json, math, sys
import pymupdf, yaml

PT_M = 0.0254 / 72  # 1 pt no papel, em metros


def toca(r, clip):
    """Interseção inclusiva: linhas puramente horizontais/verticais têm retângulo degenerado (largura 0)."""
    return r.x0 <= clip.x1 and r.x1 >= clip.x0 and r.y0 <= clip.y1 and r.y1 >= clip.y0


def bez(p0, p1, p2, p3, n=10):
    out = []
    for i in range(n + 1):
        t = i / n; u = 1 - t
        out.append((u**3 * p0.x + 3 * u * u * t * p1.x + 3 * u * t * t * p2.x + t**3 * p3.x,
                    u**3 * p0.y + 3 * u * u * t * p1.y + 3 * u * t * t * p2.y + t**3 * p3.y))
    return out


def plen(pts):
    return sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))


def same(c, ref, tol=0.03):
    return c is not None and len(c) == 3 and all(abs(a - b) <= tol for a, b in zip(c, ref))


def paths_of(drawing):
    """Quebra um desenho em polilinhas contínuas (itens consecutivos que se tocam)."""
    out, cur = [], []
    for it in drawing["items"]:
        if it[0] == "l":
            seg = [(it[1].x, it[1].y), (it[2].x, it[2].y)]
        elif it[0] == "c":
            seg = bez(*it[1:5])
        else:
            continue
        if cur and math.dist(cur[-1], seg[0]) < 0.05:
            cur.extend(seg[1:])
        else:
            if cur: out.append(cur)
            cur = list(seg)
    if cur: out.append(cur)
    return out


def tangent(pts, end):
    """Direção unitária saindo pela extremidade (end=0 início, 1 fim)."""
    if end == 0: a, b = pts[min(2, len(pts) - 1)], pts[0]
    else: a, b = pts[max(-3, -len(pts))], pts[-1]
    d = math.dist(a, b) or 1e-9
    return ((b[0] - a[0]) / d, (b[1] - a[1]) / d)


def encadear_tracos(tracos, gap_max, ang_max=40):
    """Une traços de linha tracejada: extremidade com extremidade, gap curto e direção contínua."""
    ends = [(i, e, tr[0] if e == 0 else tr[-1], tangent(tr, e)) for i, tr in enumerate(tracos) for e in (0, 1)]
    cands = []
    for a in range(len(ends)):
        ia, ea, pa, ta = ends[a]
        for b in range(a + 1, len(ends)):
            ib, eb, pb, tb = ends[b]
            if ia == ib: continue
            g = math.dist(pa, pb)
            if g > gap_max or g < 1e-6 and False: continue
            v = ((pb[0] - pa[0]) / (g or 1e-9), (pb[1] - pa[1]) / (g or 1e-9))
            ca = ta[0] * v[0] + ta[1] * v[1] if g > 1e-6 else 1
            cb = -(tb[0] * v[0] + tb[1] * v[1]) if g > 1e-6 else 1
            cab = -(ta[0] * tb[0] + ta[1] * tb[1])
            lim = math.cos(math.radians(ang_max))
            if min(ca, cb, cab) < lim: continue
            cands.append((g + (2 - ca - cb) * gap_max, a, b))
    cands.sort()
    link = {}
    for _, a, b in cands:
        if a in link or b in link: continue
        link[a] = b; link[b] = a
    # percorre cadeias
    usados, cadeias = set(), []
    idx = {(i, e): k for k, (i, e, _, _) in enumerate(ends)}
    for i in range(len(tracos)):
        if i in usados: continue
        # anda até a ponta da cadeia
        cur, e = i, 0
        seen = {i}
        while True:
            k = idx[(cur, e)]
            if k not in link: break
            j, ej = ends[link[k]][0], ends[link[k]][1]
            if j in seen: break
            seen.add(j); cur, e = j, 1 - ej
        # agora cur/e é uma ponta; percorre no sentido oposto montando a cadeia
        start, e_out = cur, e
        pts, cur, ein = [], start, e_out
        visit = set()
        while True:
            visit.add(cur)
            tr = tracos[cur] if ein == 0 else tracos[cur][::-1]
            pts.extend(tr if not pts else tr)
            k = idx[(cur, 1 - ein)]
            if k not in link: break
            j, ej = ends[link[k]][0], ends[link[k]][1]
            if j in visit: break
            cur, ein = j, ej
        usados |= visit
        cadeias.append(pts)
    return cadeias


def extrair(page, vista):
    clip = pymupdf.Rect(*vista["clip"])
    m_pt = PT_M * vista["escala"]
    corridas = []
    camada_de = {}
    for est in vista["estilos"]:
        cheios, tracos = [], []
        excl = [pymupdf.Rect(*r) for r in vista.get("excluir", [])]   # ampliações/detalhes dentro do recorte
        for g in page.get_drawings():
            if not toca(g["rect"], clip): continue
            if any(e.contains(g["rect"]) or (toca(g["rect"], e) and e.contains(pymupdf.Point((g["rect"].x0 + g["rect"].x1) / 2,
                   (g["rect"].y0 + g["rect"].y1) / 2))) for e in excl): continue
            if not same(g.get("color"), est["cor"]) or abs((g.get("width") or 0) - est["largura"]) > 0.05: continue
            # camada do CAD (OCG do PDF): opcional; quando o estilo declara `camadas`, só elas contam
            if est.get("camadas") and g.get("layer") not in est["camadas"]: continue
            for pts in paths_of(g):
                L = plen(pts)
                fechado = math.dist(pts[0], pts[-1]) < 0.5 and L > 3
                if fechado or L < 2.5: continue          # círculos de símbolo e letras/tiques
                camada_de[id(pts)] = g.get("layer")
                if L <= vista.get("traco_max_pt", 9.5): tracos.append(pts)
                else: cheios.append(pts)
        if est.get("linha") in ("cheia", "tracejada"):
            # tipo de linha DECLARADO pela legenda/camada (ex.: ObraM: TET cheia em pedaços de 8 pt; PIS tracejada com
            # traço de 14 pt): encadeia TODOS os pedaços, sem classificar por comprimento
            todos = cheios + tracos
            mapa = {(round(t[0][0], 2), round(t[0][1], 2)): camada_de.get(id(t)) for t in todos}
            for pts in encadear_tracos(todos, est.get("gap_max_pt", vista.get("gap_max_pt", 5.0))):
                # a camada/legenda já certifica que é eletroduto: pedaço curto conta (min_pt opcional, padrão 0)
                if plen(pts) < est.get("min_pt", 0): continue
                cs = collections.Counter(c for c in (mapa.get((round(x, 2), round(y, 2))) for x, y in pts) if c)
                corridas.append({"estilo": est["nome"], "linha": est["linha"], "pts_pt": pts,
                                 "camada": cs.most_common(1)[0][0] if cs else None})
            continue
        for pts in cheios:
            corridas.append({"estilo": est["nome"], "linha": "cheia", "pts_pt": pts, "camada": camada_de.get(id(pts))})
        mapa_tracos = {(round(t[0][0], 2), round(t[0][1], 2)): camada_de.get(id(t)) for t in tracos}
        for pts in encadear_tracos(tracos, vista.get("gap_max_pt", 5.0)):
            if plen(pts) < vista.get("min_tracejada_pt", 12): continue   # traço isolado: símbolo, não eletroduto
            cs = collections.Counter(c for c in (mapa_tracos.get((round(x, 2), round(y, 2))) for x, y in pts) if c)
            corridas.append({"estilo": est["nome"], "linha": "tracejada", "pts_pt": pts,
                             "camada": cs.most_common(1)[0][0] if cs else None})
    for k, c in enumerate(corridas):
        c["id"] = f"R{k:03d}"
        c["comprimento_m"] = round(plen(c["pts_pt"]) * m_pt, 3)
        c["pts_pt"] = [(round(x, 2), round(y, 2)) for x, y in c["pts_pt"]]
    return {"escala": vista["escala"], "m_por_pt": m_pt, "corridas": corridas,
            "conferencia_escala": conferir_escala(page, clip, m_pt)}


def conferir_escala(page, clip, m_pt):
    """Raios dos arcos de porta (cinza, quarto de círculo) em metros: porta real tem 0,60–0,95 m."""
    raios = []
    for g in page.get_drawings():
        if not toca(g["rect"], clip) or not g.get("color"): continue
        if not (abs(g["color"][0] - g["color"][1]) < 0.02 and 0.3 < g["color"][0] < 0.9): continue
        cs = [it for it in g["items"] if it[0] == "c"]
        if len(cs) != 1 or len(g["items"]) != 1: continue
        p0, p3 = cs[0][1], cs[0][4]
        r = math.dist((p0.x, p0.y), (p3.x, p3.y)) / math.sqrt(2)
        if 15 < r < 200: raios.append(round(r * m_pt, 2))
    raios.sort()
    portas = [r for r in raios if 0.5 <= r <= 1.0]
    return {"raios_arco_m": raios[:40], "n_portas_plausiveis": len(portas), "n_arcos": len(raios),
            "ok": len(portas) >= max(2, len(raios) // 3)}


def main():
    pdf, cfg_path, out = sys.argv[1:4]
    cfg = yaml.safe_load(open(cfg_path))
    page = pymupdf.open(pdf)[cfg.get("pagina", 0)]
    res = {v["nome"]: extrair(page, v) for v in cfg["vistas"]}
    json.dump(res, open(out, "w"), ensure_ascii=False)
    for n, v in res.items():
        tot = {}
        for c in v["corridas"]:
            k = (c["estilo"], c["linha"]); tot[k] = tot.get(k, 0) + c["comprimento_m"]
        print(n, "| escala 1:%g" % v["escala"], "| conferência:", v["conferencia_escala"]["ok"],
              v["conferencia_escala"]["raios_arco_m"][:12])
        for k, t in sorted(tot.items()): print("  ", k, round(t, 2), "m")


if __name__ == "__main__":
    main()
