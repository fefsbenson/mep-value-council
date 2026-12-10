"""Mapeamento do levantamento do viário nas folhas: cada trecho medido desenhado sobre a prancha, com a LINHA da planilha.

Lê o `mapa` gravado por viario-planilha.py (cada ponto medido pelo eixo com a linha da aba de levantamento, o item, o Ø,
o escopo; ou o motivo de ter ficado fora) e grava, por folha, um PDF com:
  pág. 1  legenda: cada linha da planilha (cor, descrição, metros no viário e na ligação) e o que ficou a conferir;
  pág. 2  a própria folha com os trechos pintados por item (cheio = viário; tracejado = ligação até a 1ª caixa;
          magenta = a conferir; cinza = concreto simples; marrom = concreto armado) e etiquetas "L12 · SR 100 · 18,4 m" ao longo de cada trecho;
          conexões levantadas (gás) marcadas com um círculo e a linha da planilha.
O que saiu do levantamento NÃO aparece no mapeamento (operador, 15/10/2026: "tire o tópico que informa o que foi retirado,
isso não importa").
Quem recebe a planilha confere cada quantidade direto no projeto.

Uso: viario-mapa.py MAPA.json PASTA_SAIDA [--dados RAIZ]
"""
import os, sys, json, math, argparse
from collections import defaultdict
import pymupdf

ap = argparse.ArgumentParser(); ap.add_argument("mapa"); ap.add_argument("saida"); ap.add_argument("--dados", default=".")
a = ap.parse_args()
MP = json.load(open(a.mapa)); os.makedirs(a.saida, exist_ok=True)
COR = {"pvc_serie_r": (0.0, 0.42, 0.95), "ocre": (0.85, 0.42, 0.0), "concreto_simples": (0.45, 0.45, 0.45), "concreto_armado": (0.5, 0.3, 0.1),
       "pead_agua": (0.0, 0.62, 0.2), "pead_incendio": (0.9, 0.0, 0.0), "pead_gas": (0.8, 0.65, 0.0), "sigas_gas": (0.85, 0.55, 0.0)}
CURTO = {"pvc_serie_r": "SR", "ocre": "Ocre", "concreto_simples": "C.S.", "concreto_armado": "C.A.", "pead_agua": "PEAD", "pead_incendio": "PEAD inc.", "pead_gas": "PEAD gás", "sigas_gas": "Sigas"}
SIS = {"ESGOTO": "Esgoto", "GORDURA": "Gordura", "PLUVIAL": "Pluvial", "AGUA_FRIA": "Água fria", "RECALQUE": "Recalque",
       "INCENDIO": "Incêndio", "TORNEIRAS": "Torneiras", "GAS_REDE": "Gás", "GAS_PEX": "Gás PEX"}
br = lambda v: f"{v:,.1f}".replace(",", "X").replace(".", ",").replace("X", ".")


