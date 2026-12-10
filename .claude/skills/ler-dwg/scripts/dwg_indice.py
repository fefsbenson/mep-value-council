# -*- coding: utf-8 -*-
"""
dwg_indice.py — índice de um DWG/DXF + renderizador vetorial rápido.

Indexar (1x por arquivo, cache em ~/.cache/dwg-ler):
  - explode TODOS os blocos (inclusive xrefs bindadas, cotas e multileaders) recursivamente;
  - achata cada entidade em polilinhas (ezdxf.path) e guarda: camada efetiva, cor RGB,
    pontos, se é fechada/preenchida e o tipo de origem;
  - guarda textos (posição, altura, rotação, alinhamento, camada, bloco de origem);
  - guarda inserções de bloco (nome, camada, ponto, atributos, caminho de aninhamento);
  - guarda layouts (pranchas) com viewports (janela no model space, escala, camadas
    congeladas em cada viewport) e o conteúdo do próprio papel (carimbo, notas).

Renderizar: desenha direto no PDF (PyMuPDF), sem passar pelo motor de desenho do ezdxf —
segundos em vez de dezenas de minutos. Fidelidade de leitura, não de plotagem: espessura de
pena e padrões de hachura são simplificados; texto, geometria e posição são fiéis.
"""
import gzip
import math
import os
import pickle
import time

import ezdxf
from ezdxf import bbox, path as ezpath, colors as ezcolors

CACHE = os.environ.get("LER_DWG_CACHE") or os.path.expanduser("~/.cache/dwg-ler")
VERSAO_INDICE = 9

TEXTOS = {"TEXT", "MTEXT", "ATTRIB", "ATTDEF"}
EXPLODIR = {"INSERT", "DIMENSION", "MULTILEADER", "ACAD_TABLE", "MLINE",
            "ACAD_PROXY_ENTITY", "ARC_DIMENSION", "LARGE_RADIAL_DIMENSION"}
IGNORAR = {"VIEWPORT", "ATTDEF", "POINT", "XLINE", "RAY", "IMAGE", "OLE2FRAME", "WIPEOUT",
           "3DSOLID", "BODY", "REGION", "MESH", "SURFACE"}


# ───────────────────────── cores ─────────────────────────
def _rgb_layer(doc, nome):
    try:
        lay = doc.layers.get(nome)
        if lay.rgb:
            return tuple(lay.rgb)
        return ezcolors.aci2rgb(abs(lay.color) or 7)
    except Exception:
        return (0, 0, 0)


def _rgb(doc, e, cam_eff, cor_pai):
    tc = e.dxf.get("true_color")
    if tc is not None:
        return ezcolors.int2rgb(tc)
    aci = e.dxf.get("color", 256)
    if aci == 256:                      # BYLAYER
        return _rgb_layer(doc, cam_eff)
    if aci == 0:                        # BYBLOCK
        return cor_pai or (0, 0, 0)
    return ezcolors.aci2rgb(aci)


def escurecer(rgb):
    """Cor legível em fundo branco (amarelo/branco do CAD somem no papel)."""
    r, g, b = rgb
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    if lum > 150:
        f = 150 / lum
        return (int(r * f), int(g * f), int(b * f))
    return rgb


# ───────────────────────── achatamento ─────────────────────────
def _texto_prim(e, cam, rgb, caminho):
    t = e.dxftype()
    try:
        if t == "MTEXT":
            s = e.plain_text()
            p = e.dxf.insert
            h = e.dxf.char_height
            rot = e.get_rotation() if hasattr(e, "get_rotation") else e.dxf.get("rotation", 0)
            att = e.dxf.get("attachment_point", 1)
        else:
            s = e.dxf.text
            h = e.dxf.height
            rot = e.dxf.get("rotation", 0)
            hal, val = e.dxf.get("halign", 0), e.dxf.get("valign", 0)
            p = e.dxf.align_point if (hal or val) and e.dxf.hasattr("align_point") else e.dxf.insert
            # converte para "attachment point" do MTEXT (1..9): linha superior=1-3, meio=4-6, base=7-9
            col = {0: 0, 1: 1, 2: 2, 4: 1}.get(hal, 0)
            lin = {0: 2, 1: 2, 2: 1, 3: 0}.get(val, 2)
            att = lin * 3 + col + 1
    except Exception:
        return None
    s = (s or "").replace("%%c", "Ø").replace("%%C", "Ø").replace("%%d", "°").replace("%%p", "±")
    if not s.strip():
        return None
    return ("T", cam, rgb, (p.x, p.y, float(h or 0), float(rot or 0), int(att), s, t, " > ".join(caminho)))


