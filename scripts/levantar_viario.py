"""Levantamento da implantação VIÁRIA (critério do operador, 14/10/2026).

Entra: tudo o que corre no viário (vias e estacionamento) e a LIGAÇÃO do viário até a primeira caixa de cada prédio
ou anexo. Fica fora: jardim, áreas comuns, interno de prédio/anexo e trecho público (fora do terreno).

Método (por prancha):
  1. Viário = fechamento morfológico das vagas (camada de vagas do paisagismo), buracos de curva preenchidos.
  2. Rede de cada sistema = traço na cor da camada + faixa preenchida (polilinha com largura) → eixo.
  3. Rótulo "[N x] MATERIAL ØDN" casado ao trecho paralelo mais próximo e herdado ao longo do trecho (entre nós).
  4. Trecho com ≥ 50 % dentro do viário = VIÁRIO. Saindo do viário, segue-se a rede até a primeira caixa
     (ou até 60 m / nó de derivação nas redes sem caixa) = LIGAÇÃO. O resto = FORA.
Saída: JSON por prancha (trechos com geometria, classe, sistema, material, Ø, multiplicador e fonte do rótulo).

Uso: python levantar_viario.py CONFIG.yaml [--dados RAIZ_DOS_DADOS]
"""
import sys, json, math, re
from collections import defaultdict, Counter
import numpy as np, cv2, yaml, networkx as nx
import pymupdf
from shapely import set_precision
from shapely.geometry import MultiLineString
from shapely.ops import unary_union
from viario import Prancha, eixo_quad
from mascara import rasteriza, fecha, RES

ROT = re.compile(r"(?:(\d+)\s*[xX]\s*)?(COLETOR\s+OCRE|OCRE|PVCR|PVC|PEAD|CPVC|C\.\s?S\.|C\.\s?A\.|TUBO\s+DRENO|AG|A[ÇC]O)?\s*[ØøΦ∅]\s*(\d{2,3})(?:\s*mm)?(?:\s*-\s*(PEAD|PEX|COBRE|A[ÇC]O))?", re.I)


def casa_camada(nome, alvo):
    return nome == alvo or nome.endswith("$" + alvo) or nome.endswith("|" + alvo)


def _eixo_fino(P, d, larg_max):
    """Forma preenchida e fina (traço de linha tracejada) → o eixo dela, pelo maior alongamento (PCA). None se não for."""
    if not d["items"] or any(i[0] != "l" for i in d["items"]) or len(d["items"]) < 3: return None
    pts = np.array([[(q * P.M).x * P.k, (q * P.M).y * P.k] for it in d["items"] for q in (it[1], it[2])])
    ctr = pts.mean(0); _, _, vt = np.linalg.svd(pts - ctr, full_matrices=False)
    pr = (pts - ctr) @ vt.T
    if np.ptp(pr[:, 1]) > larg_max: return None
    a, b = pr[:, 0].min(), pr[:, 0].max()
    return (tuple(ctr + a * vt[0]), tuple(ctr + b * vt[0]))


