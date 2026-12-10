# -*- coding: utf-8 -*-
"""eletrica_cad — motor de folha CAD do projeto elétrico autoral (MEP Value Council).

Gera LISP (`entmake`) e roda o cadcraft-cli 0.17: camadas, estilo TrueType, carga do LISP, exportpdf por janela na escala
exata, DXF e PNG a partir do PDF. Modelo em mm, escala real. Sem nada de projeto fixo: tudo vem de `configurar()`.
Task: tasks/projetar-eletrica.md · Lições: Categoria 43 (R43.15–R43.28) · Caso de teste: data/projects/reforma-cliente-a-2703/eletrico/

Uso:
    import sys; sys.path.insert(0, "<squad>/scripts")
    import eletrica_cad as C
    C.configurar(json.load(open("projeto-eletrica.json")))
    C.folha("A1", 25, plan_x0=25, plan_ytop=576, plan_h_pt=410)   # define P() e ESC da folha corrente
"""
import math, subprocess

PROJ = {}
K = PX0 = PY0 = None
ESC, PAPEL, FX, FY = 50, (420, 297), 0.0, 0.0
OFX = OFY = 0.0                  # deslocamento do desenho no modelo (detalhe ampliado: a mesma planta em outro lugar)
CLIP = None                      # janela de recorte (modelo) das folhas criadas depois de definida; None = sem recorte
PAPEIS = {"A1": (841, 594), "A3": (420, 297)}
LAYERS = [("ARQ-BASE", 9, "Continuous"), ("ELE-PONTOS", 1, "Continuous"), ("ELE-ELETRODUTO-TETO", 3, "Continuous"),
          ("ELE-ELETRODUTO-PISO-PAREDE", 3, "DASHED"), ("ELE-ENFIACAO", 3, "Continuous"), ("ELE-CIRCUITO", 1, "Continuous"),
          ("ELE-CAIXAS", 6, "Continuous"), ("ELE-QUADRO", 7, "Continuous"), ("ELE-TEXTO", 7, "Continuous"),
          ("ELE-CARIMBO", 7, "Continuous")]


def achar_cadcraft(valor=None):
    """cadcraft-cli: o do projeto-eletrica.json (aceita $CADCRAFT_CLI), a variável CADCRAFT_CLI, o instalado pelo
    ferramentas/instalar.py em ferramentas/bin/cadcraft/ ou o do PATH."""
    import glob, os, shutil
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    cands = [os.path.expandvars(valor) if valor else "", os.environ.get("CADCRAFT_CLI", "")]
    cands += sorted(glob.glob(os.path.join(raiz, "ferramentas", "bin", "cadcraft", "**", "cadcraft-cli*"), recursive=True))
    cands += [shutil.which("cadcraft-cli") or ""]
    for c in cands:
        if c and not c.startswith("$") and os.path.isfile(c) and not c.endswith((".1", ".d")):
            return c
    raise SystemExit("cadcraft-cli não encontrado: rode python ferramentas/instalar.py ou defina CADCRAFT_CLI")


def configurar(proj):
    """proj: dict de projeto-eletrica.json (obra, cliente, base, data, revisão, calibração K/origem, cadcraft)."""
    global PROJ, K, PX0, PY0
    PROJ = proj
    PROJ["cadcraft"] = achar_cadcraft(proj.get("cadcraft"))
    K = proj["calibracao"]["mm_por_pt"]
    PX0, PY0 = proj["calibracao"]["origem_pt"]


def folha(papel, esc, plan_x0, plan_ytop, plan_h_pt):
    """Folha corrente: papel (A1/A3), escala 1:esc e posição da planta (canto superior esquerdo, em mm de papel)."""
    global ESC, PAPEL, FX, FY
    ESC, PAPEL = esc, PAPEIS[papel]
    FX = -plan_x0 * esc
    FY = -(plan_ytop - plan_h_pt * K / esc) * esc


def M(x, y):
    """pt da folha base → modelo (mm, escala real), com o deslocamento do detalhe corrente."""
    return ((x - PX0) * K + OFX, (PY0 - y) * K + OFY)


