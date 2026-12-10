# -*- coding: utf-8 -*-
"""
helpers.py — Primitivas de desenho da proposta técnica (Padrão v1, cantos retos).

Cores, fontes, logo, nome da empresa e contato vêm da marca do pacote (scripts/marca.py). Todas as primitivas seguem
a Lei do Espaçamento: y é sempre o TOPO do bloco.
"""
import os, sys
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase.pdfmetrics import stringWidth, registerFontFamily

# ---------------------------------------------------------------- marca (scripts/marca.py)
def _carregar_marca():
    """Acha a raiz do pacote subindo deste arquivo (e da pasta atual) até a pasta com config.yaml e
    scripts/marca.py; MVC_RAIZ força a raiz. Devolve a marca pronta para o reportlab."""
    cands = [os.environ["MVC_RAIZ"]] if os.environ.get("MVC_RAIZ") else []
    for d in (os.path.dirname(os.path.abspath(__file__)), os.getcwd()):
        while True:
            cands.append(d)
            if os.path.dirname(d) == d:
                break
            d = os.path.dirname(d)
    for d in cands:
        if os.path.isfile(os.path.join(d, "config.yaml")) and os.path.isfile(os.path.join(d, "scripts", "marca.py")):
            sys.path.insert(0, os.path.join(d, "scripts"))
            from marca import carregar
            try:
                return carregar()
            except FileNotFoundError as e:
                raise SystemExit(f"{e}\nRode antes: python scripts/marca.py conferir")
    raise SystemExit("raiz do pacote não encontrada (pasta com config.yaml e scripts/marca.py); "
                     "rode de dentro do pacote ou defina MVC_RAIZ")


M = _carregar_marca()


def _tom(chave, base, com, f):
    """Tom de apoio: o do marca.yaml (cores.<chave>) se vier; senão, `base` misturada com branco/preto na fração f."""
    if M["cores"].get(chave):
        return M["cor"][chave]
    a = M["cores"][base].lstrip("#"); b = com.lstrip("#")
    return colors.HexColor("#" + "".join(f"{round(int(a[i:i+2], 16) + (int(b[i:i+2], 16) - int(a[i:i+2], 16))*f):02X}"
                                         for i in (0, 2, 4)))


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ TOKENS DE COR (da marca)
BRANCO, PRETO = "#FFFFFF", "#000000"
NAVY    = M["cor"]["primaria"]                        # primária
NAVY_DK = M["cor"]["primaria_escura"]                 # capa, headers
NAVY_MD = M["cor"]["primaria_media"]                  # boxes intermediários
SKY     = M["cor"]["acento"]                          # acento
SKY_LT  = M["cor"]["acento_claro"]                    # texto sobre o escuro
OFF     = M["cor"]["fundo"]                           # fundo páginas internas
G100    = _tom("zebra_v1", "primaria", BRANCO, 0.914) # zebra
G200    = _tom("borda", "primaria", BRANCO, 0.801)    # bordas
G400    = _tom("legenda", "primaria", BRANCO, 0.381)  # labels
G600    = _tom("corpo", "primaria_escura", BRANCO, 0.125)  # texto corpo
WHITE   = colors.white

F, FB, FT = M["fonte"]["texto"], M["fonte"]["negrito"], M["fonte"]["titulo"]
if F != "Helvetica":   # fonte da marca: <b> dentro de Paragraph usa o negrito dela
    registerFontFamily(F, normal=F, bold=FB, italic=F, boldItalic=FB)
EMPRESA = M["empresa"]
EMP     = M.get("nome_curto") or EMPRESA
TAGLINE = (M.get("descricao") or "").upper()
CONTATO = M["contato"].get("email") or M["contato"].get("site") or ""
CIDADE  = (M["contato"].get("cidade") or "").split("/")[0].strip()
RESP    = M["responsavel"]
LOGO    = M["logo"]["sobre_escuro"]
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ GEOMETRIA
W, H   = A4
ML, MR = 22*mm, 22*mm
CW     = W - ML - MR    # 166mm exatos
GAP    = 6*mm           # espaçamento universal — NUNCA varia
SAFE_Y = 22*mm          # limite acima do rodapé

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ PRIMITIVAS
def bg(c, x, y, w, h, fill, sc=None, sw=0.5):
    c.setFillColor(fill)
    if sc: c.setStrokeColor(sc); c.setLineWidth(sw); c.rect(x,y,w,h,fill=1,stroke=1)
    else:  c.rect(x,y,w,h,fill=1,stroke=0)

def hl(c, x, y, w, col=G200, sw=0.5):
    c.setStrokeColor(col); c.setLineWidth(sw); c.line(x, y, x+w, y)

