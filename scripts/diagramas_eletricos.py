import os
# -*- coding: utf-8 -*-
"""diagramas_eletricos — motor de desenho técnico de quadros elétricos do MEP Value Council.

Primitivas em SVG com unidade = mm (1:1 na folha), rasterizadas pelo cairosvg a 400 dpi para o PDF da
skill mvc-relatorio-tecnico (largura útil de figura: 150 mm). Fonte Liberation Sans (métrica Helvetica).
Padrão-ouro: data/projects/obra-n/reports/retrofit-quadro-elevadores/projeto-miolo/ (TNK-202610-073).
Task: tasks/projetar-quadro.md · Lições: Categoria 28.

Uso (no desenhos.py do projeto):
    import sys; sys.path.insert(0, "<squad>/scripts")
    from diagramas_eletricos import *
    configurar("TNK-AAAAMM-NNN", "R00", Path(__file__).parent / "figuras")

Folha       — folha com cabecalho(), carimbo() e salvar(nome) -> PNG
T L R C E   — texto, linha, retângulo, círculo, elipse (mm)
disjuntor   — símbolo unifilar (× + lâmina) com traços de polos; elipse E() = DR
mccb modular canaleta barramento bornes — componentes em escala para vista frontal
cota_h cota_v — cotas com setas
Ver no padrão-ouro como montar unifilar (ramos espelhados), ligação multifilar e vistas frontal/lateral.
"""
import html
from pathlib import Path

import cairosvg

def _marca_mod():
    """scripts/marca.py: nome e logo da marca configurada (/mvc-configurar-marca)."""
    import sys as _s
    _d = os.path.dirname(os.path.abspath(__file__))
    while _d != os.path.dirname(_d) and not os.path.exists(os.path.join(_d, 'marca.py')):
        _d = os.path.dirname(_d)
    if _d not in _s.path:
        _s.path.insert(0, _d)
    import marca
    return marca


EMPRESA = _marca_mod().nome_empresa()


DOC = {"codigo": "TNK-AAAAMM-NNN", "rev": "R00", "saida": "figuras"}


def configurar(codigo, rev, saida):
    """Define o código e a revisão do carimbo e a pasta de saída das figuras."""
    DOC.update(codigo=codigo, rev=rev, saida=str(saida))


FONT = "Liberation Sans, Arial, Helvetica, sans-serif"
NAVY, NAVY_DK, SKY = "#3E527A", "#2B3A57", "#5EA5D9"
INK, G600, G400, G200, G100 = "#1F2937", "#4A5568", "#8A96AB", "#D6DCE8", "#EEF1F6"
PE_C, N_C = "#2E8B57", "#2F6FB0"
COBRE, COBRE_DK = "#C8834F", "#9A5F33"
PLACA, PLACA_DK = "#F0A066", "#C27434"
BRANCO = "#FFFFFF"


# ───────────────────────────── primitivas
class Folha:
    def __init__(self, w, h):
        self.w, self.h, self.el = w, h, []

    def add(self, s):
        self.el.append(s)

    def svg(self):
        corpo = "\n".join(self.el)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}mm" height="{self.h}mm" '
                f'viewBox="0 0 {self.w} {self.h}">\n'
                f'<defs><marker id="seta" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" '
                f'markerHeight="5" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{INK}"/></marker>'
                f'<marker id="setan" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" '
                f'markerHeight="5" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{NAVY}"/></marker></defs>\n'
                f'<rect x="0" y="0" width="{self.w}" height="{self.h}" fill="{BRANCO}"/>\n{corpo}\n</svg>')

    def salvar(self, nome, dpi=400):
        """Grava <saida>/<nome>.svg e .png (largura em px = largura em mm a `dpi`)."""
        out = Path(DOC["saida"])
        out.mkdir(parents=True, exist_ok=True)
        svg = self.svg()
        (out / f"{nome}.svg").write_text(svg, encoding="utf-8")
        px = int(round(self.w / 25.4 * dpi))
        cairosvg.svg2png(bytestring=svg.encode("utf-8"), write_to=str(out / f"{nome}.png"),
                         output_width=px, background_color="white")
        return out / f"{nome}.png"


def T(f, x, y, s, size=2.3, anchor="start", weight="normal", fill=INK, italic=False, ls=0):
    st = ' font-style="italic"' if italic else ""
    lsp = f' letter-spacing="{ls}"' if ls else ""
    f.add(f'<text x="{x:.2f}" y="{y:.2f}" font-family="{FONT}" font-size="{size}" '
          f'text-anchor="{anchor}" font-weight="{weight}" fill="{fill}"{st}{lsp}>{html.escape(s)}</text>')


def L(f, x1, y1, x2, y2, stroke=INK, sw=0.35, dash=None, marker=None, cap="butt"):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    m = f' marker-end="url(#{marker})"' if marker else ""
    f.add(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{stroke}" '
          f'stroke-width="{sw}" stroke-linecap="{cap}"{d}{m}/>')