def _geom_prims(e, cam, rgb, tol):
    """Polilinhas achatadas de qualquer entidade suportada pelo ezdxf.path."""
    t = e.dxftype()
    out = []
    try:
        if t == "HATCH" or t == "MPOLYGON":
            solida = bool(e.dxf.get("solid_fill", 0))
            for p in ezpath.from_hatch(e):
                pts = [(v.x, v.y) for v in p.flattening(tol)]
                if len(pts) > 1:
                    out.append(("P", cam, rgb, (pts, True, solida, t)))
            return out
        if t in ("SOLID", "TRACE", "3DFACE"):
            vs = [e.dxf.vtx0, e.dxf.vtx1, e.dxf.vtx3, e.dxf.vtx2] if t != "3DFACE" else \
                 [e.dxf.vtx0, e.dxf.vtx1, e.dxf.vtx2, e.dxf.vtx3]
            out.append(("P", cam, rgb, ([(v.x, v.y) for v in vs], True, True, t)))
            return out
        if t == "LINE":
            s, f = e.dxf.start, e.dxf.end
            out.append(("P", cam, rgb, ([(s.x, s.y), (f.x, f.y)], False, False, t)))
            return out
        p = ezpath.make_path(e)
        for sub in p.sub_paths() if p.has_sub_paths else [p]:
            pts = [(v.x, v.y) for v in sub.flattening(tol)]
            if len(pts) > 1:
                fechada = sub.is_closed
                out.append(("P", cam, rgb, (pts, fechada, False, t)))
    except Exception:
        pass
    return out


def _achatar(doc, entidades, tol, caminho=(), cam_pai=None, cor_pai=None, prof=0,
             prims=None, inserts=None, textos=None, anc=()):
    """anc = camadas dos INSERTs acima (congelar a camada do bloco esconde o bloco inteiro)."""
    for e in entidades:
        # bloco dinâmico: entidades de estados de visibilidade ocultos vêm com invisible=1
        try:
            if e.dxf.hasattr("invisible") and e.dxf.invisible:
                continue
        except Exception:
            pass
        t = e.dxftype()
        cam = e.dxf.get("layer", "0")
        cam_eff = cam_pai if (cam == "0" and cam_pai) else cam
        rgb = _rgb(doc, e, cam_eff, cor_pai)
        if t in EXPLODIR:
            if t == "INSERT":
                ats = []
                for at in getattr(e, "attribs", []):
                    ats.append((at.dxf.tag, at.dxf.text))       # atributos ocultos ficam no levantamento
                    try:
                        if (at.dxf.get("flags", 0) & 1) or (at.dxf.hasattr("invisible") and at.dxf.invisible):
                            continue                           # atributo invisível não aparece na prancha
                    except Exception:
                        pass
                    cam_at = at.dxf.get("layer", "0")
                    cam_at = cam_eff if cam_at == "0" else cam_at
                    tp = _texto_prim(at, cam_at, _rgb(doc, at, cam_at, rgb), caminho + (e.dxf.name,))
                    if tp:
                        prims.append(tp + (anc + (cam_eff,),))
                ip = e.dxf.insert
                inserts.append((e.dxf.name, cam_eff, ip.x, ip.y, tuple(ats), " > ".join(caminho), anc))
            if prof < 14:
                try:
                    filhos = e.virtual_entities()
                    _achatar(doc, filhos, tol, caminho + ((e.dxf.name,) if t == "INSERT" else ()),
                             cam_eff, rgb, prof + 1, prims, inserts, textos, anc + (cam_eff,))
                except Exception:
                    pass
            continue
        if t == "LEADER":
            # NÃO usar virtual_entities(): o ezdxf ignora o override de tamanho de seta e gera
            # uma "seta" de ~1 unidade (vira linha atravessando a folha em legendas em escala mm).
            try:
                vs = [(v[0], v[1]) for v in e.vertices]
                if len(vs) > 1:
                    prims.append(("P", cam_eff, rgb, (vs, False, False, "LEADER"), anc))
            except Exception:
                pass
            continue
        if t in TEXTOS:
            tp = _texto_prim(e, cam_eff, rgb, caminho)
            if tp:
                prims.append(tp + (anc,))
            continue
        if t in IGNORAR:
            continue
        prims.extend(g + (anc,) for g in _geom_prims(e, cam_eff, rgb, tol))


