"""Assinatura de símbolo da planta (dor 5) — usada por `levantamento-simbolos.py` e `levantamento-sem-legenda.py`.

Símbolo SEM legenda (ou desenhado diferente: bloco explodido, esticado) = traços coloridos INTEIROS dentro da caixa do nó
do grafo (+1 pt) + o código em texto SHX encostado nele (ex.: "EX" ao lado da caixa 4x4 = exaustor). A assinatura
guarda os traços com coordenadas relativas ao centro (pt de papel), para virar modelo `X01` no `legenda-<projetista>.yaml`
depois que o agente rotular o mosaico UMA vez. Comparação: mesma cor, proporção e tamanho próximos, imagem normalizada
nas 8 orientações (f1, mesma régua do C4) e, quando há código, imagem do código (posição livre).
"""
import math
import numpy as np, cv2, pymupdf

PXL = 5.0                                     # px por pt da LEGENDA (a planta é reamostrada pela escala k)
KD = np.ones((3, 3), np.uint8)


def classe(c):
    if not c: return 0
    r, g, b = c[:3]
    if max(r, g, b) - min(r, g, b) < 0.05: return 0
    if b > 0.8 and r < 0.3 and g < 0.3: return 1
    if r > 0.6 and g < 0.4 and b < 0.4: return 2
    if g > 0.6 and r < 0.4 and b < 0.4: return 3
    return 4


def polis(g):
    out, cur = [], []
    for it in g["items"]:
        if it[0] == "l": seg = [(it[1].x, it[1].y), (it[2].x, it[2].y)]
        elif it[0] == "c":
            p0, p1, p2, p3 = it[1:5]
            seg = [((1-t)**3*p0.x+3*(1-t)**2*t*p1.x+3*(1-t)*t*t*p2.x+t**3*p3.x,
                    (1-t)**3*p0.y+3*(1-t)**2*t*p1.y+3*(1-t)*t*t*p2.y+t**3*p3.y) for t in np.linspace(0, 1, 9)]
        elif it[0] == "re":
            r = it[1]; seg = [(r.x0, r.y0), (r.x1, r.y0), (r.x1, r.y1), (r.x0, r.y1), (r.x0, r.y0)]
        elif it[0] == "qu":
            q = it[1]; seg = [(q.ul.x, q.ul.y), (q.ur.x, q.ur.y), (q.lr.x, q.lr.y), (q.ll.x, q.ll.y), (q.ul.x, q.ul.y)]
        else: continue
        if cur and math.dist(cur[-1], seg[0]) < 0.05: cur.extend(seg[1:])
        else:
            if cur: out.append(cur)
            cur = list(seg)
    if cur: out.append(cur)
    return out


def raster(desenhos, centro, meia, esc, cor=None):
    """Máscara quadrada 2·meia (pt da legenda) em volta de `centro`; esc = pt do desenho por pt da legenda
    (número, ou (ex, ey) para o bloco esticado)."""
    ex, ey = esc if isinstance(esc, tuple) else (esc, esc)
    n = int(2 * meia * PXL) + 1; m = np.zeros((n, n), np.uint8)
    for g in desenhos:
        if cor and (classe(g.get("fill")) or classe(g.get("color"))) != cor: continue
        for pts in polis(g):
            arr = np.array([[((x - centro[0]) / ex + meia) * PXL, ((y - centro[1]) / ey + meia) * PXL] for x, y in pts], np.int32)
            if classe(g.get("fill")) and len(arr) >= 3: cv2.fillPoly(m, [arr], 255)
            cv2.polylines(m, [arr], False, 255, max(1, int(round((g.get("width") or 0) / math.sqrt(ex * ey) * PXL))))
    return m > 0


def f1(t, w):
    """Escore = média harmônica de: modelo presente na planta (tolerância curta — falta de traço pesa) e
    planta explicada pelo modelo (tolerância maior — reamostragem)."""
    if t.sum() == 0: return 0.0
    td = cv2.dilate(t.astype(np.uint8), KD, iterations=2) > 0; wd = cv2.dilate(w.astype(np.uint8), KD, iterations=1) > 0
    rec = (t & wd).sum() / t.sum(); pre = (w & td).sum() / max(w.sum(), 1)
    return 2 * rec * pre / (rec + pre + 1e-9)


def variantes(m): return [np.rot90(np.fliplr(m) if f else m, k) for f in (False, True) for k in range(4)]


