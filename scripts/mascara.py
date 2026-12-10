"""Máscara raster do viário: rasteriza as camadas da rua/vagas e fecha (OpenCV). Resolução em m/px."""
import numpy as np, cv2, math
RES = 0.25

def rasteriza(P, segs, larg_px=1):
    W = int(P.p.rect.width * P.k / RES) + 2; H = int(P.p.rect.height * P.k / RES) + 2
    m = np.zeros((H, W), np.uint8)
    for (a, b) in segs:
        cv2.line(m, (int(a[0] / RES), int(a[1] / RES)), (int(b[0] / RES), int(b[1] / RES)), 255, larg_px)
    return m

def fecha(m, raio_m, abre_m=0, area_min_m2=150):
    r = max(1, int(raio_m / RES))
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    f = cv2.morphologyEx(m, cv2.MORPH_CLOSE, k)
    if abre_m:
        ra = max(1, int(abre_m / RES)); ka = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * ra + 1, 2 * ra + 1))
        f = cv2.morphologyEx(f, cv2.MORPH_OPEN, ka)
    n, lab, st, _ = cv2.connectedComponentsWithStats(f)
    out = np.zeros_like(f)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] * RES * RES >= area_min_m2: out[lab == i] = 255
    return out

def fracao_dentro(seg, mask, passo=0.5):
    (x0, y0), (x1, y1) = seg; L = math.dist(seg[0], seg[1]); n = max(2, int(L / passo))
    H, W = mask.shape; d = 0
    for i in range(n):
        t = (i + 0.5) / n; x = int((x0 + t * (x1 - x0)) / RES); y = int((y0 + t * (y1 - y0)) / RES)
        if 0 <= y < H and 0 <= x < W and mask[y, x]: d += 1
    return d / n