def _janelas(doc, lay):
    out = []
    for vp in lay.query("VIEWPORT"):
        if vp.dxf.get("id", 2) == 1:
            continue
        w, h, vh = vp.dxf.width, vp.dxf.height, vp.dxf.view_height
        if not vh or not h or not w:
            continue
        esc = h / vh
        # o centro da vista é dado no sistema da vista (DCS), relativo ao ponto-alvo
        dcx, dcy = vp.dxf.view_center_point.x, vp.dxf.view_center_point.y
        tw = math.radians(vp.dxf.get("view_twist_angle", 0) or 0)
        tgt = vp.dxf.get("view_target_point", (0, 0, 0))
        cx = tgt[0] + dcx * math.cos(-tw) - dcy * math.sin(-tw)
        cy = tgt[1] + dcx * math.sin(-tw) + dcy * math.cos(-tw)
        mw = w / esc
        try:
            cong = set(vp.frozen_layers)
        except Exception:
            cong = set()
        st = vp.dxf.get("status", 1)
        contorno = None
        try:
            if vp.dxf.get("flags", 0) & 0x10000:
                ce = vp.doc.entitydb.get(vp.dxf.get("clipping_boundary_handle"))
                if ce is not None:
                    pth = ezpath.make_path(ce)
                    contorno = [(q.x, q.y) for q in pth.flattening(min(w, h) / 2000.0)]
        except Exception:
            contorno = None
        out.append({"contorno_papel": contorno, "handle": vp.dxf.handle, "janela": (cx - mw / 2, cy - vh / 2, cx + mw / 2, cy + vh / 2),
                    "escala": esc, "rotacao": vp.dxf.get("view_twist_angle", 0) or 0,
                    "papel_centro": (vp.dxf.center.x, vp.dxf.center.y), "papel_wh": (w, h),
                    "congeladas": cong, "desligada": st <= 0})
    return out


