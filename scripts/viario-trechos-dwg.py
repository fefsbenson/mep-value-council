"""Esgoto, gordura e pluvial do viário levantados TRECHO A TRECHO, de caixa a caixa, pelo DWG.

Origem (14/10/2026, respostas do operador ao caderno de dúvidas do Obra A):
  - "uma interligação de uma caixa para a outra sempre será uma única bitola" (N01: o trecho BL→BL era C.S. Ø400 com o
    rótulo em cima; o motor punha Ø300 num pedaço pela largura);
  - "isso é uma caixa", "você tracejou as quinas da BL", "as pontinhas dos tubos dentro das caixas": linha de desenho
    de caixa (BL, PV, CEG) não é tubo;
  - o L41 (C.A. Ø800) saiu 9,1 m e o tubo desenhado tem 10,36 m: no PDF o EIXO é tracejado (pedaços de 0,5 m com vão
    de 0,1 m) e a medição pelo eixo somava só os pedaços.
No DWG o eixo de cada tubo é UMA linha (tipo de linha CEN*), e cada caixa é um bloco (centro e contorno exatos). Aqui:
  1. alinha o DWG à página do motor (textos comuns + refino pela geometria, como viario-conferir-dwg.py);
  2. eixos = linhas CEN* das camadas de tubo do sistema (fora dos blocos de conexão); caixas = blocos e círculos das
     camadas de caixa; o eixo é cortado no contorno das caixas (nada dentro da caixa conta);
  3. trecho = eixo contínuo entre caixas/junções (linemerge); o rótulo vem da LINHA DE CHAMADA do CAD (LEADER: a ponta
     no tubo) ou do texto paralelo ao lado do tubo; o trecho inteiro recebe o Ø e o material do rótulo;
  4. trecho sem rótulo: Ø pela largura entre as bordas (vai para o caderno de dúvidas);
  5. classe de cada ponto pela rede do motor (viário, ligação, fora), como na conferência.
Comprimento = eixo desenhado, de parede a parede das caixas (como o operador mede na escala; o centro a centro dá
~0,8 m a mais por trecho de PV a PV — `--centro` soma isso).
Saída: JSON no formato de viario-medir-eixo.py (sistemas → pontos a cada 0,25 m), para viario-planilha.py.

Uso: viario-trechos-dwg.py ARQ.dxf MOTOR.json CFG.yaml SAIDA.json [--dados RAIZ] [--sistemas ESGOTO,GORDURA,PLUVIAL]
     [--junta MEDICAO_PDF.json]  (copia os demais sistemas da medição do PDF para a saída)
"""
import sys, os, json, math, re, argparse, logging
from collections import Counter, defaultdict
import numpy as np, yaml, ezdxf, pymupdf, cv2
from ezdxf import bbox as ebbox
from shapely.geometry import LineString, MultiLineString, Point, Polygon, box
from shapely.ops import linemerge, unary_union
from shapely.strtree import STRtree
logging.getLogger("ezdxf").setLevel(logging.ERROR)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from levantar_viario import ROT, mascara_predios   # noqa: E402
from viario import Prancha                          # noqa: E402
from mascara import RES                             # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("dxf"); ap.add_argument("motor"); ap.add_argument("cfg"); ap.add_argument("saida")
ap.add_argument("--dados", default=".")
ap.add_argument("--sistemas", default="ESGOTO,GORDURA,PLUVIAL")
ap.add_argument("--junta", default="", help="medição do PDF de onde copiar os sistemas que não são medidos aqui")
ap.add_argument("--centro", action="store_true", help="medir de centro a centro das caixas (soma o trecho dentro da caixa)")
ap.add_argument("--passo", type=float, default=0.25)
ap.add_argument("--regra-predio-em", default="", help="JSON com caixas [x0,y0,x1,y1] (m) onde vale a regra do lado do prédio; fora delas, só a marcação de viário (Obra P2: só no recuo dos prédios que o operador respondeu 'não entram')")
ap.add_argument("--eixo-pelas-bordas", default="", help="sistemas (ex.: ESGOTO) em que o tubo sem linha de centro ganha o eixo pelo par de bordas (Obra P2: coletor ocre só com bordas)")
ap.add_argument("--aceita", action="append", default=[], help="SISTEMA=REGEX: rótulo a mais aceito (como em viario-medir-eixo.py)")
a = ap.parse_args()
dxf, motor, cfg, saida = (os.path.abspath(x) for x in (a.dxf, a.motor, a.cfg, a.saida))
junta = os.path.abspath(a.junta) if a.junta else ""
os.chdir(a.dados)
J = json.load(open(motor)); C = yaml.safe_load(open(cfg))
pr = next(p for p in C["pranchas"] if os.path.basename(p["saida"]) == os.path.basename(motor)[:-5])
CS = {s["nome"]: s for s in pr["sistemas"]}
ALVO = [s for s in a.sistemas.split(",") if s in CS]

