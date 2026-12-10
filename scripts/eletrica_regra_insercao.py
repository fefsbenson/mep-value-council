# -*- coding: utf-8 -*-
"""eletrica_regra_insercao — mede, num DXF de projeto de mercado, a regra de inserção de tomadas e interruptores:
distância da inserção do bloco à face de parede mais próxima e alinhamento da rotação com essa parede (±2°, módulo 90°).
Uso:  python eletrica_regra_insercao.py arquivo.dxf  [padrão_bloco_tomada] [padrão_camada_parede]
Saída: contagens e percentuais (JSON no stdout). Lições: Categoria 43 (geolocalização, R03 do 2703)."""
import json, math, re, sys
import ezdxf

dxf = sys.argv[1]
pat_bloco = re.compile(sys.argv[2] if len(sys.argv) > 2 else r"tomada|interru|tecla", re.I)
pat_parede = re.compile(sys.argv[3] if len(sys.argv) > 3 else r"wall|parede|alven", re.I)
doc = ezdxf.readfile(dxf)
msp = doc.modelspace()
escala = {6: 1000.0, 4: 1.0, 5: 10.0}.get(doc.header.get("$INSUNITS", 4), 1.0)    # → mm

paredes, insercoes = [], []


def coleta(ents, prof=0):
    for e in ents:
        t = e.dxftype()
        if t == "INSERT":
            if pat_bloco.search(e.dxf.name):
                insercoes.append((e.dxf.name, (e.dxf.insert.x, e.dxf.insert.y), e.dxf.rotation % 360))
            elif prof < 4:
                try:
                    coleta(e.virtual_entities(), prof + 1)
                except Exception:
                    pass
        elif pat_parede.search(e.dxf.layer or ""):
            if t == "LINE":
                paredes.append(((e.dxf.start.x, e.dxf.start.y), (e.dxf.end.x, e.dxf.end.y)))
            elif t == "LWPOLYLINE":
                pts = [(p[0], p[1]) for p in e.get_points()]
                if e.closed:
                    pts.append(pts[0])
                paredes.extend(zip(pts, pts[1:]))


coleta(msp)
paredes = [(a, b) for a, b in paredes if math.dist(a, b) * escala > 50]


def pe(p, a, b):
    ex, ey = b[0] - a[0], b[1] - a[1]; L2 = ex * ex + ey * ey
    t = max(0.0, min(1.0, ((p[0] - a[0]) * ex + (p[1] - a[1]) * ey) / L2))
    return (a[0] + ex * t, a[1] + ey * t)


res = []
for nome, p, rot in insercoes:
    best = min(((math.dist(p, pe(p, a, b)), a, b) for a, b in paredes), default=None, key=lambda t: t[0])
    if best is None:
        continue
    d, a, b = best
    ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) % 360
    dif = abs(((rot - ang) + 45) % 90 - 45)            # alinhada à parede ou à normal (módulo 90°)
    res.append(dict(d_mm=d * escala, dif=dif))
n = len(res)
out = dict(arquivo=dxf.split("/")[-1], insercoes=n, paredes=len(paredes),
           a_10mm=sum(1 for r in res if r["d_mm"] <= 10), a_50mm=sum(1 for r in res if r["d_mm"] <= 50),
           a_150mm=sum(1 for r in res if r["d_mm"] <= 150), alinhadas_2graus=sum(1 for r in res if r["dif"] <= 2),
           alinhadas_e_a_150mm=sum(1 for r in res if r["dif"] <= 2 and r["d_mm"] <= 150),
           mediana_d_mm=sorted(r["d_mm"] for r in res)[n // 2] if n else None)
for k in ("a_10mm", "a_50mm", "a_150mm", "alinhadas_2graus", "alinhadas_e_a_150mm"):
    out[k + "_pct"] = round(100 * out[k] / n, 1) if n else None
print(json.dumps(out, ensure_ascii=False))
