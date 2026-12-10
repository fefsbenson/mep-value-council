"""Marca no PDF o que o motor entendeu: área do viário (contorno laranja), trechos VIÁRIO (vermelho tracejado) e
LIGAÇÃO até a 1ª caixa (azul tracejado). Anotações editáveis (o senhor pode apagar/acrescentar no leitor de PDF).
Uso: marcar.py saida/NOME [--dados RAIZ]   →  saida/NOME_MARCADO.pdf e render/NOME_MARCADO.png"""
import sys, json, numpy as np, cv2, pymupdf
from mascara import RES
from dados import entra_na_raiz
base = entra_na_raiz()[0]   # saida/NOME, relativo à raiz dos dados (--dados ou MEP_VIARIO_DADOS)
J = json.load(open(base + ".json")); mask = np.load(base + "_mascara.npy")
doc = pymupdf.open(J["pdf"]); p = doc[0]
k = J["escala"] * 0.0254 / 72
D = p.derotation_matrix
def pt(x, y): return pymupdf.Point(x / k, y / k) * D
# área do viário. Lição de 14/10 (rodada 2): polígono de anotação no PDF não tem furo. Com o roxo do operador a área
# virou anel e o contorno externo pintava o miolo inteiro (Obra P2 IME: 27.130 m² pintados × 16.252 m² reais). O fundo
# sai em blocos sem furo (divididos até não haver furo) e os contornos, inclusive os dos furos, saem como linha.
def blocos(y0, x0, y1, x1):
    sub = mask[y0:y1, x0:x1]
    if not sub.any(): return
    cont, h = cv2.findContours(sub, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    if (h[0][:, 3] < 0).all() or (y1 - y0) <= 8 or (x1 - x0) <= 8:
        for c in cont:
            c = cv2.approxPolyDP(c, 1, True)
            if len(c) < 3: continue
            a = p.add_polygon_annot([pt((q[0][0] + x0) * RES, (q[0][1] + y0) * RES) for q in c])
            a.set_colors(fill=(1, 0.85, 0.4)); a.set_opacity(0.25); a.set_border(width=0)
            a.set_info(title="JARVIS", content="Área do viário (fundo)"); a.update()
        return
    if y1 - y0 >= x1 - x0:
        ym = (y0 + y1) // 2; blocos(y0, x0, ym, x1); blocos(ym, x0, y1, x1)
    else:
        xm = (x0 + x1) // 2; blocos(y0, x0, y1, xm); blocos(y0, xm, y1, x1)
blocos(0, 0, mask.shape[0], mask.shape[1])
cont, _ = cv2.findContours(mask, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
for c in cont:
    c = cv2.approxPolyDP(c, 2, True)
    if len(c) < 3: continue
    pts = [pt(q[0][0] * RES, q[0][1] * RES) for q in c]
    a = p.add_polyline_annot(pts + [pts[0]]); a.set_colors(stroke=(1, 0.55, 0)); a.set_border(width=1.5)
    a.set_info(title="JARVIS", content="Área do viário (vias e estacionamento) — conferir"); a.update()
# áreas que o operador desenhou (roxo): redesenhadas, para não sumirem quando o PDF marcado é refeito
import glob
for arq in sorted(glob.glob("areas_operador/" + base.split("/")[-1] + ".json")):
    for pg in json.load(open(arq))["poligonos"]:
        a = p.add_polygon_annot([pt(x, y) for x, y in pg["pontos"]]); a.set_colors(stroke=(0.5, 0, 0.5), fill=(0.5, 0, 0.5))
        a.set_opacity(0.3); a.set_border(width=1.5)
        a.set_info(title="Operador", content="Viário marcado pelo operador em 14/10 (entra inteiro)"); a.update()
cores = {"viario": (0.9, 0, 0), "ligacao": (0, 0.3, 1)}
from shapely.geometry import LineString, MultiLineString
from shapely.ops import linemerge, unary_union
n = {"viario": 0, "ligacao": 0}; metros = {"viario": 0.0, "ligacao": 0.0}
por = {}
for t in J["trechos"]:
    if t["classe"] in cores:
        por.setdefault((t["classe"], t["sistema"]), []).extend(LineString([(g[0], g[1]), (g[2], g[3])]) for g in t["geom"])
for (c, sis), ls in por.items():
    u = unary_union(ls)
    g = linemerge(u) if u.geom_type == "MultiLineString" else u
    for L in ([g] if g.geom_type == "LineString" else list(g.geoms)):
        if L.length < 0.3: continue
        L = L.simplify(0.05)
        a = p.add_polyline_annot([pt(x, y) for x, y in L.coords])
        a.set_colors(stroke=cores[c]); a.set_border(width=4, dashes=[3, 3])
        a.set_info(title="JARVIS", content=f"{c.upper()} · {sis} · {L.length:.1f} m"); a.update()
        n[c] += 1; metros[c] += L.length
out = base + "_MARCADO.pdf"; doc.save(out, garbage=3, deflate=True)
z = 3000 / p.rect.width
doc2 = pymupdf.open(out); doc2[0].get_pixmap(matrix=pymupdf.Matrix(z, z), annots=True).save("render/" + base.split("/")[-1] + "_MARCADO.png")
print(out, n, {k: round(v) for k, v in metros.items()})
