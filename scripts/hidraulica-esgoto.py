"""Esgoto em CONTORNO DUPLO → linha de centro, diâmetro e metro (dor 8 da squad: "esgoto não medido").

O projetista desenha o tubo de esgoto como duas linhas paralelas (as paredes do tubo, na escala) e as conexões como
anéis e octógonos. Somar o traço contaria ~2× o tubo. Aqui:
  1. pega os segmentos retos da camada do tubo (cor do sistema; cinza fica fora);
  2. casa cada segmento com a paralela mais próxima a uma distância compatível com tubo (largura do tubo no papel);
     o trecho sobreposto vira LINHA DE CENTRO e a distância entre as linhas vira o DIÂMETRO (DN mais próximo);
  3. funde os pedaços colineares de mesmo DN e EMENDA o vão das conexões (anel/bolsa/curva) quando os dois lados
     estão na mesma reta, até `--ponte` pt — `metodo: ponte` (o metro da emenda fica separado);
  4. a camada de linha de centro do projetista (…-CEN), se houver, entra como `metodo: centro_projetista`
     (só onde não há par de paralelas por cima);
  5. confere o DN medido com os rótulos de diâmetro (texto real, camada de texto do sistema) — coerência, não lista.

Saída no formato do tubos-0xx.json da squad (sistemas.<SIGLA>.trechos com pts_pt, m, diam, metodo).

Uso:
  python esgoto_centro.py s0202.pdf --sistema ES --camada HI-TUB-ESG --cor 1,0,1 --centro HI-TUB-ESG-CEN \
      --rotulos HI-TUB-ESG-TXT,HI-TXT-ESG --saida esgoto-0202.json --png esgoto-0202.png
"""
import argparse
import json
import math
import re
from collections import Counter, defaultdict

import pymupdf

ap = argparse.ArgumentParser()
ap.add_argument("pdf")
ap.add_argument("--pagina", type=int, default=0)
ap.add_argument("--sistema", required=True)
ap.add_argument("--camada", required=True, help="camada(s) do contorno do tubo, separadas por vírgula")
ap.add_argument("--cor", required=True, help="r,g,b do tubo (0–1)")
ap.add_argument("--centro", default="", help="camada(s) de linha de centro do projetista")
ap.add_argument("--rotulos", default="", help="camada(s) do texto de diâmetro")
ap.add_argument("--escala", type=float, default=50)
ap.add_argument("--dns", default="40,50,75,100,150", help="DNs comerciais aceitos (mm)")
ap.add_argument("--ponte", type=float, default=9.0, help="vão máximo emendado na mesma reta (pt)")
ap.add_argument("--ang", type=float, default=2.0, help="tolerância de paralelismo (graus)")
ap.add_argument("--saida", required=True)
ap.add_argument("--png")
a = ap.parse_args()

MPT = 0.0254 / 72 * a.escala
DNS = [int(x) for x in a.dns.split(",")]
COR = [float(x) for x in a.cor.split(",")]
CAMADAS = set(a.camada.split(","))
CENTRO = set(filter(None, a.centro.split(",")))
ROT = set(filter(None, a.rotulos.split(",")))
mm_pt = lambda d: d * MPT * 1000          # distância no papel (pt) → mm reais
pt_mm = lambda mm: mm / 1000 / MPT
DMIN, DMAX = pt_mm(min(DNS) * 0.75), pt_mm(max(DNS) * 1.25)

doc = pymupdf.open(a.pdf)
page = doc[a.pagina]
D = page.get_drawings()
cor_ok = lambda c: c is not None and len(c) == 3 and all(abs(x - y) < 0.06 for x, y in zip(c, COR))


def segs_de(camadas, so_cor=True):
    out = []
    for g in D:
        if g.get("layer") not in camadas or (so_cor and not cor_ok(g.get("color"))):
            continue
        for it in g["items"]:
            if it[0] == "l":
                p, q = (it[1].x, it[1].y), (it[2].x, it[2].y)
                if math.dist(p, q) > 0.8:
                    out.append((p, q))
    return out