def _pontes(segs, ponte_m, cos_min=0.95):
    """Liga as pontas soltas de traços alinhados a até ponte_m (o vão da linha tracejada)."""
    if not ponte_m or not segs: return segs
    pontas = []
    for (a, b) in segs:
        v = np.subtract(b, a); n = np.linalg.norm(v)
        if n < 1e-6: continue
        v = v / n; pontas.append((np.array(a), -v)); pontas.append((np.array(b), v))
    P_ = np.array([p for p, _ in pontas]); V_ = np.array([v for _, v in pontas])
    grade = defaultdict(list)
    for i, p in enumerate(P_): grade[(int(p[0] // ponte_m), int(p[1] // ponte_m))].append(i)
    novas = []
    for i, p in enumerate(P_):
        gx, gy = int(p[0] // ponte_m), int(p[1] // ponte_m); melhor = None
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for j in grade[(gx + dx, gy + dy)]:
                    if j // 2 == i // 2: continue
                    w = P_[j] - p; dist = np.linalg.norm(w)
                    if dist < 1e-3 or dist > ponte_m: continue
                    # a ponta i aponta para j, a j aponta de volta, e os dois traços são paralelos
                    if w @ V_[i] / dist < cos_min or -(w @ V_[j]) / dist < cos_min: continue
                    if melhor is None or dist < melhor[0]: melhor = (dist, j)
        if melhor and i < melhor[1]: novas.append((tuple(p), tuple(P_[melhor[1]])))
    return segs + novas


def rede(P, camadas, cores, tol=0.12, larg_max=0.8, traco_max=0.12, ponte_m=0.0):
    """Eixos (m) das camadas: traço numa das cores + faixa preenchida (quadrilátero) numa das cores.

    Lição de 14/10 (rodada 2): no gás do Obra P2 e do Obra A o tubo é TRACEJADO e cada traço é uma forma preenchida COM
    contorno, de seis lados e ~5 cm de largura. Lido lado a lado, cada traço contava três vezes (gás do Obra A no viário:
    190 m pela união × 59 m pelo eixo). Agora a forma fina (até traco_max) vira o eixo, e `ponte_m` liga os traços
    alinhados para o vão do tracejado contar como tubo."""
    out = []
    def cor_ok(c):
        return c is not None and any(all(abs(a - b) <= tol for a, b in zip(c, k)) for k in cores)
    for d in P.dr:
        ly = d.get("layer") or ""
        if not any(casa_camada(ly, c) for c in camadas): continue
        c, f = d.get("color"), d.get("fill")
        if f is not None and (cor_ok(c) or cor_ok(f)):
            e = _eixo_fino(P, d, traco_max)
            if e is not None:
                if math.dist(*e) > 0.02: out.append(e)
                continue
        if cor_ok(c):
            for it in d["items"]:
                if it[0] in "lc":
                    a = it[1] * P.M; b = (it[2] if it[0] == "l" else it[4]) * P.M
                    if a != b: out.append(((a.x * P.k, a.y * P.k), (b.x * P.k, b.y * P.k)))
        elif c is None and cor_ok(f) and len(d["items"]) == 4 and all(i[0] == "l" for i in d["items"]):
            pts = [((i[1] * P.M).x * P.k, (i[1] * P.M).y * P.k) for i in d["items"]]
            s, w = eixo_quad(pts)
            if w <= larg_max and math.dist(*s) > 0.05: out.append(s)
    # Lição de 14/10 (gás do Obra A: 1.034 m somados × 798 m reais): o mesmo tubo vem como traço E como faixa. A rede sai
    # pela união geométrica (grade de 2 cm), já nodada; somar trecho a trecho conta duas vezes.
    if not out: return out
    out = _pontes(out, ponte_m)
    u = unary_union(set_precision(MultiLineString([list(q) for q in out]), 0.02))
    geoms = [u] if u.geom_type == "LineString" else list(getattr(u, "geoms", []))
    return [(c[i], c[i + 1]) for g in geoms if g.geom_type == "LineString" for c in [list(g.coords)] for i in range(len(c) - 1)
            if c[i] != c[i + 1]]


def _sel(P, camadas):
    nomes = {d.get("layer") or "" for d in P.dr}
    return {n for n in nomes if any(casa_camada(n, c) for c in camadas)}


def _enche_buracos(m, buraco_max):
    cont, hier = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    if hier is not None:
        for i, h in enumerate(hier[0]):
            if h[3] >= 0 and cv2.contourArea(cont[i]) * RES * RES <= buraco_max:
                cv2.drawContours(m, cont, i, 255, -1)
    return m


def mascara_predios(P, camadas, area_min=30):
    """Pegada dos prédios e anexos (paredes e projeções do térreo), preenchida. Serve de barreira ao viário."""
    if not camadas: return None
    lin = rasteriza(P, P.segs(_sel(P, camadas)), 2)
    lin = cv2.morphologyEx(lin, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    cont, _ = cv2.findContours(lin, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    pr = np.zeros_like(lin)
    for c in cont:
        if cv2.contourArea(c) * RES * RES >= area_min: cv2.drawContours(pr, [c], -1, 255, -1)
    return pr


def mascara_jardim(P, camadas, camadas_vaga, folga_vaga=0.5):
    """Jardim = hachura de vegetação FORA das vagas. Lição do Obra A (14/10, resposta 5 do operador): a faixa entre a
    fachada das torres e o estacionamento é jardim e não é viário. A grama sozinha não serve, porque as vagas do Obra A
    são de concregrama e trazem a mesma hachura: tira-se a área das vagas (com folga) antes."""
    jar = fecha(rasteriza(P, P.segs(_sel(P, camadas)), 1), 1.0, 0, 20)
    vag = fecha(rasteriza(P, P.segs(_sel(P, camadas_vaga))), 4.5, 1.5)
    r = max(1, int(folga_vaga / RES))
    jar[cv2.dilate(vag, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))) > 0] = 0
    return fecha(jar, 0.5, 0.75, 20)


def areas_operador(P, arquivo):
    """Áreas de viário desenhadas pelo operador (areas_operador.py), em metros, rasterizadas na grade da máscara."""
    H = int(P.p.rect.height * P.k / RES) + 2; W = int(P.p.rect.width * P.k / RES) + 2
    m = np.zeros((H, W), np.uint8)
    for pg in json.load(open(arquivo))["poligonos"]:
        cv2.fillPoly(m, [np.round(np.array(pg["pontos"]) / RES).astype(np.int32)], 255)
    return m


def mascara_viario(P, camadas_vaga, fecho=4.5, abre=1.5, buraco_max=600, barreiras=None, cresce_m=5.0, so_vagas=False,
                   predios=None, sementes=None, jardim=None):
    """Viário = vagas fechadas (fecho) + pista: a área das vagas cresce até as GUIAS, no máximo cresce_m.

    Lição do Obra P2 IME (14/10): sem guia entre o estacionamento e as torres, o crescimento de 15 m atravessava os
    prédios. Agora a pegada dos prédios (camadas `predios`) é barreira e é subtraída no fim, o crescimento é curto
    (uma faixa de rolamento, 5 m) e só se preenchem buracos pequenos (ilhas de retorno, ≤ 600 m²).

    `sementes`: camadas de EIXO de rua (linha de centro). Lição do Obra F (14/10): condomínio de casas tem rua sem
    vaga, e a máscara só pelas vagas não pega a via. O eixo semeia a pista e cresce até o meio-fio."""
    sel = _sel(P, camadas_vaga)
    vagas = fecha(rasteriza(P, P.segs(sel)), fecho, abre)
    m = vagas.copy()
    if sementes and not so_vagas:
        m = cv2.bitwise_or(m, rasteriza(P, P.segs(_sel(P, sementes)), 3))
    pr = mascara_predios(P, predios)
    if barreiras and not so_vagas:
        bar = rasteriza(P, P.segs(_sel(P, barreiras)), 3)
        if pr is not None: bar = cv2.bitwise_or(bar, pr)
        livre = cv2.bitwise_not(bar)
        k3 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        for _ in range(int(cresce_m / RES)):
            m2 = cv2.bitwise_and(cv2.dilate(m, k3), livre)
            if (m2 == m).all(): break
            m = m2
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))  # fecha a própria guia
    m = _enche_buracos(m, buraco_max)
    if jardim and not so_vagas: m[mascara_jardim(P, jardim, camadas_vaga) > 0] = 0
    if pr is not None: m[pr > 0] = 0
    return (vagas if so_vagas else m), sorted(sel)


def bbox_camada(P, camada):
    r = None
    for d in P.dr:
        if casa_camada(d.get("layer") or "", camada):
            rr = d["rect"] * P.M; r = rr if r is None else r | rr
    return (r.x0 * P.k, r.y0 * P.k, r.x1 * P.k, r.y1 * P.k)


def mascara_transferida(P, md, cfg_geral):
    """Prancha sem camada de vagas: usa a máscara de outra prancha da mesma obra, alinhada por uma camada comum."""
    Q = Prancha(md["pdf"], md.get("escala", 250))
    mq, cam = mascara_viario(Q, md["vagas"], cfg_geral.get("fecho", 4.5), barreiras=md.get("guias"),
                             cresce_m=md.get("cresce_m", 5.0), predios=md.get("predios"), jardim=md.get("jardim"))
    if md.get("alinhar") == "vagas":
        # alinha a máscara de VAGAS desta prancha (texto "VAGA") com a da outra: as duas em metros (RES), só translação
        so_q, _ = mascara_viario(Q, md["vagas"], cfg_geral.get("fecho", 4.5), so_vagas=True)
        H0 = int(P.p.rect.height * P.k / RES) + 2; W0 = int(P.p.rect.width * P.k / RES) + 2
        if md.get("vagas_camada"):
            so_p, _ = mascara_viario(P, md["vagas_camada"], cfg_geral.get("fecho", 4.5), so_vagas=True)
        else:
            m0 = np.zeros((H0, W0), np.uint8)
            for t, (x0, y0, x1, y1), _ in P.textos():
                if re.fullmatch(md["vagas_texto"], t.strip()):
                    cv2.circle(m0, (int((x0 + x1) / 2 / RES), int((y0 + y1) / 2 / RES)), int(2.0 / RES), 255, -1)
            so_p = fecha(m0, cfg_geral.get("fecho", 4.5), 1.5)
        Hc, Wc = max(so_p.shape[0], so_q.shape[0]), max(so_p.shape[1], so_q.shape[1])
        A_ = np.zeros((Hc, Wc), np.float32); B_ = np.zeros((Hc, Wc), np.float32)
        A_[:so_p.shape[0], :so_p.shape[1]] = so_p / 255.; B_[:so_q.shape[0], :so_q.shape[1]] = so_q / 255.
        (sx, sy), resp = cv2.phaseCorrelate(B_, A_)
        sh = cv2.warpAffine(so_q, np.float32([[1, 0, sx], [0, 1, sy]]), (W0, H0), flags=cv2.INTER_NEAREST)
        iou = ((sh > 0) & (so_p > 0)).sum() / max(1, ((sh > 0) | (so_p > 0)).sum())
        print(f"   alinhamento pelas vagas: desloc {sx*RES:.2f}, {sy*RES:.2f} m (resposta {resp:.3f}, sobreposição {iou:.2f})")
        dx, dy = sx, sy
        m = cv2.warpAffine(mq, np.float32([[1, 0, dx], [0, 1, dy]]), (W0, H0), flags=cv2.INTER_NEAREST)
        return m, [f"transferida de {md['pdf']} alinhando as vagas (deslocamento {dx*RES:.2f}, {dy*RES:.2f} m; sobreposição {iou:.2f})"] + cam
    if md.get("alinhar") == "fase":
        # correlação de fase entre as plantas inteiras (todas as linhas), 0,5 m/px: só translação (mesma escala)
        def img(X, W_, H_):
            m_ = np.zeros((H_, W_), np.float32)
            for (a_, b_) in X.segs():
                cv2.line(m_, (int(a_[0] / .5), int(a_[1] / .5)), (int(b_[0] / .5), int(b_[1] / .5)), 1.0, 1)
            return cv2.GaussianBlur(m_, (0, 0), 1.5)
        W_ = int(max(P.p.rect.width * P.k, Q.p.rect.width * Q.k) / .5) + 4
        H_ = int(max(P.p.rect.height * P.k, Q.p.rect.height * Q.k) / .5) + 4
        (sx, sy), resp = cv2.phaseCorrelate(img(Q, W_, H_), img(P, W_, H_))
        print(f"   alinhamento por correlação de fase: desloc {sx*.5:.2f}, {sy*.5:.2f} m (resposta {resp:.3f})")
        dx, dy = sx * .5 / RES, sy * .5 / RES
    elif md.get("texto_ref"):
        # alinha pelos textos iguais nas duas pranchas (ex.: "FINAL 01".."FINAL 08" das torres): mediana dos deslocamentos
        def pts(X):
            d = defaultdict(list)
            for t, (x0, y0, x1, y1), _ in X.textos():
                if re.fullmatch(md["texto_ref"], t.strip()): d[t.strip()].append(((x0 + x1) / 2, (y0 + y1) / 2))
            return d
        pa, pb = pts(P), pts(Q); dxs = []; dys = []
        # pareia cada texto pelo vizinho mais próximo após o deslocamento grosseiro dos centróides
        allA = np.array([p for v in pa.values() for p in v]); allB = np.array([p for v in pb.values() for p in v])
        g = allA.mean(0) - allB.mean(0)
        for k_, la in pa.items():
            lb = np.array(pb.get(k_, []))
            if not len(lb): continue
            for p in la:
                j = np.argmin(np.hypot(lb[:, 0] + g[0] - p[0], lb[:, 1] + g[1] - p[1]))
                dxs.append(p[0] - lb[j][0]); dys.append(p[1] - lb[j][1])
        ddx, ddy = float(np.median(dxs)), float(np.median(dys))
        disp = float(np.median(np.hypot(np.array(dxs) - ddx, np.array(dys) - ddy)))
        print(f"   alinhamento por {len(dxs)} textos: desloc {ddx:.2f}, {ddy:.2f} m; desvio mediano {disp:.2f} m")
        dx, dy = ddx / RES, ddy / RES
    else:
        a = bbox_camada(P, md["camada_ref"]); b = bbox_camada(Q, md["camada_ref"])
        dw, dh = (a[2] - a[0]) / (b[2] - b[0]), (a[3] - a[1]) / (b[3] - b[1])
        assert abs(dw - 1) < 0.01 and abs(dh - 1) < 0.01, f"camada de referência com tamanho diferente: {dw:.3f} {dh:.3f}"
        dx, dy = (a[0] - b[0]) / RES, (a[1] - b[1]) / RES
    H = int(P.p.rect.height * P.k / RES) + 2; W = int(P.p.rect.width * P.k / RES) + 2
    m = cv2.warpAffine(mq, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H), flags=cv2.INTER_NEAREST)
    return m, [f"transferida de {md['pdf']} pela referência {md.get('camada_ref') or md.get('texto_ref')} (deslocamento {dx*RES:.2f}, {dy*RES:.2f} m)"] + cam


def caixas(P, camadas, tam_max=3.0):
    pts = []
    for d in P.dr:
        ly = d.get("layer") or ""
        if not any(casa_camada(ly, c) for c in camadas): continue
        r = d["rect"] * P.M
        if r.width * P.k <= tam_max and r.height * P.k <= tam_max:
            pts.append(((r.x0 + r.x1) / 2 * P.k, (r.y0 + r.y1) / 2 * P.k))
    return np.array(pts) if pts else np.zeros((0, 2))


def dentro(mask, x, y):
    H, W = mask.shape; i, j = int(y / RES), int(x / RES)
    return 0 <= i < H and 0 <= j < W and mask[i, j] > 0


def frac(seg, mask, passo=0.5):
    (x0, y0), (x1, y1) = seg; n = max(2, int(math.dist(*seg) / passo))
    return sum(dentro(mask, x0 + (i + .5) / n * (x1 - x0), y0 + (i + .5) / n * (y1 - y0)) for i in range(n)) / n


def processa(cfg_prancha, cfg_geral):
    P = Prancha(cfg_prancha["pdf"], cfg_prancha.get("escala", 250))
    if cfg_prancha.get("vagas_texto"):
        # vagas escritas como texto (ex.: "VAGA"): um disco por vaga + fechamento
        H = int(P.p.rect.height * P.k / RES) + 2; W = int(P.p.rect.width * P.k / RES) + 2
        m0 = np.zeros((H, W), np.uint8)
        n_v = 0
        for t, (x0, y0, x1, y1), _ in P.textos():
            if re.fullmatch(cfg_prancha["vagas_texto"], t.strip()):
                cv2.circle(m0, (int((x0 + x1) / 2 / RES), int((y0 + y1) / 2 / RES)), int(2.0 / RES), 255, -1); n_v += 1
        mask = fecha(m0, cfg_geral.get("fecho", 4.5), 1.5)
        cont, hier = cv2.findContours(mask, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
        if hier is not None:
            for i, h in enumerate(hier[0]):
                if h[3] >= 0 and cv2.contourArea(cont[i]) * RES * RES <= 2500: cv2.drawContours(mask, cont, i, 255, -1)
        cam_vaga = [f"{n_v} textos '{cfg_prancha['vagas_texto']}'"]
    elif cfg_prancha.get("mascara_de"):
        mask, cam_vaga = mascara_transferida(P, cfg_prancha["mascara_de"], cfg_geral)
    else:
        mask, cam_vaga = mascara_viario(P, cfg_prancha["vagas"], cfg_geral.get("fecho", 4.5),
                                        barreiras=(cfg_prancha.get("guias") or []) + (cfg_prancha.get("predios_linha") or []) or None, cresce_m=cfg_prancha.get("cresce_m", 5.0),
                                        predios=cfg_prancha.get("predios"), sementes=cfg_prancha.get("eixos"),
                                        jardim=cfg_prancha.get("jardim"))
    if cfg_prancha.get("areas_operador"):
        # Lição de 14/10: o operador marcou em roxo o acesso pela portaria e a rotatória (viário sem vagas), que o
        # motor não pega porque parte das vagas. A área dele entra INTEIRA, sem tirar a pegada dos prédios: no Obra P2 a
        # pegada (camada de projeção) fechava a cobertura da portaria sobre as pistas das cancelas e tirava 134-151 m²
        # do que o operador marcou. Custo declarado: os poucos metros dentro da guarita e do serviço contam como viário.
        op = areas_operador(P, cfg_prancha["areas_operador"])
        H_, W_ = mask.shape; op = op[:H_, :W_]
        if op.shape != mask.shape: op = np.pad(op, ((0, H_ - op.shape[0]), (0, W_ - op.shape[1])))
        mask = cv2.bitwise_or(mask, op)
        cam_vaga = cam_vaga + [f"+ área do operador ({cfg_prancha['areas_operador']}, {int((op > 0).sum() * RES * RES)} m²)"]
    terreno = None
    if cfg_prancha.get("terreno"):
        sel = {n for n in {d.get('layer') or '' for d in P.dr} if any(casa_camada(n, c) for c in cfg_prancha["terreno"])}
        lin = rasteriza(P, P.segs(sel), 2)
        r = max(1, int(3.0 / RES)); kk = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
        lin = cv2.morphologyEx(lin, cv2.MORPH_CLOSE, kk)
        cont, _ = cv2.findContours(lin, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if cont:
            big = max(cont, key=cv2.contourArea)
            area = cv2.contourArea(big) * RES * RES
            if area >= cfg_prancha.get("terreno_area_min", 15000):
                terreno = np.zeros_like(lin); cv2.drawContours(terreno, [big], -1, 255, -1)
        print(f"   terreno: {'%.0f m²' % area if cont else 'sem contorno'}{'' if terreno is not None else ' (descartado)'}")
    casca = None
    if cfg_prancha.get("publico_por_casca", True):
        ys, xs = np.nonzero(mask)
        if len(xs):
            hull = cv2.convexHull(np.stack([xs, ys], 1).astype(np.int32))
            casca = np.zeros_like(mask); cv2.fillPoly(casca, [hull], 255)
            r = int(3.0 / RES); casca = cv2.dilate(casca, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))
    textos = P.textos()
    trechos_out = []
    resumo = defaultdict(float)
    q = lambda p: (round(p[0] / .25), round(p[1] / .25))
    # etapa A: rede e trechos (cadeias entre nós de grau != 2) de cada sistema
    S = []
    for sis in cfg_prancha["sistemas"]:
        segs = [s for s in rede(P, sis["camadas"], [tuple(c) for c in sis["cores"]], ponte_m=sis.get("ponte_m", 0.0))
                if math.dist(*s) >= 0.05]
        if not segs: continue
        G = nx.MultiGraph()
        for i, s_ in enumerate(segs):
            G.add_edge(q(s_[0]), q(s_[1]), key=i)
        vis = set(); cadeias = []
        for u, v, k in G.edges(keys=True):
            if k in vis: continue
            cad = [k]; vis.add(k)
            for a_, b_ in ((u, v), (v, u)):
                cur, prev_k = b_, k
                while G.degree(cur) == 2:
                    nxt = [(w, kk) for _, w, kk in G.edges(cur, keys=True) if kk != prev_k]
                    if not nxt or nxt[0][1] in vis: break
                    w, kk = nxt[0]; vis.add(kk); cad.append(kk); prev_k = kk; cur = w
            cadeias.append(cad)
        seg_cad = {k: ci for ci, cad in enumerate(cadeias) for k in cad}
        S.append({"sis": sis, "segs": segs, "cadeias": cadeias, "seg_cad": seg_cad, "rot_cad": defaultdict(list),
                  "mids": np.array([((s_[0][0] + s_[1][0]) / 2, (s_[0][1] + s_[1][1]) / 2) for s_ in segs])})
    # etapa B: cada rótulo vai para o trecho paralelo mais próximo, entre os sistemas que aceitam aquele rótulo
    for t, (x0, y0, x1, y1), dr in textos:
        m = ROT.search(t)
        if not m: continue
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        best = None
        for si, X in enumerate(S):
            sis = X["sis"]
            if not any(re.search(p, t, re.I) for p in sis.get("rotulos_aceitos", [".*"])): continue
            if any(re.search(p, t, re.I) for p in sis.get("rotulos_recusados", [])): continue
            d2 = np.hypot(X["mids"][:, 0] - cx, X["mids"][:, 1] - cy)
            for idx in np.argsort(d2)[:60]:
                s_ = X["segs"][idx]
                ax, ay = s_[0]; bx, by = s_[1]; vx, vy = bx - ax, by - ay; L2 = vx * vx + vy * vy or 1e-9
                tt = max(0, min(1, ((cx - ax) * vx + (cy - ay) * vy) / L2))
                dist = math.hypot(ax + tt * vx - cx, ay + tt * vy - cy)
                if dist > sis.get("raio_rotulo", 4.0): continue
                if dr is not None and math.dist(*s_) > 0.5:
                    Ls = math.sqrt(L2)
                    cosang = max(abs((vx * dr[0] - vy * dr[1]) / Ls), abs((vx * dr[0] + vy * dr[1]) / Ls))
                    if cosang < 0.8: continue
                if best is None or dist < best[0]: best = (dist, si, idx)
        if best:
            _, si, idx = best
            mult = int(m.group(1)) if m.group(1) else 1
            mat = (m.group(2) or m.group(4) or "").upper().replace(" ", "")
            mat = {"COLETOROCRE": "OCRE", "C.S.": "CS", "C.A.": "CA", "TUBODRENO": "DRENO", "AÇO": "AG", "ACO": "AG"}.get(mat, mat)
            S[si]["rot_cad"][S[si]["seg_cad"][idx]].append((mult, mat, int(m.group(3)), t))
    for X in S:
        sis, segs, cadeias, rot_cad = X["sis"], X["segs"], X["cadeias"], X["rot_cad"]
        # rótulo do trecho: o mais frequente; sem rótulo → herda do vizinho (até 6 passos)
        rot = {}
        for ci, rs in rot_cad.items():
            rot[ci] = (Counter((r[0], r[1], r[2]) for r in rs).most_common(1)[0][0], "lido", "; ".join(sorted({r[3] for r in rs}))[:80])
        ponta = {}
        for ci, cad in enumerate(cadeias):
            ns = set()
            for k in cad:
                s = segs[k]; ns |= {q(s[0]), q(s[1])}
            ponta[ci] = ns
        no_cad = defaultdict(set)
        for ci, ns in ponta.items():
            for n in ns: no_cad[n].add(ci)
        for _ in range(6):
            novos = {}
            for ci in range(len(cadeias)):
                if ci in rot: continue
                viz = [rot[cj] for n in ponta[ci] for cj in no_cad[n] if cj in rot and cj != ci]
                if viz:
                    novos[ci] = (Counter(v[0] for v in viz).most_common(1)[0][0], "herdado", "")
            if not novos: break
            rot.update(novos)
        # classe por PEDAÇO (segmento), não por trecho: o trecho que sai do viário para a rua pública é cortado na borda
        cls = {}
        for k, s_ in enumerate(segs):
            if casca is not None and frac(s_, casca) < 0.5: cls[k] = "publico"
            elif frac(s_, mask) >= 0.5: cls[k] = "viario"
        # ligação: do viário para fora, pedaço a pedaço, até a primeira caixa (ou o limite de metros)
        cx_pts = caixas(P, sis.get("caixas", []))
        def tem_caixa(n):
            if not len(cx_pts): return False
            x, y = n[0] * .25, n[1] * .25
            return bool((np.hypot(cx_pts[:, 0] - x, cx_pts[:, 1] - y) < sis.get("raio_caixa", 0.9)).any())
        no_seg = defaultdict(list)
        for k, s_ in enumerate(segs):
            no_seg[q(s_[0])].append(k); no_seg[q(s_[1])].append(k)
        limite = sis.get("ligacao_max_m", 60)
        fila = [(n, 0.0) for k, c in cls.items() if c == "viario" for n in (q(segs[k][0]), q(segs[k][1]))]
        melhor = {}
        while fila:
            n, acum = fila.pop()
            if n in melhor and melhor[n] <= acum: continue
            melhor[n] = acum
            if acum > 0 and tem_caixa(n): continue
            if sis.get("para_em_derivacao") and acum > 0 and len(no_seg[n]) > 2: continue
            for k in no_seg[n]:
                if k in cls and cls[k] != "ligacao": continue
                nova = acum + math.dist(*segs[k])
                if nova > limite: continue
                cls[k] = "ligacao"
                for m2 in (q(segs[k][0]), q(segs[k][1])):
                    if m2 != n: fila.append((m2, nova))
        # saída: por trecho (cadeia) e por classe
        for ci, cad in enumerate(cadeias):
            padrao = ((1, "", sis["dn_padrao"]), "camada", "") if sis.get("dn_padrao") else ((1, "", 0), "sem rotulo", "")
            (mult, mat, dn), fonte, txt = rot.get(ci, padrao)
            mat = mat or sis.get("material_padrao", "")
            grupos = defaultdict(list)
            for k in cad: grupos[cls.get(k, "fora")].append(k)
            for c, ks in grupos.items():
                Lc = sum(math.dist(*segs[k]) for k in ks)
                trechos_out.append({"sistema": sis["nome"], "classe": c, "metros": round(Lc, 2), "mult": mult,
                                    "material": mat, "dn": dn, "fonte_rotulo": fonte, "rotulo": txt, "trecho": ci,
                                    "geom": [[round(segs[k][0][0], 2), round(segs[k][0][1], 2), round(segs[k][1][0], 2), round(segs[k][1][1], 2)] for k in ks]})
                resumo[(c, sis["nome"], mat, dn)] += Lc * mult
    return P, mask, cam_vaga, trechos_out, resumo


if __name__ == "__main__":
    from dados import entra_na_raiz
    args = entra_na_raiz()          # --dados DIR ou MEP_VIARIO_DADOS: raiz dos PDFs e das saídas
    cfg = yaml.safe_load(open(args[0]))
    for pr in cfg["pranchas"]:
        P, mask, cam_vaga, tr, res = processa(pr, cfg)
        out = pr["saida"]
        np.save(out + "_mascara.npy", mask)
        json.dump({"pdf": pr["pdf"], "escala": pr.get("escala", 250), "camadas_vaga": cam_vaga,
                   "trechos": tr}, open(out + ".json", "w"), ensure_ascii=False)
        print(f"== {pr['pdf']}  (vagas: {cam_vaga})")
        for (c, s, mat, dn), m in sorted(res.items()):
            if c in ("viario", "ligacao") and m > 0.5:
                print(f"   {c:<8} {s:<10} {mat:<10} Ø{dn:<4} {m:8.1f} m")
        tot = defaultdict(float)
        for (c, s, mat, dn), m in res.items(): tot[c] += m
        print("   totais:", {k: round(v) for k, v in tot.items()})