# ------------------------------------------------------------------ serialização (JSON/YAML) ⇄ desenho do pymupdf
def serial(g, c):
    its = []
    for it in g["items"]:
        if it[0] == "l": pts = [it[1], it[2]]
        elif it[0] == "c": pts = list(it[1:5])
        elif it[0] == "re": pts = [it[1].tl, it[1].br]
        elif it[0] == "qu": pts = [it[1].ul, it[1].ur, it[1].ll, it[1].lr]
        else: continue
        its.append([it[0]] + [round(v, 2) for p in pts for v in (p.x - c[0], p.y - c[1])])
    cor = lambda x: [round(v, 3) for v in x] if x else None
    return {"color": cor(g.get("color")), "fill": cor(g.get("fill")), "width": round(g.get("width") or 0, 2), "items": its}


def desserial(s):
    its, xs, ys = [], [], []
    for it in s["items"]:
        v = it[1:]; P = [pymupdf.Point(v[i], v[i + 1]) for i in range(0, len(v), 2)]
        if it[0] == "l": its.append(("l", P[0], P[1]))
        elif it[0] == "c": its.append(("c", *P))
        elif it[0] == "re": its.append(("re", pymupdf.Rect(P[0], P[1])))
        elif it[0] == "qu": its.append(("qu", pymupdf.Quad(*P)))
        xs += [p.x for p in P]; ys += [p.y for p in P]
    r = pymupdf.Rect(min(xs), min(ys), max(xs), max(ys)) if xs else pymupdf.Rect()
    return {"items": its, "color": s.get("color"), "fill": s.get("fill"), "width": s.get("width"), "rect": r}


# ------------------------------------------------------------------ assinatura do nó
def uniao(*rs):
    """União que não descarta retângulo degenerado (traço horizontal/vertical) — o `|` do pymupdf descarta."""
    return pymupdf.Rect(min(r.x0 for r in rs), min(r.y0 for r in rs), max(r.x1 for r in rs), max(r.y1 for r in rs))


def dentro(r, R): return r.x0 >= R.x0 and r.x1 <= R.x1 and r.y0 >= R.y0 and r.y1 <= R.y1


def preto(g): c = g.get("color"); return bool(c) and max(c[:3]) < 0.25 and not g.get("fill")


def assinatura(bbox, coloridos, todos_desenhos):
    """Traços coloridos inteiros na caixa do nó + código SHX encostado. None se a caixa não tem símbolo."""
    R = pymupdf.Rect(bbox[0] - 1, bbox[1] - 1, bbox[2] + 1, bbox[3] + 1)
    ds = [g for g in coloridos if dentro(g["rect"], R)]
    if not ds or (len(ds) == 1 and len(ds[0]["items"]) <= 2 and all(it[0] == "l" for it in ds[0]["items"])):
        return None                                  # nada, ou só um trecho de eletroduto: não é símbolo
    S = uniao(*(g["rect"] for g in ds))
    tam = max(S.width, S.height)
    if tam < 1: return None
    c = ((S.x0 + S.x1) / 2, (S.y0 + S.y1) / 2)
    # código ao lado (EX, CH, F.EL…): traços pretos curtos a ≤ 0,8·tam do símbolo, crescendo letra a letra (≤ 1,5 pt)
    perto = lambda r, A, d: r.x0 <= A.x1 + d and r.x1 >= A.x0 - d and r.y0 <= A.y1 + d and r.y1 >= A.y0 - d
    letras = [g for g in todos_desenhos if preto(g) and all(it[0] == "l" for it in g["items"])
              and max(g["rect"].width, g["rect"].height) <= max(0.75 * tam, 3) and not perto(g["rect"], S, 0)]
    txt = [g for g in letras if perto(g["rect"], S, 0.8 * tam)]
    if txt:
        T = uniao(*(g["rect"] for g in txt))
        mudou = True
        while mudou:
            mudou = False
            for g in letras:
                if g not in txt and perto(g["rect"], T, 1.5) and uniao(T, g["rect"]).width <= 3 * tam \
                        and uniao(T, g["rect"]).height <= 3 * tam:
                    txt.append(g); T = uniao(T, g["rect"]); mudou = True
    cores = sorted({classe(g.get("fill")) or classe(g.get("color")) for g in ds})
    return {"tam": round(tam, 2), "asp": round(min(S.width, S.height) / tam, 3), "cores": cores,
            "rect": [round(v, 1) for v in S], "desenhos": [serial(g, c) for g in ds], "texto": [serial(g, c) for g in txt]}


