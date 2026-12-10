"""Conferência do viário pelo DWG: a mesma rede, tirada da geometria do DWG (não do PDF), no formato da saída do motor.

1. Alinha o DWG às coordenadas do motor (m, página girada) por mínimos quadrados sobre os textos únicos que existem nos
   dois (origem da linha de base), com reflexão permitida; refina pela geometria (vértices do DWG × rede do motor).
2. Lê LINE, LWPOLYLINE, POLYLINE e ARC (corda) das camadas de tubo de cada sistema, no model space e dentro dos
   blocos (explodidos na posição de cada inserção; camada "0" herda a da inserção), só com a cor da camada.
3. Cada pedaço do DWG herda a classe (viário, ligação, fora, público) do pedaço do motor mais próximo do mesmo sistema
   (até 0,6 m); sem vizinho, "fora".
Saída: JSON no formato do motor (`trechos` com geom e classe) — medir depois com viario-medir-eixo.py, que aplica as
mesmas regras de eixo e de rótulo. Assim a diferença entre PDF e DWG mede só a extração da geometria.

Uso: viario-conferir-dwg.py ARQ.dxf MOTOR.json CFG.yaml SAIDA.json [--dados RAIZ] [--camadas SIS=CAM1,CAM2 ...]
     (ezdxf: ~/.local/share/dwg-tools/.venv/bin/python; o DXF sai de `ler-dwg converter`)
"""
import sys, os, json, math, re, argparse
from collections import Counter, defaultdict
import numpy as np, yaml, ezdxf, logging
logging.getLogger("ezdxf").setLevel(logging.ERROR)
import pymupdf

ap = argparse.ArgumentParser()
ap.add_argument("dxf"); ap.add_argument("motor"); ap.add_argument("cfg"); ap.add_argument("saida")
ap.add_argument("--dados", default=os.environ.get("MEP_VIARIO_DADOS", "."))
ap.add_argument("--camadas", action="append", default=[], help="SISTEMA=CAMADA1,CAMADA2 (padrão: as camadas da config)")
a = ap.parse_args()
dxf, motor, cfg, saida = (os.path.abspath(x) for x in (a.dxf, a.motor, a.cfg, a.saida))
os.chdir(a.dados)
J = json.load(open(motor)); C = yaml.safe_load(open(cfg))
pr = next(p for p in C["pranchas"] if os.path.basename(p["saida"]) == os.path.basename(motor)[:-5])
camadas = defaultdict(list)   # o mesmo sistema pode vir em mais de uma entrada (gás do Obra A: TUBO 25 e TUBO 40)
for s_ in pr["sistemas"]: camadas[s_["nome"]] += s_["camadas"]
for x in a.camadas:
    s_, cs = x.split("=", 1); camadas[s_] = cs.split(",")

# --- textos do PDF (origem da linha de base, coordenadas do motor)
doc = pymupdf.open(J["pdf"]); pg = doc[0]; M = pg.rotation_matrix; k = J.get("escala", 250) * 0.0254 / 72
P, cP = {}, Counter()
for b in pg.get_text("dict")["blocks"]:
    for l in b.get("lines", []):
        t = "".join(s["text"] for s in l["spans"]).strip()
        if t:
            o = pymupdf.Point(l["spans"][0]["origin"]) * M; cP[t] += 1; P[t] = (o.x * k, o.y * k)
D = ezdxf.readfile(dxf); msp = D.modelspace()
T = []
for e in msp.query("TEXT MTEXT"):
    t = (e.plain_text() if e.dxftype() == "MTEXT" else e.dxf.text).strip()
    T.append((t, e.dxf.insert.x, e.dxf.insert.y))
cD = Counter(x[0] for x in T)
par = [(P[t], (x, y)) for t, x, y in T if cD[t] == 1 and cP.get(t) == 1 and len(t) >= 4 and re.search(r"[A-Z]", t) and re.search(r"\d", t)]
A0 = np.array([q[1] for q in par]); B0 = np.array([q[0] for q in par])


def fit(A, B):
    best = None
    for refl in (1, -1):
        A2 = A * [1, refl]; ma, mb = A2.mean(0), B.mean(0); aa, bb = A2 - ma, B - mb
        U, S, Vt = np.linalg.svd(bb.T @ aa); Dg = np.diag([1, np.sign(np.linalg.det(U @ Vt))]); R = U @ Dg @ Vt
        s = (S * np.diag(Dg)).sum() / (aa ** 2).sum(); t = mb - s * R @ ma
        r = np.linalg.norm((s * (R @ A2.T)).T + t - B, axis=1)
        if best is None or np.median(r) < np.median(best[4]): best = (s, R, t, refl, r)
    return best


