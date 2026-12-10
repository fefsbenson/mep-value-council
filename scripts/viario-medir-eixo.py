"""Mede a rede do viário pelo EIXO do tubo e lê Ø e material trecho a trecho (depois do motor levantar_viario.py).

Lição de 14/10/2026 (Obra P2 IME e Obra A HID): esgoto, gordura e pluvial vêm desenhados com as DUAS BORDAS do tubo em
escala (afastadas do Ø) e, às vezes, o eixo na mesma camada. O motor soma cada linha como tubo: o esgoto saía ×2 e o
pluvial ×2 a ×3. Aqui cada ponto da rede (a cada 0,25 m) recebe um corte transversal: as linhas paralelas da mesma rede
a até 0,95 m dizem se o ponto é eixo (conta), borda com eixo desenhado (não conta), borda de par sem eixo (conta só a
borda da esquerda) ou linha simples (conta). A largura entre bordas dá o Ø desenhado. A classe do ponto é a do TUBO:
a da linha contada ou, se ela ficou "fora", a da linha paralela do mesmo tubo que o motor marcou viário/ligação.

Ø e material de cada ponto, nesta ordem de fonte:
  lido      rótulo de texto aceito pelo sistema a até `raio` m, paralelo ao tubo (ou rótulo de chamada: --chamada);
  herdado   rótulo lido no mesmo sistema, com o mesmo Ø desenhado, a até `raio_herda` m;
  camada    Ø pelo nome da camada, como o motor leu (gás do Obra A);
  único na prancha  todos os rótulos do sistema na prancha dizem o mesmo material e Ø (recalque e incêndio do Obra P2);
  largura   só o Ø, pela largura entre bordas; material não lido;
  não lido  nada.
Direção do texto: o PyMuPDF dá a direção na página sem rotação; aqui ela é girada pela matriz da página antes do teste
de paralelismo (o motor compara sem girar e, nas pranchas a 270°, recusava rótulos paralelos ao tubo).
Rótulo "Nx" em linha simples NÃO multiplica: cada tubo do feixe está desenhado (IMA do Obra P2: "8x PEAD Ø75" = 8 linhas).

Uso: viario-medir-eixo.py SAIDA_DO_MOTOR.json CFG.yaml SAIDA.json [--dados RAIZ] [--sistemas ESGOTO,PLUVIAL]
"""
import sys, os, json, math, re, argparse
from collections import defaultdict, Counter
import numpy as np, yaml, pymupdf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from viario import Prancha                      # noqa: E402
from levantar_viario import ROT, mascara_predios, caixas  # noqa: E402
from mascara import RES                          # noqa: E402
import cv2                                       # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("motor"); ap.add_argument("cfg"); ap.add_argument("saida")
ap.add_argument("--dados", default=os.environ.get("MEP_VIARIO_DADOS", "."))
ap.add_argument("--sistemas", default="")
ap.add_argument("--bordas", default="ESGOTO,GORDURA,PLUVIAL", help="sistemas desenhados com as bordas do tubo; os demais são linha simples (cada linha um tubo)")
ap.add_argument("--aceita", action="append", default=[], help="SISTEMA=REGEX: rótulo a mais aceito nesta medição (ex.: TORNEIRAS=PEAD, quando a prancha rotula a torneira só com 'PEAD Ø25')")
ap.add_argument("--recusa", action="append", default=[], help="SISTEMA=REGEX: rótulo recusado nesta medição (ex.: AGUA_FRIA='^\\s*Ø\\s*[1-9]\\d\\d', Ø de esgoto/pluvial sem material)")
ap.add_argument("--sem-predios", action="store_true", help="não tirar o que cai dentro da pegada dos prédios (camadas `predios` da config)")
ap.add_argument("--passo", type=float, default=0.25)
ap.add_argument("--raio", type=float, default=3.5)
ap.add_argument("--raio-herda", type=float, default=30.0, help="herança por proximidade (só linha simples), m")
ap.add_argument("--raio-herda-tubo", type=float, default=100.0, help="herança ao longo do mesmo tubo, m de caminho")
ap.add_argument("--chamada", type=float, default=0.0, help="raio (m) para rótulo de chamada (com linha de chamada), sem exigir paralelismo")
a = ap.parse_args()
motor, cfg_arq, saida = (os.path.abspath(x) for x in (a.motor, a.cfg, a.saida))
os.chdir(a.dados)

