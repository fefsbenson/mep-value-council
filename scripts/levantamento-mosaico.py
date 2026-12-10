"""Mosaico numerado das anotações de tracinhos (C3) para o agente ler o número do circuito de cada grupo.

Uso: python levantamento-mosaico.py PRANCHA.pdf TRACINHOS.json VISTA SAIDA_PREFIXO [--por-pagina 24] [--dpi 260]
Gera SAIDA_PREFIXO-01.png, -02.png… Cada quadro traz: id da anotação, trecho ligado, distância e os grupos lidos.
"""
import argparse, json
import pymupdf
from PIL import Image, ImageDraw

ap = argparse.ArgumentParser()
for x in ("pdf", "tracinhos", "vista", "saida"): ap.add_argument(x)
ap.add_argument("--por-pagina", type=int, default=24)
ap.add_argument("--dpi", type=int, default=260)
ap.add_argument("--so-ligadas", action="store_true")
a = ap.parse_args()
page = pymupdf.open(a.pdf)[0]
T = json.load(open(a.tracinhos))[a.vista]["anotacoes"]
if a.so_ligadas: T = [t for t in T if t.get("aresta")]
tiles = []
for an in T:
    if "base" in an:
        b = an["base"]
        if isinstance(b[0], (list, tuple)):       # formato novo: dois pontos (suporta base girada)
            xs_, ys_ = [p_[0] for p_ in b], [p_[1] for p_ in b]
            r = pymupdf.Rect(min(xs_) - 12, min(ys_) - 22, max(xs_) + 12, max(ys_) + 16)
        else:
            x0, y, x1 = b; r = pymupdf.Rect(x0 - 12, y - 22, x1 + 12, y + 16)
    else:
        r = pymupdf.Rect(*an["caixa_pt"])
    r = r * page.rotation_matrix; r.normalize()          # página girada
    pix = page.get_pixmap(dpi=a.dpi, clip=r)
    im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    t = Image.new("RGB", (max(im.width, 260), im.height + 16), "white"); t.paste(im, (0, 16))
    ImageDraw.Draw(t).text((2, 1), f'{an["id"]} {an.get("aresta")} {an.get("dist_m")} {an["grupos"]}', fill=(200, 0, 0))
    tiles.append(t)
cols = 4
for k in range(0, len(tiles), a.por_pagina):
    bloco = tiles[k:k + a.por_pagina]
    W = max(t.width for t in bloco); rows = [bloco[i:i + cols] for i in range(0, len(bloco), cols)]
    M = Image.new("RGB", (W * cols, sum(max(t.height for t in r) for r in rows)), "white"); y = 0
    for r in rows:
        for j, t in enumerate(r): M.paste(t, (j * W, y))
        y += max(t.height for t in r)
    M.save(f"{a.saida}-{k // a.por_pagina + 1:02d}.png")
print(f"{len(tiles)} anotações em {(len(tiles) - 1) // a.por_pagina + 1} página(s)")