# ---------------- alinhamento DWG → página do motor (m, página girada)
doc = pymupdf.open(J["pdf"]); pg = doc[0]; MR = pg.rotation_matrix; k = J.get("escala", 250) * 0.0254 / 72
Ptx, cP = {}, Counter()
for b in pg.get_text("dict")["blocks"]:
    for l in b.get("lines", []):
        t = "".join(s["text"] for s in l["spans"]).strip()
        if t: o = pymupdf.Point(l["spans"][0]["origin"]) * MR; cP[t] += 1; Ptx[t] = (o.x * k, o.y * k)
D = ezdxf.readfile(dxf); msp = D.modelspace()


def texto(e):
    t = e.plain_text() if e.dxftype() == "MTEXT" else e.dxf.text
    return re.sub(r"%%[cC]", "Ø", t).replace("\n", " ").strip()


TX = [(texto(e), e) for e in msp.query("TEXT MTEXT")]
cD = Counter(t for t, _ in TX)
par = [(Ptx[t], (e.dxf.insert.x, e.dxf.insert.y)) for t, e in TX if cD[t] == 1 and cP.get(t) == 1 and len(t) >= 4 and re.search(r"[A-Z]", t) and re.search(r"\d", t)]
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


s_, R_, t_, refl, r_ = fit(A0, B0); ok = r_ < 2.0; s_, R_, t_, refl, r_ = fit(A0[ok], B0[ok])
tr = lambda X: (s_ * (R_ @ (np.asarray(X, float).reshape(-1, 2) * [1, refl]).T)).T + t_
ang_tr = lambda ang: (lambda v: math.atan2(v[1], v[0]))(R_ @ (np.array([math.cos(ang), math.sin(ang)]) * [1, refl]))
print(f"alinhamento por textos: {ok.sum()} pares · escala {s_:.5f} · resíduo mediano {np.median(r_):.3f} m")

ltl = {l.dxf.name: (l.dxf.linetype or "") for l in D.layers}
def eh_eixo(e):
    lt = e.dxf.get("linetype", "BYLAYER")
    if lt.upper() in ("BYLAYER", ""): lt = ltl.get(e.dxf.layer, "")
    return lt.upper().startswith("CEN")