def R(f, x, y, w, h, fill="none", stroke=INK, sw=0.3, rx=0, dash=None, op=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    o = f' opacity="{op}"' if op is not None else ""
    f.add(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{rx}" fill="{fill}" '
          f'stroke="{stroke}" stroke-width="{sw}"{d}{o}/>')


def C(f, cx, cy, r, fill="none", stroke=INK, sw=0.3):
    f.add(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')


def E(f, cx, cy, rx, ry, stroke=INK, sw=0.3):
    f.add(f'<ellipse cx="{cx:.2f}" cy="{cy:.2f}" rx="{rx}" ry="{ry}" fill="none" stroke="{stroke}" stroke-width="{sw}"/>')


def cabecalho(f, titulo, sub):
    R(f, 1, 1, f.w - 2, f.h - 2, stroke=NAVY, sw=0.35)
    R(f, 1, 1, f.w - 2, 9, fill=NAVY_DK, stroke=NAVY_DK, sw=0)
    R(f, 1, 10, f.w - 2, 0.6, fill=SKY, stroke=SKY, sw=0)
    T(f, 4, 6.8, titulo, 3.0, weight="bold", fill=BRANCO, ls=0.15)
    T(f, f.w - 4, 6.8, sub, 2.2, anchor="end", fill="#CBD7EA")


def carimbo(f, folha, titulo, escala):
    y = f.h - 11
    R(f, 1, y, f.w - 2, 10, fill=G100, stroke=NAVY, sw=0.3)
    cols = [(1, 30, "EMPRESA", EMPRESA),
            (31, 44, "DOCUMENTO", f"{DOC['codigo']} · {DOC['rev']}"),
            (75, 40, "DESENHO", titulo),
            (115, 17, "ESCALA", escala),
            (132, f.w - 133, "FOLHA", folha)]
    for x, w, lbl, val in cols:
        if x > 1:
            L(f, x, y, x, y + 10, NAVY, 0.25)
        T(f, x + 2, y + 3.6, lbl, 1.7, fill=G400, weight="bold", ls=0.1)
        T(f, x + 2, y + 7.6, val, 2.2 if lbl != "EMPRESA" else 2.0,
          weight="bold" if lbl in ("DESENHO", "DOCUMENTO") else "normal",
          fill=NAVY_DK if lbl != "EMPRESA" else G600)
    T(f, 33, y + 3.6, "", 1.7)


def disjuntor(f, x, y, polos=3, sw=0.45, esq=True):
    """Contato fixo com × em y; lâmina articulada em y+10. Retorna y da base."""
    for i in range(polos):
        yy = y - 7 + i * 1.6
        L(f, x - 1.6, yy + 0.9, x + 1.6, yy - 0.9, INK, 0.25)
    L(f, x - 1.3, y - 1.3, x + 1.3, y + 1.3, INK, sw)
    L(f, x - 1.3, y + 1.3, x + 1.3, y - 1.3, INK, sw)
    dx = -4.2 if esq else 4.2
    L(f, x, y + 10, x + dx, y + 1.6, INK, sw)
    return y + 10


# ───────────────────────────── componentes em escala (frontal)
def mccb(f, x, y, s, tag):
    w, h = 105 * s, 161 * s
    R(f, x, y, w, h, fill="#E7EBF1", stroke=NAVY_DK, sw=0.35, rx=0.8)
    R(f, x + w * 0.08, y + h * 0.24, w * 0.84, h * 0.52, fill="#F5F7FA", stroke=G400, sw=0.25, rx=0.6)
    for i in range(3):  # tampas dos terminais
        cx = x + w * (0.22 + i * 0.28)
        C(f, cx, y + h * 0.09, 1.1, fill="#CFD6E1", stroke=G400, sw=0.2)
        C(f, cx, y + h * 0.91, 1.1, fill="#CFD6E1", stroke=G400, sw=0.2)
    R(f, x + w * 0.39, y + h * 0.36, w * 0.22, h * 0.24, fill=NAVY_DK, stroke=NAVY_DK, sw=0.2, rx=0.5)
    R(f, x + w * 0.42, y + h * 0.38, w * 0.16, h * 0.08, fill="#3A4C70", stroke="none", sw=0)
    T(f, x + w / 2, y + h * 0.70, "50 A", 2.0, "middle", "bold", NAVY_DK)
    T(f, x + w / 2, y + h * 0.31, tag, 2.4, "middle", "bold", NAVY_DK)


def modular(f, x, y, s, larg, tag, alt=85, cor="#FAFBFC", tipo="dj"):
    w, h = larg * s, alt * s
    R(f, x, y, w, h, fill=cor, stroke=G600, sw=0.25, rx=0.4)
    if tipo in ("dj", "ddr"):
        polos = max(1, round(larg / 18))
        for i in range(polos):
            px = x + (i + 0.5) * w / polos
            R(f, px - 0.75, y + h * 0.38, 1.5, h * 0.2, fill=NAVY_DK if tipo == "dj" else "#B03A3A", stroke="none", sw=0)
        if tipo == "ddr":
            R(f, x + w * 0.2, y + h * 0.66, w * 0.25, h * 0.07, fill="#E9C46A", stroke="none", sw=0)
    if tipo == "sdm":
        R(f, x + w * 0.12, y + h * 0.16, w * 0.76, h * 0.26, fill="#24332A", stroke=G600, sw=0.2, rx=0.3)
        T(f, x + w / 2, y + h * 0.33, "220.4 V", 1.6, "middle", "bold", "#7CE0A3")
        for i in range(4):
            C(f, x + w * (0.25 + i * 0.17), y + h * 0.53, 0.55, fill="#DDE3EC", stroke=G600, sw=0.15)
    if tipo == "sst":
        for i in range(2):
            C(f, x + w / 2, y + h * (0.36 + i * 0.22), 1.25, fill="#E5E9F0", stroke=G600, sw=0.2)
        C(f, x + w * 0.3, y + h * 0.18, 0.45, fill="#2FBF71", stroke="none", sw=0)
    if tipo == "res":
        R(f, x, y, w, h, fill="none", stroke=G400, sw=0.25, rx=0.4, dash="1 0.8")
    T(f, x + w / 2, y + h * 0.88, tag, 1.8, "middle", "bold", NAVY_DK if tipo != "res" else G400)


def canaleta(f, x, y, w, h, vertical=False):
    R(f, x, y, w, h, fill="#E3E7EE", stroke=G400, sw=0.25)
    n = int((h if vertical else w) / 1.6)
    for i in range(1, n):
        if vertical:
            yy = y + i * 1.6
            L(f, x + 0.6, yy, x + w * 0.28, yy, G400, 0.12)
            L(f, x + w * 0.72, yy, x + w - 0.6, yy, G400, 0.12)
        else:
            xx = x + i * 1.6
            L(f, xx, y + 0.6, xx, y + h * 0.28, G400, 0.12)
            L(f, xx, y + h * 0.72, xx, y + h - 0.6, G400, 0.12)


def barramento(f, x, y, w, h, cor_iso, tag):
    R(f, x, y, w, h, fill=COBRE, stroke=COBRE_DK, sw=0.25, rx=0.3)
    for i in range(12):
        C(f, x + w * (0.12 + i * 0.07), y + h / 2, 0.45, fill="#8C5530", stroke="none", sw=0)
    R(f, x - 1.8, y - 0.6, 2.2, h + 1.2, fill=cor_iso, stroke="none", sw=0, rx=0.3)
    R(f, x + w - 0.4, y - 0.6, 2.2, h + 1.2, fill=cor_iso, stroke="none", sw=0, rx=0.3)
    T(f, x - 3.2, y + h / 2 + 0.7, tag, 1.9, "end", "bold", cor_iso)


def bornes(f, x, y, s, n, larg, alt, cor, tag, cor_tag=NAVY):
    for i in range(n):
        R(f, x + i * larg * s, y, larg * s, alt * s, fill=cor, stroke=G600, sw=0.18)
        C(f, x + (i + 0.5) * larg * s, y + alt * s * 0.2, min(larg * s * 0.28, 0.9), fill="#C9CFD8", stroke=G600, sw=0.12)
        C(f, x + (i + 0.5) * larg * s, y + alt * s * 0.8, min(larg * s * 0.28, 0.9), fill="#C9CFD8", stroke=G600, sw=0.12)
    R(f, x + n * larg * s, y - 0.2, 1.0, alt * s + 0.4, fill="#9AA4B5", stroke="none", sw=0)
    T(f, x + n * larg * s / 2, y - 1.2, tag, 1.9, "middle", "bold", cor_tag)


def cota_h(f, x1, x2, y, txt):
    L(f, x1, y, x2, y, G600, 0.2, marker="seta")
    L(f, x2, y, x1, y, G600, 0.2, marker="seta")
    L(f, x1, y - 2.5, x1, y + 1, G600, 0.15)
    L(f, x2, y - 2.5, x2, y + 1, G600, 0.15)
    T(f, (x1 + x2) / 2, y - 0.8, txt, 2.0, "middle", fill=G600)


def cota_v(f, y1, y2, x, txt):
    L(f, x, y1, x, y2, G600, 0.2, marker="seta")
    L(f, x, y2, x, y1, G600, 0.2, marker="seta")
    L(f, x - 1, y1, x + 2.5, y1, G600, 0.15)
    L(f, x - 1, y2, x + 2.5, y2, G600, 0.15)
    f.add(f'<text x="{x + 1.6:.2f}" y="{(y1 + y2) / 2:.2f}" font-family="{FONT}" font-size="2.0" '
          f'text-anchor="middle" fill="{G600}" transform="rotate(90 {x + 1.6:.2f} {(y1 + y2) / 2:.2f})">{txt}</text>')
