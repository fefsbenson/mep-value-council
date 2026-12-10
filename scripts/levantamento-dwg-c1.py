"""C10 — DWG → formato do C1 (levantamento-vetor.py), com camada, tipo de linha e blocos.

Lê o DWG (convertido pelo ler-dwg: ODA File Converter → DXF) e devolve as corridas de eletroduto no mesmo
formato que o C1 tira do PDF, nas coordenadas do PDF plotado da mesma prancha, para o resto do motor
(grafo, tracinhos, símbolos) continuar lendo o PDF sem saber de onde veio a geometria.

O que o DWG dá e o PDF não:
- comprimento medido no modelo (não no papel), sem erro de escala;
- cheia × tracejada pelo TIPO DE LINHA da entidade/camada (não por encadear traços soltos);
- a camada (no ObraM: EIL-ELO-…-TET = teto, -ALV = parede, -PIS = piso);
- blocos com atributos (pontos, caixas, luminárias), na posição do PDF.

Alinhamento modelo → PDF (a prancha pode estar girada e o plot tem margem própria):
1. palavras únicas que existem no DWG (TEXT/MTEXT/ATTRIB) e no PDF → RANSAC de similaridade (escala, rotação,
   espelho, translação);
2. refino pela geometria: os pontos do eletroduto do DWG contra os traços do PDF na mesma camada (ICP);
3. conferência: % dos pontos amostrados do DWG a até 1 pt de um traço do PDF da mesma camada.

Chamadas de fiação (MULTILEADER): no padrão SPHE (ObraM) os tiques NÃO estão no bloco de anotação EIL_*_LINK_*
(só atributos). Estão num MULTILEADER (camada …FIA…LCH) cujo conteúdo é um bloco ELEADER_* (tiques + número do
circuito acima de cada grupo + letra de comando abaixo do retorno) e cuja seta encosta no eletroduto. Com
--chamadas REGEX (camada), cada chamada sai com as setas, os tiques e os textos, nas coordenadas do PDF.

Uso (porte de mep-open-source/dwg/dwg_para_c1.py; venv da squad o ambiente Python do pacote (.venv)):
  python levantamento-dwg-c1.py PRANCHA.dwg --pdf PRANCHA.pdf --camadas "EIL-ELO" --saida c1_dwg.json
         [--layout NOME] [--chamadas "FIA.*LCH"] [--bbox-blocos "^SPHE-E"]
Saída (igual ao C1, mais campos extras):
  {vista: {escala, m_por_pt, corridas: [{id, estilo, linha, pts_pt, comprimento_m, camada, tipo_linha}],
           blocos: [{nome, camada, xy_pt, atributos, ocultos, pai, prof, rot, atributos_xy_pt, bbox_pt}],
           chamadas: [{id, camada, bloco, setas_pt, lideres_pt, tiques_pt, textos}], conferencia_escala, alinhamento}}
  atributos_xy_pt = posição de cada atributo VISÍVEL (ponto de alinhamento); bbox_pt só nos blocos de --bbox-blocos.
Leva ~10 min no ObraM 016 (conversão ODA + 130 mil entidades).
"""
import argparse
import json
import math
import os
import random
import re
import sys
from collections import Counter, defaultdict

import numpy as np
import pymupdf
import ezdxf
from ezdxf import bbox as ezbbox
from ezdxf import path as ezpath

sys.path.insert(0, os.path.expanduser(os.environ.get("MVC_DWG_TOOLS", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".claude", "skills", "ler-dwg", "scripts"))))
import dwg_ler as L  # noqa: E402
import dwg_indice as DI  # noqa: E402

PT_M = 0.0254 / 72


def tipo_linha(doc, e, camada):
    lt = e.dxf.get("linetype", "BYLAYER")
    if lt.upper() in ("BYLAYER", "BYBLOCK"):
        try:
            lt = doc.layers.get(camada).dxf.linetype
        except Exception:
            lt = "Continuous"
    return lt


def wcs(e, p):
    """Ponto de INSERT/TEXT/ATTRIB está no OCS da entidade. Bloco espelhado costuma vir com extrusão (0,0,−1): sem
    converter, o x sai trocado de sinal e o bloco cai fora da janela (ObraM 016: o QD dos 6 aptos do bloco
    '3-10-11-16-20-36' sumia)."""
    ex = e.dxf.get("extrusion")
    if ex is not None and (abs(ex[0]) > 1e-9 or abs(ex[1]) > 1e-9 or ex[2] < 0):
        return e.ocs().to_wcs(p)
    return p


