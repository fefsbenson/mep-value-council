"""Extrai as áreas de viário que o operador desenhou no PDF marcado (polígono de anotação na cor dada, roxo por
padrão) e grava em metros, nas coordenadas do motor (página girada). O motor soma essas áreas à máscara do viário.

Origem: 14/10/2026, o operador marcou em roxo, nas cinco pranchas de hidráulica e gás, o trecho de viário que o motor
não pegou (acesso pela portaria e rotatória, sem vagas). A anotação é fato do operador, não inferência.

Uso: areas_operador.py PDF_MARCADO ESCALA SAIDA.json [--cor 0.5,0,0.5] [--dados RAIZ]
"""
import sys, json
import pymupdf
from dados import entra_na_raiz

a = entra_na_raiz()
cor = (0.5, 0.0, 0.5)
if "--cor" in a:
    i = a.index("--cor"); cor = tuple(float(x) for x in a[i + 1].split(",")); del a[i:i + 2]
pdf, escala, out = a[0], float(a[1]), a[2]
doc = pymupdf.open(pdf); p = doc[0]
k = escala * 0.0254 / 72; R = p.rotation_matrix
polis = []
for an in p.annots():
    c = an.colors.get("stroke")
    if an.type[1] != "Polygon" or not c or any(abs(x - y) > 0.05 for x, y in zip(c, cor)): continue
    pts = [(pymupdf.Point(x, y) * R) * k for x, y in an.vertices]
    polis.append({"autor": an.info.get("title") or "", "nota": an.info.get("content") or "",
                  "pontos": [[round(q.x, 3), round(q.y, 3)] for q in pts]})
json.dump({"pdf": pdf, "escala": escala, "cor": cor, "poligonos": polis}, open(out, "w"), ensure_ascii=False, indent=1)
print(out, len(polis), "polígono(s)")