def pontos(e):
    ty = e.dxftype()
    if ty == "LINE": return [(e.dxf.start.x, e.dxf.start.y), (e.dxf.end.x, e.dxf.end.y)]
    if ty == "LWPOLYLINE":
        p = [q[:2] for q in e.get_points("xy")]
        return p + [p[0]] if e.closed else p
    if ty == "ARC":
        c, rr = e.dxf.center, e.dxf.radius; a0, a1 = math.radians(e.dxf.start_angle), math.radians(e.dxf.end_angle)
        if a1 < a0: a1 += 2 * math.pi
        n = max(2, int((a1 - a0) * rr / 0.1)); return [(c.x + rr * math.cos(a0 + (a1 - a0) * i / n), c.y + rr * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
    return []


def casa(ly, alvo): return ly == alvo or ly.endswith("$" + alvo) or ly.endswith("|" + alvo)


# ---------------- geometria por sistema (model space; blocos de conexão ficam de fora do eixo)
eixos, bordas, caixas_g = defaultdict(list), defaultdict(list), defaultdict(list)
for e in msp.query("LINE LWPOLYLINE ARC"):
    for sis in ALVO:
        cams = CS[sis]["camadas"] + [c + "-CEN" for c in CS[sis]["camadas"]]
        if any(casa(e.dxf.layer, c) for c in cams):
            p = pontos(e)
            if len(p) < 2: continue
            g = LineString(tr(p))
            if g.length < 0.01: continue
            (eixos if eh_eixo(e) else bordas)[sis].append(g)
for sis in ALVO:
    for e in msp.query("INSERT CIRCLE"):
        if not any(casa(e.dxf.layer, c) for c in CS[sis].get("caixas", [])): continue
        if e.dxftype() == "CIRCLE":
            c = tr([(e.dxf.center.x, e.dxf.center.y)])[0]; caixas_g[sis].append((Point(c).buffer(e.dxf.radius * s_), e.dxf.layer, "círculo")); continue
        try:
            ext = ebbox.extents(e.virtual_entities(), fast=True)
            if not ext.has_data: continue
            q = tr([(ext.extmin.x, ext.extmin.y), (ext.extmax.x, ext.extmin.y), (ext.extmax.x, ext.extmax.y), (ext.extmin.x, ext.extmax.y)])
            caixas_g[sis].append((Polygon(q), e.dxf.layer, e.dxf.name))
        except Exception:
            continue

# refino: deslocamento mediano dos vértices de eixo do DWG até a rede do motor (mesmo sistema)
mot = defaultdict(list)
for x in J["trechos"]:
    for g in x["geom"]: mot[x["sistema"]].append((LineString([g[:2], g[2:]]), x["classe"]))
desl = []
for sis in ALVO:
    if not mot[sis] or not eixos[sis]: continue
    arv = STRtree([g for g, _ in mot[sis]])
    for g in eixos[sis][:: max(1, len(eixos[sis]) // 400)]:
        p = Point(g.coords[0]); i = arv.nearest(p); q = mot[sis][i][0]
        d = q.distance(p)
        if d < 0.6:
            pr_ = q.interpolate(q.project(p)); desl.append((pr_.x - p.x, pr_.y - p.y))
off = np.median(np.array(desl), axis=0) if desl else np.zeros(2)
from shapely import affinity
if desl:
    t_ = t_ + off
    for dd in (eixos, bordas):
        for sis in dd: dd[sis] = [affinity.translate(g, *off) for g in dd[sis]]
    for sis in caixas_g: caixas_g[sis] = [(affinity.translate(g, *off), l, n) for g, l, n in caixas_g[sis]]
    print(f"refino pela geometria: deslocamento {np.round(off, 3).tolist()} m")

# ---------------- rótulos: textos aceitos + linhas de chamada (LEADER)
def aceito(sis, t):
    cs = CS[sis]
    return any(re.search(p, t, re.I) for p in cs.get("rotulos_aceitos", [".*"]) + [x.split("=", 1)[1] for x in a.aceita if x.split("=", 1)[0] == sis]) and \
        not any(re.search(p, t, re.I) for p in cs.get("rotulos_recusados", []))
ROTS = []   # (texto, centro, ângulo)
for t, e in TX:
    m = ROT.search(t)
    if not m: continue
    c = tr([(e.dxf.insert.x, e.dxf.insert.y)])[0] + off
    ang = math.radians(e.dxf.get("rotation", 0)) if e.dxftype() == "TEXT" else math.atan2(*reversed(tuple(e.dxf.get("text_direction", (1, 0, 0)))[:2]))
    # centro do texto: insert + metade do comprimento na direção do texto (TEXT alinhado à esquerda)
    alt = e.dxf.get("height", 0.25) if e.dxftype() == "TEXT" else e.dxf.get("char_height", 0.25)
    larg = len(t) * (alt or 0.25) * 0.8 if e.dxftype() == "TEXT" else 0.0   # MTEXT: o insert já costuma ser o centro/canto
    dv = R_ @ (np.array([math.cos(ang), math.sin(ang)]) * [1, refl])
    ROTS.append({"t": t, "m": m, "c": c + dv * larg / 2 * (1 if e.dxftype() == "TEXT" else 1), "u": dv, "ins": c})
LEAD = []
for e in msp.query("LEADER"):
    v = [tuple(p)[:2] for p in e.vertices]
    if len(v) >= 2: LEAD.append(tr(v) + off)


def rotulo_de(txt_c):
    """Rótulo de texto mais perto da ponta final de uma chamada (até 1,5 m)."""
    best = None
    for r in ROTS:
        d = min(np.linalg.norm(r["ins"] - txt_c), np.linalg.norm(r["c"] - txt_c))
        if d <= 1.5 and (best is None or d < best[0]): best = (d, r)
    return best[1] if best else None


def mat_de(m):
    mat = (m.group(2) or m.group(4) or "").upper().replace(" ", "")
    return {"COLETOROCRE": "OCRE", "C.S.": "CS", "C.A.": "CA", "TUBODRENO": "DRENO"}.get(mat, mat)


def dn_largura(w):
    DNS = [40, 50, 75, 100, 150, 200, 250, 300, 400, 500, 600, 800, 1000]
    if w is None: return None
    d = min(DNS, key=lambda x: abs(x / 1000 - w))
    return d if abs(d / 1000 - w) <= max(0.025, 0.2 * d / 1000) else None


# ---------------- tipo de cada caixa pelo rótulo do CAD (chamada que aponta para ela, ou texto ao lado)
RX_CX = re.compile(r"^\s*(PVAP|PVES|PV|BL|CIE|CEG|CE|CGC|CG|CI|CS)[\.\s\d]", re.I)
RUA = {"PVAP", "PVES", "PV", "BL"}
CXT = []   # (tipo, ponto)
for txt_, e in TX:
    m = RX_CX.match(txt_ + " ")
    if m: CXT.append((m.group(1).upper(), (tr([(e.dxf.insert.x, e.dxf.insert.y)])[0] + off)))


# O texto da chamada pela CAIXA do texto no PDF (exata), não pelo ponto de inserção do DWG: a ponta da chamada
# "GIT=637,86" do PVAP.02 ficava a 1,2 m da inserção de um "CIE60" e a 2,1 m da do próprio GIT. Cotas ("638,85",
# "1,40") ficam entre o nome da caixa e a ponta: não contam como "o texto da chamada".
TODOS = []
for b in pg.get_text("dict")["blocks"]:
    for l in b.get("lines", []):
        t0 = " ".join(s["text"] for s in l["spans"]).strip()
        if t0 and not re.fullmatch(r"[\d\s,\.]+", t0):
            r = pymupdf.Rect(l["bbox"]) * MR; TODOS.append((t0, (r.x0 * k, r.y0 * k, r.x1 * k, r.y1 * k)))


class _Arv:
    def __init__(s, B): s.B = np.array(B)
    def query(s, p):
        x, y = p; B = s.B
        dx = np.maximum(np.maximum(B[:, 0] - x, 0), x - B[:, 2]); dy = np.maximum(np.maximum(B[:, 1] - y, 0), y - B[:, 3])
        d = np.hypot(dx, dy); i = int(d.argmin()); return float(d[i]), i
    def perto(s, p, r):
        x, y = p; B = s.B
        dx = np.maximum(np.maximum(B[:, 0] - x, 0), x - B[:, 2]); dy = np.maximum(np.maximum(B[:, 1] - y, 0), y - B[:, 3])
        d = np.hypot(dx, dy); ii = np.nonzero(d <= r)[0]
        return sorted((float(d[i]), int(i)) for i in ii)


ARV_TXT = _Arv([c for _, c in TODOS])


def nome_da_chamada(v):
    """Nome de caixa da chamada (PVAP, BL, CE...) ou None: primeiro texto não numérico perto da ponta final, pulando
    rótulo de tubo; cota (GIT=, Q=) antes = chamada de cota."""
    for d_, i_ in ARV_TXT.perto(v[-1], 2.0):
        t0 = TODOS[i_][0]
        if ROT.search(t0): continue
        m = RX_CX.match(t0 + " ")
        return m.group(1).upper() if m else None
    return None


# Nó de caixa pela PONTA da chamada com nome de caixa: no Obra P2 várias BLs são desenhadas com linhas soltas (não são
# bloco nem círculo) — a única marca certa da caixa é a chamada "BL" apontando para ela.
NOS = []
for v in LEAD:
    tp_ = nome_da_chamada(v)
    if tp_: NOS.append((tp_, Point(v[0])))


def tipo_caixa(poly, nome_bloco):
    if "C69CD526A" in nome_bloco: return "BL"          # bloco "BOCA LEÃO"
    # a ponta da chamada costuma cair no ANEL externo do PV (PVAP.02: 0,53 m do bloco cx60): até 0,8 m; entre várias
    # chamadas (cota de fundo, GIT...), vale a de ponta mais perto que traz rótulo de caixa
    # O texto da chamada é o texto MAIS PERTO da ponta final, de qualquer tipo: a chamada de cota ("GIT=637,86") que
    # sai do PVAP.02 terminava a 2 m de um "CIE60" e tipava o PV como CIE.
    cand = []
    for v in LEAD:
        dp = poly.distance(Point(v[0]))
        if dp <= 0.8:
            # textos a até 2 m da ponta, do mais perto ao mais longe: rótulo de TUBO ("C.S. Ø400", que fica junto da
            # ponta da chamada do PVAP.02) é pulado; o primeiro nome de caixa vale; outro texto antes (GIT=, Q=) diz
            # que a chamada é de cota, não de nome
            for d_, i_ in ARV_TXT.perto(v[-1], 2.0):
                t0 = TODOS[i_][0]
                if ROT.search(t0): continue
                m = RX_CX.match(t0 + " ")
                if m: cand.append((dp, m.group(1).upper()))
                break
    if cand: return min(cand)[1]
    best = None
    for tp, c in CXT:
        d = poly.distance(Point(c))
        if d <= 2.5 and (best is None or d < best[0]): best = (d, tp)
    return best[1] if best else "?"


res = {"motor": motor, "pdf": J["pdf"], "origem": "DWG " + os.path.basename(dxf), "sistemas": {}, "interno_m": {}, "alem_da_caixa_m": {},
       "metodo": "trecho de caixa a caixa pelo eixo do DWG (viario-trechos-dwg.py)"}
P = Prancha(J["pdf"], J.get("escala", 250))
PRED = mascara_predios(P, pr.get("predios")) if pr.get("predios") else None
if PRED is not None:
    r0 = max(1, int(0.5 / RES)); PRED = cv2.erode(PRED, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r0 + 1, 2 * r0 + 1)))
def interno(x, y):
    if PRED is None: return False
    i, j = int(y / RES), int(x / RES)
    return 0 <= i < PRED.shape[0] and 0 <= j < PRED.shape[1] and PRED[i, j] > 0


def eixo_das_bordas(sis, cx):
    """Tubo desenhado SÓ com as duas bordas, sem linha de centro (coletor ocre Ø150 do Obra P2 junto à Torre 8): o eixo
    sai do meio do par de bordas paralelas (largura 0,05–0,85 m), só onde não há eixo CEN perto, fora das caixas e
    longe (> 1,5 m) da ponta de chamada de BL/PV (linhas do desenho da caixa não viram tubo). Um eixo por par: só a
    borda que tem o par à ESQUERDA gera o eixo."""
    B = [g for g in bordas[sis] if g.length >= 0.5]
    if not B: return []
    arv = STRtree(B); arv_e = STRtree(eixos[sis]) if eixos[sis] else None
    nos_cx = [p_ for tp_, p_ in NOS if tp_ in ("BL", "PV", "PVAP", "PVES")]
    novos = []
    for g in B:
        c = list(g.coords)
        for a0, b0 in zip(c, c[1:]):
            v = np.array([b0[0] - a0[0], b0[1] - a0[1]]); L = np.linalg.norm(v)
            if L < 0.5: continue
            u = v / L; n = np.array([-u[1], u[0]]); meio = []
            for s in np.arange(0.125, L, 0.25):
                p = np.array(a0) + u * s; P0 = Point(*p); best = None
                for j in arv.query(P0.buffer(0.9)):
                    h = B[j]
                    if h is g: continue
                    q = h.interpolate(h.project(P0)); d = np.array([q.x - p[0], q.y - p[1]])
                    o = d @ n
                    if 0.05 <= o <= 0.85 and abs(d @ u) < 0.03 and (best is None or o < best): best = o
                if best is None: meio.append(None); continue
                m = p + n * best / 2; M_ = Point(*m)
                # eixo verdadeiro a até a largura do par + 0,3 m: o par é parede-parede de um tubo de concreto (parede
                # dupla) que já tem eixo — não cria tubo falso ao lado
                if arv_e is not None and any(eixos[sis][k].distance(M_) <= best + 0.3 for k in arv_e.query(M_.buffer(best + 0.3))):
                    meio.append(None); continue
                if (cx is not None and cx.buffer(0.1).contains(M_)) or any(M_.distance(p_) <= 1.5 for p_ in nos_cx):
                    meio.append(None); continue
                meio.append(tuple(m))
            run = []
            for m in meio + [None]:
                if m is not None: run.append(m); continue
                if len(run) >= 4: novos.append(LineString(run))
                run = []
    return novos


for sis in ALVO:
    cx = unary_union([g for g, _, _ in caixas_g[sis]]) if caixas_g[sis] else None
    sint = eixo_das_bordas(sis, cx) if sis in a.eixo_pelas_bordas.split(",") else []
    if sint:
        print(f"{sis:8s} eixo tirado das bordas (tubo sem linha de centro): {sum(g.length for g in sint):.1f} m")
        eixos[sis] = eixos[sis] + sint
    u = linemerge(unary_union(eixos[sis])) if eixos[sis] else None
    if u is None: continue
    linhas = [u] if u.geom_type == "LineString" else list(u.geoms)
    dentro_caixa = 0.0; tre = []
    # caixa: sai o eixo INTEIRO dentro do contorno (as "pontinhas" dentro do PV/BL) e o que atravessa o MIOLO dela
    # (contorno recuado 0,15 m); a ponta do tubo que entra no anel do PV fica — o operador mede o tubo desenhado (L41:
    # 10,36 m de parede a parede; cortar pelo contorno inteiro dava 9,62 m)
    cx_cheio = cx.buffer(0.05) if cx is not None else None
    cx_miolo = cx.buffer(-0.15) if cx is not None else None
    for g in linhas:
        if cx is not None:
            if g.within(cx_cheio): dentro_caixa += g.length; continue
            fora = g.difference(cx_miolo) if not cx_miolo.is_empty else g
            partes = [fora] if fora.geom_type == "LineString" else [x for x in getattr(fora, "geoms", []) if x.geom_type == "LineString"]
            for x in partes:
                if x.within(cx_cheio): partes = [y for y in partes if y is not x]
            dentro_caixa += g.length - sum(x.length for x in partes)
        else:
            partes = [g]
        tre += [p for p in partes if p.length >= 0.2]   # trecho real nunca tem < 0,2 m (14 pedaços de 0,1 m eram o desenho de uma junção)
    # eixo DUPLICADO no CAD (duas linhas de centro a 5 cm uma da outra — N07 do Obra P2: a de cima com o rótulo PVCR
    # Ø150, a de baixo "Ø75 pela largura", tubo contado duas vezes): trecho com ≥ 80 % do comprimento a até 0,12 m de
    # outro já aceito sai
    tre.sort(key=lambda g: -g.length)
    aceitos = []
    for g in tre:
        if aceitos:
            perto_ = unary_union([h for h in aceitos if h.distance(g) <= 0.12])
            if not perto_.is_empty and g.intersection(perto_.buffer(0.12)).length >= 0.8 * g.length:
                continue
        aceitos.append(g)
    dup = sum(g.length for g in tre) - sum(g.length for g in aceitos)
    if dup > 0.01: print(f"{sis:8s} eixo duplicado no desenho (contado uma vez só): {dup:.1f} m")
    tre = aceitos
    # bordas para a largura desenhada
    arv_b = STRtree(bordas[sis]) if bordas[sis] else None
    # rótulos: chamada (ponta do LEADER a até 0,6 m do trecho) e texto paralelo ao lado (até 1,5 m, dentro da extensão)
    arv_t = STRtree(tre)
    lab = defaultdict(list)
    # chamada de tubo: o texto pela CAIXA do texto no PDF (como nas caixas); cota e nome de caixa no caminho = não é
    # chamada de tubo
    for v in LEAD:
        r = None
        for d_, i_ in ARV_TXT.perto(v[-1], 1.5):
            t0 = TODOS[i_][0]; m0 = ROT.search(t0)
            if m0: r = {"t": t0, "m": m0}
            break
        if not r or not aceito(sis, r["t"]): continue
        p = Point(v[0]); i = arv_t.nearest(p)
        if tre[i].distance(p) <= 0.6: lab[i].append(("chamada", r))
    for r in ROTS:
        if not aceito(sis, r["t"]): continue
        p = Point(r["c"]); cands = arv_t.query(p.buffer(1.6))
        best = None
        for i in cands:
            g = tre[i]; d = g.distance(p)
            if d > 1.5: continue
            s0 = g.project(p); a_ = g.interpolate(max(0, s0 - 0.3)); b_ = g.interpolate(min(g.length, s0 + 0.3))
            vt = np.array([b_.x - a_.x, b_.y - a_.y]); nv = np.linalg.norm(vt)
            if nv < 1e-6 or abs(vt @ r["u"]) / nv < 0.9: continue
            if s0 <= 0.01 or s0 >= g.length - 0.01: continue     # o texto tem de estar ao lado do trecho, não além da ponta
            if best is None or d < best[0]: best = (d, i)
        if best: lab[best[1]].append(("paralelo", r))
    def largura_de(g):
        """Largura desenhada: distância do meio do trecho às bordas paralelas mais próximas (dos dois lados)."""
        if arv_b is None: return None
        mid = g.interpolate(0.5, normalized=True)
        s0 = g.project(mid); a_ = g.interpolate(max(0, s0 - 0.2)); b_ = g.interpolate(min(g.length, s0 + 0.2))
        vt = np.array([b_.x - a_.x, b_.y - a_.y]); vt = vt / (np.linalg.norm(vt) or 1); n = np.array([-vt[1], vt[0]])
        lados = {1: [], -1: []}
        for j in arv_b.query(mid.buffer(0.7)):
            bj = bordas[sis][j]; q = bj.interpolate(bj.project(mid)); dv = np.array([q.x - mid.x, q.y - mid.y])
            o = dv @ n
            if 0.02 < abs(o) < 0.65 and abs(dv @ vt) < 0.05: lados[1 if o > 0 else -1].append(abs(o))
        return min(lados[1]) + min(lados[-1]) if lados[1] and lados[-1] else None
    LARG = [largura_de(g) for g in tre]; DNL = [dn_largura(w) for w in LARG]
    # chamada só vale se o Ø bater com a largura desenhada: a ponta da chamada "OCRE Ø200" do tubo que chega ao PVAP.06
    # caía no trecho C.S. Ø400 do lado (N23 do Obra P2). Texto ao longo do tubo vale mesmo contra a largura (L38 do Obra A:
    # rótulo C.S. Ø400 em tubo desenhado com largura de Ø300 — o operador confirmou o rótulo). O filtro vem ANTES da
    # herança: a chamada descartada deixava o trecho sem rótulo e sem herdar (N03 do Obra P2, C.S. Ø400 do pedaço de cima)
    for i in range(len(tre)):
        lab[i] = [(k_, r) for k_, r in lab.get(i, []) if not (k_ == "chamada" and DNL[i] and int(r["m"].group(3)) != DNL[i])]
        if not lab[i]: del lab[i]
    # "uma interligação de uma caixa para a outra sempre será uma única bitola": pedaço sem rótulo herda do pedaço
    # rotulado que CONTINUA em linha (|cos| ≥ 0,95) por uma junção sem caixa (tê de ramal, curva de desenho)
    def direcao(g, na_ponta):
        c = list(g.coords); a_, b_ = (c[0], c[1]) if na_ponta == 0 else (c[-1], c[-2])
        v = np.array([b_[0] - a_[0], b_[1] - a_[1]]); return v / (np.linalg.norm(v) or 1)
    herda = {}
    mudou = True
    while mudou:
        mudou = False
        for i, g in enumerate(tre):
            if lab.get(i) or i in herda: continue
            # até 0,4 m: o tubo é desenhado INTERROMPIDO onde outro passa por cima (C.S. Ø400 do PVAP.03: vão de 0,27 m
            # no cruzamento com o PVCR Ø150) — vale se os dois pedaços estão em linha e o vão está na direção do tubo
            for k_, pt in ((0, Point(g.coords[0])), (1, Point(g.coords[-1]))):
                for j in arv_t.query(pt.buffer(0.4)):
                    if j == i or not (lab.get(j) or j in herda): continue
                    h = tre[j]
                    for k2, pt2 in ((0, Point(h.coords[0])), (1, Point(h.coords[-1]))):
                        d_ = pt.distance(pt2); dg = direcao(g, k_)
                        vao = np.array([pt2.x - pt.x, pt2.y - pt.y]) / (d_ or 1)
                        if d_ <= 0.4 and dg @ direcao(h, k2) <= -0.95 and (d_ < 0.05 or vao @ dg <= -0.9):
                            herda[i] = j; mudou = True; break
                    if i in herda: break
                if i in herda: break
    if os.environ.get("MVC_DEBUG_HERDA"):
        for i_ in map(int, os.environ["MVC_DEBUG_HERDA"].split(",")):
            if i_ < len(tre): print("  [herda]", sis, i_, "lab", [r["t"] for _, r in lab.get(i_, [])], "herda de", herda.get(i_), [round(v, 2) for v in tre[i_].coords[0]], [round(v, 2) for v in tre[i_].coords[-1]])
    def lab_de(i):
        seen = set()
        while i in herda and i not in seen: seen.add(i); i = herda[i]
        return lab.get(i, [])
    pts = []; resumo = Counter(); conflitos = 0
    for i, g in enumerate(tre):
        larg, dnl = LARG[i], DNL[i]
        L = lab.get(i) or lab_de(i)
        dns = Counter((r["m"].group(3), mat_de(r["m"])) for _, r in L)
        if dns:
            # dois rótulos no mesmo trecho (o do tubo e a chamada de um ramal que chega nele): vale o que bate com a
            # LARGURA desenhada do tubo (trecho 105: largura Ø400, "C.S. Ø400" e "PVCR Ø150"); senão, o mais repetido
            bate = [(c_, k_) for k_, c_ in dns.items() if dnl and int(k_[0]) == dnl]
            (dn, mat) = max(bate)[1] if bate else dns.most_common(1)[0][0]; dn = int(dn)
            if len({d for d, _ in dns}) > 1 and not bate: conflitos += 1
            if len({d for d, _ in dns}) > 1 and not bate and os.environ.get("MVC_DEBUG_CONFLITO"):
                print("  [conflito]", sis, i, round(g.length, 1), dict(dns), "largura", dnl, "escolhido", dn, [round(v, 1) for v in g.coords[0]])
            fonte = "lido" if lab.get(i) else "herdado"; rot = " | ".join(sorted({r["t"] + (" (chamada)" if k_ == "chamada" else "") for k_, r in L}))[:120]
        else:
            dn, mat, fonte, rot = dnl, "", ("largura" if dnl else "não lido"), ""
        n_ = max(1, int(math.ceil(g.length / a.passo))); w = g.length / n_
        for j in range(n_):
            p = g.interpolate((j + 0.5) * w); a_ = g.interpolate(j * w); b_ = g.interpolate((j + 1) * w)
            vv = np.array([b_.x - a_.x, b_.y - a_.y]); vv = vv / (np.linalg.norm(vv) or 1)
            pts.append({"x": round(p.x, 2), "y": round(p.y, 2), "m": w, "classe": None, "larg": larg, "tipo": "eixo dwg", "dn_larg": dnl,
                        "dn": dn, "mat": mat, "fonte": fonte, "rot": rot, "u": (float(vv[0]), float(vv[1])), "trecho": i})
    # classe pela rede do motor (mesmo sistema, até 0,6 m); sem vizinho: fora
    if mot[sis]:
        arv = STRtree([g for g, _ in mot[sis]])
        for q in pts:
            p = Point(q["x"], q["y"]); j = arv.nearest(p)
            q["classe"] = mot[sis][j][1] if mot[sis][j][0].distance(p) <= 0.6 else "fora"
    # classe do TRECHO inteiro (o trecho de caixa a caixa é uma unidade): a classe ponto a ponto da rede do PDF punha
    # "fora" o primeiro metro junto ao PV (L41: 0,74 m perdidos). Viário se ≥ 50 % do trecho é viário; senão ligação se
    # ≥ 0,5 m (ou 20 %) é viário/ligação; senão fora.
    por_t = defaultdict(lambda: defaultdict(float))
    for q in pts: por_t[q["trecho"]][q["classe"]] += q["m"]
    cls_t = {}
    for i_, d_ in por_t.items():
        L_ = sum(d_.values()); vl = d_["viario"] + d_["ligacao"]
        cls_t[i_] = "viario" if d_["viario"] >= 0.5 * L_ else ("ligacao" if vl >= min(0.5, 0.2 * L_) else "fora")
    # regra do operador (Obra A, 14/10): "Só entra o trecho que vem da rua até a 1ª caixa; do lado do prédio, não" e
    # "tudo que está dentro do corpo do prédio não entra". Trechos ligados por junção sem caixa formam uma LIGAÇÃO;
    # a ligação entra se toca uma caixa da RUA (PV, BL); entre caixas do prédio (CE, CIE, CEG, CG) ou do prédio a
    # ponta solta, não entra — mesmo que esteja na área de viário da marcação (recuo das torres).
    tipos = [(g, tipo_caixa(g, n)) for g, _, n in caixas_g[sis]]
    if os.environ.get("MVC_DEBUG_TIPOS"):
        print("  [tipos por bloco]", sis, Counter((n, tp) for (g, tp), (_, _, n) in zip(tipos, caixas_g[sis])).most_common(30))
    if os.environ.get("MVC_DEBUG_XY"):
        dx_, dy_ = map(float, os.environ["MVC_DEBUG_XY"].split(","))
        for (g, tp), (_, l_, n_) in zip(tipos, caixas_g[sis]):
            if g.distance(Point(dx_, dy_)) < 1.5:
                print("  [debug]", sis, n_, l_, [round(v, 2) for v in g.bounds], tp,
                      [(round(g.distance(Point(v[0])), 2), TODOS[ARV_TXT.query(v[-1])[1]][0][:20], round(ARV_TXT.query(v[-1])[0], 2)) for v in LEAD if g.distance(Point(v[0])) <= 0.8])
    arv_c = STRtree([g for g, _ in tipos]) if tipos else None
    pai = list(range(len(tre)))
    def raiz(i):
        while pai[i] != i: pai[i] = pai[pai[i]]; i = pai[i]
        return i
    toca = defaultdict(set)
    for i, g in enumerate(tre):
        for pt in (Point(g.coords[0]), Point(g.coords[-1])):
            cx_ = None
            if arv_c is not None:
                j = arv_c.nearest(pt)
                if tipos[j][0].distance(pt) <= 0.8: cx_ = j     # o tubo para no anel externo do PV, fora do bloco
            if cx_ is not None and tipos[cx_][1] != "?": toca[i].add(tipos[cx_][1]); continue
            no = min(((pt.distance(p_), tp_) for tp_, p_ in NOS if pt.distance(p_) <= 1.0), default=None)
            if no: toca[i].add(no[1]); continue
            if cx_ is not None: toca[i].add("?"); continue
            for j in arv_t.query(pt.buffer(0.15)):
                if j != i and tre[j].distance(pt) <= 0.15: pai[raiz(i)] = raiz(j)
    comp_tipos = defaultdict(set)
    for i in range(len(tre)): comp_tipos[raiz(i)] |= toca[i]
    regra = {}
    for i in range(len(tre)):
        K = comp_tipos[raiz(i)]
        regra[i] = "rua" if K & RUA else ("prédio" if K - {"?"} else "sem caixa")
    zonas = json.load(open(a.regra_predio_em)) if a.regra_predio_em else None
    if zonas is not None:
        for i in range(len(tre)):
            if regra[i] != "prédio": continue
            m_ = tre[i].interpolate(0.5, normalized=True)
            if not any(z[0] <= m_.x <= z[2] and z[1] <= m_.y <= z[3] for z in zonas): regra[i] = "prédio, fora das zonas"
    fora_regra = 0.0
    for q in pts:
        q["classe_pdf"] = q["classe"]; q["classe"] = cls_t[q["trecho"]]; q["regra"] = regra[q["trecho"]]
        if q["classe"] != "fora" and regra[q["trecho"]] == "prédio": fora_regra += q["m"]; q["classe"] = "fora"
    res.setdefault("lado_do_predio_m", {})[sis] = round(fora_regra, 1)
    res.setdefault("trechos", {})[sis] = [{"i": i, "ini": [round(v, 2) for v in tre[i].coords[0]], "fim": [round(v, 2) for v in tre[i].coords[-1]],
                                           "m": round(tre[i].length, 2), "toca": sorted(toca[i]), "ligacao": raiz(i), "caixas_da_ligacao": sorted(comp_tipos[raiz(i)]),
                                           "regra": regra[i], "classe": cls_t.get(i)} for i in range(len(tre))]
    print(f"{sis:8s} caixas por tipo: " + ", ".join(f"{k_} {v}" for k_, v in Counter(tp for _, tp in tipos).most_common())
          + f" · lado do prédio da 1ª caixa (fora): {fora_regra:.1f} m")
    dentro = sum(q["m"] for q in pts if q["classe"] in ("viario", "ligacao") and interno(q["x"], q["y"]))
    saiu = [dict(q, motivo=("lado do prédio da 1ª caixa" if q.get("regra") == "prédio" and q["classe_pdf"] in ("viario", "ligacao") else
                            "dentro do prédio" if interno(q["x"], q["y"]) else "fora do viário")) for q in pts
            if not (q["classe"] in ("viario", "ligacao") and not interno(q["x"], q["y"]))]
    pts = [q for q in pts if q["classe"] in ("viario", "ligacao") and not interno(q["x"], q["y"])]
    res["interno_m"][sis] = round(dentro, 1); res["alem_da_caixa_m"][sis] = 0.0
    tot = defaultdict(float)
    for q in pts: tot[(q["classe"], q["mat"] or "?", q["dn"] or 0, q["fonte"])] += q["m"]
    res["sistemas"][sis] = {"rotulos": sum(len(v) for v in lab.values()), "trechos": len(tre),
                            "resumo": [{"classe": k_[0], "material": k_[1], "dn": k_[2], "fonte": k_[3], "metros": round(v, 2)} for k_, v in sorted(tot.items())],
                            "pontos": pts, "saiu": [q for q in saiu if q["motivo"] != "fora do viário" or q["classe_pdf"] != "fora"]}
    via = sum(q["m"] for q in pts if q["classe"] == "viario"); lig = sum(q["m"] for q in pts if q["classe"] == "ligacao")
    fl = Counter()
    for q in pts: fl[q["fonte"]] += q["m"]
    print(f"{sis:8s} {len(tre)} trechos · eixo dentro de caixa (fora) {dentro_caixa:.1f} m · viário {via:.1f} m · ligação {lig:.1f} m · "
          f"dentro de prédio (fora) {dentro:.1f} m · " + " · ".join(f"{k_} {v:.0f}" for k_, v in fl.most_common()) + f" · trechos com Ø em conflito {conflitos}")

if junta:
    Jp = json.load(open(junta))
    for sis, v in Jp["sistemas"].items():
        if sis not in res["sistemas"]: res["sistemas"][sis] = v; res["interno_m"][sis] = Jp.get("interno_m", {}).get(sis, 0)
json.dump(res, open(saida, "w"), ensure_ascii=False, default=lambda o: o.item() if hasattr(o, "item") else str(o))
print("gravado:", saida)