def pos_texto(t):
    """Ponto de referência de TEXT/ATTRIB (WCS): o de alinhamento quando o texto não é alinhado à esquerda na base."""
    if (t.dxf.get("halign", 0) or t.dxf.get("valign", 0)) and t.dxf.hasattr("align_point"):
        return wcs(t, t.dxf.align_point)
    return wcs(t, t.dxf.insert)


def registrar_chamada(doc, e, cam, janela, chamadas):
    """MULTILEADER de fiação: setas (1º vértice de cada linha de chamada), linhas, tiques e textos do bloco-conteúdo."""
    x0, y0, x1, y1 = janela
    ctx = e.context
    lideres = []
    for ld in ctx.leaders:
        for ln in ld.lines:
            pts = [(v.x, v.y) for v in ln.vertices] + [(ld.last_leader_point.x, ld.last_leader_point.y)]
            lideres.append(pts)
    if not any(x0 <= x <= x1 and y0 <= y <= y1 for pts in lideres for x, y in pts[:1]):
        return
    nome_bloco = None
    if ctx.block is not None:
        try:
            nome_bloco = doc.entitydb[ctx.block.block_record_handle].dxf.name
        except Exception:
            nome_bloco = None
    tiques, txts = [], []
    for v in e.virtual_entities():
        if v.dxftype() != "INSERT" or (nome_bloco and v.dxf.name != nome_bloco):
            continue                                   # linhas de chamada e pontas de seta já estão em `lideres`
        for w in v.virtual_entities():
            wt = w.dxftype()
            if wt in ("TEXT", "MTEXT"):
                p = pos_texto(w) if wt == "TEXT" else w.dxf.insert
                txts.append(((w.plain_text() if wt == "MTEXT" else w.dxf.text), p.x, p.y, w.dxf.get("char_height" if wt == "MTEXT" else "height", 0)))
            elif wt in ("LINE", "LWPOLYLINE", "POLYLINE"):
                try:
                    pts = [(q.x, q.y) for q in ezpath.make_path(w).flattening(0.005)]
                except Exception:
                    continue
                if len(pts) >= 2:
                    tiques.append({"pts": pts, "camada": w.dxf.get("layer", cam)})
    chamadas.append({"camada": cam, "bloco": nome_bloco, "lideres": lideres, "tiques": tiques, "textos": txts})


def explodir(doc, ents, janela, camadas_re, out, textos, blocos, camada_pai=None, prof=0, caminho=(),
             chamadas=None, chamadas_re=None, bbox_re=None):
    x0, y0, x1, y1 = janela
    for e in ents:
        t = e.dxftype()
        cam = e.dxf.get("layer", "0")
        if cam == "0" and camada_pai:
            cam = camada_pai
        if t == "INSERT":
            try:
                ins = wcs(e, e.dxf.insert)
                for at in e.attribs:  # atributo visível também é texto da prancha (circuito, código)
                    pa = wcs(at, at.dxf.insert)
                    if not at.is_invisible and x0 <= pa.x <= x1 and y0 <= pa.y <= y1:
                        textos.append((at.dxf.text, pa.x, pa.y, cam))
                filhos = list(e.virtual_entities()) if prof < 8 else []
                if x0 <= ins.x <= x1 and y0 <= ins.y <= y1:
                    atrs = {a.dxf.tag: a.dxf.text for a in e.attribs} if e.attribs else {}
                    ocultos = sorted(a.dxf.tag for a in e.attribs if a.is_invisible) if e.attribs else []
                    axy = {a.dxf.tag: (pos_texto(a).x, pos_texto(a).y) for a in e.attribs if not a.is_invisible}
                    bb = None
                    if bbox_re is not None and bbox_re.search(e.dxf.name.split("$")[-1]) and filhos:
                        ext = ezbbox.extents(filhos, fast=True)
                        if ext.has_data:
                            bb = (ext.extmin.x, ext.extmin.y, ext.extmax.x, ext.extmax.y)
                    blocos.append({"nome": e.dxf.name, "camada": cam, "xy": (ins.x, ins.y), "atributos": atrs,
                                   "ocultos": ocultos, "pai": list(caminho), "prof": prof,
                                   "rot": round(e.dxf.get("rotation", 0.0), 3), "axy": axy, "bbox": bb})
                if prof < 8:
                    explodir(doc, filhos, janela, camadas_re, out, textos, blocos, cam, prof + 1,
                             caminho + (e.dxf.name,), chamadas, chamadas_re, bbox_re)
            except Exception:
                pass
            continue
        if t == "MULTILEADER":
            if chamadas is not None and chamadas_re is not None and chamadas_re.search(cam):
                try:
                    registrar_chamada(doc, e, cam, janela, chamadas)
                except Exception:
                    pass
            continue
        if t in ("TEXT", "MTEXT"):
            try:
                p = wcs(e, e.dxf.insert) if t == "TEXT" else e.dxf.insert
                if x0 <= p.x <= x1 and y0 <= p.y <= y1:
                    txt = e.plain_text() if t == "MTEXT" else e.dxf.text
                    textos.append((txt, p.x, p.y, cam))
            except Exception:
                pass
            continue
        if not camadas_re.search(cam):
            continue
        try:
            p = ezpath.make_path(e)
        except Exception:
            continue
        for sub in (p.sub_paths() if p.has_sub_paths else [p]):
            pts = [(v.x, v.y) for v in sub.flattening(0.005)]
            if len(pts) < 2:
                continue
            if not any(x0 <= x <= x1 and y0 <= y <= y1 for x, y in pts):
                continue
            out.append({"camada": cam, "tipo_linha": tipo_linha(doc, e, cam), "pts_m": pts, "origem": t})