def indexar(doc, chave, forcar=False):
    os.makedirs(CACHE, exist_ok=True)
    arq = os.path.join(CACHE, f"{chave}.idx.pkl.gz")
    if os.path.exists(arq) and not forcar:
        with gzip.open(arq, "rb") as f:
            idx = pickle.load(f)
        if idx.get("versao") == VERSAO_INDICE:
            return idx
    t0 = time.time()
    msp = doc.modelspace()
    ext = None
    try:
        ext = bbox.extents(msp, fast=True)
        if not ext.has_data:
            ext = None
    except Exception:
        ext = None                           # entidade corrompida não derruba a leitura
    diag = math.hypot(ext.size.x, ext.size.y) if ext else 1000
    tol = max(diag / 200000.0, 1e-6)        # ~0,1 mm numa prancha A0
    prims, inserts = [], []
    _achatar(doc, msp, tol, prims=prims, inserts=inserts)
    if ext is None and prims:
        bb = _bboxes(prims)
        class _E: pass
        ext = _E(); ext.has_data = True
        from ezdxf.math import Vec3
        ext.extmin = Vec3(bb[:, 0].min(), bb[:, 1].min(), 0); ext.extmax = Vec3(bb[:, 2].max(), bb[:, 3].max(), 0)
    camadas = {}
    for l in doc.layers:
        try:
            camadas[l.dxf.name] = {"off": l.is_off(), "frozen": l.is_frozen(), "rgb": _rgb_layer(doc, l.dxf.name),
                                   "plot": bool(l.dxf.get("plot", 1))}
        except Exception:
            pass
    layouts = {}
    for lay in doc.layouts:
        if lay.name == "Model":
            continue
        pp, pi = [], []
        _achatar(doc, lay, tol, prims=pp, inserts=pi)
        lim = None
        try:
            lim = (lay.dxf.limmin.x, lay.dxf.limmin.y, lay.dxf.limmax.x, lay.dxf.limmax.y)
        except Exception:
            pass
        try:
            pext = bbox.extents([e for e in lay if e.dxftype() != "VIEWPORT"], fast=True)
        except Exception:
            pext = bbox.BoundingBox()
        cong_papel = set()
        for vp in lay.query("VIEWPORT"):
            if vp.dxf.get("id", 2) == 1:
                try:
                    cong_papel = set(vp.frozen_layers)
                except Exception:
                    pass
        layouts[lay.name] = {"viewports": _janelas(doc, lay), "prims": pp, "inserts": pi,
                             "congeladas_papel": cong_papel,
                             "limites": lim,
                             "extensao": (pext.extmin.x, pext.extmin.y, pext.extmax.x, pext.extmax.y)
                             if pext.has_data else None,
                             "papel": (lay.dxf.get("paper_width", 0), lay.dxf.get("paper_height", 0),
                                       lay.dxf.get("plot_paper_units", 1))}
    xrefs = []
    for b in doc.blocks:
        pth = b.block.dxf.get("xref_path")
        if pth:
            xrefs.append((b.name, pth, bool(b.block.is_xref), len(b)))
    idx = {"versao": VERSAO_INDICE, "dxfversion": doc.dxfversion,
           "insunits": doc.header.get("$INSUNITS", 0),
           "extensao": (ext.extmin.x, ext.extmin.y, ext.extmax.x, ext.extmax.y) if ext else None,
           "prims": prims, "inserts": inserts, "camadas": camadas, "layouts": layouts,
           "xrefs": xrefs, "tol": tol, "segundos": round(time.time() - t0, 1)}
    with gzip.open(arq, "wb", compresslevel=3) as f:
        pickle.dump(idx, f, protocol=pickle.HIGHEST_PROTOCOL)
    return idx


# ───────────────────────── visibilidade ─────────────────────────
def visivel(idx, cam, congeladas=(), anc=()):
    """Regras do AutoCAD: camada desligada/congelada/não plotável some; congelada na viewport
    some; camada CONGELADA de um bloco acima (anc) esconde o bloco inteiro."""
    c = idx["camadas"].get(cam)
    if c and (c["off"] or c["frozen"] or not c.get("plot", True)):
        return False
    if cam in congeladas:
        return False
    for a in anc:
        ca = idx["camadas"].get(a)
        if (ca and ca["frozen"]) or a in congeladas:
            return False
    return True


def _bboxes(prims):
    """Matriz (n,4) com a caixa de cada primitiva — filtro espacial rápido."""
    import numpy as np
    bb = np.empty((len(prims), 4))
    for i, (k, _, _, d, *_r) in enumerate(prims):
        if k == "P":
            pts = d[0]
            xs = [q[0] for q in pts]; ys = [q[1] for q in pts]
            bb[i] = (min(xs), min(ys), max(xs), max(ys))
        else:
            bb[i] = (d[0], d[1], d[0], d[1])
    return bb


def _selecionar(idx, chave, janela):
    import numpy as np
    if chave not in idx:
        idx[chave] = _bboxes(idx[chave.replace("_bb", "")] if chave != "prims_bb" else idx["prims"])
    bb = idx[chave]
    x0, y0, x1, y1 = janela
    m = (bb[:, 2] >= x0) & (bb[:, 0] <= x1) & (bb[:, 3] >= y0) & (bb[:, 1] <= y1)
    return np.nonzero(m)[0]