s, R, t, refl, r = fit(A0, B0); ok = r < 2.0; s, R, t, refl, r = fit(A0[ok], B0[ok])
tr = lambda X: (s * (R @ (np.asarray(X) * [1, refl]).T)).T + t
print(f"alinhamento por textos: {ok.sum()} pares · escala {s:.5f} · reflexão {refl} · resíduo mediano {np.median(r):.3f} m")

# --- geometria do DWG por sistema
def segs_de(e):
    ty = e.dxftype()
    if ty == "LINE":
        yield (e.dxf.start.x, e.dxf.start.y), (e.dxf.end.x, e.dxf.end.y)
    elif ty == "LWPOLYLINE":
        pts = [p[:2] for p in e.get_points("xy")]
        if e.closed: pts.append(pts[0])
        for i in range(len(pts) - 1): yield pts[i], pts[i + 1]
    elif ty == "POLYLINE":
        pts = [(v.dxf.location.x, v.dxf.location.y) for v in e.vertices]
        if e.is_closed: pts.append(pts[0])
        for i in range(len(pts) - 1): yield pts[i], pts[i + 1]
    elif ty == "ARC":
        c, rr = e.dxf.center, e.dxf.radius; a0, a1 = math.radians(e.dxf.start_angle), math.radians(e.dxf.end_angle)
        if a1 < a0: a1 += 2 * math.pi
        n = max(1, int((a1 - a0) * rr / 0.25)); angs = [a0 + (a1 - a0) * i / n for i in range(n + 1)]
        pts = [(c.x + rr * math.cos(q), c.y + rr * math.sin(q)) for q in angs]
        for i in range(n): yield pts[i], pts[i + 1]


def casa(ly, alvo):
    return ly == alvo or ly.endswith("$" + alvo) or ly.endswith("|" + alvo)


def explode(ents, ly_pai=None, cor_pai=None, prof=0):
    """Entidades do model space e de dentro dos blocos (recursivo, na posição de cada inserção). Camada "0" dentro do
    bloco herda a camada da inserção, como no AutoCAD."""
    for e in ents:
        ly = e.dxf.layer
        if ly == "0" and ly_pai: ly = ly_pai
        cor = e.dxf.get("color", 256)
        if cor == 0: cor = cor_pai if cor_pai is not None else 256           # BYBLOCK
        if e.dxftype() == "INSERT" and prof < 6:
            try:
                yield from explode(e.virtual_entities(), ly, cor, prof + 1)
            except Exception:
                continue
        else:
            yield ly, cor, e


# só a cor da camada (BYLAYER ou a mesma ACI): no PDF o motor lê o sistema pela cor; linha com cor própria na camada
# do tubo (cinza de referência, muro, canaleta) não é o tubo
cor_camada = {l.dxf.name: abs(l.dxf.color) for l in D.layers}
bruto = defaultdict(list); fora_cor = Counter()
for ly, cor, e in explode(msp):
    for sis, cs in camadas.items():
        if any(casa(ly, c) for c in cs):
            ok_cor = cor == 256 or cor == cor_camada.get(ly)
            for p, q in segs_de(e):
                if math.dist(p, q) <= 0.01: continue
                if ok_cor: bruto[sis].append((p, q))
                else: fora_cor[(sis, cor)] += math.dist(p, q)
for (sis, cor), m in sorted(fora_cor.items()):
    print(f"  {sis:10s} {m:8.1f} m de linha com cor própria (ACI {cor}) na camada do tubo: fora")

# linhas repetidas no CAD (uma sobre a outra) somam duas vezes: união geométrica em grade de 2 cm, como no motor
from shapely import set_precision
from shapely.geometry import MultiLineString
from shapely.ops import unary_union
for sis in list(bruto):
    u = unary_union(set_precision(MultiLineString([list(x) for x in bruto[sis]]), 0.02))
    gs = [u] if u.geom_type == "LineString" else list(getattr(u, "geoms", []))
    antes = sum(math.dist(p, q) for p, q in bruto[sis])
    bruto[sis] = [(c[i], c[i + 1]) for g in gs if g.geom_type == "LineString" for c in [list(g.coords)] for i in range(len(c) - 1) if c[i] != c[i + 1]]
    print(f"  {sis:10s} união: {antes:8.1f} → {sum(math.dist(p, q) for p, q in bruto[sis]):8.1f} m de linha")

# --- refino pela geometria: deslocamento mediano dos vértices do DWG até a rede do motor
mot = defaultdict(list)
for x in J["trechos"]:
    for g in x["geom"]: mot[x["sistema"]].append((g, x["classe"]))
