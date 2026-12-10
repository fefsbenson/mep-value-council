"""Conexões do esgoto pela TOPOLOGIA da linha de centro (saída do esgoto_centro.py).

Em cada encontro de tubos o instalador põe uma peça: joelho 45/90 onde o tubo dobra, junção 45 ou tê onde um
ramal entra, redução onde o Ø muda, e a caixa sifonada (CS) / ralo seco (RS) onde os ramais do banheiro se juntam.
Aqui:
  1. ramal que termina no MEIO de outro tubo (a ≤ Ø/2 + 4 pt do eixo) = derivação → junção 45 ou tê 90 pelo ângulo;
  2. pontas que se encontram (≤ 6 pt + 0,6 Ø) = nó → pelo ângulo entre os tubos: joelho 45, joelho 90, redução
     (reto com Ø diferente) ou junção/tê (3+ tubos);
  3. nó a ≤ 14 pt de um rótulo "CS.n"/"RS.n" (texto real) = entrada na caixa/ralo, não conexão solta;
  4. Ø do trecho `centro_projetista` (sem Ø medido) HERDA o Ø do trecho ligado — marcado `diam_herdado`.
Tudo é INFERÊNCIA pela geometria (sem gabarito no Obra P2); o desenho de auditoria mostra cada peça para o operador.

Uso: python esgoto_conexoes.py esgoto-0202-ES.json s0202.pdf --saida conexoes-0202-ES.json --png conexoes-0202-ES.png
"""
import argparse
import json
import math
import re
from collections import Counter, defaultdict

import pymupdf

ap = argparse.ArgumentParser()
ap.add_argument("esgoto")
ap.add_argument("pdf")
ap.add_argument("--saida", required=True)
ap.add_argument("--png")
ap.add_argument("--rotulos_caixa", default="HI-TXT-ESG")
a = ap.parse_args()

E = json.load(open(a.esgoto))
SIG, S = next(iter(E["sistemas"].items()))
MPT = E["m_por_pt"]
pt_mm = lambda mm: mm / 1000 / MPT
T = [t for t in S["trechos"]]
page = pymupdf.open(a.pdf)[0]

# rótulos de caixa sifonada / ralo seco (fato: texto real)
caixas = []
for sp in page.get_texttrace():
    if sp.get("layer") not in set(a.rotulos_caixa.split(",")):
        continue
    t = "".join(chr(c[0]) for c in sp["chars"]).strip()
    m = re.match(r"^(CS|RS)\.?(\d+)$", t)
    if m:
        b = sp["bbox"]
        caixas.append({"t": t, "tipo": m.group(1), "c": ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)})


def dirv(p, q):
    L = math.dist(p, q) or 1e-9
    return ((q[0] - p[0]) / L, (q[1] - p[1]) / L)


def ang(u, v):
    return math.degrees(math.acos(max(-1, min(1, u[0] * v[0] + u[1] * v[1]))))


def dn(t):
    return t["diam"] or t.get("diam_herdado")


# pontas: (trecho, ponto, direção apontando PARA FORA do tubo na ponta). A linha de centro do projetista vem picada
# em pedaços encadeados: emenda entre dois pedaços dela (≤ 0,8 pt) não é encontro de tubos — só a ponta da cadeia conta.
pontas = []
cen = [i for i, t in enumerate(T) if t["metodo"] == "centro_projetista"]
grau_cen = Counter()
for i in cen:
    for p in T[i]["pts_pt"]:
        grau_cen[(round(p[0] / 0.8), round(p[1] / 0.8))] += 1
def emenda_cen(i, p):
    if T[i]["metodo"] != "centro_projetista":
        return False
    k = (round(p[0] / 0.8), round(p[1] / 0.8))
    return sum(grau_cen.get((k[0] + dx, k[1] + dy), 0) for dx in (-1, 0, 1) for dy in (-1, 0, 1)) >= 2
for i, t in enumerate(T):
    p, q = t["pts_pt"]
    if not emenda_cen(i, p):
        pontas.append({"i": i, "p": tuple(p), "d": dirv(q, p)})
    if not emenda_cen(i, q):
        pontas.append({"i": i, "p": tuple(q), "d": dirv(p, q)})

# 4) herança de Ø para o centro do projetista (do trecho cuja ponta encosta)
for k in range(3):
    for i, t in enumerate(T):
        if t["diam"] or t.get("diam_herdado"):
            continue
        for pt in (t["pts_pt"][0], t["pts_pt"][1]):
            viz = [T[o["i"]] for o in pontas if o["i"] != i and dn(T[o["i"]]) and math.dist(o["p"], pt) < 12]
            if viz:
                t["diam_herdado"] = max(dn(v) for v in viz)
                break

pecas, rastro = Counter(), []
usada = set()