J = json.load(open(motor)); C = yaml.safe_load(open(cfg_arq))
pr = next(p for p in C["pranchas"] if os.path.basename(p["saida"]) == os.path.basename(motor)[:-5])
cfg_sis = {s["nome"]: s for s in pr["sistemas"]}
P = Prancha(J["pdf"], J.get("escala", 250))
textos = P.textos()
# Pegada dos prédios (paredes e projeções do térreo), recuada 0,5 m: tubo que corre DENTRO da torre/anexo/guarita é
# interno (depois da primeira caixa), mesmo quando o motor o marcou como ligação ou viário (Torre 1 do Obra P2, 14/10).
PRED = None
if pr.get("predios") and not a.sem_predios:
    PRED = mascara_predios(P, pr["predios"])
    if PRED is not None:
        r_ = max(1, int(0.5 / RES)); PRED = cv2.erode(PRED, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r_ + 1, 2 * r_ + 1)))


def interno(x, y):
    if PRED is None: return False
    i, j = int(y / RES), int(x / RES)
    return 0 <= i < PRED.shape[0] and 0 <= j < PRED.shape[1] and PRED[i, j] > 0
DNS = [20, 25, 32, 40, 50, 63, 75, 100, 150, 200, 250, 300, 400, 500, 600, 800]


def dn_largura(w):
    if w is None: return None
    d = min(DNS, key=lambda x: abs(x / 1000 - w))
    return d if abs(d / 1000 - w) <= max(0.025, 0.2 * d / 1000) else None


