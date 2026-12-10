"""Base ReportLab no design system Empresa R (Engineering Premium: navy + ouro).

Fonte única dos documentos técnicos e comerciais da Empresa R gerados pela squad
(escopo para cotação, lista de equipamentos, estudo ao cliente, esclarecimento de aditivo). Identidade lida da skill
proposta-empresa_r-engenharia (design_system.py + components.py); logos copiados para data/brand/.
Uso no gerador da obra: um rl_base.py de 3 linhas que põe scripts/ no sys.path e faz `from empresa_r_base import *`.
Implementação de referência: data/projects/reforma-cliente-a-2703/reports/ (climatizacao/, aditivo01/).
"""
import os
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT, TA_JUSTIFY
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table, TableStyle,
                                Flowable, PageBreak, NextPageTemplate, CondPageBreak, KeepTogether, Image)

NAVY, NAVY_MD, STEEL = colors.HexColor('#0A1628'), colors.HexColor('#102038'), colors.HexColor('#1B3A5C')
GOLD, GOLD_DK, GOLD_LT = colors.HexColor('#D4A853'), colors.HexColor('#C49643'), colors.HexColor('#E8C887')
CONCRETO, SAND, WHITE = colors.HexColor('#F7F5F0'), colors.HexColor('#EDEAE3'), colors.white
GRAPH, STEEL_MD, G_BORDER = colors.HexColor('#1A1A1A'), colors.HexColor('#5A6270'), colors.HexColor('#D6CFC0')
SUCCESS, ERROR, PURPLE = colors.HexColor('#2D8A56'), colors.HexColor('#C4342D'), colors.HexColor('#8E44AD')

FP = "/usr/share/fonts/truetype/dejavu"
pdfmetrics.registerFont(TTFont('DejaVu', f"{FP}/DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont('DejaVu-Bold', f"{FP}/DejaVuSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont('DejaVuMono', f"{FP}/DejaVuSansMono.ttf"))
pdfmetrics.registerFont(TTFont('DejaVuMono-Bold', f"{FP}/DejaVuSansMono-Bold.ttf"))
pdfmetrics.registerFont(TTFont('DejaVuSerif', f"{FP}/DejaVuSerif-Bold.ttf"))
registerFontFamily('DejaVu', normal='DejaVu', bold='DejaVu-Bold', italic='DejaVu', boldItalic='DejaVu-Bold')
F_DISPLAY, F_HEADING, F_BODY, F_BODY_B, F_MONO, F_MONO_B = "DejaVuSerif", "DejaVu-Bold", "DejaVu", "DejaVu-Bold", "DejaVuMono", "DejaVuMono-Bold"

W, H = A4
ML = MR = 20 * mm
CW = W - ML - MR
HDR_H, FH = 20 * mm, 13 * mm
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "brand")
LOGO_EDIF = f"{ASSETS}/empresa_r_edificio_white.png"
EMPRESA = "Empresa R"
EMAIL = "contato@exemplo.com.br"
TAGLINE = "Construindo confiança, entregando excelência"
SEDE = "CREA-SP · Sede São Paulo"

# ------------------------------------------------------------------ estilos
def S(name, **kw):
    base = dict(fontName=F_BODY, fontSize=8.8, leading=12.6, textColor=GRAPH, alignment=TA_LEFT)
    base.update(kw)
    return ParagraphStyle(name, **base)

BODY = S('body')
BODYJ = S('bodyj', alignment=TA_JUSTIFY)
SMALL = S('small', fontSize=7.4, leading=10, textColor=STEEL_MD)
BUL = S('bul', leftIndent=11, bulletIndent=1, bulletFontName=F_BODY_B, bulletFontSize=8.6, bulletColor=GOLD_DK, spaceAfter=2.2)
BUL2 = S('bul2', leftIndent=22, bulletIndent=12, bulletFontName=F_BODY, bulletFontSize=8, bulletColor=STEEL_MD, spaceAfter=1.6,
         fontSize=8.4, leading=11.8)
H2 = S('h2', fontName=F_HEADING, fontSize=9.6, leading=13, textColor=NAVY, spaceBefore=7, spaceAfter=3)
CELL = S('cell', fontSize=7.6, leading=9.8)
CELLB = S('cellb', fontName=F_BODY_B, fontSize=7.6, leading=9.8, textColor=NAVY)
CELLW = S('cellw', fontName=F_BODY_B, fontSize=7.2, leading=9.2, textColor=WHITE)
CELLR = S('cellr', fontSize=7.6, leading=9.8, alignment=TA_RIGHT)
CELLC = S('cellc', fontSize=7.6, leading=9.8, alignment=TA_CENTER)
CAP = S('cap', fontSize=7.2, leading=9.4, textColor=STEEL_MD)
CAPB = S('capb', fontName=F_BODY_B, fontSize=7.6, leading=9.8, textColor=NAVY)


def P(t, st=BODY):
    return Paragraph(t, st)


def B(t, st=BUL):
    return Paragraph(t, st, bulletText='•')


def B2(t):
    return Paragraph(t, BUL2, bulletText='–')