def item(nome, onde, porque):
    pecas[nome] += 1
    rastro.append({"peca": nome, "xy": [round(onde[0], 1), round(onde[1], 1)], "porque": porque})


# caixas pela FORMA (círculo desenhado na camada do tubo): CS Ø150 ≈ 8,5 pt a 1:50; ralo seco Ø100 ≈ 5,7 pt (só o
# círculo mais perto de cada rótulo RS, porque saída de peça também tem círculo desse tamanho). Rótulo só dá o nome.
circ = []
for g in page.get_drawings():
    if g.get("layer") not in set(S["camadas"]) or [i[0] for i in g["items"]] != ["c"] * 4:
        continue
    r_ = g["rect"]
    if abs(r_.width - r_.height) < 0.6:
        circ.append(((r_.x0 + r_.x1) / 2, (r_.y0 + r_.y1) / 2, r_.width))
def dedup(cs):
    out = []
    for c in sorted(cs, key=lambda c: -c[2]):
        if all(math.dist(c[:2], o[:2]) > 2 for o in out):
            out.append(c)
    return out
d150, d100 = pt_mm(150), pt_mm(100)
cs_geo = dedup([c for c in circ if 0.85 * d150 <= c[2] <= 1.15 * d150])
rs_cand = dedup([c for c in circ if 0.85 * d100 <= c[2] <= 1.09 * d100])
caixas_geo = []
for c in cs_geo:
    lab = min((x for x in caixas if x["tipo"] == "CS"), key=lambda x: math.dist(x["c"], c[:2]), default=None)
    nome = lab["t"] if lab and math.dist(lab["c"], c[:2]) < 45 else "CS (sem rótulo)"
    caixas_geo.append({"t": nome, "c": c[:2], "r": c[2] / 2})
for lab in (x for x in caixas if x["tipo"] == "RS"):
    c = min(rs_cand, key=lambda c: math.dist(c[:2], lab["c"]), default=None)
    if c and math.dist(c[:2], lab["c"]) < 30 and all(math.dist(c[:2], g_["c"]) > 2 for g_ in caixas_geo):
        caixas_geo.append({"t": lab["t"], "c": c[:2], "r": c[2] / 2})


def perto_caixa(xy):
    c = min(caixas_geo, key=lambda c: math.dist(c["c"], xy) - c["r"], default=None)
    return c if c and math.dist(c["c"], xy) <= c["r"] + 4 else None


# 1) derivação no meio de outro tubo
for k, o in enumerate(pontas):
    t = T[o["i"]]
    for j, u in enumerate(T):
        if j == o["i"] or not dn(u):
            continue
        (x0, y0), (x1, y1) = u["pts_pt"]
        L = math.dist((x0, y0), (x1, y1))
        if L < 1:
            continue
        s = ((o["p"][0] - x0) * (x1 - x0) + (o["p"][1] - y0) * (y1 - y0)) / L
        if s < 3 or s > L - 3:
            continue
        perp = abs(-(o["p"][0] - x0) * (y1 - y0) + (o["p"][1] - y0) * (x1 - x0)) / L
        if perp <= pt_mm(dn(u)) / 2 + 4:
            a_ = ang(o["d"], dirv((x0, y0), (x1, y1)))
            a_ = min(a_, 180 - a_)
            base = f"Ø{dn(u)}x{dn(t) or dn(u)}"
            if perto_caixa(o["p"]):
                break
            nome = f"junção 45 {base}" if a_ < 67 else f"tê 90 {base}"
            item(nome, o["p"], f"ramal Ø{dn(t)} entra no meio do tubo Ø{dn(u)} a {a_:.0f}°")
            usada.add(k)
            break

# 2) nós de pontas
livres = [k for k in range(len(pontas)) if k not in usada]
pai = {k: k for k in livres}
def r(k):
    while pai[k] != k:
        pai[k] = pai[pai[k]]; k = pai[k]
    return k
for x in range(len(livres)):
    for y in range(x + 1, len(livres)):
        kx, ky = livres[x], livres[y]
        ox, oy = pontas[kx], pontas[ky]
        if ox["i"] == oy["i"]:
            continue
        tol = 6 + 0.6 * pt_mm(max(dn(T[ox["i"]]) or 40, dn(T[oy["i"]]) or 40))
        if math.dist(ox["p"], oy["p"]) <= tol:
            pai[r(kx)] = r(ky)
nos = defaultdict(list)
for k in livres:
    nos[r(k)].append(pontas[k])