def _recortar(pts, jan):
    """Recorta uma polilinha no retângulo jan (Liang-Barsky por segmento). Devolve trechos."""
    x0, y0, x1, y1 = jan
    trechos, atual = [], []
    for i in range(len(pts) - 1):
        (ax, ay), (bx, by) = pts[i], pts[i + 1]
        dx, dy = bx - ax, by - ay
        t0, t1, ok = 0.0, 1.0, True
        for p_, q_ in ((-dx, ax - x0), (dx, x1 - ax), (-dy, ay - y0), (dy, y1 - ay)):
            if p_ == 0:
                if q_ < 0:
                    ok = False; break
            else:
                r = q_ / p_
                if p_ < 0:
                    if r > t1: ok = False; break
                    t0 = max(t0, r)
                else:
                    if r < t0: ok = False; break
                    t1 = min(t1, r)
        if not ok:
            if atual: trechos.append(atual); atual = []
            continue
        A = (ax + t0 * dx, ay + t0 * dy); B = (ax + t1 * dx, ay + t1 * dy)
        if not atual:
            atual = [A, B]
        elif abs(atual[-1][0] - A[0]) < 1e-12 and abs(atual[-1][1] - A[1]) < 1e-12:
            atual.append(B)
        else:
            trechos.append(atual); atual = [A, B]
        if t1 < 1.0:
            trechos.append(atual); atual = []
    if atual: trechos.append(atual)
    return trechos


# ───────────────────────── renderização (PyMuPDF) ─────────────────────────
def _clip_poligono(pts, poly):
    """Trechos de uma polilinha dentro de um polígono (shapely)."""
    from shapely.geometry import LineString
    try:
        g = LineString(pts).intersection(poly)
    except Exception:
        return []
    if g.is_empty:
        return []
    geoms = getattr(g, "geoms", [g])
    out = []
    for gg in geoms:
        if gg.geom_type == "LineString" and len(gg.coords) > 1:
            out.append(list(gg.coords))
    return out


