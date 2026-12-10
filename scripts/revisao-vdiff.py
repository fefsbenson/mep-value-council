"""Diferença visual entre duas revisões de prancha (motor de revisão de levantamento — task revisar-levantamento).

Uso: python3 revisao-vdiff.py OLD.pdf NEW.pdf OUTDIR [dpi] [--hd]
  padrão: 60 dpi, alinhamento por correlação de fase, tolerância 2 px (visão geral da prancha)
  --hd  : sem alinhamento (deslocamento já conferido = 0), tolerância 1 px — pega troca de algarismo/símbolo.
          Obrigatório em folhas com multiplicador alto (apartamentos), unifilares e tabelas (R25.3).
Saídas: OUTDIR/<nome>_overlay.png (verde = entrou, vermelho = saiu, caixas numeradas),
        OUTDIR/<nome>_regions.json (caixas em pontos PDF + px adicionados/removidos).
"""
import sys, os, json, subprocess, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

old, new, out = sys.argv[1:4]
HD = "--hd" in sys.argv
args = [a for a in sys.argv if a != "--hd"]
dpi = int(args[4]) if len(args) > 4 else (200 if HD else 60)
os.makedirs(out, exist_ok=True)
name = os.path.basename(new)[:14]

def render(pdf):
    with tempfile.TemporaryDirectory() as td:
        subprocess.run(["pdftoppm", "-r", str(dpi), "-gray", "-singlefile", "-png", pdf, f"{td}/p"], check=True)
        return np.array(Image.open(f"{td}/p.png").convert("L"))

a, b = render(old), render(new)
h, w = min(a.shape[0], b.shape[0]), min(a.shape[1], b.shape[1])
a, b = a[:h, :w], b[:h, :w]
ia, ib = a < 200, b < 200

# alinhamento por correlação de fase (deslocamento inteiro)
if HD:
    dy = dx = 0
else:
    fa, fb = np.fft.fft2(ia.astype(float)), np.fft.fft2(ib.astype(float))
    r = np.abs(np.fft.ifft2(fa * np.conj(fb)))
    dy, dx = np.unravel_index(np.argmax(r), r.shape)
    if dy > h // 2: dy -= h
    if dx > w // 2: dx -= w
ib_al = np.roll(np.roll(ib, dy, 0), dx, 1)
b_al = np.roll(np.roll(b, dy, 0), dx, 1)

tol = ndimage.binary_dilation
it = 1 if HD else 2
added = ib_al & ~tol(ia, iterations=it)
removed = ia & ~tol(ib_al, iterations=it)
chg = added | removed
# agrupa traços próximos em regiões
grp = ndimage.binary_closing(ndimage.binary_dilation(chg, iterations=6), iterations=6)
lab, n = ndimage.label(grp)
regions = []
for i, sl in enumerate(ndimage.find_objects(lab), 1):
    ys, xs = sl
    sub_a = added[ys, xs][lab[ys, xs] == i].sum()
    sub_r = removed[ys, xs][lab[ys, xs] == i].sum()
    if sub_a + sub_r < 25:
        continue
    k = 72.0 / dpi
    regions.append({"x0": xs.start * k, "y0": ys.start * k, "x1": xs.stop * k, "y1": ys.stop * k,
                    "px_added": int(sub_a), "px_removed": int(sub_r)})
regions.sort(key=lambda q: -(q["px_added"] + q["px_removed"]))
for j, q in enumerate(regions, 1): q["id"] = j

# overlay
base = np.stack([b_al] * 3, -1).astype(np.uint8)
base = (255 - (255 - base) * 0.35).astype(np.uint8)      # desenho novo esmaecido
base[removed] = (220, 38, 38)
base[added] = (22, 163, 74)
im = Image.fromarray(base); d = ImageDraw.Draw(im)
try: f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
except Exception: f = None
k = dpi / 72.0
for q in regions:
    box = [q["x0"] * k - 4, q["y0"] * k - 4, q["x1"] * k + 4, q["y1"] * k + 4]
    d.rectangle(box, outline=(37, 99, 235), width=3)
    d.text((box[0], max(0, box[1] - 24)), str(q["id"]), fill=(37, 99, 235), font=f)
im.save(f"{out}/{name}_overlay{'_hd' if HD else ''}.png")
json.dump({"old": os.path.basename(old), "new": os.path.basename(new), "dpi": dpi, "shift_px": [int(dx), int(dy)],
           "px_added": int(added.sum()), "px_removed": int(removed.sum()), "ink_new": int(ib.sum()),
           "regions": regions}, open(f"{out}/{name}_regions{'_hd' if HD else ''}.json", "w"), ensure_ascii=False, indent=1)
print(f"{name}: shift=({dx},{dy}) +{int(added.sum())} -{int(removed.sum())} regiões={len(regions)}")