def _corta(a, b, c):
    """Liang–Barsky: segmento a–b recortado pela janela c = (x0, y0, x1, y1); None se fora."""
    x0, y0, x1, y1 = c
    dx, dy = b[0] - a[0], b[1] - a[1]
    t0, t1 = 0.0, 1.0
    for p_, q_ in ((-dx, a[0] - x0), (dx, x1 - a[0]), (-dy, a[1] - y0), (dy, y1 - a[1])):
        if p_ == 0:
            if q_ < 0:
                return None
        else:
            t = q_ / p_
            if p_ < 0:
                t0 = max(t0, t)
            else:
                t1 = min(t1, t)
            if t0 > t1:
                return None
    return (a[0] + dx * t0, a[1] + dy * t0), (a[0] + dx * t1, a[1] + dy * t1)


def P(xp, yp):
    """mm de papel (origem no canto inferior esquerdo da folha) → modelo."""
    return (FX + xp * ESC, FY + yp * ESC)


def mm(v):
    """mm de papel → modelo, na folha corrente."""
    return v * ESC


# ---------------------------------------------------------------- escritor LISP
class Folha:
    def __init__(self, nome):
        self.nome, self.ents, self.caixas_txt = nome, [], []
        self.clip = CLIP

    def _dentro(self, p):
        c = self.clip
        return c is None or (c[0] <= p[0] <= c[2] and c[1] <= p[1] <= c[3])

    def _q(self, s):
        return s.replace("\\", "\\\\").replace('"', '\\"')

    def line(self, lay, a, b, cor=None):
        if self.clip is not None:
            r = _corta(a, b, self.clip)
            if r is None:
                return
            a, b = r
        c = f" (62 . {cor})" if cor is not None else ""
        self.ents.append(f'(entmake \'((0 . "LINE") (8 . "{lay}"){c} (10 {a[0]:.1f} {a[1]:.1f} 0.0) (11 {b[0]:.1f} {b[1]:.1f} 0.0)))')

    def pline(self, lay, pts, fechada=False, larg=0.0, cor=None):
        if self.clip is not None:
            pts = list(pts) + ([pts[0]] if fechada else [])
            runs, cur = [], []
            for a, b in zip(pts, pts[1:]):
                r = _corta(a, b, self.clip)
                if r is None:
                    if len(cur) > 1:
                        runs.append(cur)
                    cur = []
                    continue
                if cur and math.dist(cur[-1], r[0]) < 1e-6:
                    cur.append(r[1])
                else:
                    if len(cur) > 1:
                        runs.append(cur)
                    cur = [r[0], r[1]]
            if len(cur) > 1:
                runs.append(cur)
            clip, self.clip = self.clip, None
            for run in runs:
                self.pline(lay, run, False, larg, cor)
            self.clip = clip
            return
        c = f" (62 . {cor})" if cor is not None else ""
        v = " ".join(f"(10 {x:.1f} {y:.1f})" for x, y in pts)
        self.ents.append(f'(entmake \'((0 . "LWPOLYLINE") (100 . "AcDbEntity") (8 . "{lay}"){c} (100 . "AcDbPolyline") '
                         f'(90 . {len(pts)}) (70 . {1 if fechada else 0}) (43 . {larg:.1f}) {v}))')

    def circle(self, lay, c0, r, cor=None):
        if not self._dentro(c0):
            return
        c = f" (62 . {cor})" if cor is not None else ""
        self.ents.append(f'(entmake \'((0 . "CIRCLE") (8 . "{lay}"){c} (10 {c0[0]:.1f} {c0[1]:.1f} 0.0) (40 . {r:.1f})))')

    def solid(self, lay, pts, cor=None):
        if not all(self._dentro(q) for q in pts):
            return
        p = list(pts) + [pts[-1]] * (4 - len(pts))
        c = f" (62 . {cor})" if cor is not None else ""
        v = " ".join(f"({10 + i} {x:.1f} {y:.1f} 0.0)" for i, (x, y) in enumerate(p))
        self.ents.append(f'(entmake \'((0 . "SOLID") (8 . "{lay}"){c} {v}))')

    def point(self, lay, p):
        if not self._dentro(p):
            return
        self.ents.append(f'(entmake \'((0 . "POINT") (8 . "{lay}") (10 {p[0]:.1f} {p[1]:.1f} 0.0)))')

    def text(self, lay, p, s, h, cor=None, reg=True, ang=0.0):
        if not self._dentro(p):
            return
        c = f" (62 . {cor})" if cor is not None else ""
        a = f" (50 . {math.radians(ang):.6f})" if ang else ""   # entmake (LISP): ângulo em RADIANOS (R43.17)
        self.ents.append(f'(entmake \'((0 . "TEXT") (8 . "{lay}"){c} (10 {p[0]:.1f} {p[1]:.1f} 0.0) (40 . {h:.1f}){a} '
                         f'(1 . "{self._q(s)}")))')
        if reg:
            self.caixas_txt.append((p[0], p[1], p[0] + larg_txt(s, h), p[1] + h, s))

    def rect(self, lay, a, b, cor=None):
        self.pline(lay, [a, (b[0], a[1]), b, (a[0], b[1])], fechada=True, cor=cor)

    def grava(self, path):
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(self.ents) + "\n")