def _mask(sig, chave, esc, meia, centro=(0.0, 0.0)):
    return raster([desserial(s) for s in sig[chave]], centro, meia, esc)


def _centro_texto(sig):
    T = uniao(*(desserial(s)["rect"] for s in sig["texto"]))
    return ((T.x0 + T.x1) / 2, (T.y0 + T.y1) / 2), T


def compara(a, b):
    """Escore 0–1 entre duas assinaturas (b reamostrada para o tamanho de a)."""
    if a["cores"] != b["cores"] or abs(a["asp"] - b["asp"]) > 0.15: return 0.0
    k = b["tam"] / a["tam"]
    if not 0.6 <= k <= 1.67: return 0.0
    if bool(a["texto"]) != bool(b["texto"]): return 0.0
    meia = 0.6 * a["tam"] + 1
    ta = _mask(a, "desenhos", 1.0, meia)
    esc = max(f1(ta, v) for v in variantes(_mask(b, "desenhos", k, meia)))
    if a["texto"]:
        (ca, Ta), (cb, Tb) = _centro_texto(a), _centro_texto(b)
        mt = 0.6 * max(Ta.width, Ta.height) + 1
        tt = _mask(a, "texto", 1.0, mt, ca)
        esc = min(esc, max(f1(tt, v) for v in variantes(_mask(b, "texto", k, mt, cb))[:4]))   # texto: só rotação
    return float(esc)


def desenho_da_assinatura(sig, px=12):
    """Imagem RGB (numpy) da assinatura: símbolo na cor dele, código em preto — tile do mosaico 'sem legenda'."""
    S = pymupdf.Rect(sig["rect"]); c = ((S.x0 + S.x1) / 2, (S.y0 + S.y1) / 2)
    pts = [p for s in sig["desenhos"] + sig["texto"] for p in (desserial(s)["rect"].tl, desserial(s)["rect"].br)]
    x0 = min(p.x for p in pts) - 1.5; y0 = min(p.y for p in pts) - 1.5; x1 = max(p.x for p in pts) + 1.5; y1 = max(p.y for p in pts) + 1.5
    esc = px * min(1.0, 160 / (px * max(x1 - x0, y1 - y0)))
    W, H = int((x1 - x0) * esc) + 1, int((y1 - y0) * esc) + 1
    im = np.full((H, W, 3), 255, np.uint8)
    for s in sig["desenhos"] + sig["texto"]:
        g = desserial(s); cor = g.get("fill") or g.get("color") or (0, 0, 0)
        bgr = tuple(int(255 * v) for v in reversed(cor[:3]))
        for P in polis(g):
            arr = np.array([[(x - x0) * esc, (y - y0) * esc] for x, y in P], np.int32)
            if g.get("fill") and len(arr) >= 3: cv2.fillPoly(im, [arr], bgr)
            cv2.polylines(im, [arr], False, bgr, max(1, int(round((g.get("width") or 0.3) * esc))))
    return im[:, :, ::-1]


def contorno_retangular(desenhos, r0, tol=0.4):
    """O bloco tem contorno retangular em r0: um re/qu em r0 ou linhas cobrindo ≥ 90 % das 4 bordas (bloco explodido)."""
    cob = [0.0] * 4                                  # topo, base, esquerda, direita
    for g in desenhos:
        for it in g["items"]:
            if it[0] in ("re", "qu"):
                rr = it[1] if it[0] == "re" else it[1].rect
                if all(abs(u - v) <= tol for u, v in zip(rr, r0)): return True
            elif it[0] == "l":
                p, q = it[1], it[2]
                if abs(p.y - q.y) <= tol:
                    for e, y in ((0, r0.y0), (1, r0.y1)):
                        if abs(p.y - y) <= tol: cob[e] += abs(p.x - q.x)
                elif abs(p.x - q.x) <= tol:
                    for e, x in ((2, r0.x0), (3, r0.x1)):
                        if abs(p.x - x) <= tol: cob[e] += abs(p.y - q.y)
    return min(cob[0], cob[1]) >= 0.9 * r0.width and min(cob[2], cob[3]) >= 0.9 * r0.height