class Sec(Flowable):
    """Cabeçalho de seção: barra ouro + número + título."""
    def __init__(self, num, title, sub=None):
        super().__init__()
        self.num, self.title, self.sub = num, title, sub

    def wrap(self, aw, ah):
        self.aw = aw
        return aw, 10.5 * mm

    def draw(self):
        c = self.canv
        y0 = 2.2 * mm
        c.setFillColor(GOLD); c.rect(0, y0, 3, 7 * mm, fill=1, stroke=0)
        x = 5 * mm
        if self.num:
            c.setFillColor(GOLD_DK); c.setFont(F_HEADING, 11)
            c.drawString(x, y0 + 2 * mm, self.num)
            x += pdfmetrics.stringWidth(self.num, F_HEADING, 11) + 2.5 * mm
        c.setFillColor(NAVY); c.setFont(F_HEADING, 11)
        c.drawString(x, y0 + 2 * mm, self.title.upper())
        if self.sub:
            c.setFillColor(STEEL_MD); c.setFont(F_BODY, 7.6)
            c.drawRightString(self.aw, y0 + 2 * mm, self.sub)
        c.setStrokeColor(SAND); c.setLineWidth(0.6)
        c.line(0, y0 - 1.2 * mm, self.aw, y0 - 1.2 * mm)


def callout(flows, fill=CONCRETO, bar=GOLD, w=CW, pad=7):
    t = Table([[flows]], colWidths=[w])
    t.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, -1), fill), ('LINEBEFORE', (0, 0), (0, -1), 3, bar),
                           ('LEFTPADDING', (0, 0), (-1, -1), pad + 2), ('RIGHTPADDING', (0, 0), (-1, -1), pad),
                           ('TOPPADDING', (0, 0), (-1, -1), pad - 1), ('BOTTOMPADDING', (0, 0), (-1, -1), pad)]))
    return t


def tabela(rows, widths, head=True, zebra=True, total=False, fs=None, align=None, valign='MIDDLE'):
    """rows: lista de listas (str ou Flowable). Strings viram Paragraph."""
    out = []
    for i, r in enumerate(rows):
        rr = []
        for j, v in enumerate(r):
            if isinstance(v, str):
                if head and i == 0:
                    st = CELLW
                elif total and i == len(rows) - 1:
                    st = CELLB
                else:
                    st = CELL
                if align and align[j] in ('r', 'c') and not (head and i == 0):
                    st = ParagraphStyle('x', parent=st, alignment=TA_RIGHT if align[j] == 'r' else TA_CENTER)
                elif align and align[j] in ('r', 'c') and head and i == 0:
                    st = ParagraphStyle('x', parent=st, alignment=TA_RIGHT if align[j] == 'r' else TA_CENTER)
                v = Paragraph(v, st)
            rr.append(v)
        out.append(rr)
    t = Table(out, colWidths=widths, repeatRows=1 if head else 0)
    st = [('VALIGN', (0, 0), (-1, -1), valign), ('LEFTPADDING', (0, 0), (-1, -1), 4), ('RIGHTPADDING', (0, 0), (-1, -1), 4),
          ('TOPPADDING', (0, 0), (-1, -1), 3), ('BOTTOMPADDING', (0, 0), (-1, -1), 3.4),
          ('LINEBELOW', (0, 0), (-1, -1), 0.35, SAND)]
    if head:
        st += [('BACKGROUND', (0, 0), (-1, 0), NAVY), ('LINEBELOW', (0, 0), (-1, 0), 0.8, GOLD)]
    if zebra:
        for i in range(1 if head else 0, len(out) - (1 if total else 0)):
            if (i - (1 if head else 0)) % 2 == 0:
                st.append(('BACKGROUND', (0, i), (-1, i), CONCRETO))
    if total:
        st += [('BACKGROUND', (0, -1), (-1, -1), SAND), ('LINEABOVE', (0, -1), (-1, -1), 0.9, GOLD_DK)]
    t.setStyle(TableStyle(st))
    return t


# ------------------------------------------------------------------ primitivos de canvas
def logo(c, x, ytop, w):
    if not os.path.exists(LOGO_EDIF):  # sem logo o documento sai sem identidade e ninguém percebe
        raise FileNotFoundError(LOGO_EDIF)
    img = ImageReader(LOGO_EDIF)
    iw, ih = img.getSize()
    h = w * ih / iw
    c.drawImage(img, x, ytop - h, w, h, mask='auto')


def header(c, ctx, lbl):
    c.setFillColor(NAVY); c.rect(0, H - HDR_H, W, HDR_H, fill=1, stroke=0)
    c.setStrokeColor(GOLD); c.setLineWidth(0.8); c.line(0, H - HDR_H, W, H - HDR_H)
    logo(c, ML, H - 4.5 * mm, 22 * mm)
    c.setFillColor(WHITE); c.setFont(F_DISPLAY, 11); c.drawString(ML + 25 * mm, H - 9 * mm, "EMPRESA R")
    c.setFillColor(GOLD); c.setFont(F_HEADING, 5.5); c.drawString(ML + 25 * mm, H - 13.5 * mm, "ENGENHARIA & INOVAÇÕES")
    c.setFillColor(WHITE); c.setFont(F_HEADING, 8.6); c.drawRightString(W - MR, H - 8 * mm, lbl)
    c.setFillColor(GOLD_LT); c.setFont(F_BODY, 6.8)
    c.drawRightString(W - MR, H - 12.3 * mm, ctx['linha2'])
    c.drawRightString(W - MR, H - 16.2 * mm, ctx['linha3'])


def footer(c, ctx, pg):
    c.setFillColor(NAVY); c.rect(0, 0, W, FH, fill=1, stroke=0)
    c.setStrokeColor(GOLD); c.setLineWidth(0.8); c.line(0, FH, W, FH)
    ty = FH / 2 - 1 * mm
    c.setFillColor(GOLD_LT); c.setFont(F_BODY, 6.4)
    c.drawString(ML, ty, EMPRESA)
    c.drawCentredString(W * 0.43, ty, EMAIL)
    c.drawCentredString(W * 0.69, ty, ctx['doc'])
    c.drawRightString(W - MR, ty, f"Página {pg} / {ctx['NP']}")