def larg_txt(s, h):
    """Largura conservadora (o em do CADCraft vale h ÷ 0,716 — R43.28). Texto em maiúsculas (blocos do original, G1) é mais
    largo que 0,78 h por letra: vale o maior entre a média e a largura real estimada com 5 % de folga."""
    return max(len(s) * h * 0.78, wr(s, h) * 1.05)


def wr(s, h):
    """Largura real aproximada (Liberation Sans), na unidade de h."""
    w = 0.0
    for ch in s:
        w += 0.278 if ch in " .,:;|!il'" else 0.556 if ch.isdigit() or ch.islower() else 0.72 if ch.isupper() else 0.5
    return w * h / 0.716


# ---------------------------------------------------------------- colocação de rótulos sem sobreposição
class Rotulos:
    def __init__(self, folha_, obst=(), limites=None):
        self.f, self.ocup = folha_, list(obst)
        self.lim = limites
        self.falhas = 0

    def livre(self, bb):
        x0, y0, x1, y1 = bb
        lx0, ly0, lx1, ly1 = self.lim
        if x0 < lx0 or y0 < ly0 or x1 > lx1 or y1 > ly1:
            return False
        return all(x1 < a or x0 > c or y1 < b or y0 > d for a, b, c, d in self.ocup)

    def tenta(self, bb):
        if self.livre(bb):
            self.ocup.append(bb)
            return True
        return False

    def poe(self, lay, anc, linhas, h, cor=None, raio=None, lider=True):
        w = max(larg_txt(s, h) for s in linhas)
        H = len(linhas) * h * 1.45
        raio = raio or 1.6 * h
        cands = []
        for r in (raio, raio * 2, raio * 3.2, raio * 5, raio * 7.5, raio * 10, raio * 13, raio * 17, raio * 22):
            for ang in (0, 45, -45, 90, -90, 135, -135, 180) + tuple(range(15, 360, 30)):
                a = math.radians(ang)
                cx, cy = anc[0] + r * math.cos(a), anc[1] + r * math.sin(a)
                x0 = cx if math.cos(a) >= -0.1 else cx - w
                y0 = cy - H / 2
                cands.append((x0, y0, x0 + w, y0 + H))
        for bb in cands:
            if self.livre(bb):
                break
        else:
            bb = cands[-1]; self.falhas += 1
        self.ocup.append(bb)
        for i, s in enumerate(linhas):
            self.f.text(lay, (bb[0], bb[3] - (i + 1) * h * 1.45 + 0.3 * h), s, h, cor)
        if lider:
            px = min(max(anc[0], bb[0]), bb[2]); py = min(max(anc[1], bb[1]), bb[3])
            if math.hypot(px - anc[0], py - anc[1]) > 1.0 * h:
                self.f.line("ELE-TEXTO", anc, (px, py), cor=(cor if cor is not None else 8))
        return bb


