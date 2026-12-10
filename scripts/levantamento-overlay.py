"""C9 — Imagem de auditoria: desenha corridas/arestas do levantamento sobre a planta (fundo esmaecido).

Uso: python levantamento-overlay.py PRANCHA.pdf VETOR_OU_GRAFO.json VISTA SAIDA.png [dpi] [rotulos=1]
- Aceita a saída do levantamento-vetor (corridas) ou do levantamento-grafo (arestas + nós).
"""
import json, sys, colorsys
import pymupdf
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

pdf, js, vista, out = sys.argv[1:5]
dpi = int(sys.argv[5]) if len(sys.argv) > 5 else 150
rot = (sys.argv[6] if len(sys.argv) > 6 else "1") == "1"
data = json.load(open(js))[vista]
clip = data.get("clip") or None
page = pymupdf.open(pdf)[0]
if clip is None:
    xs = [p[0] for c in data.get("corridas", data.get("arestas", [])) for p in c["pts_pt"]]
    ys = [p[1] for c in data.get("corridas", data.get("arestas", [])) for p in c["pts_pt"]]
    clip = [min(xs) - 30, min(ys) - 30, max(xs) + 30, max(ys) + 30]
R = pymupdf.Rect(*clip)                      # coordenadas dos desenhos (página sem rotação)
RM = page.rotation_matrix                     # página girada (ex.: 270°): o recorte da imagem é na página exibida
RR = R * RM; RR.normalize()
pix = page.get_pixmap(dpi=dpi, clip=RR)
img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
img = ImageEnhance.Contrast(ImageEnhance.Brightness(img).enhance(1.6)).enhance(0.35).convert("RGB")
d = ImageDraw.Draw(img)
k = dpi / 72
def P(p):
    q = pymupdf.Point(p[0], p[1]) * RM
    return ((q.x - RR.x0) * k, (q.y - RR.y0) * k)
try:
    fnt = ImageFont.truetype("DejaVuSans-Bold.ttf", max(10, int(k * 5)))
except OSError:
    fnt = ImageFont.load_default()
itens = data.get("arestas") or data.get("corridas")
for i, c in enumerate(itens):
    h = (i * 0.61803) % 1
    cor = tuple(int(255 * v) for v in colorsys.hsv_to_rgb(h, 0.95, 0.85))
    pts = [P(p) for p in c["pts_pt"]]
    w = max(2, int(k * 1.4))
    if c.get("linha") == "tracejada":
        for a in range(0, len(pts) - 1, 2): d.line(pts[a:a + 2], fill=cor, width=w)
        d.line(pts, fill=cor + (90,), width=1)
    else:
        d.line(pts, fill=cor, width=w)
    if rot:
        m = pts[len(pts) // 2]
        d.text((m[0] + 3, m[1] - 3), f"{c['id']} {c['comprimento_m']:.2f}", fill=cor, font=fnt)
for n in data.get("nos", []):
    x, y = P(n["xy_pt"]); r = max(4, int(k * 3))
    d.ellipse([x - r, y - r, x + r, y + r], outline=(0, 0, 0), width=2)
    if rot: d.text((x + r + 1, y + 1), f"{n['id']} {n.get('rotulo') or ''}", fill=(0, 0, 0), font=fnt)
img.save(out)
print(out, img.size)