def _desenhar(page, prims, M, idx, congeladas=(), clip=None, mono=False, sw=0.25, fonte_min=0.0,
              poligono=None):
    """M(x,y)->(px,py) transforma mundo -> página (pt). clip=(x0,y0,x1,y1) em mundo:
    a geometria é cortada exatamente na borda (como a viewport do AutoCAD)."""
    import pymupdf
    shape = page.new_shape()
    grupos = {}
    for kind, cam, rgb, d, *resto in prims:
        if not visivel(idx, cam, congeladas, resto[0] if resto else ()):
            continue
        cor = (0, 0, 0) if mono else escurecer(rgb)
        if kind == "P":
            pts, fechada, cheia, _ = d
            if fechada and len(pts) > 2:
                pts = list(pts) + [pts[0]]
            if clip:
                xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
                if max(xs) < clip[0] or min(xs) > clip[2] or max(ys) < clip[1] or min(ys) > clip[3]:
                    continue
                dentro_ = min(xs) >= clip[0] and max(xs) <= clip[2] and min(ys) >= clip[1] and max(ys) <= clip[3]
                if poligono is not None:
                    from shapely.geometry import box as _box
                    if not poligono.contains(_box(min(xs), min(ys), max(xs), max(ys))):
                        for tr in _clip_poligono(pts, poligono):
                            grupos.setdefault((cor, False), []).append((tr, False))
                        continue
                elif not dentro_:
                    for tr in _recortar(pts, clip):
                        grupos.setdefault((cor, False), []).append((tr, False))
                    continue
            grupos.setdefault((cor, cheia), []).append((pts, False))
    for (cor, cheia), itens in grupos.items():
        c01 = tuple(v / 255 for v in cor)
        for pts, fechada in itens:
            shape.draw_polyline([pymupdf.Point(*M(*p)) for p in pts])
        if cheia:
            shape.finish(color=c01, fill=c01, width=sw * 0.5, closePath=False, fill_opacity=0.85)
        else:
            shape.finish(color=c01, width=sw, closePath=False)
    # textos — no MESMO shape (page.insert_text regrava a página a cada chamada: custo quadrático)
    escala = abs(M(1, 0)[0] - M(0, 0)[0])
    for kind, cam, rgb, d, *resto in prims:
        if kind != "T" or not visivel(idx, cam, congeladas, resto[0] if resto else ()):
            continue
        x, y, h, rot, att, s, tipo, _ = d
        if clip and not (clip[0] <= x <= clip[2] and clip[1] <= y <= clip[3]):
            continue
        if poligono is not None:
            from shapely.geometry import Point as _Pt
            if not poligono.contains(_Pt(x, y)):
                continue
        fs = h * escala
        if fs < fonte_min or fs <= 0:
            continue
        cor = (0, 0, 0) if mono else tuple(v / 255 for v in escurecer(rgb))
        linhas = s.split("\n")
        px, py = M(x, y)
        lh = fs * 1.55
        # deslocamento vertical conforme o ponto de inserção (1-3 topo, 4-6 meio, 7-9 base)
        n = len(linhas)
        if att in (1, 2, 3):
            dy0 = fs
        elif att in (4, 5, 6):
            dy0 = fs / 2 - (n - 1) * lh / 2
        else:
            dy0 = -(n - 1) * lh
        col = (att - 1) % 3
        mat = pymupdf.Matrix(-rot)
        for i, ln in enumerate(linhas):
            if not ln.strip():
                continue
            wtxt = pymupdf.get_text_length(ln, fontname="helv", fontsize=fs)
            dx = -wtxt * (0, 0.5, 1)[col]
            pt = pymupdf.Point(px + dx, py + dy0 + i * lh)
            try:
                shape.insert_text(pt, ln, fontsize=fs, fontname="helv", color=cor,
                                  morph=(pymupdf.Point(px, py), mat))
            except Exception:
                pass
    shape.commit()


def _fmt(v, nd):
    return f"{v:.{nd}f}".rstrip("0").rstrip(".") if nd > 0 else str(int(round(v)))


def _stream_geom(prims, idx, congeladas, mono, ox, oy, nd, lw):
    """Operadores PDF das geometrias em coordenadas de MUNDO relativas a (ox, oy).
    A transformação e o recorte ficam a cargo do PDF (cm + W n) — rápido para 500 mil+ linhas."""
    grupos = {}
    for kind, cam, rgb, d, *resto in prims:
        if kind != "P" or not visivel(idx, cam, congeladas, resto[0] if resto else ()):
            continue
        cor = (0, 0, 0) if mono else escurecer(rgb)
        grupos.setdefault((cor, d[2]), []).append(d)
    out = []
    for (cor, cheia), itens in grupos.items():
        r, g, b = (v / 255 for v in cor)
        if cheia:
            fr, fg, fb = (0.25 + 0.75 * v for v in (r, g, b))
            out.append(f"{fr:.3f} {fg:.3f} {fb:.3f} rg")
        out.append(f"{r:.3f} {g:.3f} {b:.3f} RG {lw:.6g} w")
        partes = []
        for pts, fechada, _, _ in itens:
            seg = [f"{_fmt(pts[0][0] - ox, nd)} {_fmt(pts[0][1] - oy, nd)} m"]
            seg += [f"{_fmt(x - ox, nd)} {_fmt(y - oy, nd)} l" for x, y in pts[1:]]
            if fechada:
                seg.append("h")
            partes.append(" ".join(seg))
        out.append("\n".join(partes))
        out.append("B" if cheia else "S")
    return "\n".join(out)