def ajustar_similaridade(pares, tol=6.0, it=4000):
    """RANSAC: z' = a·z + b (sem espelho) ou a·conj(z) + b (com espelho), z complexo. Devolve (a, b, espelho, inliers)."""
    if len(pares) < 2:
        return None
    Z = np.array([complex(m[0], m[1]) for m, _ in pares])
    W = np.array([complex(q[0], q[1]) for _, q in pares])
    melhor = (0, None)
    rng = random.Random(7)
    for _ in range(it):
        i, j = rng.sample(range(len(pares)), 2)
        for esp in (False, True):
            zi, zj = (np.conj(Z[i]), np.conj(Z[j])) if esp else (Z[i], Z[j])
            if abs(zj - zi) < 1e-9:
                continue
            a = (W[j] - W[i]) / (zj - zi)
            b = W[i] - a * zi
            pred = a * (np.conj(Z) if esp else Z) + b
            inl = np.abs(pred - W) < tol
            if inl.sum() > melhor[0]:
                melhor = (inl.sum(), (a, b, esp, inl))
    if melhor[1] is None:
        return None
    a, b, esp, inl = melhor[1]
    Zi = np.conj(Z[inl]) if esp else Z[inl]
    A = np.vstack([Zi, np.ones(len(Zi))]).T
    sol, *_ = np.linalg.lstsq(A, W[inl], rcond=None)
    return sol[0], sol[1], esp, inl


def aplicar(T, x, y):
    a, b, esp = T
    z = complex(x, -y) if esp else complex(x, y)
    w = a * z + b
    return (w.real, w.imag)


def segmentos_pdf(pagina, camadas):
    segs = defaultdict(list)
    for d in pagina.get_drawings():
        if d.get("layer") not in camadas:
            continue
        for it in d["items"]:
            if it[0] == "l":
                segs[d["layer"]].append((it[1].x, it[1].y, it[2].x, it[2].y))
            elif it[0] == "c":
                segs[d["layer"]].append((it[1].x, it[1].y, it[4].x, it[4].y))
    return {k: np.array(v) for k, v in segs.items()}