# ---------------------------------------------------------------- geometria
def chanfra(pts, d):
    """Cantos de caminho ortogonal chanfrados a 45° (R43.24)."""
    if len(pts) < 3:
        return pts
    out = [pts[0]]
    for a, c, b in zip(pts, pts[1:], pts[2:]):
        la, lb = math.dist(a, c), math.dist(c, b)
        k = min(d, 0.4 * la, 0.4 * lb)
        ua = ((c[0] - a[0]) / la, (c[1] - a[1]) / la); ub = ((b[0] - c[0]) / lb, (b[1] - c[1]) / lb)
        out += [(c[0] - ua[0] * k, c[1] - ua[1] * k), (c[0] + ub[0] * k, c[1] + ub[1] * k)]
    return out + [pts[-1]]


def desloca(pts, off):
    if off == 0:
        return pts
    out = []
    for i, p in enumerate(pts):
        ns = []
        for a, b in ((pts[i - 1], p) if i > 0 else (p, pts[1]),) + (((p, pts[i + 1]),) if 0 < i < len(pts) - 1 else ()):
            L = math.dist(a, b) or 1
            ns.append((-(b[1] - a[1]) / L, (b[0] - a[0]) / L))
        nx = sum(n[0] for n in ns) / len(ns); ny = sum(n[1] for n in ns) / len(ns)
        out.append((p[0] + nx * off, p[1] + ny * off))
    return out


def ponto_medio(pts, fr=0.5):
    segs = list(zip(pts, pts[1:])); tot = sum(math.dist(a, b) for a, b in segs); alvo = tot * fr
    for a, b in segs:
        L = math.dist(a, b)
        if alvo <= L and L > 0:
            t = alvo / L
            return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        alvo -= L
    return pts[-1]