def _anexar_stream(doc, page, conteudo):
    """Acrescenta um content stream ANTES dos existentes (geometria por baixo dos textos)."""
    xref = doc.get_new_xref()
    doc.update_object(xref, "<<>>")
    doc.update_stream(xref, conteudo.encode("latin-1"))
    conts = page.get_contents()
    doc.xref_set_key(page.xref, "Contents", "[" + " ".join(f"{x} 0 R" for x in [xref] + conts) + "]")


def _bb_de(idx, chave="prims"):
    k = chave + "_bb"
    if k not in idx:
        idx[k] = _bboxes(idx[chave])
    return idx[k]


def render_janela(idx, janela, saida, largura_mm=420, mono=False, congeladas=()):
    """PDF vetorial de uma janela do model space (x0,y0,x1,y1)."""
    import numpy as np
    import pymupdf
    x0, y0, x1, y1 = janela
    W = largura_mm / 25.4 * 72
    H = W * (y1 - y0) / (x1 - x0)
    s = W / (x1 - x0)
    bb = _bb_de(idx)
    sel_i = np.nonzero((bb[:, 2] >= x0) & (bb[:, 0] <= x1) & (bb[:, 3] >= y0) & (bb[:, 1] <= y1))[0]
    sel = [idx["prims"][i] for i in sel_i]
    doc = pymupdf.open()
    page = doc.new_page(width=W, height=H)
    M = lambda x, y: ((x - x0) * s, (y1 - y) * s)
    _desenhar(page, [p for p in sel if p[0] == "T"], M, idx, congeladas, clip=janela, mono=mono)
    nd = max(0, int(math.ceil(math.log10(max(s, 1e-9) * 50))))
    geo = _stream_geom(sel, idx, congeladas, mono, x0, y0, nd, 0.25 / s)
    _anexar_stream(doc, page, f"q 0 0 {W:.2f} {H:.2f} re W n {s:.6g} 0 0 {s:.6g} 0 0 cm\n{geo}\nQ")
    doc.save(saida, garbage=1, deflate=True)
    return saida


def folha(idx, nome):
    """Retângulo da folha no papel. Usa os LIMITES do layout quando eles contêm todas as viewports
    (objeto solto fora da folha não invalida); senão, a extensão de viewports + conteúdo do papel."""
    L = idx["layouts"][nome]
    vx, vy = [], []
    for v in L["viewports"]:
        (cx, cy), (w, h) = v["papel_centro"], v["papel_wh"]
        vx += [cx - w / 2, cx + w / 2]; vy += [cy - h / 2, cy + h / 2]
    lim = L.get("limites")
    padrao = lim and [round(v, 3) for v in lim] in ([0, 0, 12, 9], [0, 0, 420, 297], [0, 0, 12.0, 9.0])
    if lim and not padrao and (lim[2] - lim[0]) > 0 and (lim[3] - lim[1]) > 0 and vx:
        tol = 0.02 * max(lim[2] - lim[0], lim[3] - lim[1])
        span_v = max(max(vx) - min(vx), max(vy) - min(vy))
        if (lim[0] - tol <= min(vx) and lim[1] - tol <= min(vy) and max(vx) <= lim[2] + tol
                and max(vy) <= lim[3] + tol and span_v >= 0.4 * max(lim[2] - lim[0], lim[3] - lim[1])):
            return lim
    xs, ys = list(vx), list(vy)
    if L["extensao"]:
        xs += [L["extensao"][0], L["extensao"][2]]; ys += [L["extensao"][1], L["extensao"][3]]
    if not xs:
        return lim
    return (min(xs), min(ys), max(xs), max(ys))