S = segs_de(CAMADAS)


def geo(s):
    (x0, y0), (x1, y1) = s
    L = math.dist(s[0], s[1])
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    if ux < 0 or (abs(ux) < 1e-9 and uy < 0):
        ux, uy = -ux, -uy
    return ux, uy, L


G = [geo(s) for s in S]
ang = [math.degrees(math.atan2(uy, ux)) % 180 for ux, uy, _ in G]
balde = defaultdict(list)
for i, t in enumerate(ang):
    balde[int(t // 2)].append(i)


def proj(i, p):
    ux, uy, _ = G[i]
    o = S[i][0]
    return (p[0] - o[0]) * ux + (p[1] - o[1]) * uy, -(p[0] - o[0]) * uy + (p[1] - o[1]) * ux


# 2) para cada segmento, o parceiro paralelo mais próximo cobre cada pedaço do comprimento
def faixa(i):
    """Intervalo do próprio segmento no eixo dele (a direção pode ter sido invertida na normalização)."""
    b = proj(i, S[i][1])[0]
    return min(0.0, b), max(0.0, b)


def vizinhos(i):
    """Paralelas a distância de tubo, com sobreposição: (dist, j, lo, hi, d com sinal)."""
    b = int(ang[i] // 2)
    lo_i, hi_i = faixa(i)
    out = []
    for bb in {b - 1, b, b + 1, (b + 1) % 90, (b - 1) % 90}:
        for j in balde.get(bb, []):
            if j == i:
                continue
            da = abs(ang[i] - ang[j]); da = min(da, 180 - da)
            if da > a.ang:
                continue
            (s0, d0), (s1, d1) = proj(i, S[j][0]), proj(i, S[j][1])
            d = (d0 + d1) / 2
            if not (DMIN <= abs(d) <= DMAX):
                continue
            lo, hi = max(lo_i, min(s0, s1)), min(hi_i, max(s0, s1))
            if hi - lo > 0.8:
                out.append((abs(d), j, lo, hi, d))
    return out


# linha INTERNA (eixo tracejado, risco de bolsa no meio do tubo): tem paralela a distância de tubo dos DOIS lados,
# cobrindo o mesmo trecho, e as duas paralelas distam entre si ainda um tubo → fica fora do casamento
VZ = [vizinhos(i) for i in range(len(S))]
interna = defaultdict(list)    # segmento → intervalos (no eixo dele) em que ele é linha interna
for i, vs in enumerate(VZ):
    pos = [v for v in vs if v[4] > 0]
    neg = [v for v in vs if v[4] < 0]
    for vp in pos:
        for vn in neg:
            x, y = max(vp[2], vn[2]), min(vp[3], vn[3])
            # as duas paredes se sobrepõem por boa parte do trecho delas e distam entre si um tubo
            curta = min(vp[3] - vp[2], vn[3] - vn[2])
            if y - x > max(0.8, 0.5 * curta) and DMIN <= vp[0] + vn[0] <= DMAX and abs(vp[0] - vn[0]) < 0.35 * (vp[0] + vn[0]):
                interna[i].append((x, y))

def tira(intervalos, buracos):
    for (u0, u1) in buracos:
        novo = []
        for (a0, a1) in intervalos:
            if u1 <= a0 or u0 >= a1:
                novo.append((a0, a1)); continue
            if u0 - a0 > 0.8: novo.append((a0, u0))
            if a1 - u1 > 0.8: novo.append((u1, a1))
        intervalos = novo
    return intervalos


def interna_em(j, i, lo, hi):
    """O trecho [lo, hi] (eixo de i) cai onde o parceiro j é linha interna?"""
    if j not in interna:
        return False
    for (x, y) in interna[j]:
        # intervalos de j estão no eixo de j; projeta as pontas no eixo de i
        oj, (ux, uy, _) = S[j][0], G[j]
        a0 = proj(i, (oj[0] + ux * x, oj[1] + uy * x))[0]
        a1 = proj(i, (oj[0] + ux * y, oj[1] + uy * y))[0]
        if min(hi, max(a0, a1)) - max(lo, min(a0, a1)) > 0.5 * (hi - lo):
            return True
    return False


pares = {}
for i in range(len(S)):
    livres = tira([faixa(i)], interna.get(i, []))
    if not livres:
        continue
    cand = sorted(v for v in VZ[i] if not interna_em(v[1], i, v[2], v[3]))
    for dist, j, lo, hi, d in cand:
        novo = []
        for (u, v) in livres:
            x, y = max(u, lo), min(v, hi)
            if y - x > 0.8:
                k = (min(i, j), max(i, j))
                pares.setdefault(k, []).append((i, x, y, d))
                if x - u > 0.8: novo.append((u, x))
                if v - y > 0.8: novo.append((y, v))
            else:
                novo.append((u, v))
        livres = novo

# um par vale quando os dois lados se escolheram (evita casar a parede de um tubo com a do tubo vizinho)
centros = []
for (i, j), lst in pares.items():
    if not any(x[0] == i for x in lst) or not any(x[0] == j for x in lst):
        continue
    for (k, x, y, d) in lst:
        if k != i:
            continue
        ux, uy, _ = G[i]
        o = S[i][0]
        nx, ny = -uy, ux
        p = (o[0] + ux * x + nx * d / 2, o[1] + uy * x + ny * d / 2)
        q = (o[0] + ux * y + nx * d / 2, o[1] + uy * y + ny * d / 2)
        mm = mm_pt(abs(d))
        dn = min(DNS, key=lambda v: abs(v - mm))
        if math.dist(p, q) < 1.2 * abs(d):
            continue
        centros.append({"p": p, "q": q, "mm": mm, "dn": dn, "metodo": "par_paralelas"})

# 3) fundir colineares do mesmo DN e emendar vãos (conexão) na mesma reta
def reta(c):
    (x0, y0), (x1, y1) = c["p"], c["q"]
    L = math.dist(c["p"], c["q"]) or 1e-9
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    if ux < 0 or (abs(ux) < 1e-9 and uy < 0):
        ux, uy = -ux, -uy
    off = -x0 * uy + y0 * ux
    return ux, uy, off


grupos = defaultdict(list)
for c in centros:
    ux, uy, off = reta(c)
    t = math.degrees(math.atan2(uy, ux)) % 180
    grupos[(c["dn"], round(t / 1.5), round(off / 1.2))].append(c)

trechos = []
for (dn, _, _), cs in grupos.items():
    ux, uy, off = reta(cs[0])
    iv = sorted(tuple(sorted((c["p"][0] * ux + c["p"][1] * uy, c["q"][0] * ux + c["q"][1] * uy))) for c in cs)
    mm = sum(c["mm"] for c in cs) / len(cs)
    atual = list(iv[0]); pontes = 0.0
    def fecha(seg, pontes):
        s0, s1 = seg
        nx, ny = -uy, ux
        p = (ux * s0 + nx * off, uy * s0 + ny * off)
        q = (ux * s1 + nx * off, uy * s1 + ny * off)
        trechos.append({"pts_pt": [list(map(lambda v: round(v, 2), p)), list(map(lambda v: round(v, 2), q))],
                        "dn": dn, "mm_medido": round(mm, 1), "ponte_pt": round(pontes, 2)})
    for s0, s1 in iv[1:]:
        if s0 <= atual[1] + a.ponte:
            if s0 > atual[1]:
                pontes += s0 - atual[1]
            atual[1] = max(atual[1], s1)
        else:
            fecha(atual, pontes); atual = [s0, s1]; pontes = 0.0
    fecha(atual, pontes)

# 3b) anel de bolsa/luva: par curto ATRAVESSADO num tubo (perpendicular, com o meio dentro do contorno dele) → fora
def _ang(t):
    (x0, y0), (x1, y1) = t["pts_pt"]
    return math.degrees(math.atan2(y1 - y0, x1 - x0)) % 180


def _dist_ponto_seg(c, t):
    (x0, y0), (x1, y1) = t["pts_pt"]
    L2 = (x1 - x0) ** 2 + (y1 - y0) ** 2 or 1e-9
    u = max(0, min(1, ((c[0] - x0) * (x1 - x0) + (c[1] - y0) * (y1 - y0)) / L2))
    return math.dist(c, (x0 + u * (x1 - x0), y0 + u * (y1 - y0)))


aneis = 0
fica = []
for t in trechos:
    (x0, y0), (x1, y1) = t["pts_pt"]
    L = math.dist((x0, y0), (x1, y1))
    meio = ((x0 + x1) / 2, (y0 + y1) / 2)
    anel = False
    if L < 2.2 * pt_mm(max(DNS)):
        for u in trechos:
            if u is t:
                continue
            da = abs(_ang(t) - _ang(u)); da = min(da, 180 - da)
            if da > 60 and L < 1.6 * pt_mm(u["dn"]) + 2 and _dist_ponto_seg(meio, u) < pt_mm(u["dn"]) / 2 + 1.5:
                anel = True; break
    if anel:
        aneis += 1
    else:
        fica.append(t)
trechos = fica

# 4) linha de centro desenhada pelo projetista, só onde não há par por cima
extra = []
if CENTRO:
    for p, q in segs_de(CENTRO):
        m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
        perto = False
        for t in trechos:
            (x0, y0), (x1, y1) = t["pts_pt"]
            L2 = (x1 - x0) ** 2 + (y1 - y0) ** 2 or 1e-9
            u = max(0, min(1, ((m[0] - x0) * (x1 - x0) + (m[1] - y0) * (y1 - y0)) / L2))
            if math.dist(m, (x0 + u * (x1 - x0), y0 + u * (y1 - y0))) < 4:
                perto = True; break
        if not perto:
            extra.append({"pts_pt": [[round(p[0], 2), round(p[1], 2)], [round(q[0], 2), round(q[1], 2)]], "dn": None,
                          "mm_medido": None, "ponte_pt": 0.0, "metodo": "centro_projetista"})

# 5) rótulos de diâmetro (texto real) → coerência com o DN medido
rotulos = []
if ROT:
    for sp in page.get_texttrace():
        if sp.get("layer") not in ROT:
            continue
        txt = "".join(chr(c[0]) for c in sp["chars"])
        m = re.search(r"[øØ∅]\s*(\d{2,3})(?!\s*(?:cm|x))", txt)
        if m:
            b = sp["bbox"]
            rotulos.append({"t": txt.strip(), "dn": int(m.group(1)), "c": ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)})


def dist_seg(c, t):
    (x0, y0), (x1, y1) = t["pts_pt"]
    L2 = (x1 - x0) ** 2 + (y1 - y0) ** 2 or 1e-9
    u = max(0, min(1, ((c[0] - x0) * (x1 - x0) + (c[1] - y0) * (y1 - y0)) / L2))
    return math.dist(c, (x0 + u * (x1 - x0), y0 + u * (y1 - y0)))


coer = Counter()
for r in rotulos:
    if not trechos:
        break
    t = min(trechos, key=lambda t: dist_seg(r["c"], t))
    dd = dist_seg(r["c"], t)
    r["dn_medido"] = t["dn"] if dd < 25 else None
    r["dist_pt"] = round(dd, 1)
    # rótulo entre dois tubos: vale se algum trecho com o DN do rótulo está quase tão perto quanto o mais próximo
    viz = [u for u in trechos if u["dn"] == r["dn"] and dist_seg(r["c"], u) <= max(15, dd + 6)]
    if dd >= 25:
        cls = "sem trecho a 25 pt"
    elif t["dn"] == r["dn"]:
        cls = "igual (mais próximo)"
    elif viz:
        cls = "igual (vizinho: rótulo entre dois tubos)"
        r["dn_medido"] = r["dn"]
    else:
        cls = f"rótulo {r['dn']} × medido {t['dn']}"
    coer[cls] += 1

# 4b) planta × detalhes: agrupa os trechos conectados (vão ≤ 60 pt) e dá cada grupo ao título mais próximo;
# grupo de título de DETALHE/CORTE/VISTA/ESQUEMA sai do total (o detalhe repete a planta em outra escala)
# título de desenho = linha de texto logo "acima" (na vista) de um "ESCALA 1:NN" / "SEM ESCALA", alinhada à esquerda;
# a planta é o título com a escala da planta que começa com PLANTA (ou o maior, se nenhum começar)
linhas_txt = []
for b in page.get_text("dict")["blocks"]:
    for l in b.get("lines", []):
        t = "".join(sp["text"] for sp in l["spans"]).strip()
        if t:
            linhas_txt.append((t, pymupdf.Rect(l["bbox"])))
gir_t = page.rotation in (90, 270)
Ut = (lambda r: (r.x0, r.x1, r.y0, r.y1)) if gir_t else (lambda r: (-r.y1, -r.y0, r.x0, r.x1))
titulos = []
for t, R in linhas_txt:
    m = re.match(r"(?i)^(ESCALA\s*1\s*[:/]\s*(\d+)|SEM\s+ESCALA)", t)
    if not m:
        continue
    esc = int(m.group(2)) if m.group(2) else None
    ea0, ea1, eb0, eb1 = Ut(R)
    cands = [(tt, RR) for tt, RR in linhas_txt if abs(Ut(RR)[2] - eb0) < 4 and ea1 - 2 < Ut(RR)[0] < ea1 + 30 and not re.match(r"(?i)^(ESCALA|SEM ESCALA)", tt)]
    if cands:
        tt, RR = min(cands, key=lambda c: Ut(c[1])[0])
        titulos.append((tt, RR, esc == a.escala and bool(re.match(r"(?i)PLANTA", tt))))
lista_t = trechos + extra
fora_planta = set()
detalhes_m = Counter()
caixa_planta = None
plantas = [tt for tt in titulos if tt[2]]
if plantas:
    # Folha girada (270°): na vista, "acima" do título = x maior; "à direita" = y maior (coordenadas sem giro).
    # Para folha sem giro, troca os eixos.
    gir = page.rotation in (90, 270)
    U = (lambda r: (r.x0, r.x1, r.y0, r.y1)) if gir else (lambda r: (-r.y1, -r.y0, r.x0, r.x1))
    _, PR, _ = max(plantas, key=lambda tt: tt[1].width * tt[1].height)
    a0, a1, b0, b1 = U(PR)          # a = altura na vista (cresce para cima), b = horizontal na vista
    topo, direita = float("inf"), float("inf")
    for t, R, pl in titulos:                                                   # coluna de detalhes à DIREITA
        ta0, ta1, tb0, tb1 = U(R)
        if not pl and tb0 > b1 + 20 and ta0 < a1 + 150:
            direita = min(direita, tb0)
    zonas = []                                                                 # vista/detalhe dentro da coluna da planta
    for t, R, pl in titulos:
        ta0, ta1, tb0, tb1 = U(R)
        if not pl and ta0 > a1 + 20 and tb1 > b0 and tb0 < direita - 10:
            zonas.append({"titulo": t[:40], "a_min": ta0 - 5, "b": [tb0 - 30, tb1 + 0.5 * (tb1 - tb0)]})
    caixa_planta = {"a": [a0 - 15, topo], "b": [b0 - 400, direita - 10], "zonas_excluidas": zonas}
    for k, t in enumerate(lista_t):
        m = ((t["pts_pt"][0][0] + t["pts_pt"][1][0]) / 2, (t["pts_pt"][0][1] + t["pts_pt"][1][1]) / 2)
        ma, _, mb, _ = U(pymupdf.Rect(m[0], m[1], m[0], m[1]))
        na_zona = any(ma >= z["a_min"] and z["b"][0] <= mb <= z["b"][1] for z in zonas)
        if na_zona or not (caixa_planta["a"][0] <= ma and caixa_planta["b"][0] <= mb <= caixa_planta["b"][1]):
            fora_planta.add(k)
            outros = [tt for tt in titulos if not tt[2]]
            nome = min(outros, key=lambda tt: math.dist(m, ((tt[1].x0 + tt[1].x1) / 2, (tt[1].y0 + tt[1].y1) / 2)))[0][:40] if outros else "fora da planta"
            detalhes_m[nome] += math.dist(*t["pts_pt"]) * MPT
trechos = [t for k, t in enumerate(trechos) if k not in fora_planta]
extra = [t for k, t in enumerate(extra, start=len(lista_t) - len(extra)) if k not in fora_planta]

todos = []
for k, t in enumerate(trechos + extra):
    (x0, y0), (x1, y1) = t["pts_pt"]
    m = math.dist((x0, y0), (x1, y1)) * MPT
    todos.append({"id": f"{a.sistema}{k:04d}", "pts_pt": t["pts_pt"], "m": round(m, 3), "diam": t["dn"],
                  "mm_medido": t["mm_medido"], "mat": "PVC", "metodo": t.get("metodo", "par_paralelas"),
                  "ponte_m": round(t["ponte_pt"] * MPT, 3)})
por = defaultdict(lambda: defaultdict(float))
for t in todos:
    chave = f"PVC ø{t['diam']}" if t["diam"] else "? (centro do projetista, sem Ø)"
    if t["metodo"] == "par_paralelas":
        por[chave]["par_paralelas"] += t["m"] - t["ponte_m"]
        por[chave]["ponte"] += t["ponte_m"]
    else:
        por[chave][t["metodo"]] += t["m"]
por = {k: {kk: round(vv, 2) for kk, vv in v.items()} | {"total": round(sum(v.values()), 2)} for k, v in sorted(por.items())}
total = round(sum(v["total"] for v in por.values()), 2)
hist = Counter(round(t["mm_medido"] / 5) * 5 for t in todos if t["mm_medido"])

saida = {"prancha": a.pdf, "escala": a.escala, "m_por_pt": MPT,
         "sistemas": {a.sistema: {"camadas": sorted(CAMADAS), "representacao": "contorno",
                                  "total_m": total, "por_diametro": por,
                                  "segmentos_lidos": len(S), "linhas_internas": len(interna), "pares": len(centros), "aneis_descartados": aneis, "fora_da_planta_m": {k: round(v, 2) for k, v in detalhes_m.items()}, "caixa_planta": {k: (v if k != "a" else [v[0], None]) for k, v in caixa_planta.items()} if caixa_planta else None,
                                  "histograma_mm_medido": dict(sorted(hist.items())),
                                  "rotulos": {"n": len(rotulos), "coerencia": dict(coer)},
                                  "rotulos_detalhe": rotulos, "trechos": todos}}}
json.dump(saida, open(a.saida, "w"), indent=1, ensure_ascii=False)
print(f"{a.sistema}: {len(S)} segmentos ({len(interna)} internos, {aneis} anéis fora) → {len(centros)} pedaços de centro → {len(todos)} trechos · {total} m")
for k, v in por.items():
    print(f"   {k:<34} {v}")
print("   mm medido (histograma):", dict(sorted(hist.items())))
print("   rótulos:", len(rotulos), dict(coer))
print("   fora da planta (detalhe/corte/vista, não somado):", {k: round(v, 2) for k, v in detalhes_m.items()})

if a.png:
    from PIL import Image, ImageDraw
    pix = page.get_pixmap(dpi=100)
    im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples).convert("L").point(lambda v: 200 + v // 5).convert("RGB")
    dr = ImageDraw.Draw(im)
    M = page.rotation_matrix
    k = 100 / 72
    corDN = {40: (0, 150, 0), 50: (0, 90, 255), 75: (255, 140, 0), 100: (220, 0, 0), 150: (120, 0, 160), None: (0, 0, 0)}
    for t in todos:
        p, q = (pymupdf.Point(*t["pts_pt"][0]) * M, pymupdf.Point(*t["pts_pt"][1]) * M)
        dr.line([(p.x * k, p.y * k), (q.x * k, q.y * k)], fill=corDN.get(t["diam"], (0, 0, 0)), width=3)
    im.save(a.png)