def seg_cruza(a, b, c, d):
    def o(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return (o(a, b, c) * o(a, b, d) < 0) and (o(c, d, a) * o(c, d, b) < 0)


# ---------------------------------------------------------------- base e carimbo
LARG_TEXTO = (0.57,)        # largura do traço do TEXTO da arquiteta (2703: 0,57; 2603: 0,54) — projeto-eletrica.json "largura_texto_pt"


def base(f, BASE, cor_ignorar=("parede",), larg_ignorar=None):
    """Base da arquitetura (extraída do PDF vetorial): só contorno, esquadria e mobiliário (R43.15). O texto da arquiteta
    vem em traço preto da largura LARG_TEXTO (varia por arquivo) e fica de fora, com o preenchimento (largura 0)."""
    larg_ignorar = larg_ignorar or (0.0,) + tuple(PROJ.get("largura_texto_pt", LARG_TEXTO))
    for o in BASE:
        if o["c"] in cor_ignorar and o["w"] in larg_ignorar:
            continue                               # preenchimento triangulado e texto da arquiteta em traço
        if o["c"] == "parede" and o["w"] > 0.6:
            (x0, y0), (x1, y1) = o["pts"][0], o["pts"][-1]
            if len(o["pts"]) == 2 and abs(x0 - x1) > 0.5 and abs(y0 - y1) > 0.5 and math.hypot(x0 - x1, y0 - y1) < 60:
                continue                           # linhas de chamada da arquiteta
        f.pline("ARQ-BASE", [M(x, y) for x, y in o["pts"]])


_AVISO_REV = False


def moldura(f, titulo, folha_n, escala):
    """Moldura e carimbo. Sem `empresa` no projeto, o carimbo é NEUTRO (o operador decide quem assina). Com `empresa`,
    `responsavel`, `registro` e `logo` (PNG), leva RT, registro, empresa e ART; o logotipo entra no PDF depois da
    exportação (o CADCraft não insere imagem), pela caixa guardada na própria folha (f.logo_box)."""
    W, Hp = PAPEL
    A1 = W > 600
    R = lambda a, b: f.rect("ELE-CARIMBO", P(*a), P(*b), cor=7)
    L = lambda a, b: f.line("ELE-CARIMBO", P(*a), P(*b), cor=7)
    t = lambda xp, yp, s, h: f.text("ELE-CARIMBO", P(xp, yp), s, h * ESC, cor=7, reg=False)
    pj = PROJ
    global _AVISO_REV
    if pj.get("empresa") and not pj.get("revisao_interna") and not _AVISO_REV:
        print(f"AVISO carimbo (R60.1): emissão assinada com REVISÃO {pj['revisao']} e sem 'revisao_interna'. "
              "Ao cliente, a 1ª emissão é R00; a contagem interna fica em 'revisao_interna' e na pasta.")
        _AVISO_REV = True
    f.logo_box = None
    f.carimbo_mm = (W - 10 - (190 if A1 else 180), 10, W - 10, 10 + (46 if A1 else 42))
    R((0, 0), (W, Hp))
    R((20, 10), (W - 10, Hp - 10))
    cw, ch = (190, 46) if A1 else (180, 42)
    x0, y0, x1 = W - 10 - cw, 10, W - 10
    R((x0, y0), (x1, y0 + ch))
    for yy in ((y0 + 34, y0 + 22, y0 + 11) if A1 else (y0 + 32, y0 + 22, y0 + 12)):
        L((x0, yy), (x1, yy))
    xd = x1 - (50 if A1 else 55)
    L((xd, y0), (xd, y0 + 22))
    s1, s2, s3 = (2.2, 3.6, 1.8) if A1 else (2.0, 3.0, 1.6)
    t(x0 + 2, y0 + (40 if A1 else 37.5), f"OBRA: {pj['obra']}", s1)
    t(x0 + 2, y0 + (36 if A1 else 34), f"CLIENTE: {pj['cliente']}", s1)
    t(x0 + 2, y0 + (27 if A1 else 27), f"{folha_n} · {titulo}", s2)
    t(x0 + 2, y0 + (23.5 if A1 else 24), "Projeto elétrico — instalações elétricas de baixa tensão (NBR 5410:2004)", s3)
    t(x0 + 2, y0 + (16 if A1 else 17), f"Base: {pj['base']}", 2.0 if A1 else 1.8)
    if pj.get("empresa"):                                # identidade dentro do carimbo: RT + registro; logotipo + ART
        t(x0 + 2, y0 + (12.5 if A1 else 13.5), f"Responsável técnico: {pj['responsavel']} · {pj.get('registro', '')}", 2.0 if A1 else 1.8)
        xl = x0 + 2
        if pj.get("logo"):
            f.logo_box = (x0 + 2, y0 + 1.2, x0 + 30, y0 + (9.8 if A1 else 10.8))
            xl = x0 + 32
        t(xl, y0 + (6 if A1 else 7), f"{pj['empresa']} · ART nº: {pj.get('art', '________________')}", s3)
        t(xl, y0 + (2.5 if A1 else 3), "Medidas em metros, salvo indicação. Conferir no local.", s3)
    else:
        t(x0 + 2, y0 + (12.5 if A1 else 13.5), f"Responsável técnico: {pj.get('responsavel', 'a preencher (ART)')}", 2.0 if A1 else 1.8)
        t(x0 + 2, y0 + (6 if A1 else 7), "Desenho: CADCraft 0.17 · gerado das fases F1–F6", s3)
        t(x0 + 2, y0 + (2.5 if A1 else 3), "Medidas em metros, salvo indicação. Conferir no local.", s3)
    xt = xd + 2
    t(xt, y0 + (16 if A1 else 17), f"ESCALA {escala}", s1)
    t(xt, y0 + (12.5 if A1 else 13.5), f"DATA {pj['data']}", s1)
    t(xt, y0 + (6 if A1 else 7), f"REVISÃO {pj['revisao']}", s1)
    t(xt, y0 + (2.5 if A1 else 3), f"FOLHA {folha_n}", s1)


# ---------------------------------------------------------------- execução no cadcraft-cli
def roda(f, nome, papel, escala_txt, dpi=150, extra_layers=(), ltscale=None):
    """LISP → cadcraft-cli: camadas, estilo TrueType, load, exportpdf (janela da folha, escala exata), DXF, PNG pelo PDF."""
    lsp = f"{nome}.lsp"
    f.grava(lsp)
    cmds = ['linetype {"load":"DASHED"}', 'linetype {"load":"DASHDOT"}']              # tipo de linha antes da camada
    cmds += [f'layer.new {{"name":"{n}","color":{c},"linetype":"{lt}"}}' for n, c, lt in list(LAYERS) + list(extra_layers)]
    cmds += ['layer.new {"name":"ELE-CONF","color":8}', 'layer.set {"name":"ELE-CONF","plot":false}',
             f'ltscale {{"scale":{ltscale or (6 if ESC <= 25 else 12)}}}',
             'style {"name":"Standard","font":"Liberation Sans","current":true}']
    a, b = P(0, 0), P(*PAPEIS[papel])
    args = [PROJ["cadcraft"], "run", "--metric"]
    for c in cmds:
        args += ["--cmd", c]
    args += ["--script", f'(load "{lsp}")\n',
             "--cmd", f'exportpdf {{"path":"{nome}.pdf","paper":"{papel}","landscape":true,"plotArea":"window",'
                      f'"window":[[{a[0]:.0f},{a[1]:.0f}],[{b[0]:.0f},{b[1]:.0f}]],"scale":"{escala_txt}","center":true}}',
             "--save", f"{nome}.dxf"]
    r = subprocess.run(args, capture_output=True, text=True)
    if r.returncode:
        print(r.stdout[-2000:], r.stderr[-3000:])
        raise SystemExit(f"falhou {nome}")
    if getattr(f, "logo_box", None) and PROJ.get("logo"):        # caixa da PRÓPRIA folha (R43.45: era global e a A3 sobrescrevia)
        carimba_logo(f"{nome}.pdf", PROJ["logo"], f.logo_box, PAPEIS[papel])
    subprocess.run(["pdftoppm", "-r", str(dpi), "-png", "-singlefile", f"{nome}.pdf", nome], check=True)
    return r



def carimba_logo(pdf, png, caixa_mm, papel_mm):
    """Logotipo no PDF (PyMuPDF do venv), na caixa (x0, y0, x1, y1) em mm do papel, origem embaixo à esquerda."""
    import os
    py = os.path.expanduser(PROJ.get("venv_python", os.environ.get("MVC_PYTHON", __import__("sys").executable)))
    k = 72 / 25.4
    x0, y0, x1, y1 = caixa_mm
    # a impressão reduz e centraliza a folha (margem da impressora): a moldura externa (união dos traços) dá a escala e a origem
    cod = ("import pymupdf, sys\n"
           "d = pymupdf.open(sys.argv[1]); pg = d[0]\n"
           "m = pymupdf.Rect(); [m.include_rect(g['rect']) for g in pg.get_drawings()]\n"
           f"sx, sy = m.width / {papel_mm[0] * k}, m.height / {papel_mm[1] * k}\n"
           f"r = pymupdf.Rect(m.x0 + {x0 * k} * sx, m.y1 - {y1 * k} * sy, m.x0 + {x1 * k} * sx, m.y1 - {y0 * k} * sy)\n"
           "import io; from PIL import Image\n"
           "im = Image.open(sys.argv[2]); im.thumbnail((900, 900)); b = io.BytesIO(); im.save(b, 'PNG', optimize=True)\n"
           "pg.insert_image(r, stream=b.getvalue(), keep_proportion=True)\n"
           "d.save(sys.argv[1] + '.tmp', garbage=3, deflate=True); d.close()\n"
           "import os; os.replace(sys.argv[1] + '.tmp', sys.argv[1])\n")
    subprocess.run([py, "-I", "-c", cod, pdf, png], check=True)
