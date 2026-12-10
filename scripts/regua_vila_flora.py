"""Régua do motor do viário: compara a saída do motor no Obra F com o tracejado vermelho do operador.

O gabarito é `modelo-vila-flora/tracejado_felipe.json` (205 anotações do operador na folha 3002.HID.EX.0103.IMP-R00,
coordenadas já sem a rotação de 270°). A saída do motor é `saida/vf_hid.json` (rodar antes:
`levantar_viario.py cfg_vila_flora.yaml`).

Métricas, medidas ao longo do tracejado (passo de 0,25 m, tolerância lateral de 1 m):
  cobertura = parte do tracejado que está sobre a rede E foi marcada VIÁRIO pelo motor
  precisão  = parte dos trechos VIÁRIO do motor que cai sobre o tracejado
  faltas por causa: junto ao talude (coletor entre fileiras de casas) × outras
Compara com `regua_vila_flora_esperado.json` (tolerância de 2 pontos percentuais). Saída 0 = passou, 1 = regrediu.

Uso: python regua_vila_flora.py [--gravar] [--dados RAIZ_DOS_DADOS]   (--gravar troca o esperado pelo resultado atual)
"""
import sys, json
import numpy as np, cv2
from viario import Prancha
from mascara import RES
from levantar_viario import _sel

PDF = "modelo-vila-flora/3002.HID.EX.0103.IMP-R00.pdf"
GAB = "modelo-vila-flora/tracejado_felipe.json"
SAI = "saida/vf_hid.json"
ESP = "regua_vila_flora_esperado.json"
TOL_M = 1.0      # tolerância lateral entre o tracejado e o eixo do tubo
TOL_PP = 2.0     # tolerância da comparação com o esperado, em pontos percentuais


def ras(segs, H, W, raio_m):
    m = np.zeros((H, W), np.uint8)
    for a, b in segs:
        cv2.line(m, (int(a[0] / RES), int(a[1] / RES)), (int(b[0] / RES), int(b[1] / RES)), 255, 1)
    r = max(1, int(raio_m / RES))
    return cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))


def amostra(segs, passo=0.25):
    for a, b in segs:
        A, B = np.array(a, float), np.array(b, float); L = float(np.linalg.norm(B - A)); n = max(1, int(L / passo))
        for t in (np.arange(n) + .5) / n:
            yield A + t * (B - A), L / n


def mede():
    P = Prancha(PDF, 250)
    J = json.load(open(SAI)); G = json.load(open(GAB))
    H = int(P.p.rect.height * P.k / RES) + 2; W = int(P.p.rect.width * P.k / RES) + 2
    tod = [g for t in J["trechos"] for g in t["geom"]]
    via = [g for t in J["trechos"] if t["classe"] == "viario" for g in t["geom"]]
    seg = lambda gs: [((g[0], g[1]), (g[2], g[3])) for g in gs]
    gab = [((a[0] * P.k, a[1] * P.k), (b[0] * P.k, b[1] * P.k)) for a, b in G["segmentos_pt"]]
    rT, rV, rG = ras(seg(tod), H, W, TOL_M), ras(seg(via), H, W, TOL_M), ras(gab, H, W, TOL_M)
    tal = ras(P.segs(_sel(P, ["AR - TALUDE"])), H, W, 4.0)
    cat = {"coberto": 0.0, "junto_ao_talude": 0.0, "outras_faltas": 0.0, "fora_da_rede": 0.0}
    for (x, y), dl in amostra(gab):
        X, Y = int(x / RES), int(y / RES)
        if not (0 <= Y < H and 0 <= X < W): continue
        k = "coberto" if rV[Y, X] else "fora_da_rede" if not rT[Y, X] else "junto_ao_talude" if tal[Y, X] else "outras_faltas"
        cat[k] += dl
    vt = vg = 0.0
    for (x, y), dl in amostra(seg(via)):
        X, Y = int(x / RES), int(y / RES)
        if 0 <= Y < H and 0 <= X < W:
            vt += dl; vg += dl * (rG[Y, X] > 0)
    sobre = cat["coberto"] + cat["junto_ao_talude"] + cat["outras_faltas"]
    return {"tracejado_sobre_a_rede_m": round(sobre), "coberto_m": round(cat["coberto"]),
            "falta_junto_ao_talude_m": round(cat["junto_ao_talude"]), "falta_outras_m": round(cat["outras_faltas"]),
            "viario_do_motor_m": round(vt), "viario_fora_do_tracejado_m": round(vt - vg),
            "cobertura_pct": round(100 * cat["coberto"] / max(1, sobre), 1), "precisao_pct": round(100 * vg / max(1, vt), 1)}


if __name__ == "__main__":
    from dados import entra_na_raiz
    entra_na_raiz()            # --dados DIR ou MEP_VIARIO_DADOS: raiz com modelo-vila-flora/ e saida/
    r = mede()
    for k, v in r.items(): print(f"  {k:<30} {v}")
    if "--gravar" in sys.argv:
        json.dump(r, open(ESP, "w"), ensure_ascii=False, indent=1); print("esperado gravado em", ESP); sys.exit(0)
    e = json.load(open(ESP)); falhou = False
    for k in ("cobertura_pct", "precisao_pct"):
        if r[k] < e[k] - TOL_PP:
            print(f"REGREDIU: {k} {r[k]} < esperado {e[k]} − {TOL_PP}"); falhou = True
        elif r[k] > e[k] + TOL_PP:
            print(f"MELHOROU: {k} {r[k]} > esperado {e[k]} (rodar com --gravar para subir a meta)")
    print("PASSOU" if not falhou else "FALHOU"); sys.exit(1 if falhou else 0)