def render_layout(idx, nome, saida, mono=False, largura_pt=2384.0):
    """PDF vetorial da prancha: papel (carimbo, notas, legendas) + cada viewport recortando o
    model space na escala dela, sem as camadas congeladas naquela viewport. Recorte e
    transformação feitos pelo próprio PDF (W n + cm)."""
    import numpy as np
    import pymupdf
    L = idx["layouts"][nome]
    px0, py0, px1, py1 = folha(idx, nome)
    s = largura_pt / (px1 - px0)
    H = (py1 - py0) * s
    doc = pymupdf.open()
    page = doc.new_page(width=largura_pt, height=H)
    Mp = lambda x, y: ((x - px0) * s, (py1 - y) * s)
    bb = _bb_de(idx)
    streams = []
    for v in L["viewports"]:
        if v["desligada"]:
            continue
        (cx, cy), (w, h) = v["papel_centro"], v["papel_wh"]
        jan = v["janela"]
        k = v["escala"]
        mcx, mcy = (jan[0] + jan[2]) / 2, (jan[1] + jan[3]) / 2
        rot = math.radians(v["rotacao"])
        cr, sr = math.cos(rot), math.sin(rot)
        # recorte (em coordenadas PDF: origem embaixo-esquerda)
        if v.get("contorno_papel"):
            pts = [((qx - px0) * s, (qy - py0) * s) for qx, qy in v["contorno_papel"]]
            clip = " ".join(f"{x:.2f} {y:.2f} {'m' if i == 0 else 'l'}" for i, (x, y) in enumerate(pts)) + " h W n"
        else:
            clip = f"{(cx - w / 2 - px0) * s:.2f} {(cy - h / 2 - py0) * s:.2f} {w * s:.2f} {h * s:.2f} re W n"
        a, b_, c, d = s * k * cr, s * k * sr, -s * k * sr, s * k * cr
        e, f = s * (cx - px0), s * (cy - py0)
        # janela no model space que cobre a viewport (com rotação, usa o círculo circunscrito)
        rr = math.hypot(w, h) / 2 / k
        jx0, jy0, jx1, jy1 = (mcx - rr, mcy - rr, mcx + rr, mcy + rr) if v["rotacao"] else jan
        sel_i = np.nonzero((bb[:, 2] >= jx0) & (bb[:, 0] <= jx1) & (bb[:, 3] >= jy0) & (bb[:, 1] <= jy1))[0]
        sel = [idx["prims"][i] for i in sel_i]
        nd = max(0, int(math.ceil(math.log10(max(s * k, 1e-9) * 50))))
        geo = _stream_geom(sel, idx, v["congeladas"], mono, mcx, mcy, nd, 0.25 / (s * k))
        streams.append(f"q {clip}\n{a:.6g} {b_:.6g} {c:.6g} {d:.6g} {e:.4f} {f:.4f} cm\n{geo}\nQ")
        # textos (poucos) pelo caminho com fonte
        poly = None
        if v.get("contorno_papel"):
            from shapely.geometry import Polygon
            pms = []
            for (qx, qy) in v["contorno_papel"]:
                dx, dy = (qx - cx) / k, (qy - cy) / k
                pms.append((mcx + dx * cr + dy * sr, mcy - dx * sr + dy * cr))
            try:
                poly = Polygon(pms).buffer(0)
            except Exception:
                poly = None

        def Mv(x, y, mcx=mcx, mcy=mcy, k=k, cx=cx, cy=cy, cr=cr, sr=sr):
            dx, dy = (x - mcx) * k, (y - mcy) * k
            return Mp(cx + dx * cr - dy * sr, cy + dx * sr + dy * cr)
        _desenhar(page, [p for p in sel if p[0] == "T"], Mv, idx, v["congeladas"], clip=jan, mono=mono,
                  poligono=poly)
    # papel
    cong = L.get("congeladas_papel", ())
    nd = max(0, int(math.ceil(math.log10(max(s, 1e-9) * 50))))
    geo = _stream_geom(L["prims"], idx, cong, mono, px0, py0, nd, 0.25 / s)
    streams.append(f"q 0 0 {largura_pt:.2f} {H:.2f} re W n {s:.6g} 0 0 {s:.6g} 0 0 cm\n{geo}\nQ")
    _desenhar(page, [p for p in L["prims"] if p[0] == "T"], Mp, idx, cong, clip=(px0, py0, px1, py1), mono=mono)
    _anexar_stream(doc, page, "\n".join(streams))
    doc.save(saida, garbage=1, deflate=True)
    return saida