def medir(sis):
    segs, cls, info = [], [], []
    for t in J["trechos"]:
        if t["sistema"] != sis: continue
        for g in t["geom"]:
            if math.dist(g[:2], g[2:]) > 0.01:
                segs.append(g); cls.append(t["classe"]); info.append((t["fonte_rotulo"], t["dn"], t["material"]))
    bordas = sis in a.bordas.split(",")
    if not segs: return []
    A = np.array(segs, float); Pa, Pb = A[:, :2], A[:, 2:]
    V = Pb - Pa; Ln = np.linalg.norm(V, axis=1); U = V / Ln[:, None]
    # índice em grade de 1 m pelas caixas dos segmentos
    grade = defaultdict(list)
    for i in range(len(A)):
        x0, x1 = sorted((A[i, 0], A[i, 2])); y0, y1 = sorted((A[i, 1], A[i, 3]))
        for gx in range(int(math.floor(x0 - 1)), int(math.floor(x1 + 1)) + 1):
            for gy in range(int(math.floor(y0 - 1)), int(math.floor(y1 + 1)) + 1):
                grade[(gx, gy)].append(i)
    out = []
    VL = ("viario", "ligacao")
    perto_vl = set()
    if bordas:   # só interessam linhas a até 1 m de uma linha do viário/ligação (o tubo inteiro, não só a linha classificada)
        for i in range(len(A)):
            if cls[i] in VL:
                x0, x1 = sorted((A[i, 0], A[i, 2])); y0, y1 = sorted((A[i, 1], A[i, 3]))
                for gx in range(int(math.floor(x0 - 1)), int(math.floor(x1 + 1)) + 1):
                    for gy in range(int(math.floor(y0 - 1)), int(math.floor(y1 + 1)) + 1):
                        perto_vl.update(grade[(gx, gy)])
    for i in range(len(A)):
        if cls[i] not in VL and i not in perto_vl: continue
        n = np.array([-U[i, 1], U[i, 0]])
        k = max(1, int(math.ceil(Ln[i] / a.passo))); w_ = Ln[i] / k
        for s in range(k):
            p = Pa[i] + U[i] * (s + 0.5) * w_
            if not bordas:   # linha simples: cada linha desenhada é um tubo (feixe "8x" = 8 linhas)
                if cls[i] not in VL: continue
                out.append({"x": round(float(p[0]), 2), "y": round(float(p[1]), 2), "m": w_, "classe": cls[i],
                            "u": (float(U[i, 0]), float(U[i, 1])), "larg": None, "tipo": "simples", "motor": info[i]})
                continue
            cand = set(grade.get((int(math.floor(p[0])), int(math.floor(p[1]))), []))
            off = []; cls_par = []
            for j in cand:
                if j == i or abs(U[j] @ U[i]) < 0.97: continue
                t = (p - Pa[j]) @ U[j]
                if t < -0.02 or t > Ln[j] + 0.02: continue
                o = (Pa[j] + U[j] * t - p) @ n
                if 0.03 <= abs(o) <= 0.95: off.append(o); cls_par.append((abs(o), cls[j]))
            esq = sorted(o for o in off if o > 0); dir_ = sorted(-o for o in off if o < 0)
            conta, larg, tipo = True, None, "simples"
            if esq and dir_ and abs(esq[0] - dir_[0]) < 0.03:
                larg, tipo = esq[0] + dir_[0], "eixo"
            elif esq or dir_:
                lado, lista = ("esq", esq) if (esq and (not dir_ or esq[0] < dir_[0])) else ("dir", dir_)
                d = lista[0]
                if any(abs(x - 2 * d) < 0.03 for x in lista):
                    conta, tipo = False, "borda com eixo"
                else:
                    conta, larg, tipo = (lado == "esq"), d, "borda"
            # classe do TUBO: a da própria linha, ou a da linha paralela mais próxima do mesmo tubo (até a largura) que seja
            # viário/ligação — o motor classifica cada borda e o eixo separados, e a linha contada pode ter ficado "fora"
            classe = cls[i]
            if classe not in VL:
                lim = (larg or 0) + 0.03
                viz = sorted((d_, c_) for d_, c_ in cls_par if c_ in VL and d_ <= lim)
                classe = viz[0][1] if viz else None
            if conta and classe:
                out.append({"x": round(float(p[0]), 2), "y": round(float(p[1]), 2), "m": w_, "classe": classe,
                            "u": (float(U[i, 0]), float(U[i, 1])), "larg": None if larg is None else round(larg, 3), "tipo": tipo, "motor": info[i]})
    return out


