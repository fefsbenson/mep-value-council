"""Viário da implantação: área da rua montada pelas camadas de arquitetura (fechamento morfológico) e
redes classificadas como viário / fora. Coordenadas da página GIRADA (como no render), metros pela escala.

Uso como lib: from viario import Prancha
"""
import math, json
import pymupdf
from shapely.geometry import LineString, Polygon, MultiLineString
from shapely.ops import unary_union, linemerge

class Prancha:
    def __init__(self, pdf, escala=250):
        self.doc = pymupdf.open(pdf); self.p = self.doc[0]
        self.M = self.p.rotation_matrix
        self.k = escala * 0.0254 / 72          # pt → m
        self.dr = self.p.get_drawings()

    def segs(self, camadas=None, cor=None, tol=0.12, larg_min=None, filtro=None):
        """Segmentos (em m) das camadas pedidas; cor = (r,g,b) com tolerância; curvas viram corda."""
        out = []
        for d in self.dr:
            ly = d.get("layer") or ""
            if camadas and ly not in camadas: continue
            c = d.get("color")
            if cor is not None:
                if not c or any(abs(a - b) > tol for a, b in zip(c, cor)): continue
            if larg_min is not None and (d.get("width") or 0) < larg_min: continue
            if filtro and not filtro(d): continue
            for it in d["items"]:
                if it[0] == "l": a, b = it[1], it[2]
                elif it[0] == "c": a, b = it[1], it[4]
                else: continue
                a = a * self.M; b = b * self.M
                if a == b: continue
                out.append(((a.x * self.k, a.y * self.k), (b.x * self.k, b.y * self.k)))
        return out

    def textos(self):
        """Textos com caixa (em m, página girada)."""
        out = []
        for b in self.p.get_text("dict")["blocks"]:
            for ln in b.get("lines", []):
                t = " ".join(s["text"] for s in ln["spans"]).strip()
                if t:
                    r = pymupdf.Rect(ln["bbox"]) * self.M
                    out.append((t, (r.x0 * self.k, r.y0 * self.k, r.x1 * self.k, r.y1 * self.k), ln.get("dir")))
        return out

def area_viario(segs, fecho=4.0, area_min=150.0):
    """Fecha as linhas de rua/guia/vaga: buffer(+fecho) e buffer(-fecho) preenche o corredor entre guias."""
    g = unary_union([LineString(s).buffer(fecho, cap_style=2) for s in segs])
    g = g.buffer(-fecho * 0.9)
    if g.geom_type == "Polygon": g = [g]
    else: g = list(g.geoms)
    return unary_union([x for x in g if x.area >= area_min])

def comprimento_dentro(segs, area):
    tot = dentro = 0.0
    for s in segs:
        ls = LineString(s); tot += ls.length; dentro += ls.intersection(area).length
    return tot, dentro

def eixo_quad(pts):
    """Quadrilátero preenchido (polilinha com largura) → (segmento do eixo, largura)."""
    import itertools
    lados = [(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts))]
    lados.sort(key=lambda s: -math.dist(*s))
    (a1, b1), (a2, b2) = lados[0], lados[1]
    # casa as pontas do 2º lado longo com as do 1º (mais perto)
    if math.dist(a1, a2) + math.dist(b1, b2) > math.dist(a1, b2) + math.dist(b1, a2): a2, b2 = b2, a2
    m1 = ((a1[0] + a2[0]) / 2, (a1[1] + a2[1]) / 2); m2 = ((b1[0] + b2[0]) / 2, (b1[1] + b2[1]) / 2)
    w = min(math.dist(*lados[-1]), math.dist(*lados[-2]))
    return (m1, m2), w

def redes(P, camada, cor, tol=0.12, larg_max_m=0.6):
    """Eixo da rede de uma camada/cor: linhas com traço na cor + faixas preenchidas na cor (lado longo)."""
    out = []
    for d in P.dr:
        if (d.get("layer") or "") != camada: continue
        c, f = d.get("color"), d.get("fill")
        ok_c = c is not None and all(abs(a - b) <= tol for a, b in zip(c, cor))
        ok_f = f is not None and c is None and all(abs(a - b) <= tol for a, b in zip(f, cor))
        if ok_c:
            for it in d["items"]:
                if it[0] in "lc":
                    a = it[1] * P.M; b = (it[2] if it[0] == "l" else it[4]) * P.M
                    if a != b: out.append(((a.x * P.k, a.y * P.k), (b.x * P.k, b.y * P.k)))
        elif ok_f and len(d["items"]) in (3, 4) and all(i[0] == "l" for i in d["items"]):
            pts = [((i[1] * P.M).x * P.k, (i[1] * P.M).y * P.k) for i in d["items"]]
            if len(pts) == 4:
                s, w = eixo_quad(pts)
                if w <= larg_max_m and math.dist(*s) > 0: out.append(s)
    return out