def ponto_seg(pts, G):
    a = G[:, :2]; b = G[:, 2:]; v = b - a; L2 = (v ** 2).sum(1) + 1e-12
    res = []
    for p in pts:
        tt = np.clip(((p - a) * v).sum(1) / L2, 0, 1); proj = a + v * tt[:, None]; d = np.hypot(*(proj - p).T); i = d.argmin()
        res.append((d[i], proj[i] - p, i))
    return res
amostra = []
for sis, L in bruto.items():
    if sis not in mot or not L: continue
    G = np.array([g for g, _ in mot[sis]]); pts = tr([p for p, _ in L[:: max(1, len(L) // 300)]])
    amostra += [(d, off) for d, off, _ in ponto_seg(pts, G) if d < 0.6]
if amostra:
    off = np.median(np.array([o for _, o in amostra]), axis=0); t = t + off
    print(f"refino pela geometria: deslocamento {off.round(3).tolist()} m · distância mediana antes {np.median([d for d, _ in amostra]):.3f} m")

# --- classe pelo pedaço do motor mais próximo e saída no formato do motor
trechos = []; resumo = Counter()
for sis, L in bruto.items():
    if sis not in mot: continue
    G = np.array([g for g, _ in mot[sis]]); cls = [c for _, c in mot[sis]]
    mids = np.array([g[:2] for g in G]) * 0 + (G[:, :2] + G[:, 2:]) / 2
    grade = defaultdict(list)   # cada segmento do motor em TODAS as células de 2 m que ele atravessa (não só a do meio)
    for i, g in enumerate(G):
        for gx in range(int(min(g[0], g[2]) // 2) - 1, int(max(g[0], g[2]) // 2) + 2):
            for gy in range(int(min(g[1], g[3]) // 2) - 1, int(max(g[1], g[3]) // 2) + 2):
                grade[(gx, gy)].append(i)
    por_classe = defaultdict(list)
    # pedaços de até 0,5 m: linha longa do DWG cruza a borda do viário e não pode herdar uma classe só
    Lp = []
    for p, q in L:
        n_ = max(1, int(math.ceil(math.dist(p, q) / 0.5)))
        for i in range(n_):
            Lp.append(((p[0] + (q[0] - p[0]) * i / n_, p[1] + (q[1] - p[1]) * i / n_), (p[0] + (q[0] - p[0]) * (i + 1) / n_, p[1] + (q[1] - p[1]) * (i + 1) / n_)))
    X = tr([p for p, _ in Lp]); Y = tr([q for _, q in Lp])
    dists = []
    for p, q in zip(X, Y):
        m_ = (p + q) / 2; cand = list(set(grade.get((int(m_[0] // 2), int(m_[1] // 2)), [])))
        c = "fora"
        if cand:
            Gc = G[cand]; a_ = Gc[:, :2]; b_ = Gc[:, 2:]; v = b_ - a_; L2 = (v ** 2).sum(1) + 1e-12
            tt = np.clip(((m_ - a_) * v).sum(1) / L2, 0, 1); d = np.hypot(*(a_ + v * tt[:, None] - m_).T); i = d.argmin()
            if d[i] <= 0.6: c = cls[cand[i]]; dists.append(d[i])
        por_classe[c].append([round(float(p[0]), 3), round(float(p[1]), 3), round(float(q[0]), 3), round(float(q[1]), 3)])
        resumo[(sis, c)] += math.dist(p, q)
    for c, gs in por_classe.items():
        trechos.append({"sistema": sis, "classe": c, "metros": round(sum(math.dist(g[:2], g[2:]) for g in gs), 2), "mult": 1,
                        "material": "", "dn": 0, "fonte_rotulo": "sem rotulo", "rotulo": "", "trecho": 0, "geom": gs})
    print(f"  {sis:10s} DWG {sum(math.dist(p, q) for p, q in L):8.1f} m de linha · distância mediana à rede do PDF {np.median(dists) if dists else float('nan'):.3f} m · "
          + " · ".join(f"{c} {resumo[(sis, c)]:.0f}" for c in ("viario", "ligacao", "fora", "publico") if resumo[(sis, c)]))
json.dump({"pdf": J["pdf"], "escala": J.get("escala", 250), "origem": "DWG " + os.path.basename(dxf),
           "alinhamento": {"escala": s, "reflexao": refl, "residuo_textos_m": float(np.median(r))}, "trechos": trechos},
          open(saida, "w"), ensure_ascii=False)
print("gravado:", saida)