def para_na_caixa(sis, pts):
    """Ligação = do viário até a PRIMEIRA caixa (regra do operador). O motor espalha a ligação por linha, e a borda do tubo
    passa ao lado do centro da caixa sem parar (CIE60 da Torre 1 do Obra P2, 14/10). Aqui: grafo dos pontos contados
    (vizinhos a até 0,45 m), busca a partir dos pontos do viário; ponto de ligação a até `raio_caixa` (0,9 m) de uma caixa
    entra e não propaga. Ligação não alcançada = depois da 1ª caixa (fora). Devolve (pontos, metros tirados)."""
    cs = cfg_sis[sis]
    if not cs.get("caixas"): return pts, 0.0
    CX = caixas(P, cs["caixas"]); rc = cs.get("raio_caixa", 0.9)
    if not len(CX): return pts, 0.0
    gc = defaultdict(list)
    for x, y in CX: gc[(int(x // 1), int(y // 1))].append((x, y))
    def na_caixa(q):
        return any(math.hypot(x - q["x"], y - q["y"]) <= rc for dx in (-1, 0, 1) for dy in (-1, 0, 1)
                   for x, y in gc.get((int(q["x"] // 1) + dx, int(q["y"] // 1) + dy), []))
    g = defaultdict(list)
    for i, q in enumerate(pts): g[(int(q["x"] // 0.5), int(q["y"] // 0.5))].append(i)
    vistos = {i for i, q in enumerate(pts) if q["classe"] == "viario"}; fila = list(vistos)
    while fila:
        i = fila.pop(); q = pts[i]
        if q["classe"] == "ligacao" and na_caixa(q): continue
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for j in g.get((int(q["x"] // 0.5) + dx, int(q["y"] // 0.5) + dy), []):
                    if j in vistos or pts[j]["classe"] != "ligacao": continue
                    if math.hypot(pts[j]["x"] - q["x"], pts[j]["y"] - q["y"]) <= 0.45:
                        vistos.add(j); fila.append(j)
    tirado = sum(q["m"] for i, q in enumerate(pts) if q["classe"] == "ligacao" and i not in vistos)
    return [q for i, q in enumerate(pts) if q["classe"] != "ligacao" or i in vistos], tirado


def chamadas():
    """Rótulo de CHAMADA (Obra P2 IME, 14/10): elipse pequena desenhada SOBRE o tubo e uma linha que sai dela e passa por
    baixo do texto ("C.S. Ø400 / TRECHO 07" na ligação BL → PVAP.09). O texto fica longe (3 m) e atravessado em relação
    ao tubo: o teste de raio + paralelismo o recusa. Devolve {índice do texto: (x, y) do centro da elipse}."""
    elip, lin = [], []
    for d in P.dr:
        it = d["items"]
        if len(it) == 4 and all(x[0] == "c" for x in it):
            r = d["rect"] * P.M; w, h = abs(r.width) * P.k, abs(r.height) * P.k
            if 0.1 <= max(w, h) <= 1.0: elip.append(((r.x0 + r.x1) / 2 * P.k, (r.y0 + r.y1) / 2 * P.k, max(w, h) / 2))
        elif len(it) == 1 and it[0][0] == "l":
            a_, b_ = it[0][1] * P.M, it[0][2] * P.M
            lin.append(((a_.x * P.k, a_.y * P.k), (b_.x * P.k, b_.y * P.k)))
    if not elip: return {}
    ge = defaultdict(list)
    for e in elip: ge[(int(e[0] // 2), int(e[1] // 2))].append(e)
    def elipse_em(p):
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for e in ge.get((int(p[0] // 2) + dx, int(p[1] // 2) + dy), []):
                    if math.dist(p, e[:2]) <= e[2] + 0.15: return e
    out = {}
    for a_, b_ in lin:
        L = math.dist(a_, b_)
        if not 0.8 <= L <= 15: continue
        for p0, p1 in ((a_, b_), (b_, a_)):
            e = elipse_em(p0)
            if not e or math.dist(p1, e[:2]) <= e[2] + 0.15: continue
            u = ((p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L)
            for i, (t, (x0, y0, x1, y1), dr) in enumerate(textos):
                cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
                s = (cx - p0[0]) * u[0] + (cy - p0[1]) * u[1]
                o = abs(-(cx - p0[0]) * u[1] + (cy - p0[1]) * u[0])
                alt = min(abs(x1 - x0), abs(y1 - y0))
                if 0 < s < L + 0.3 and o <= alt / 2 + 0.25 and (i not in out or o < out[i][1]):
                    out[i] = ((e[0], e[1]), o)
    return {i: v[0] for i, v in out.items()}


CHAMADA = chamadas()


def le_rotulos(sis):
    cs = cfg_sis[sis]; R = []
    for i_t, (t, (x0, y0, x1, y1), dr) in enumerate(textos):
        m = ROT.search(t)
        if not m: continue
        extra = [x.split("=", 1)[1] for x in a.aceita if x.split("=", 1)[0] == sis]
        if not any(re.search(p, t, re.I) for p in cs.get("rotulos_aceitos", [".*"]) + extra): continue
        recusa = [x.split("=", 1)[1] for x in a.recusa if x.split("=", 1)[0] == sis]
        if any(re.search(p, t, re.I) for p in cs.get("rotulos_recusados", []) + recusa): continue
        mat = (m.group(2) or m.group(4) or "").upper().replace(" ", "")
        mat = {"COLETOROCRE": "OCRE", "C.S.": "CS", "C.A.": "CA", "TUBODRENO": "DRENO"}.get(mat, mat) or cs.get("material_padrao", "")
        if dr is not None:   # a direção do texto vem na página SEM rotação: gira para o sistema do motor (página girada)
            v = pymupdf.Point(dr) * P.M - pymupdf.Point(0, 0) * P.M; nv = math.hypot(v.x, v.y) or 1.0
            dr = (v.x / nv, v.y / nv)
        R.append({"x": (x0 + x1) / 2, "y": (y0 + y1) / 2, "dr": dr, "mat": mat, "dn": int(m.group(3)), "txt": t.strip()[:60]})
        if i_t in CHAMADA:   # o mesmo rótulo ancorado na elipse sobre o tubo, sem teste de paralelismo, raio curto
            ex, ey = CHAMADA[i_t]
            R.append({"x": ex, "y": ey, "dr": None, "mat": mat, "dn": int(m.group(3)), "txt": t.strip()[:60] + " (chamada)", "raio": 0.6})
    return R


res = {"motor": motor, "pdf": J["pdf"], "sistemas": {}, "interno_m": {}}
alvo = [s for s in (a.sistemas.split(",") if a.sistemas else cfg_sis) if s in cfg_sis]
for sis in alvo:
    pts = medir(sis); rot = le_rotulos(sis)
    dentro_m = sum(q["m"] for q in pts if interno(q["x"], q["y"]))
    pts = [q for q in pts if not interno(q["x"], q["y"])]
    res["interno_m"][sis] = round(dentro_m, 1)
    alem_m = 0.0
    if sis in a.bordas.split(","):
        pts, alem_m = para_na_caixa(sis, pts)
    res.setdefault("alem_da_caixa_m", {})[sis] = round(alem_m, 1)
    if not pts: continue
    RX = np.array([[r["x"], r["y"]] for r in rot]) if rot else np.zeros((0, 2))
    for q in pts:
        q["dn_larg"] = dn_largura(q["larg"]); q["fonte"] = "não lido"; q["mat"] = ""; q["dn"] = q["dn_larg"]; q["rot"] = ""
        if not len(RX): continue
        d = np.hypot(RX[:, 0] - q["x"], RX[:, 1] - q["y"])
        for k in np.argsort(d):
            if d[k] > max(a.raio, a.chamada): break
            r = rot[k]; para = True
            if "raio" in r:   # âncora de chamada: vale só sobre o tubo marcado pela elipse
                if d[k] <= r["raio"]: q.update(fonte="lido", mat=r["mat"], dn=r["dn"], rot=r["txt"]); break
                continue
            if r["dr"] is not None:
                para = abs(q["u"][0] * r["dr"][0] + q["u"][1] * r["dr"][1]) >= 0.8
            if d[k] <= a.raio and para or d[k] <= a.chamada:
                if q["dn_larg"] and r["dn"] != q["dn_larg"] and d[k] > a.raio * 0.6: continue   # rótulo de outro tubo
                q.update(fonte="lido", mat=r["mat"], dn=r["dn"], rot=r["txt"]); break
    # Herança AO LONGO DO TUBO (14/10, mapeamento): o rótulo passa de ponto em ponto vizinho (≤ 0,45 m), só em linha
    # (|cos| ≥ 0,9: não vira em junção) e só para o mesmo Ø desenhado, até `raio_herda` m de caminho. A herança pela
    # distância em linha reta punha no coletor ocre o "Ø150" de um ramal ao lado.
    import heapq
    gp = defaultdict(list)
    for i, q in enumerate(pts): gp[(int(q["x"] // 0.5), int(q["y"] // 0.5))].append(i)
    dist = {}; heap = []
    for i, q in enumerate(pts):
        if q["fonte"] == "lido": dist[i] = 0.0; heapq.heappush(heap, (0.0, i, i))
    origem = {}
    while heap:
        d_, i, src = heapq.heappop(heap)
        if d_ > dist.get(i, 1e9) or i in origem: continue
        origem[i] = (src, d_); q = pts[i]
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for j in gp.get((int(q["x"] // 0.5) + dx, int(q["y"] // 0.5) + dy), []):
                    if j in origem: continue
                    w = pts[j]; dd = math.hypot(w["x"] - q["x"], w["y"] - q["y"])
                    if dd > 0.45 or abs(w["u"][0] * q["u"][0] + w["u"][1] * q["u"][1]) < 0.9: continue
                    l = pts[src]
                    if w["dn_larg"] is not None and l["dn"] != w["dn_larg"]: continue
                    nd = d_ + dd
                    if nd <= a.raio_herda_tubo and nd < dist.get(j, 1e9): dist[j] = nd; heapq.heappush(heap, (nd, j, src))
    for i, (src, d_) in origem.items():
        q = pts[i]
        if q["fonte"] == "lido": continue
        l = pts[src]; q.update(fonte="herdado", mat=l["mat"], dn=l["dn"], rot=f"{l['rot']} (a {d_:.0f} m pelo tubo)")
    if sis not in a.bordas.split(","):
        # linha simples (PEAD em feixe, gás tracejado): o rótulo de chamada fica numa linha só do feixe e o tracejado tem
        # vão; aqui vale também o rótulo mais próximo do mesmo sistema, a até `raio_herda` m
        lidos = [q for q in pts if q["fonte"] == "lido"]
        if lidos:
            LX = np.array([[q["x"], q["y"]] for q in lidos])
            for q in pts:
                if q["fonte"] != "não lido": continue
                d = np.hypot(LX[:, 0] - q["x"], LX[:, 1] - q["y"]); k = int(d.argmin())
                if d[k] <= a.raio_herda: l = lidos[k]; q.update(fonte="herdado", mat=l["mat"], dn=l["dn"], rot=f"{l['rot']} (a {d[k]:.0f} m)")
    unico = {(r["mat"], r["dn"]) for r in rot}
    for q in pts:
        if q["fonte"] != "não lido": continue
        if q["motor"][0] == "camada" and q["motor"][1]:     # Ø pelo nome da camada (gás do Obra A: TUBO 25, TUBO 40)
            q.update(fonte="camada", mat=q["motor"][2], dn=q["motor"][1], rot="nome da camada")
        elif len(unico) == 1 and q["dn_larg"] in (None, next(iter(unico))[1]):
            m_, d_ = next(iter(unico)); q.update(fonte="único na prancha", mat=m_, dn=d_, rot=f"todos os {len(rot)} rótulos do sistema: {m_} Ø{d_}")
        elif q["dn_larg"]:
            q["fonte"] = "largura"
    tot = defaultdict(float); tipos = Counter()
    for q in pts:
        tot[(q["classe"], q["mat"] or "?", q["dn"] or 0, q["fonte"])] += q["m"]; tipos[q["tipo"]] += q["m"]
    res["sistemas"][sis] = {"rotulos": len(rot), "metros_por_tipo": {k: round(v, 1) for k, v in tipos.items()},
                            "resumo": [{"classe": k[0], "material": k[1], "dn": k[2], "fonte": k[3], "metros": round(v, 2)}
                                       for k, v in sorted(tot.items())],
                            "pontos": [{k: q[k] for k in ("x", "y", "m", "classe", "larg", "tipo", "dn_larg", "dn", "mat", "fonte", "rot", "u")} for q in pts]}
    via = sum(q["m"] for q in pts if q["classe"] == "viario"); lig = sum(q["m"] for q in pts if q["classe"] == "ligacao")
    fl = Counter(); [fl.__setitem__(q["fonte"], fl[q["fonte"]] + q["m"]) for q in pts]
    print(f"{sis:10s} viário {via:7.1f} m · ligação {lig:6.1f} m · dentro de prédio (fora) {dentro_m:6.1f} m · depois da 1ª caixa (fora) {alem_m:6.1f} m · " + " · ".join(f"{k} {v:.0f}" for k, v in fl.most_common())
          + f" · tipos {dict((k, round(v)) for k, v in tipos.items())}")
json.dump(res, open(saida, "w"), ensure_ascii=False)