contagem_nos = Counter()
for _, ps in nos.items():
    c = (sum(o["p"][0] for o in ps) / len(ps), sum(o["p"][1] for o in ps) / len(ps))
    cx = perto_caixa(c)
    dns = [dn(T[o["i"]]) for o in ps]
    if cx:
        contagem_nos["entrada em caixa/ralo"] += len(ps)
        rastro.append({"peca": f"(entrada na {cx['t']})", "xy": [round(c[0], 1), round(c[1], 1)], "porque": f"{len(ps)} tubo(s) chegam à {cx['t']}"})
        continue
    if len(ps) == 1:
        contagem_nos["ponta (peça, descida ou tubo de queda)"] += 1
        continue
    if len(ps) == 2:
        a_ = ang(ps[0]["d"], ps[1]["d"])          # 180 = reto (as duas apontam para fora em sentidos opostos)
        desvio = 180 - a_
        d0, d1 = dns
        if desvio < 15:
            if d0 and d1 and d0 != d1:
                item(f"redução Ø{max(d0, d1)}x{min(d0, d1)}", c, "tubo reto com mudança de Ø")
            else:
                contagem_nos["emenda reta (luva ou vão de conexão)"] += 1
        elif desvio < 67:
            item(f"joelho 45 Ø{max(d0 or 0, d1 or 0) or '?'}", c, f"tubo dobra {desvio:.0f}°")
            if d0 and d1 and d0 != d1:
                item(f"redução Ø{max(d0, d1)}x{min(d0, d1)}", c, "dobra com mudança de Ø")
        else:
            item(f"joelho 90 Ø{max(d0 or 0, d1 or 0) or '?'}", c, f"tubo dobra {desvio:.0f}°")
            if d0 and d1 and d0 != d1:
                item(f"redução Ø{max(d0, d1)}x{min(d0, d1)}", c, "dobra com mudança de Ø")
        continue
    maior = max((d for d in dns if d), default=None)
    menor = min((d for d in dns if d), default=None)
    angs = [180 - ang(ps[x]["d"], ps[y]["d"]) for x in range(len(ps)) for y in range(x + 1, len(ps))]
    tem45 = any(30 < v < 60 or 120 < v < 150 for v in angs)
    item(f"{'junção 45' if tem45 else 'tê 90'} Ø{maior or '?'}x{menor or '?'}" + (f" (+{len(ps) - 3} entrada)" if len(ps) > 3 else ""), c,
         f"{len(ps)} tubos se encontram (ângulos {', '.join(f'{v:.0f}' for v in sorted(angs))})")

herdados = sum(1 for t in T if t.get("diam_herdado"))
saida = {"sistema": SIG, "prancha": a.pdf, "caixas_por_rotulo": dict(Counter(c["t"].split(".")[0] for c in caixas)),
         "caixas_pela_forma": dict(Counter(c["t"] for c in caixas_geo)),
         "caixas_detalhe": dict(Counter(c["t"] for c in caixas)), "pecas": dict(sorted(pecas.items())),
         "nos_sem_peca": dict(contagem_nos), "trechos_diam_herdado": herdados,
         "metros_diam_herdado": {f"PVC ø{d}": round(sum(t["m"] for t in T if t.get("diam_herdado") == d), 2)
                                 for d in sorted({t["diam_herdado"] for t in T if t.get("diam_herdado")})},
         "rastro": rastro, "aviso": "inferido pela geometria; sem gabarito no Obra P2"}
json.dump(saida, open(a.saida, "w"), indent=1, ensure_ascii=False)
print(f"{SIG}: caixas pela forma {saida['caixas_pela_forma']} · pelo rótulo {saida['caixas_detalhe']} · Ø herdado em {herdados} trechos {saida['metros_diam_herdado']}")
for k, v in sorted(pecas.items()):
    print(f"   {v:>3} × {k}")
print("   nós sem peça:", dict(contagem_nos))

if a.png:
    from PIL import Image, ImageDraw, ImageFont
    pix = page.get_pixmap(dpi=100)
    im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples).convert("L").point(lambda v: 205 + v // 5).convert("RGB")
    dr = ImageDraw.Draw(im)
    M = page.rotation_matrix
    k = 100 / 72
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 11)
    for t in T:
        p, q = (pymupdf.Point(*t["pts_pt"][0]) * M, pymupdf.Point(*t["pts_pt"][1]) * M)
        dr.line([(p.x * k, p.y * k), (q.x * k, q.y * k)], fill=(0, 120, 255) if t["diam"] else (150, 0, 200), width=3)
    cor = lambda n: (220, 0, 0) if n.startswith("joelho 90") else (255, 140, 0) if n.startswith("joelho 45") else (0, 150, 0) if n.startswith(("junção", "tê")) else (120, 0, 160) if n.startswith("redução") else (90, 90, 90)
    for rr in rastro:
        p = pymupdf.Point(*rr["xy"]) * M
        x, y = p.x * k, p.y * k
        dr.ellipse([x - 4, y - 4, x + 4, y + 4], outline=cor(rr["peca"]), width=2)
    im.save(a.png)