def t(c, x, y, s, font, sz, color):
    c.setFillColor(color); c.setFont(font, sz); c.drawString(x, y, s)

def ct(c, x, y, s, font, sz, color):
    c.setFillColor(color); c.setFont(font, sz); c.drawCentredString(x, y, s)

def rt(c, x, y, s, font, sz, color):
    c.setFillColor(color); c.setFont(font, sz); c.drawRightString(x, y, s)

def fmt(v):
    """Formata valor em reais: 9000.0 -> 'R$ 9.000,00'"""
    return f"R$ {v:,.2f}".replace(",","X").replace(".",",").replace("X",".")

def safe(s):
    """Evita ligaduras (fi/fl) — encoding latin-1 seguro."""
    return s.encode('latin-1', 'replace').decode('latin-1')

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ LOGO
def prepare_logo(src, dst):
    """Logo com fundo preto vira transparente (pixels quase pretos -> alpha 0). Usar só quando o logo da marca
    veio sobre fundo preto; o normal é o PNG transparente de marca/ (python scripts/marca.py conferir)."""
    try:
        from PIL import Image
        img = Image.open(src).convert("RGBA")
        data = [(255,255,255,0) if (p[0]<30 and p[1]<30 and p[2]<30) else p
                for p in img.getdata()]
        img.putdata(data); img.save(dst, "PNG")
        return dst
    except Exception:
        return src

def logo_img(c, logo_path, x, y, w=36*mm):
    """Logo com a base em y; sem logo na marca, o nome da empresa em texto."""
    if not logo_path:
        sz = min(w/max(stringWidth(EMPRESA, FT, 10), 1)*10, w/2.8*0.8)
        t(c, x, y + 0.15*sz, EMPRESA, FT, sz, WHITE); return
    img = ImageReader(logo_path); iw, ih = img.getSize()
    c.drawImage(logo_path, x, y, width=w, height=w*(ih/iw),
                mask='auto', preserveAspectRatio=True)

def logo_capa(c, logo_path, w=52*mm, top_margin=12*mm):
    """Logo da capa — pré-calcula altura para nunca cortar (AP-05)."""
    if not logo_path:
        logo_img(c, None, ML, H - top_margin - w/2.8, w); return H - top_margin - w/2.8
    img = ImageReader(logo_path); iw, ih = img.getSize()
    lh = w*(ih/iw); ly = H - top_margin - lh
    c.drawImage(logo_path, ML, ly, width=w, height=lh,
                mask='auto', preserveAspectRatio=True)
    return ly  # base do logo

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ ESTRUTURA DE PÁGINA
def page_hdr(c, logo_path=LOGO, lbl=""):
    bg(c, 0, H-20*mm, W, 20*mm, NAVY_DK)
    logo_img(c, logo_path, ML, H-16*mm, w=38*mm)
    if lbl: rt(c, W-MR, H-9*mm, lbl, F, 7.5, G400)

def footer(c, pg, num, total=4):
    FH=13*mm; TY=FH/2-1*mm
    bg(c, 0, 0, W, FH, NAVY_DK); hl(c, 0, FH, W, SKY, 0.8)
    t(c, ML, TY, EMPRESA, F, 6.5, G400)
    ct(c, W*0.38, TY, CONTATO, F, 6.5, SKY_LT)
    ct(c, W*0.62, TY, num, F, 6.5, SKY_LT)
    rt(c, W-MR, TY, f"Página {pg} / {total}", F, 6.5, G400)

def sec_hdr(c, y, title, sub=None):
    """LEI DO ESPAÇAMENTO: y = TOPO. Barra desce de y até y-7mm.
    Caller deve fazer: y -= GAP; y = sec_hdr(c,y,...); y -= GAP."""
    bg(c, ML, y-7*mm, 3, 7*mm, SKY)
    t(c, ML+5*mm, y-5.5*mm, title.upper(), FT, 12, NAVY_DK)
    if sub: t(c, ML+5*mm, y-9.5*mm, sub, F, 7.5, G400)
    return y - (11*mm if sub else 9*mm)

def chk(c, y, need, pg, num, logo_path, subtitle, total=4):
    """Quebra de página se 'need' mm não couberem acima do rodapé."""
    if y - need < SAFE_Y:
        footer(c, pg[0], num, total); c.showPage(); pg[0] += 1
        bg(c, 0, 0, W, H, OFF); page_hdr(c, logo_path, subtitle)
        return H - 38*mm
    return y

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ ESTILOS DE PARÁGRAFO
def pstyle(name="p", size=8, color=G600, leading=12.5, bold=False):
    return ParagraphStyle(name, fontName=FB if bold else F,
                          fontSize=size, textColor=color, leading=leading)