def dist_pontos_segs(P, S):
    """Distância de cada ponto P (n×2) ao segmento mais próximo de S (m×4), em blocos para caber na memória."""
    out = np.empty(len(P))
    A, B = S[:, :2], S[:, 2:]
    AB = B - A
    L2 = (AB ** 2).sum(1) + 1e-12
    for k in range(0, len(P), 2000):
        p = P[k:k + 2000, None, :]
        t = np.clip(((p - A) * AB).sum(2) / L2, 0, 1)
        proj = A + t[..., None] * AB
        out[k:k + 2000] = np.sqrt(((p - proj) ** 2).sum(2)).min(1)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dwg")
    ap.add_argument("--pdf", required=True)
    ap.add_argument("--camadas", default="ELO", help="regex das camadas de eletroduto")
    ap.add_argument("--layout", default=None)
    ap.add_argument("--vista", default="planta")
    ap.add_argument("--estilo", default="eletrica", help="nome de estilo que o grafo (C2) espera")
    ap.add_argument("--chamadas", default="FIA.*LCH",
                    help="regex da camada dos MULTILEADER de fiação (tiques + circuito); '' desliga")
    ap.add_argument("--bbox-blocos", default="",
                    help="regex do nome dos blocos de ponto que levam caixa (bbox_pt), p. ex. '^SPHE-E' no ObraM")
    ap.add_argument("--saida", required=True)
    a = ap.parse_args()

    dxf = L.converter(a.dwg) if a.dwg.lower().endswith(".dwg") else a.dwg
    doc = ezdxf.readfile(dxf)
    lays = [l for l in doc.layouts if l.name != "Model"]
    lay = next((l for l in lays if a.layout and a.layout in l.name), lays[0])
    vps = [v for v in DI._janelas(doc, lay) if not v["desligada"]]
    vp = max(vps, key=lambda v: v["papel_wh"][0] * v["papel_wh"][1])
    janela = vp["janela"]
    print(f"layout {lay.name} · viewport principal {vp['handle']} · janela {tuple(round(v, 1) for v in janela)}")

    corridas_m, textos, blocos, chamadas = [], [], [], []
    explodir(doc, doc.modelspace(), janela, re.compile(a.camadas), corridas_m, textos, blocos, chamadas=chamadas,
             chamadas_re=re.compile(a.chamadas) if a.chamadas else None,
             bbox_re=re.compile(a.bbox_blocos) if a.bbox_blocos else None)
    print(f"DWG: {len(corridas_m)} polilinhas nas camadas /{a.camadas}/ · {len(textos)} textos · {len(blocos)} blocos"
          f" · {len(chamadas)} chamadas de fiação")

    pag = pymupdf.open(a.pdf)[0]
    palavras = pag.get_text("words")
    cont_pdf = Counter(w[4] for w in palavras)
    pos_pdf = {w[4]: ((w[0] + w[2]) / 2, (w[1] + w[3]) / 2) for w in palavras if cont_pdf[w[4]] == 1}

    # papel → PDF pelos textos do papel (carimbo, notas): são únicos, ao contrário dos rótulos da planta
    textos_papel = []
    explodir(doc, lay, (-1e9, -1e9, 1e9, 1e9), re.compile(r"^$"), [], textos_papel, [])
    toks, pos_dwg = Counter(), {}
    for txt, x, y, _ in textos_papel:
        for tok in str(txt).split():
            toks[tok] += 1
            pos_dwg[tok] = (x, y)
    pares = [(pos_dwg[t], pos_pdf[t]) for t in pos_dwg if toks[t] == 1 and t in pos_pdf and len(t) >= 3]
    print(f"alinhamento papel → PDF: {len(textos_papel)} textos no papel · {len(pares)} palavras únicas em comum")
    aj = ajustar_similaridade(pares, tol=8.0)
    if aj is None:
        raise SystemExit("ERRO: não deu para alinhar o papel do DWG com o PDF")
    av, bv, esp, inl = aj
    print(f"  RANSAC: {inl.sum()}/{len(pares)} pares a até 8 pt · {abs(av):.4f} pt por unidade de papel · "
          f"rotação {math.degrees(np.angle(av)):.2f}° · espelho {esp}")
    # modelo → papel pela viewport: p = esc·r·(z − c) + pc; composto com o papel → PDF numa similaridade só
    x0j, y0j, x1j, y1j = janela
    c = complex((x0j + x1j) / 2, (y0j + y1j) / 2)
    pc = complex(*vp["papel_centro"])
    r = complex(math.cos(math.radians(-vp["rotacao"])), math.sin(math.radians(-vp["rotacao"])))
    e_ = vp["escala"]
    if esp:
        T = (av * e_ * r.conjugate(), bv + av * (pc.conjugate() - e_ * r.conjugate() * c.conjugate()), True)
    else:
        T = (av * e_ * r, bv + av * (pc - e_ * r * c), False)
    print(f"  viewport: escala {e_:.5f} papel/modelo · rotação {vp['rotacao']}° → {abs(T[0]):.3f} pt por unidade de modelo")

    # refino pela geometria (ICP de translação + escala) e conferência por camada
    nomes_cam = {c["camada"] for c in corridas_m}
    segs = segmentos_pdf(pag, nomes_cam)

    def amostra(T):
        P, C = [], []
        for c in corridas_m:
            pts = [aplicar(T, x, y) for x, y in c["pts_m"]]
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                n = max(1, int(math.hypot(x1 - x0, y1 - y0) / 4))
                for k in range(n):
                    P.append((x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n))
                    C.append(c["camada"])
        return np.array(P), np.array(C)

    # ICP de similaridade: ponto do DWG ↔ ponto mais próximo do traço do PDF na mesma camada; tolerância apertando
    def amostra_modelo():
        Z, C = [], []
        for c in corridas_m:
            for (x0, y0), (x1, y1) in zip(c["pts_m"], c["pts_m"][1:]):
                n = max(1, int(math.hypot(x1 - x0, y1 - y0) * abs(T[0]) / 4))
                for k in range(n):
                    Z.append(complex(x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n))
                    C.append(c["camada"])
        return np.array(Z), np.array(C)

    Zm, Cm = amostra_modelo()
    for tol in (20, 14, 10, 7, 5, 3.5, 2.5, 2, 1.5, 1.5):
        Ze = np.conj(Zm) if T[2] else Zm
        pred = T[0] * Ze + T[1]
        fonte, alvo = [], []
        for cam in set(Cm):
            if cam not in segs:
                continue
            S = segs[cam]
            A, B = S[:, :2], S[:, 2:]
            AB = B - A
            L2 = (AB ** 2).sum(1) + 1e-12
            idx = np.where(Cm == cam)[0]
            for k in range(0, len(idx), 1500):
                ii = idx[k:k + 1500]
                p = np.stack([pred[ii].real, pred[ii].imag], 1)[:, None, :]
                t = np.clip(((p - A) * AB).sum(2) / L2, 0, 1)
                proj = A + t[..., None] * AB
                d = np.sqrt(((p - proj) ** 2).sum(2))
                jm = d.argmin(1)
                dm = d[np.arange(len(jm)), jm]
                pr = proj[np.arange(len(jm)), jm]
                ok = dm < tol
                fonte += list(Ze[ii][ok])
                alvo += list(pr[ok, 0] + 1j * pr[ok, 1])
        if len(fonte) < 50:
            break
        M = np.vstack([np.array(fonte), np.ones(len(fonte))]).T
        sol, *_ = np.linalg.lstsq(M, np.array(alvo), rcond=None)
        T = (sol[0], sol[1], T[2])
    print(f"  ICP: {abs(T[0]):.4f} pt por unidade de modelo · rotação {math.degrees(np.angle(T[0])):.3f}°")

    P, C = amostra(T)
    conf = {}
    for cam in sorted(set(C)):
        if cam not in segs:
            conf[cam] = {"pontos": int((C == cam).sum()), "no_pdf": None}
            continue
        d = dist_pontos_segs(P[C == cam], segs[cam])
        conf[cam] = {"pontos": int(len(d)), "ate_1pt_%": round(100 * float((d <= 1.0).mean()), 1),
                     "ate_3pt_%": round(100 * float((d <= 3.0).mean()), 1), "mediana_pt": round(float(np.median(d)), 3)}
    m_por_pt = 1.0 / abs(T[0])  # unidade do modelo por pt; o ObraM está em metros
    escala = m_por_pt / PT_M

    corridas = []
    for k, c in enumerate(corridas_m):
        pts_pt = [aplicar(T, x, y) for x, y in c["pts_m"]]
        comp = sum(math.dist(c["pts_m"][i], c["pts_m"][i + 1]) for i in range(len(c["pts_m"]) - 1))
        cam_u = c["camada"].upper()
        instalacao = "teto" if "TET" in cam_u else "parede" if "ALV" in cam_u else "piso" if "PIS" in cam_u else None
        corridas.append({"id": f"D{k:04d}", "estilo": a.estilo, "instalacao": instalacao,
                         "linha": "cheia" if c["tipo_linha"].upper() in ("CONTINUOUS", "") else "tracejada",
                         "pts_pt": [[round(x, 2), round(y, 2)] for x, y in pts_pt], "comprimento_m": round(comp, 4),
                         "camada": c["camada"], "tipo_linha": c["tipo_linha"]})
    blocos_pt = [{"nome": b["nome"], "camada": b["camada"], "xy_pt": [round(v, 2) for v in aplicar(T, *b["xy"])],
                  "atributos": b["atributos"], "ocultos": b["ocultos"], "pai": b["pai"], "prof": b["prof"]} for b in blocos]
    for bp, b in zip(blocos_pt, blocos):
        bp["rot"] = b["rot"]
        bp["atributos_xy_pt"] = {k: [round(v, 2) for v in aplicar(T, *xy)] for k, xy in b["axy"].items()}
        if b["bbox"]:
            cs = [aplicar(T, x, y) for x in (b["bbox"][0], b["bbox"][2]) for y in (b["bbox"][1], b["bbox"][3])]
            bp["bbox_pt"] = [round(min(p[0] for p in cs), 2), round(min(p[1] for p in cs), 2),
                             round(max(p[0] for p in cs), 2), round(max(p[1] for p in cs), 2)]
    escala_txt = abs(T[0])
    chamadas_pt = [{"id": f"CH{k:04d}", "camada": c["camada"], "bloco": c["bloco"],
                    "setas_pt": [[round(v, 2) for v in aplicar(T, *l[0])] for l in c["lideres"]],
                    "lideres_pt": [[[round(v, 2) for v in aplicar(T, *p)] for p in l] for l in c["lideres"]],
                    "tiques_pt": [{"camada": tq["camada"], "pts_pt": [[round(v, 2) for v in aplicar(T, *p)] for p in tq["pts"]]}
                                  for tq in c["tiques"]],
                    "textos": [{"texto": str(tx), "xy_pt": [round(v, 2) for v in aplicar(T, x, y)],
                                "altura_pt": round(h * escala_txt, 2)} for tx, x, y, h in c["textos"]]}
                   for k, c in enumerate(chamadas)]
    textos_pt = [{"texto": str(t), "camada": c, "xy_pt": [round(v, 2) for v in aplicar(T, x, y)]} for t, x, y, c in textos]

    cantos = [aplicar(T, x, y) for x in (janela[0], janela[2]) for y in (janela[1], janela[3])]
    clip = [round(min(p[0] for p in cantos), 2), round(min(p[1] for p in cantos), 2),
            round(max(p[0] for p in cantos), 2), round(max(p[1] for p in cantos), 2)]
    res = {a.vista: {"escala": round(escala, 2), "m_por_pt": m_por_pt, "clip": clip, "corridas": corridas, "blocos": blocos_pt, "textos": textos_pt,
                     "chamadas": chamadas_pt,
                     "transformacao": {"a": [T[0].real, T[0].imag], "b": [T[1].real, T[1].imag], "espelho": bool(T[2])},
                     "conferencia_escala": {"ok": all((v.get("ate_3pt_%") or 0) >= 90 for v in conf.values() if v.get("no_pdf", 1) is not None),
                                            "por_camada": conf, "fonte": "DWG (modelo) alinhado ao PDF plotado",
                                            "raios_arco_m": []},
                     "alinhamento": {"pares_texto": len(pares), "inliers": int(inl.sum()), "espelho": bool(esp),
                                     "rotacao_graus": round(math.degrees(np.angle(T[0])), 3),
                                     "pt_por_unidade": round(abs(T[0]), 5)}}}
    json.dump(res, open(a.saida, "w"), ensure_ascii=False)
    por_cam = defaultdict(float)
    for c in corridas:
        por_cam[(c["camada"], c["linha"])] += c["comprimento_m"]
    print(f"escala deduzida 1:{escala:.2f} · m_por_pt {m_por_pt:.6f}")
    for (cam, lin), v in sorted(por_cam.items()):
        print(f"  {cam:40s} {lin:9s} {v:9.2f} m   conferência PDF: {conf.get(cam)}")
    print("saída:", a.saida)


if __name__ == "__main__":
    main()