def trechos(pts, chave):
    """Agrupa pontos vizinhos (≤ 0,6 m) com a mesma chave em trechos contínuos."""
    g = defaultdict(list)
    for i, q in enumerate(pts): g[(int(q["x"] // 0.6), int(q["y"] // 0.6))].append(i)
    visto, out = set(), []
    for i in range(len(pts)):
        if i in visto: continue
        fila, comp = [i], []; visto.add(i)
        while fila:
            j = fila.pop(); comp.append(j); q = pts[j]
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for k in g.get((int(q["x"] // 0.6) + dx, int(q["y"] // 0.6) + dy), []):
                        if k not in visto and chave(pts[k]) == chave(q) and math.hypot(pts[k]["x"] - q["x"], pts[k]["y"] - q["y"]) <= 0.6:
                            visto.add(k); fila.append(k)
        out.append([pts[j] for j in comp])
    return out


os.chdir(a.dados)
for pr in MP["pranchas"]:
    M = json.load(open(pr["medicao"])); pts = [q for q in MP["pontos"] if q["folha"] == pr["folha"] and q["sit"] != "retirado"]
    cns = [c for c in MP.get("conexoes", []) if c["folha"] == pr["folha"]]
    if not pts: continue
    src = pymupdf.open(M["pdf"]); esc = json.load(open(M["motor"])).get("escala", 250) if os.path.exists(M.get("motor", "")) else 250
    k = esc * 0.0254 / 72
    out = pymupdf.open()
    # ---- pág. 1: legenda
    leg = out.new_page(width=842, height=1191)   # A3 em pé
    y = 50
    leg.insert_text((40, y), f"MAPEAMENTO DO LEVANTAMENTO · {MP['obra'].upper()} · {MP['codigo']}", fontsize=14, fontname="hebo"); y += 22
    leg.insert_text((40, y), f"Folha {pr['folha']} - {pr['titulo']}", fontsize=11, fontname="helv"); y += 16
    leg.insert_text((40, y), f"Cada trecho levantado está desenhado na página 2 com a linha da aba \"{MP['aba']}\" (L = linha).", fontsize=9, fontname="helv"); y += 13
    leg.insert_text((40, y), "Traço cheio = viário · tracejado = ligação até a 1ª caixa" + (" · magenta = a conferir (fora da lista)" if any(q["sit"] == "conferir" for q in pts) else "") + ". Cinza e marrom são concreto (C.S. e C.A.)." + (" Círculo = conexão." if cns else ""), fontsize=9, fontname="helv"); y += 24
    tot = defaultdict(lambda: [0.0, 0.0]); info = {}
    for q in pts:
        if q["sit"] == "lista":
            tot[q["linha"]][0 if q["grupo"] == "Viário" else 1] += q["m"]; info[q["linha"]] = (q["fam"], q["desc"], q["sis"])
    for x_, t_ in ((40, "Linha"), (90, "Item da planilha"), (420, "Sistema"), (520, "Viário (m)"), (600, "Ligação (m)")):
        leg.insert_text((x_, y), t_, fontsize=9, fontname="hebo")
    y += 6; leg.draw_line((40, y), (800, y), color=(0.24, 0.32, 0.48), width=0.8); y += 14
    for ln in sorted(info):
        f, d, s = info[ln]
        leg.draw_rect(pymupdf.Rect(40, y - 8, 58, y), color=COR[f], fill=COR[f])
        leg.insert_text((62, y), f"L{ln}", fontsize=9, fontname="hebo")
        leg.insert_text((90, y), d, fontsize=9, fontname="helv"); leg.insert_text((420, y), SIS.get(s, s), fontsize=9, fontname="helv")
        leg.insert_text((520, y), br(tot[ln][0]), fontsize=9, fontname="helv"); leg.insert_text((600, y), br(tot[ln][1]), fontsize=9, fontname="helv"); y += 15
    for ln in sorted({c["linha"] for c in cns}):
        c0_ = next(c for c in cns if c["linha"] == ln); nn = sum(1 for c in cns if c["linha"] == ln)
        leg.draw_circle((49, y - 4), 4.5, color=COR[c0_["fam"]], width=1.4)
        leg.insert_text((62, y), f"L{ln}", fontsize=9, fontname="hebo")
        leg.insert_text((90, y), c0_["desc"], fontsize=9, fontname="helv"); leg.insert_text((420, y), SIS.get(c0_["sis"], c0_["sis"]), fontsize=9, fontname="helv")
        leg.insert_text((520, y), f"{nn} un", fontsize=9, fontname="helv"); y += 15
    fora = defaultdict(float)
    for q in pts:
        if q["sit"] == "conferir": fora[(q["sit"], SIS.get(q["sis"], q["sis"]), q["motivo"])] += q["m"]
    if fora:
        y += 14; leg.insert_text((40, y), "A conferir (fora da lista)", fontsize=10, fontname="hebo"); y += 16
        for (sit, s, mot), m in sorted(fora.items()):
            leg.draw_rect(pymupdf.Rect(40, y - 8, 58, y), color=(0.85, 0, 0.85), fill=(0.85, 0, 0.85))
            leg.insert_textbox(pymupdf.Rect(62, y - 9, 800, y + 20), f"{s} · {br(m)} m - {mot}", fontsize=8, fontname="helv")
            y += 26
    # ---- pág. 2: a folha com os trechos
    out.insert_pdf(src, from_page=0, to_page=0); pg = out[-1]; inv = ~pg.rotation_matrix
    # o PDF do projetista traz anotações "AutoCAD SHX Text" (retângulos invisíveis aqui, mas o Drive e o navegador os
    # desenham como quadradinhos por cima da folha): saem do mapeamento (Obra P2, 15/10/2026)
    while pg.first_annot: pg.delete_annot(pg.first_annot)
    P = lambda x_, y_: pymupdf.Point(x_ / k, y_ / k) * inv
    sh = pg.new_shape()
    for q in pts:
        ux, uy = q["u"]; h = q["m"] / 2 + 0.03
        p0, p1 = P(q["x"] - ux * h, q["y"] - uy * h), P(q["x"] + ux * h, q["y"] + uy * h)
        if q["sit"] == "lista":
            cor = COR[q["fam"]]; tr = None if q["grupo"] == "Viário" else "[3 2] 0"
        else:
            cor = (0.85, 0, 0.85); tr = "[1 1] 0"
        sh.draw_line(p0, p1); sh.finish(color=cor, width=2.2, dashes=tr, stroke_opacity=0.8)
    for c in cns:
        sh.draw_circle(P(c["x"], c["y"]), 7); sh.finish(color=COR[c["fam"]], width=1.6)
    sh.commit()
    rot = pg.rotation
    grupos_cn = defaultdict(list)                      # tê + reduções no mesmo ponto: uma etiqueta de várias linhas
    for c in cns: grupos_cn[(round(c["x"], 1), round(c["y"], 1))].append(c)
    for (gx, gy), cs in grupos_cn.items():
        for j_, c in enumerate(cs):
            nome_ = c["desc"].replace(" Sigas Termofusão SGT", "").replace(" mm", "")
            pg.insert_text(P(gx + 1.0, gy - 1.0 + j_ * 1.3), f"L{c['linha']} · {nome_}" + ("" if "×" in nome_ else ""), fontsize=3.6, fontname="hebo", color=COR[c["fam"]], rotate=rot)
    for tc in trechos([q for q in pts if q["sit"] == "lista"], lambda q: (q["linha"], q["grupo"])):
        m = sum(q["m"] for q in tc)
        if m < 1.5: continue
        q = sorted(tc, key=lambda q_: (q_["x"], q_["y"]))[len(tc) // 2]
        txt = f"L{q['linha']} · {CURTO[q['fam']]} {q['dn']} · {br(m)} m"
        pt = P(q["x"], q["y"])
        pg.insert_text(pt, txt, fontsize=3.2, fontname="hebo", color=COR[q["fam"]], rotate=rot, render_mode=0)
    nome = os.path.join(a.saida, f"{pr['folha']} - Mapeamento - {MP['codigo']}.pdf")
    out.save(nome, garbage=3, deflate=True); print("gravado:", nome)
