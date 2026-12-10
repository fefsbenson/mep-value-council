"""Recorte lado a lado: ANTIGA | NOVA | DIFERENÇA (verde=entrou, vermelho=saiu).
Uso: python3 revisao-pair.py OLD.pdf NEW.pdf x0 y0 x1 y1 dpi out.png   (coordenadas em pontos PDF, origem no topo)"""
import sys, subprocess, tempfile, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
old, new, x0, y0, x1, y1, dpi, out = sys.argv[1], sys.argv[2], *map(float, sys.argv[3:7]), int(sys.argv[7]), sys.argv[8]
def crop(pdf):
    k = dpi / 72.0
    with tempfile.TemporaryDirectory() as td:
        subprocess.run(["pdftoppm", "-r", str(dpi), "-gray", "-singlefile", "-png", "-x", str(int(x0 * k)), "-y", str(int(y0 * k)),
                        "-W", str(int((x1 - x0) * k)), "-H", str(int((y1 - y0) * k)), pdf, f"{td}/c"], check=True)
        return np.array(Image.open(f"{td}/c.png").convert("L"))
a, b = crop(old), crop(new)
ia, ib = a < 200, b < 200
add = ib & ~ndimage.binary_dilation(ia, iterations=2); rem = ia & ~ndimage.binary_dilation(ib, iterations=2)
d = np.stack([b] * 3, -1).astype(np.uint8); d = (255 - (255 - d) * 0.35).astype(np.uint8)
d[rem] = (220, 38, 38); d[add] = (22, 163, 74)
A, B, C = Image.fromarray(a).convert("RGB"), Image.fromarray(b).convert("RGB"), Image.fromarray(d)
W, Hh = A.size; sheet = Image.new("RGB", (W * 3 + 20, Hh + 24), "white"); dr = ImageDraw.Draw(sheet)
for i, (im, t) in enumerate([(A, "ANTIGA"), (B, "NOVA"), (C, "DIF: verde=entrou vermelho=saiu")]):
    sheet.paste(im, (i * (W + 10), 24)); dr.text((i * (W + 10) + 4, 4), t, fill=(0, 0, 0))
sheet.save(out); print(out, sheet.size)
