# -*- coding: utf-8 -*-
"""
helpers.py — Primitivas de desenho do relatório técnico (mvc-relatorio-tecnico).

O layout (grade, tamanhos, componentes) é fixo; a identidade vem da marca de quem usa o pacote,
lida por `scripts/marca.py` na raiz do pacote (marca/marca.yaml ou a variável MVC_MARCA).
As constantes de cor mantêm os nomes históricos (NAVY = primária, SKY = acento etc.) para o resto
do código não mudar. Ver REFERENCE/design-system.md.
"""
import os, re, tempfile, importlib.util
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER

try:
    from PIL import Image
except ImportError:
    Image = None

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ MARCA
def raiz_pacote():
    """Raiz do pacote: sobe a partir deste arquivo até achar config.yaml (ou usa MVC_RAIZ)."""
    env = os.environ.get("MVC_RAIZ")
    if env and os.path.exists(os.path.join(env, "scripts", "marca.py")):
        return os.path.abspath(env)
    for base in (os.path.dirname(os.path.abspath(__file__)), os.getcwd()):
        d = base
        while True:
            if os.path.exists(os.path.join(d, "config.yaml")) and \
               os.path.exists(os.path.join(d, "scripts", "marca.py")):
                return d
            pai = os.path.dirname(d)
            if pai == d: break
            d = pai
    raise SystemExit("raiz do pacote não encontrada (config.yaml + scripts/marca.py); defina MVC_RAIZ")

def _carregar_marca():
    caminho = os.path.join(raiz_pacote(), "scripts", "marca.py")
    spec = importlib.util.spec_from_file_location("mvc_marca", caminho)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    try:
        return mod.carregar()
    except (FileNotFoundError, ValueError) as e:
        raise SystemExit(f"FALTA MARCA: {e}")

M = _carregar_marca()
_C = M["cor"]
def _hexc(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def _mist(base, com, f):
    a = _hexc(M["cores"][base]); b = _hexc(M["cores"].get(com, com))
    return '#' + ''.join(f'{round(x + (y - x) * f):02X}' for x, y in zip(a, b))
def _clarear(base, dl, ks):
    """Mesmo matiz da cor-base, mais clara (dl na luminosidade HLS) e mais saturada (x ks)."""
    import colorsys
    r, g, b = (v / 255 for v in _hexc(M["cores"][base]))
    h, l, s_ = colorsys.rgb_to_hls(r, g, b)
    r, g, b = colorsys.hls_to_rgb(h, min(1.0, l + dl), min(1.0, s_ * ks))
    return '#' + ''.join(f'{round(v * 255):02X}' for v in (r, g, b))
def _tom(papel, derivado):
    """Tom fino opcional do marca.yaml (cores.<papel>); ausente, usa o derivado."""
    return colors.HexColor(M["cores"].get(papel) or derivado)

# fontes: nomes registrados pela marca (Helvetica quando o marca.yaml não traz .ttf)
F_REG = M["fonte"]["texto"]; F_BOLD = M["fonte"]["negrito"]; F_TIT = M["fonte"]["titulo"]
if F_REG != F_REG:
    from reportlab.pdfbase.pdfmetrics import registerFontFamily
    for _f in {F_REG, F_BOLD}:
        registerFontFamily(_f, normal=F_REG, bold=F_BOLD, italic=F_REG, boldItalic=F_BOLD)

EMPRESA = M.get("empresa") or ""
CONTATO_RODAPE = (M.get("contato") or {}).get("email") or (M.get("contato") or {}).get("site") or ""
TAGLINE = M.get("descricao") or ""

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ TOKENS (nomes históricos → papéis da marca)
NAVY    = _C['primaria']
NAVY_DK = _C['primaria_escura']
SKY     = _C['acento']
OFF     = _C['fundo']
CARD    = _C['cartao']
G200    = colors.HexColor('#D6DCE8')
G400    = colors.HexColor('#8A96AB')
G600    = colors.HexColor('#4A5568')
WHITE   = colors.white
OK_COL   = _C['ok']
NOK_COL  = _C['nok']
WARN_COL = _C['atencao']
EV_COL   = _C['evidencia']
TEAL     = _C['segundo_tom']   # 2o tom p/ distinguir colunas
LIGHT    = _C['texto_claro']   # texto claro sobre paineis da capa
PANEL    = _C['painel']        # painel um tom acima do fundo da capa
# tons finos (opcionais no marca.yaml; senão derivados da primária e do acento)
GRAD_END  = _tom('gradiente_fim', _clarear('primaria', 0.11, 1.15))   # fim do degradê da barra de seção
L3_COL    = _tom('titulo_n3', _clarear('primaria', 0.07, 1.30))       # texto do título nível 3
KQ_END    = _tom('pergunta_fim', _mist('primaria', '#000000', 0.16))  # fim do degradê da key-question
FAIXA_TXT = _tom('texto_faixa', _mist('texto_claro', 'primaria', 0.10)) # faixa de valor no re-card
ADV_BG    = _tom('fundo_avancar', _mist('acento', '#FFFFFF', 0.87))   # fundo do "Para avançar"

W, H = A4
ML = MR = 22*mm
CW = W - ML - MR
GAP = 5*mm   # espaco entre blocos (era 6mm)
FH = 13*mm
HDR_H = 20*mm
TOP_Y = H - 38*mm
BOTTOM_LIMIT = FH + 12*mm   # margem inferior util (era 20mm; 12mm recupera ~8mm/pagina)

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ PRIMITIVAS
def bg(c, x, y, w, h, fill, stroke=None, sw=0):
    c.setFillColor(fill)
    if stroke is not None:
        c.setStrokeColor(stroke); c.setLineWidth(sw)
    c.rect(x, y, w, h, fill=1, stroke=1 if stroke is not None else 0)

def hl(c, x, y, w, col, sw=0.5):
    c.setStrokeColor(col); c.setLineWidth(sw); c.line(x, y, x + w, y)

def t(c, x, y, text, font=F_REG, size=9, col=G600, align="left"):
    c.setFillColor(col); c.setFont(font, size)
    if align == "center":   c.drawCentredString(x, y, text)
    elif align == "right":  c.drawRightString(x, y, text)
    else:                   c.drawString(x, y, text)

def gradient_rect(c, x, y, w, h, c1, c2, steps=40):
    """Barra com gradiente horizontal c1→c2 (ex.: NAVY → steel blue)."""
    for i in range(steps):
        r = i / (steps - 1)
        col = colors.Color(c1.red + (c2.red - c1.red) * r,
                           c1.green + (c2.green - c1.green) * r,
                           c1.blue + (c2.blue - c1.blue) * r)
        c.setFillColor(col); c.rect(x + w * i / steps, y, w / steps + 0.5, h, fill=1, stroke=0)


_AMP_RE = re.compile(r'&(?!(?:[a-zA-Z][a-zA-Z0-9]{1,7}|#\d{1,7}|#[xX][0-9a-fA-F]{1,6});)')
def esc_cell(text):
    """Escapa & solto para o mini-markup do ReportLab.

    render_table recebe texto ja desescapado por get_text(); um '&' cru faz o
    Paragraph interpretar '&A ' como entidade e emitir 'R&A;'. Escapamos apenas
    o & que NAO inicia uma entidade valida, preservando &amp; &lt; &#160; etc.
    """
    if not text: return text
    return _AMP_RE.sub("&amp;", str(text))

def para(text, size=9, col=G600, font=F_REG, align=TA_LEFT, leading=None):
    return Paragraph(text, ParagraphStyle('p', fontName=font, fontSize=size,
                     textColor=col, alignment=align, leading=leading or size * 1.35))

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ LOGO
def prepare_logo(upload_path, out_path):
    """PNG branco-sobre-escuro → alpha (threshold 30). Retorna (path, ratio)."""
    if Image is None: return upload_path, 2.844
    img = Image.open(upload_path).convert("RGBA")
    data = [(255, 255, 255, 0) if (p[0] < 30 and p[1] < 30 and p[2] < 30) else p
            for p in img.getdata()]
    img.putdata(data); img.save(out_path, "PNG")
    return out_path, img.width / img.height

def draw_logo(c, x, y_top, width, path, ratio):
    if path and os.path.exists(path):
        c.drawImage(path, x, y_top - width / ratio, width=width, height=width / ratio,
                    mask='auto', preserveAspectRatio=True)

def draw_logo_centered(c, x, y_center, width, path, ratio):
    """Desenha o logo centrado verticalmente em y_center.

    O par de logos tem proporcoes diferentes (ex.: 2.844 e 5.220): ancorar
    ambos pelo TOPO com deslocamento fixo desalinha visivelmente (3-4mm). Centrar
    resolve para qualquer par, sem recalibrar constante por asset.
    """
    if path and os.path.exists(path):
        h = width / ratio
        c.drawImage(path, x, y_center - h / 2, width=width, height=h,
                    mask='auto', preserveAspectRatio=True)

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ ESTADO DE PÁGINA
class PageState:
    def __init__(self, code, subtitle, total=None,
                 logo_tk=None, ratio_tk=None, logo_rm=None, ratio_rm=None):
        self.pg = 1; self.total = total; self.code = code; self.subtitle = subtitle
        self.logo_tk = logo_tk; self.ratio_tk = ratio_tk or 2.844
        self.logo_rm = logo_rm; self.ratio_rm = ratio_rm or 2.0

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ HEADER / FOOTER
def page_header(c, ps):
    bg(c, 0, H - HDR_H, W, HDR_H, NAVY_DK)
    if ps.logo_tk: draw_logo(c, ML, H - 5*mm, 34*mm, ps.logo_tk, ps.ratio_tk)
    if ps.logo_rm:
        _cy = H - 5*mm - (34*mm / ps.ratio_tk) / 2     # centro vertical do logo principal
        draw_logo_centered(c, ML + 40*mm, _cy, 18*mm, ps.logo_rm, ps.ratio_rm)
    t(c, W - MR, H - 11*mm, ps.subtitle, F_REG, 7.5, G400, align="right")
    hl(c, 0, H - HDR_H, W, SKY, 1)

def footer(c, ps, pg, total):
    bg(c, 0, 0, W, FH, NAVY_DK)
    parts = [EMPRESA, CONTATO_RODAPE, ps.code,
             f"Página {pg}" + (f"/{total}" if total else "")]
    t(c, ML, 5*mm, parts[0], F_REG, 7, G400)
    t(c, W/2 - 30*mm, 5*mm, parts[1], F_REG, 7, G400)
    t(c, W/2 + 35*mm, 5*mm, parts[2], F_REG, 7, G400)
    t(c, W - MR, 5*mm, parts[3], F_REG, 7, G400, align="right")

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ CHK / ANTI-ÓRFÃO
def chk(c, y, need, ps):
    if y - need < BOTTOM_LIMIT:
        footer(c, ps, ps.pg, ps.total)
        c.showPage(); ps.pg += 1
        bg(c, 0, 0, W, H, OFF); page_header(c, ps)
        return TOP_Y
    return y

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ ÍCONES (geometria — nunca emoji)
def _circle_icon(c, cx, cy, ch, col):
    c.setFillColor(col); c.circle(cx, cy, 2.6*mm, fill=1, stroke=0)
    t(c, cx, cy - 1.3*mm, ch, F_BOLD, 8, WHITE, align="center")

def info_icon(c, cx, cy):  _circle_icon(c, cx, cy, "i", SKY)
def warn_icon(c, cx, cy):  _circle_icon(c, cx, cy, "!", WARN_COL)
def err_icon(c, cx, cy):   _circle_icon(c, cx, cy, "!", NOK_COL)
def plus_icon(c, cx, cy):  _circle_icon(c, cx, cy, "+", OK_COL)
def ev_icon(c, cx, cy):    _circle_icon(c, cx, cy, "E", EV_COL)

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ HEADERS DE SEÇÃO
def render_sec_header(c, y, text, ps):          # nível 1
    y = chk(c, y, 16*mm, ps); hh = 10*mm
    gradient_rect(c, ML, y - hh, CW, hh, NAVY, GRAD_END)
    t(c, ML + 5*mm, y - 7*mm, text[:110], F_TIT, 10, WHITE)
    return y - hh - GAP

def render_sub_header(c, y, text, ps):          # nível 2
    y = chk(c, y, 14*mm, ps)
    t(c, ML, y - 3*mm, text[:120], F_BOLD, 9, NAVY)
    hl(c, ML, y - 5.5*mm, CW, NAVY, 1.2)
    return y - 9*mm - GAP/2

def render_tertiary_header(c, y, text, ps):     # nível 3
    y = chk(c, y, 12*mm, ps)
    c.setFillColor(SKY); c.rect(ML, y - 4*mm, 3*mm, 3*mm, fill=1, stroke=0)
    t(c, ML + 5*mm, y - 3.5*mm, text[:120], F_BOLD, 8, L3_COL)
    return y - 7*mm - GAP/2

def render_quaternary_header(c, y, text, ps):   # nível 4 (subsubseção, ex.: 10.1.1)
    y = chk(c, y, 10*mm, ps)
    c.setFillColor(G400); c.circle(ML + 1.4*mm, y - 2.6*mm, 1.1*mm, fill=1, stroke=0)
    t(c, ML + 5*mm, y - 3.4*mm, text[:120], F_BOLD, 7.5, NAVY)
    return y - 6.5*mm - GAP/2

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ BOX SEMÂNTICO
_BOX = {"info": (SKY, info_icon), "success": (OK_COL, plus_icon),
        "error": (NOK_COL, err_icon), "attention": (WARN_COL, warn_icon),
        "ev": (EV_COL, ev_icon)}

def render_box(c, y, kind, html_text, ps):
    col, icon = _BOX.get(kind, _BOX["info"])
    tint = colors.Color(col.red, col.green, col.blue, 0.08)
    p = para(html_text, 8.5, G600); tw = CW - 21*mm
    _, ph = p.wrap(tw, 999); bh = ph + 8*mm
    y = chk(c, y, bh + GAP, ps)
    bg(c, ML, y - bh, CW, bh, tint)
    bg(c, ML, y - bh, 1.4*mm, bh, col)            # faixa de acento à esquerda
    icon(c, ML + 9*mm, y - bh/2)
    p.drawOn(c, ML + 16*mm, y - bh + 4*mm)
    return y - bh - GAP

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ CALC-BLOCK
def render_calc_block(c, y, title, body_lines, ps):
    """title fora do card (L3); body_lines em card CARD; '»'/'→' = conclusão."""
    paras, total = [], 0
    for ln in body_lines:
        concl = ln.strip().startswith('»')   # marcador unico; '->' nao renderiza
        p = para(ln, 8.5, NAVY if concl else G600,
                 F_BOLD if concl else F_REG)
        _, hh = p.wrap(CW - 12*mm, 999); paras.append((p, hh, concl)); total += hh + 1.5*mm
    block_h = total + 7*mm
    y = chk(c, y, block_h + 14*mm, ps)            # mede TOTAL antes de desenhar
    y = render_tertiary_header(c, y, title, ps)
    bg(c, ML, y - block_h, CW, block_h, CARD, G200, 0.5)
    bg(c, ML, y - block_h, 1.4*mm, block_h, SKY)
    yy = y - 5*mm
    for p, hh, concl in paras:
        if concl:
            bg(c, ML + 3*mm, yy - hh + 1*mm, CW - 6*mm, hh, colors.Color(SKY.red, SKY.green, SKY.blue, 0.10))
        p.drawOn(c, ML + 6*mm, yy - hh); yy -= hh + 1.5*mm
    return y - block_h - GAP

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ CELL_COLOR
def cell_color(text):
    tt = (text or "").upper().strip()
    if re.search(r'\bN[ÃA]O\s+(CONFORME|ATENDE|RECOMENDAD|VI[ÁA]VEL)', tt): return NOK_COL
    if 'TETO ABSOLUTO' in tt or 'GARGALO' in tt: return NOK_COL
    if re.match(r'^N[ÃA]O\s*[\(,]', tt): return OK_COL
    if any(w in tt for w in ['PARCIAL', 'CONDICIONAL', 'POSSÍVEL', 'PENDENTE', 'A PROVER', 'A VERIFICAR', 'A AVALIAR']): return WARN_COL
    if any(w in tt for w in ['CONFORME', 'ATENDE', 'SIM']): return OK_COL
    if 'NÃO' in tt: return NOK_COL
    return None

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ CAPA
def _cover_bg(path, a_top, fade_to):
    """Compoe o degrade NAVY_DK sobre a imagem da capa (PIL, sem faixas): opacidade a_top no
    topo, crescendo ate 0,97 em fade_to da altura e constante dai para baixo."""
    from PIL import Image
    im = Image.open(path).convert("RGB")
    w, h = im.size
    col = tuple(int(round(v * 255)) for v in (NAVY_DK.red, NAVY_DK.green, NAVY_DK.blue))
    over = Image.new("RGB", (w, h), col)
    mask = Image.new("L", (1, h))
    for yy in range(h):
        f = yy / max(h - 1, 1)                              # 0 = topo, 1 = base
        mask.putpixel((0, yy), int(255 * (a_top + (0.97 - a_top) * min(1.0, f / fade_to))))
    out = Image.composite(over, im, mask.resize((w, h)))
    dst = os.path.join(os.environ.get("RTP_WORK", tempfile.gettempdir()), "_cover_bg.jpg")
    out.save(dst, quality=90)
    return dst


def cover(c, ps, meta):
    """Capa full-bleed na primária escura (NAVY_DK). meta: title(list), subtitle, badges(list),
    empreendimento, emp_lines(list), kv(list de (label,valor)), sobre.
    Card do empreendimento com padding SIMETRICO (altura calculada do conteudo),
    bloco 'Sobre este Estudo' em painel destacado e rodape da capa com banda propria."""
    bg(c, 0, 0, W, H, NAVY_DK)
    # imagem de fundo opcional (meta["bg_image"], ja recortada na proporcao da pagina):
    # degrade NAVY_DK por cima, mais leve no topo e quase opaco a partir de ~55% da altura,
    # para o conteudo da capa manter a legibilidade. Sem a chave, a capa nao muda.
    _bgi = meta.get("bg_image")
    if _bgi and os.path.exists(_bgi):
        c.drawImage(_cover_bg(_bgi, meta.get("bg_alpha_top", 0.30),
                              meta.get("bg_fade_to", 0.62)), 0, 0, W, H)
    if ps.logo_tk: draw_logo(c, ML, H - 22*mm, 40*mm, ps.logo_tk, ps.ratio_tk)
    if ps.logo_rm:
        _cy = H - 22*mm - (40*mm / ps.ratio_tk) / 2    # centro vertical do logo principal
        draw_logo_centered(c, ML + 48*mm, _cy, 22*mm, ps.logo_rm, ps.ratio_rm)
    y = H - 48*mm
    hl(c, ML, y, 45*mm, SKY, 1.5); y -= 6*mm
    if TAGLINE: t(c, ML, y, TAGLINE, F_REG, 8, G400)
    y -= 10*mm
    bx = ML
    for b in meta.get("badges", []):
        w = c.stringWidth(b, F_BOLD, 7) + 10*mm
        bg(c, bx, y - 5*mm, w, 6*mm, SKY)
        t(c, bx + 5*mm, y - 3.3*mm, b, F_BOLD, 7, NAVY_DK); bx += w + 4*mm
    y -= 18*mm
    for line in meta.get("title", []):
        t(c, ML, y, line, F_TIT, 26, WHITE); y -= 13*mm
    y -= 2*mm
    # subtitulo com quebra automatica — nunca encostar na margem direita.
    _sub = meta.get("subtitle", "") or ""
    if _sub:
        _words, _lines, _cur = _sub.split(), [], ""
        for _w in _words:
            _try = (_cur + " " + _w).strip()
            if c.stringWidth(_try, F_REG, 11) <= CW:
                _cur = _try
            else:
                if _cur: _lines.append(_cur)
                _cur = _w
        if _cur: _lines.append(_cur)
        for _ln in _lines:
            t(c, ML, y, _ln, F_REG, 11, SKY); y -= 6.2*mm
        y -= 14*mm - 6.2*mm
    else:
        y -= 14*mm
    # ---- card EMPREENDIMENTO: padding simetrico, altura derivada do conteudo ----
    PAD = 6*mm; emp = meta.get("emp_lines", [])
    y_label = y - PAD - 3.0*mm
    y_name  = y_label - 7.5*mm
    y_line0 = y_name - 6.8*mm
    last_bl = y_line0 - (max(len(emp), 1) - 1) * 5.0*mm
    card_bottom = last_bl - 1.8*mm - PAD
    ch = y - card_bottom
    bg(c, ML, card_bottom, CW, ch, NAVY, G400, 0.5)
    bg(c, ML, card_bottom, 1.6*mm, ch, SKY)
    t(c, ML + 7*mm, y_label, "EMPREENDIMENTO", F_BOLD, 7, SKY)
    t(c, ML + 7*mm, y_name, meta.get("empreendimento", ""), F_BOLD, 13, WHITE)
    yy = y_line0
    for ln in emp:
        t(c, ML + 7*mm, yy, ln, F_REG, 8.5, LIGHT); yy -= 5.0*mm
    y = card_bottom - 10*mm
    # ---- linha de metadados ----
    kv = meta.get("kv", []); colw = CW / max(len(kv), 1)
    for i, (lbl, val) in enumerate(kv):
        x = ML + i * colw
        t(c, x, y, lbl, F_REG, 7, G400)
        t(c, x, y - 6*mm, val, F_BOLD, 9, WHITE)
    y -= 18*mm
    # ---- painel SOBRE ESTE ESTUDO (destacado, nao texto solto no escuro) ----
    psob = para(meta.get("sobre", ""), 9, LIGHT, leading=13)
    _, sh = psob.wrap(CW - 16*mm, 999)
    panel_h = sh + 9*mm + 7*mm
    bg(c, ML, y - panel_h, CW, panel_h, PANEL, G400, 0.5)
    bg(c, ML, y - panel_h, 1.6*mm, panel_h, SKY)
    # rotulo parametrizavel: META["cover"]["sobre_titulo"] (default = laudo)
    t(c, ML + 8*mm, y - 7*mm, meta.get("sobre_titulo", "Sobre este Estudo"),
      F_BOLD, 11, WHITE)
    psob.drawOn(c, ML + 8*mm, y - panel_h + 6*mm)
    # ---- rodape da capa com banda destacada (NAVY sobre NAVY_DK + regua SKY) ----
    bg(c, 0, 0, W, FH, NAVY)
    hl(c, 0, FH, W, SKY, 1.2)
    t(c, ML, 5*mm, EMPRESA, F_BOLD, 7, WHITE)
    t(c, W/2 - 30*mm, 5*mm, CONTATO_RODAPE, F_REG, 7, LIGHT)
    t(c, W/2 + 35*mm, 5*mm, ps.code, F_REG, 7, LIGHT)
    t(c, W - MR, 5*mm, "Página 1" + ("/%d" % ps.total if ps.total else ""),
      F_REG, 7, LIGHT, align="right")
    c.showPage(); ps.pg += 1


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ KEY-QUESTION
def render_key_question(c, y, text, ps):
    p = para(text, 11, WHITE, F_BOLD, TA_CENTER, leading=15)
    _, ph = p.wrap(CW - 20*mm, 999); bh = ph + 12*mm
    y = chk(c, y, bh + GAP, ps)
    gradient_rect(c, ML, y - bh, CW, bh, NAVY, KQ_END)
    p.drawOn(c, ML + 10*mm, y - bh + 6*mm)
    return y - bh - GAP


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ ÍNDICE
def render_index(c, y, items, ps):
    """items: lista de (num, titulo)."""
    y = render_sub_header(c, y, "Índice", ps)
    for i, (num, titulo) in enumerate(items):
        y = chk(c, y, 9*mm, ps)
        if i % 2 == 0:
            bg(c, ML, y - 6.5*mm, CW, 6.5*mm, CARD)
        t(c, ML + 4*mm, y - 4.6*mm, str(num) + ".", F_BOLD, 8.5, NAVY)
        t(c, ML + 18*mm, y - 4.6*mm, titulo, F_REG, 8.5, G600)
        y -= 6.5*mm
    return y - GAP


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ TABELA
def _table_row_height(row, cw):
    """Altura de uma linha de tabela, medida via Paragraph.

    Mede com a MESMA fonte usada no desenho (col 0 e status vao em Bold, que ocupa
    mais largura -> mais linhas). Medir em Helvetica subestimava a altura.
    """
    hh = 7*mm
    for j, cell in enumerate(row):
        fnt = F_BOLD if j == 0 else F_REG
        p = para(esc_cell(cell), 7.5, G600, fnt); _, ph = p.wrap(cw[j]-6*mm, 999)
        hh = max(hh, ph + 5*mm)
    return hh


_TABLE_LIM_CURTA = 120*mm
def table_reserve(headers, rows, widths=None):
    """Altura que render_table reserva antes de desenhar.

    Tabela CURTA (<= 120mm) e reservada inteira para nao rachar entre paginas (o
    motor ignora page-break alem do primeiro); longa reserva cabecalho + ~2 linhas.
    O keep-with-next do gerador usa ESTA funcao: se estimasse menos do que o render
    reserva, o titulo caberia no pe da pagina e a tabela saltaria sozinha (orfao
    visto num anexo técnico, 2026-09-26).
    """
    n = len(headers)
    cw = [w*CW for w in (widths or [1.0/n]*n)]
    alturas = [_table_row_height(r, cw) for r in rows]
    total = 9*mm + sum(alturas)
    if total <= _TABLE_LIM_CURTA:
        return total
    # longa: cabecalho + as 2 primeiras linhas pela altura REAL (min. 14 mm, teto 60 mm), e nunca menos que a 1a linha
    # inteira -- com 1a linha alta, a reserva fixa de 14 mm deixava o cabecalho sozinho no pe da pagina (R57.9; Natus R01 p495).
    r0 = alturas[0] if alturas else 0
    r01 = sum(alturas[:2])
    return 9*mm + max(14*mm, min(r01, 60*mm), r0)


def _wrap_head(txt, largura, fonte=F_BOLD, tam=7.5):
    """Cabeçalho de tabela em até 2 linhas pela largura disponível (stringWidth)."""
    from reportlab.pdfbase.pdfmetrics import stringWidth
    palavras, linhas, atual = txt.split(), [], ""
    for w in palavras:
        cand = (atual + " " + w).strip()
        if stringWidth(cand, fonte, tam) <= largura or not atual:
            atual = cand
        else:
            linhas.append(atual); atual = w
    if atual:
        linhas.append(atual)
    if len(linhas) > 2:
        linhas = [linhas[0], " ".join(linhas[1:])]
    return linhas or [""]


def render_table(c, y, headers, rows, ps, widths=None, color_last=True, col_colors=None):
    """headers: list; rows: list de lists. widths: proporções (somam ~1).
    color_last: aplica cell_color na última coluna (status).
    col_colors: dict {indice_coluna: cor} — pinta o texto daquela coluna (e a faixa
    do cabeçalho) numa cor própria. Usado para distinguir visualmente colunas de
    responsabilidade (ex.: Morador x Condomínio) sem recorrer a ícones."""
    n = len(headers)
    if widths is None:
        widths = [1.0/n]*n
    cw = [w*CW for w in widths]
    rh_head = 9*mm

    cc = col_colors or {}

    def draw_head(yy):
        bg(c, ML, yy - rh_head, CW, rh_head, NAVY)
        x = ML
        for j, htxt in enumerate(headers):
            if j in cc:                       # faixa de acento no topo da coluna
                bg(c, x, yy - 1.6*mm, cw[j], 1.6*mm, cc[j])
            # quebra pela largura real da coluna (até 2 linhas), nunca por contagem de caracteres (R18.2)
            linhas = _wrap_head(str(htxt), cw[j] - 5*mm)
            if len(linhas) == 1:
                t(c, x + 3*mm, yy - 5.8*mm, linhas[0], F_BOLD, 7.5, WHITE)
            else:
                t(c, x + 3*mm, yy - 3.9*mm, linhas[0], F_BOLD, 7.5, WHITE)
                t(c, x + 3*mm, yy - 7.0*mm, linhas[1], F_BOLD, 7.5, WHITE)
            x += cw[j]
        return yy - rh_head

    def row_height(row):
        return _table_row_height(row, cw)

    # Tabela CURTA nao deve rachar entre paginas (ver table_reserve).
    y = chk(c, y, table_reserve(headers, rows, widths), ps)
    y = draw_head(y)
    for ri, row in enumerate(rows):
        rh = row_height(row)
        # anti-orfao: nunca deixar a ultima linha sozinha -- mantem as 2 ultimas juntas
        need = rh
        if ri == len(rows) - 2:
            need = rh + row_height(rows[ri + 1])
        if y - need < BOTTOM_LIMIT:
            footer(c, ps, ps.pg, ps.total); c.showPage(); ps.pg += 1
            bg(c, 0, 0, W, H, OFF); page_header(c, ps); y = TOP_Y
            y = draw_head(y)
        if ri % 2 == 1:
            bg(c, ML, y - rh, CW, rh, CARD)
        x = ML
        for j, cell in enumerate(row):
            txt = str(cell)
            col = cell_color(txt) if (color_last and j == n-1) else None
            bold = col is not None
            if col is None and j in cc and txt.strip() not in ("", "—", "-"):
                col = cc[j]; bold = True      # valor da coluna na cor da coluna
            font = F_BOLD if (bold or j == 0) else F_REG
            p = para(esc_cell(txt), 7.5, col or (NAVY if j == 0 else G600), font)
            # ancorar pelo TOPO da linha (nao pelo fundo): mede a altura real do
            # paragrafo e desenha a 2mm do topo. Evita que celulas com varias linhas
            # "subam" e invadam a linha/header acima (bug de sobreposicao 7.4).
            pw, ph_cell = p.wrap(cw[j]-6*mm, 999)   # medir SEM teto: com teto=rh o
            # ReportLab trunca celulas longas (texto cortado no fim da linha).
            p.drawOn(c, x + 3*mm, y - 2*mm - ph_cell)
            x += cw[j]
        hl(c, ML, y - rh, CW, G200, 0.4)
        y -= rh
    return y - GAP


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ SCENARIO GRID (cards de cenário)
_LABEL_COL = {"CONDICIONAL": WARN_COL, "NÃO RECOMENDADO": NOK_COL,
              "RECOMENDADO P/ ESCALA": SKY, "RECOMENDADO": OK_COL}

def render_scenario_grid(c, y, cards, ps):
    """cards: list de dict(label, titulo, big_label, big_num, bullets=[(tipo,txt)]).
    tipo em '+','x','!'. Renderiza em coluna (1 card por bloco)."""
    for card in cards:
        bcol = _LABEL_COL.get(card.get("label","").upper(), SKY)
        bl = card.get("bullets", [])
        bh = 16*mm + len(bl)*5.5*mm + 6*mm
        y = chk(c, y, bh + GAP, ps)
        bg(c, ML, y - bh, CW, bh, WHITE, G200, 0.6)
        bg(c, ML, y - bh, 1.4*mm, bh, bcol)
        t(c, ML + 6*mm, y - 5*mm, card.get("label","").upper(), F_BOLD, 6.5, bcol)
        t(c, ML + 6*mm, y - 12*mm, card.get("titulo",""), F_BOLD, 11, NAVY)
        t(c, W - MR - 4*mm, y - 5*mm, card.get("big_label",""), F_REG, 5.5, G400, align="right")
        t(c, W - MR - 4*mm, y - 12*mm, str(card.get("big_num","")), F_BOLD, 14, NAVY, align="right")
        yy = y - 18*mm
        for tipo, txt in bl:
            icc = {"+": OK_COL, "x": NOK_COL, "!": WARN_COL}.get(tipo, G400)
            sym = {"+": "+", "x": "×", "!": "!"}.get(tipo, "-")
            t(c, ML + 6*mm, yy, sym, F_BOLD, 8, icc)
            t(c, ML + 11*mm, yy, txt, F_REG, 8, G600)
            yy -= 5.5*mm
        y -= bh + GAP
    return y


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ BARRAS DE CAPACIDADE
def render_capacity_bars(c, y, bars, ps):
    """bars: list de dict(titulo, segments=[(label, frac, cor)])."""
    for bar in bars:
        y = chk(c, y, 16*mm, ps)
        t(c, ML, y - 3.5*mm, bar.get("titulo",""), F_REG, 8, G600)
        y -= 7*mm
        bh = 7*mm; x = ML
        for label, frac, col in bar["segments"]:
            sw = frac * CW
            bg(c, x, y - bh, sw, bh, col)
            if sw > 18*mm:
                t(c, x + 2*mm, y - 4.6*mm, label, F_BOLD, 5.5, WHITE)
            elif sw > 10*mm:
                t(c, x + 1.5*mm, y - 4.6*mm, label.split()[0], F_BOLD, 5, WHITE)
            x += sw
        y -= bh + GAP
    return y


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ PHASE-TIMELINE
def render_phase_timeline(c, y, phases, ps):
    """phases: list de dict(num, titulo, desc). desc pode ter <br/>."""
    y = chk(c, y, 38*mm, ps)
    n = len(phases); step = CW / n; r = 5*mm
    cy = y - r
    # linha conectora
    hl(c, ML + step/2, cy, CW - step, G200, 1)
    for i, ph in enumerate(phases):
        cx = ML + step*i + step/2
        c.setFillColor(NAVY); c.circle(cx, cy, r, fill=1, stroke=0)
        t(c, cx, cy - 1.6*mm, str(ph.get("num", i+1)), F_BOLD, 10, WHITE, align="center")
        # titulo tambem quebra por largura (evita colisao entre fases vizinhas)
        _tt, _tl, _tc = ph.get("titulo","") or "", [], ""
        for _w in _tt.split():
            _try = (_tc + " " + _w).strip()
            if c.stringWidth(_try, F_BOLD, 8) <= step - 3*mm:
                _tc = _try
            else:
                if _tc: _tl.append(_tc)
                _tc = _w
        if _tc: _tl.append(_tc)
        _ty = cy - r - 5*mm
        for _ln in _tl[:2]:
            t(c, cx, _ty, _ln, F_BOLD, 8, NAVY, align="center")
            _ty -= 3.8*mm
        _tdrop = max(0, (len(_tl[:2]) - 1)) * 3.8*mm
        # descricao: quebra por LARGURA real da coluna (nao truncar em N chars).
        _raw = " ".join(x.strip() for x in re.split(r'<br\s*/?>', ph.get("desc","")) if x.strip())
        _maxw = step - 4*mm
        _lines, _cur = [], ""
        for _w in _raw.split():
            _try = (_cur + " " + _w).strip()
            if c.stringWidth(_try, F_REG, 6.5) <= _maxw:
                _cur = _try
            else:
                if _cur: _lines.append(_cur)
                _cur = _w
        if _cur: _lines.append(_cur)
        if len(_lines) > 3:                      # cabe 3 linhas; sinaliza corte
            _lines = _lines[:3]
            _lines[2] = _lines[2].rstrip(" ,.;") + "..."
        dy = cy - r - 10*mm - _tdrop
        for line in _lines:
            t(c, cx, dy, line, F_REG, 6.5, G400, align="center")
            dy -= 3.4*mm
    return y - 38*mm - GAP


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ PROTECTION-FLOW (fluxo vertical vetorial)
def render_protection_flow(c, y, steps, ps):
    """Fluxograma vertical de proteção: caixas empilhadas ligadas por setas
    descendentes. steps: list de dict(titulo, desc). A caixa final (origem/carga)
    pode ter cor de acento. Substitui a arvore ASCII do calc-block — desenho
    vetorial, forte, com hierarquia visual."""
    n = len(steps)
    # medir alturas
    box_paras = []
    for s in steps:
        pt = para("<b>%s</b>" % sanitize_glyphs(s.get("titulo","")), 8.5, NAVY)
        _, th = pt.wrap(CW - 20*mm, 999)
        desc = sanitize_glyphs(s.get("desc","") or "")
        pd = para(desc, 7.5, G600) if desc else None
        dh = 0
        if pd is not None:
            _, dh = pd.wrap(CW - 20*mm, 999)
        bh = th + (dh + 1.5*mm if pd is not None else 0) + 6*mm
        box_paras.append((pt, pd, th, dh, bh))
    ARROW = 6*mm
    total = sum(b[4] for b in box_paras) + ARROW * (n - 1) + 4*mm
    y = chk(c, y, total + 4*mm, ps)
    yy = y
    for i, (pt, pd, th, dh, bh) in enumerate(box_paras):
        is_last = (i == n - 1)
        is_first = (i == 0)
        acc = SKY if (is_first or is_last) else NAVY
        fill = CARD
        # caixa
        bg(c, ML + 6*mm, yy - bh, CW - 12*mm, bh, fill, G200, 0.6)
        bg(c, ML + 6*mm, yy - bh, 1.6*mm, bh, acc)      # faixa de acento
        pt.drawOn(c, ML + 12*mm, yy - 4*mm - th)
        if pd is not None:
            pd.drawOn(c, ML + 12*mm, yy - 4*mm - th - 1.5*mm - dh)
        yy -= bh
        # seta descendente ate a proxima caixa
        if not is_last:
            cx = ML + CW/2
            c.setStrokeColor(NAVY); c.setLineWidth(1.4)
            c.line(cx, yy, cx, yy - ARROW + 2*mm)
            # ponta da seta (triangulo)
            c.setFillColor(NAVY)
            p = c.beginPath()
            p.moveTo(cx, yy - ARROW + 0.2*mm)
            p.lineTo(cx - 1.8*mm, yy - ARROW + 3.4*mm)
            p.lineTo(cx + 1.8*mm, yy - ARROW + 3.4*mm)
            p.close(); c.drawPath(p, fill=1, stroke=0)
            yy -= ARROW
    return yy - GAP


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ DASHBOARD (cards A/B/C)
def render_dashboard(c, y, cards, ps):
    """cards: list de dict(letra, cor, caption)."""
    y = chk(c, y, 30*mm, ps)
    n = len(cards); gap = 4*mm; cw = (CW - gap*(n-1)) / n; ch = 26*mm
    x = ML
    for card in cards:
        bg(c, x, y - ch, cw, ch, WHITE, G200, 0.6)
        col = card.get("cor", NAVY)
        t(c, x + cw/2, y - 13*mm, card.get("letra",""), F_BOLD, 24, col, align="center")
        t(c, x + cw/2, y - 19*mm, card.get("caption","")[:36], F_REG, 6.5, G400, align="center")
        x += cw + gap
    return y - ch - GAP


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ GARGALO / ADQ CARD
_BADGE = {"CRÍTICO": NOK_COL, "ALTO": WARN_COL, "ELIMINADO": OK_COL,
          "MÍNIMO NECESSÁRIO": WARN_COL, "NÃO RECOMENDADO": NOK_COL}

def render_gargalo_card(c, y, titulo, badge, fields, ps):
    """fields: list de (label, valor)."""
    bcol = _BADGE.get(badge.upper(), SKY)
    paras = []
    for lbl, val in fields:
        p = para("<b>%s:</b> %s" % (lbl, val), 8, G600); _, ph = p.wrap(CW - 12*mm, 999)
        paras.append((p, ph))
    body = sum(ph for _, ph in paras) + len(paras)*2*mm
    bh = body + 12*mm
    y = chk(c, y, bh + GAP, ps)
    bg(c, ML, y - bh, CW, bh, CARD, G200, 0.5)
    bg(c, ML, y - bh, 1.4*mm, bh, bcol)
    t(c, ML + 6*mm, y - 6*mm, titulo, F_BOLD, 9, NAVY)
    bw = c.stringWidth(badge, F_BOLD, 6.5) + 6*mm
    bg(c, W - MR - bw - 3*mm, y - 7.5*mm, bw, 5*mm, WHITE, bcol, 0.8)
    t(c, W - MR - bw/2 - 3*mm, y - 5.8*mm, badge, F_BOLD, 6.5, bcol, align="center")
    yy = y - 11*mm
    for p, ph in paras:
        p.drawOn(c, ML + 6*mm, yy - ph); yy -= ph + 2*mm
    return y - bh - GAP


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ ASSINATURAS
def render_signatures(c, y, sigs, footer_lines, ps):
    """sigs: list de dict(papel, nome, cargo). footer_lines: list de str.
    Espacamentos verticais compactados (2026-08-24): o bloco reservava 70mm mas
    desenhava ~64mm; folgas do titulo e do rodape reduzidas para que a assinatura
    caiba no fim da ultima pagina de conteudo em vez de abrir pagina propria."""
    y = chk(c, y, 45*mm, ps)
    t(c, W/2, y - 3*mm, "RESPONSABILIDADE TÉCNICA", F_BOLD, 9.5, NAVY, align="center")
    y -= 8*mm
    n = len(sigs); gap = 6*mm; cw = (CW - gap*(n-1)) / n; ch = 27*mm; x = ML   # 27 mm: espaço para assinar e folga no pé (2026-10-16)
    for s in sigs:
        bg(c, x, y - ch, cw, ch, CARD, G200, 0.5)
        bg(c, x, y - 7*mm, cw, 7*mm, NAVY)
        t(c, x + cw/2, y - 4.8*mm, s.get("papel","").upper(), F_BOLD, 7, SKY, align="center")
        hl(c, x + 8*mm, y - 15.5*mm, cw - 16*mm, G400, 0.5)
        t(c, x + cw/2, y - 18*mm, "Assinatura", F_REG, 6.2, G400, align="center")
        t(c, x + cw/2, y - 21.3*mm, s.get("nome",""), F_BOLD, 8, NAVY, align="center")
        t(c, x + cw/2, y - 24.4*mm, s.get("cargo",""), F_REG, 6.2, G400, align="center")
        x += cw + gap
    y -= ch + 5*mm
    for line in footer_lines:
        t(c, W/2, y, line, F_BOLD if line is footer_lines[0] else F_REG,
          8 if line is footer_lines[0] else 7, NAVY if line is footer_lines[0] else G400, align="center")
        y -= 4.0*mm
    return y


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ LISTAS (ul/ol)
def render_list(c, y, items, ps, ordered=False):
    """items: lista de strings (HTML inline com <b>/<i> permitidos). Bullet nao
    ordenado e um CIRCULO VETORIAL (nao o glifo Unicode), para nao virar (cid:) na
    extracao de texto e nao depender da fonte."""
    for i, html in enumerate(items):
        p = para(html, 9, G600)
        _, ph = p.wrap(CW - 9*mm, 999)
        y = chk(c, y, ph + 2.6*mm, ps)
        if ordered:
            t(c, ML + 3*mm, y - 3.6*mm, str(i + 1) + ".", F_BOLD, 9, NAVY)
        else:
            c.setFillColor(SKY); c.circle(ML + 4*mm, y - 2.9*mm, 1.0*mm, fill=1, stroke=0)
        p.drawOn(c, ML + 9*mm, y - ph)
        y -= ph + 2.6*mm
    return y - GAP + 2.6*mm


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ METRIC-CARDS (faixa de KPIs)
def render_metric_cards(c, y, cards, ps):
    """cards: lista de (label, value, accent) com accent em {'navy','sky'}."""
    n = len(cards); gap = 4*mm; cw = (CW - gap*(n-1)) / max(n, 1); ch = 22*mm
    y = chk(c, y, ch + GAP, ps); x = ML
    for label, value, accent in cards:
        col = SKY if accent == "sky" else NAVY
        bg(c, x, y - ch, cw, ch, WHITE, G200, 0.6)
        bg(c, x, y - 7*mm, cw, 7*mm, col)
        t(c, x + cw/2, y - 4.9*mm, label.upper(), F_BOLD, 6.8, WHITE, align="center")
        # fonte adaptativa: com 4+ cards o valor precisa encolher para nao vazar
        fs = 18
        while fs > 9 and c.stringWidth(str(value), F_BOLD, fs) > cw - 6*mm:
            fs -= 0.5
        t(c, x + cw/2, y - 16.5*mm, str(value), F_BOLD, fs, col, align="center")
        x += cw + gap
    return y - ch - GAP


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ GLIFOS SEGUROS (Helvetica/WinAnsi)
# O Helvetica padrao do ReportLab so renderiza WinAnsi (cp1252). Glifos comuns de
# engenharia (raiz, setas, minus tipografico, box-drawing) viram quadrado/(cid:).
# sanitize_glyphs() troca os mais comuns por equivalentes que renderizam.
_GLYPH_MAP = {
    "\u2192": "->", "\u2190": "<-", "\u2194": "<->", "\u21D2": "=>", "\u21D0": "<=",
    "\u2212": "-",                      # minus tipografico -> hifen
    "\u221A": "raiz ",                  # raiz quadrada
    "\u2264": "<=", "\u2265": ">=", "\u2260": "!=", "\u2248": "~", "\u221E": "inf",
    "\u2022": "\u00B7",                  # bullet -> ponto medio (extrai limpo)
    "\u2500": "-", "\u2502": "|", "\u2514": "-", "\u2518": "-", "\u251C": "-",
    "\u2524": "-", "\u252C": "-", "\u2534": "-", "\u253C": "-", "\u2588": " ",
    "\u25AA": "-", "\u25A0": "-", "\u25CF": "\u00B7",
}
import re as _re
def sanitize_glyphs(text):
    if not text:
        return text
    for a, b in _GLYPH_MAP.items():
        if a in text:
            text = text.replace(a, b)
    # rede final: troca runs de box-drawing/blocos remanescentes por hifen
    text = _re.sub(r"[\u2500-\u257F]+", "-", text)
    return text

def find_unsafe_glyphs(text):
    """Retorna o conjunto de caracteres que NAO renderizam no Helvetica/WinAnsi
    (uso na validacao: se vier nao-vazio, sanitizar a fonte)."""
    bad = set()
    for ch in (text or ""):
        try:
            ch.encode("cp1252")
        except Exception:
            bad.add(ch)
    return bad


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ REGISTRO FOTOGRAFICO
# Renderers de foto (padrao dos laudos com registro de campo): foto unica com
# legenda e grade 2 colunas. Card CARD + borda G200, imagem centralizada, legenda
# G600 abaixo. Medem a altura ANTES de desenhar (chk anti-orfao) e o ImageReader e
# cacheado para nao reabrir o arquivo em cada passada. Disparados pelas classes CSS
# "photo" (foto unica) e "photo-grid" com filhos ".ph" (grade) -- ver o dispatcher
# dos geradores relatorio-html.py e relatorio-html-antiorfao-reforcado.py.
from reportlab.lib.utils import ImageReader as _ImageReader
_IMG_CACHE = {}

def _img_reader(path):
    if path not in _IMG_CACHE:
        _IMG_CACHE[path] = _ImageReader(path)
    return _IMG_CACHE[path]

def _img_ratio(path):
    """largura/altura da imagem (w/h)."""
    try:
        iw, ih = _img_reader(path).getSize()
        return (iw / ih) if ih else 1.0
    except Exception:
        return 0.75

def _caption_h(text, tw):
    if not text:
        return 0
    p = para(text, 7.8, G600, align=TA_CENTER, leading=10.5)
    _, ph = p.wrap(tw, 999)
    return ph

def photo_block_height(path, caption, img_w, cap_w):
    """Altura total (card + imagem + legenda) de uma foto unica de largura img_w."""
    r = _img_ratio(path)
    img_h = img_w / r if r else img_w * 1.4
    return img_h + _caption_h(caption, cap_w) + 12*mm

def render_photo(c, y, path, caption, ps, max_w=None):
    """Foto unica centralizada em card, com legenda abaixo. max_w limita a largura
    da imagem (default: retrato ~66mm; paisagem ~108mm)."""
    if not os.path.exists(path):
        return y
    r = _img_ratio(path)
    if max_w is None:
        max_w = 108*mm if r >= 1 else 66*mm     # paisagem larga, retrato estreito
    img_w = min(max_w, CW - 16*mm)
    img_h = img_w / r if r else img_w * 1.4
    # teto de altura para nao estourar a pagina util
    max_h = (TOP_Y - BOTTOM_LIMIT) - 26*mm
    if img_h > max_h:
        img_h = max_h; img_w = img_h * r
    cap_w = CW - 12*mm
    cap_h = _caption_h(caption, cap_w)
    block_h = img_h + cap_h + 12*mm
    y = chk(c, y, block_h + GAP, ps)
    bg(c, ML, y - block_h, CW, block_h, CARD, G200, 0.6)
    bg(c, ML, y - block_h, 1.4*mm, block_h, SKY)
    ix = ML + (CW - img_w) / 2
    iy = y - 5*mm - img_h
    c.drawImage(_img_reader(path), ix, iy, width=img_w, height=img_h,
                preserveAspectRatio=True, mask='auto')
    c.setStrokeColor(G200); c.setLineWidth(0.5)
    c.rect(ix, iy, img_w, img_h, fill=0, stroke=1)
    if caption:
        p = para(caption, 7.8, G600, align=TA_CENTER, leading=10.5)
        p.wrap(cap_w, 999); p.drawOn(c, ML + 6*mm, iy - 3.5*mm - cap_h)
    return y - block_h - GAP

def render_photo_grid(c, y, items, ps, cols=2):
    """items: lista de dicts {path, caption}. Grade de `cols` colunas; cada celula
    e uma foto com legenda. Fotos de uma mesma linha compartilham a MAIOR altura
    (alinhamento). Mede a linha inteira antes de desenhar (anti-orfao)."""
    items = [it for it in items if it.get("path") and os.path.exists(it["path"])]
    if not items:
        return y
    gap = 5*mm
    cell_w = (CW - gap*(cols-1)) / cols
    img_w = cell_w - 8*mm
    cap_w = cell_w - 8*mm
    for i in range(0, len(items), cols):
        row = items[i:i+cols]
        dims = []
        for it in row:
            r = _img_ratio(it["path"])
            ih = img_w / r if r else img_w * 1.35
            ih = min(ih, 78*mm)                  # teto por foto na grade
            ch_ = _caption_h(it.get("caption", ""), cap_w)
            dims.append((ih, ch_))
        img_h = max(d[0] for d in dims)
        cap_h = max(d[1] for d in dims)
        cell_h = img_h + cap_h + 11*mm
        y = chk(c, y, cell_h + GAP, ps)
        x = ML
        for it, (ih, ch_) in zip(row, dims):
            bg(c, x, y - cell_h, cell_w, cell_h, CARD, G200, 0.6)
            r = _img_ratio(it["path"])
            iw = min(img_w, ih * r) if r else img_w
            ix = x + (cell_w - iw) / 2
            iy = y - 5*mm - ih
            c.drawImage(_img_reader(it["path"]), ix, iy, width=iw, height=ih,
                        preserveAspectRatio=True, mask='auto')
            c.setStrokeColor(G200); c.setLineWidth(0.5)
            c.rect(ix, iy, iw, ih, fill=0, stroke=1)
            cap = it.get("caption", "")
            if cap:
                p = para(cap, 7.6, G600, align=TA_CENTER, leading=10)
                p.wrap(cap_w, 999)
                p.drawOn(c, x + (cell_w - cap_w)/2, y - cell_h + (cell_h - img_h - 5*mm - ch_))
            x += cell_w + gap
        y -= cell_h + GAP
    return y


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ CARD DE REENGENHARIA (re-card) — 2026-10-06
# Card premium de reengenharia/proposta técnica: cabeçalho navy com código, disciplina,
# selo de status e título com quebra por largura (R18.3); bloco de estimativa à direita;
# campos rotulados; faixa de pontos de atenção e linha "Para avançar". Altura medida ANTES
# de desenhar (R18.21) e reservada inteira (bloco atômico).
_RE_BADGE = {"aplicavel": ("APLICÁVEL", OK_COL),
             "condicional": ("DEPENDE DE CONFIRMAÇÃO", WARN_COL),
             "analise": ("ANÁLISE CRÍTICA", SKY),
             "oportunidade": ("OPORTUNIDADE", SKY),
             # pendências de projeto — 2026-10-15
             "bloqueia": ("BLOQUEIA O LEVANTAMENTO", NOK_COL),
             "imprecisao": ("IMPRECISÃO", WARN_COL),
             "confirmacao": ("CONFIRMAÇÃO", SKY),
             # análise crítica de projeto por prioridade — 2026-10-27
             "alta": ("PRIORIDADE ALTA", NOK_COL),
             "media": ("PRIORIDADE MÉDIA", WARN_COL),
             "baixa": ("PRIORIDADE BAIXA", SKY),
             # documento único de pendências — 2026-10-31
             "sem_efeito": ("SEM EFEITO NA QUANTIDADE", G400),
             "resolvido": ("RESOLVIDO", OK_COL),
             # retorno do projetista aos relatórios — 2026-11-07
             "aprovada": ("APROVADA", OK_COL),
             "ajuste": ("APROVADA COM AJUSTE", TEAL),
             "sem_objecao": ("SEM OBJEÇÃO · DECISÃO DO CLIENTE", SKY),
             "mantem_cliente": ("PROJETISTA MANTÉM · DECISÃO DO CLIENTE", WARN_COL),
             "reprovada": ("REPROVADA", NOK_COL),
             "condicionada": ("CONDICIONADA A CÁLCULO", WARN_COL),
             "verificacao": ("EM VERIFICAÇÃO", WARN_COL),
             "outra": ("OUTRA SOLUÇÃO", SKY),
             "nao_aplica": ("NÃO SE APLICA", G400),
             "superada": ("DEPENDE DE REVISÃO NÃO ENVIADA", WARN_COL),
             "sem_resposta": ("SEM RESPOSTA", G400),
             "procede": ("PROCEDE", OK_COL),
             "procede_parte": ("PROCEDE EM PARTE", TEAL),
             "nao_procede": ("NÃO PROCEDE", NOK_COL),
             "decisao": ("DECISÃO DO CLIENTE", SKY)}
_RE_ATT_BG = colors.HexColor('#FBF5E6')
_RE_ADV_BG = ADV_BG


def _re_layout(d):
    pad = 4.5*mm; vw = 42*mm if d.get("valor") else 0
    tw = CW - 2*pad - 1.4*mm - (vw + 4*mm if vw else 0)
    pt = para(d.get("titulo", ""), 10, WHITE, F_BOLD, leading=12.6)
    _, th = pt.wrap(tw, 999)
    hh = max(8.5*mm + th + 3.5*mm, 20*mm if vw else 0)
    iw = CW - 2*pad - 1.4*mm
    fields = []
    for lbl, val in d.get("fields", []):
        p = para(val, 7.9, G600, leading=10.4); _, ph = p.wrap(iw, 999)
        fields.append((lbl, p, ph))
    body = sum(3.4*mm + ph + 2.0*mm for _, _, ph in fields)
    att_items = d.get("atencao", []); adv_txt = d.get("avancar", "")
    dual = bool(att_items and adv_txt)
    aw = (iw - 3*mm) * 0.58 if dual else iw          # largura do bloco de atenção
    vw2 = (iw - 3*mm) - aw if dual else iw           # largura do bloco "para avançar"
    att = []
    for a in att_items:
        p = para(a, 7.6, G600, leading=10); _, ph = p.wrap(aw - 10*mm, 999)
        att.append((p, ph))
    att_h = (6.2*mm + sum(ph + 1.1*mm for _, ph in att) + 1.6*mm) if att else 0
    adv = None; adv_h = 0
    if adv_txt:
        adv = para(adv_txt, 7.6, G600, leading=10); _, aph = adv.wrap(vw2 - 7*mm, 999)
        adv_h = 6.2*mm + aph + 2.2*mm
    if dual:
        foot = max(att_h, adv_h); att_h = adv_h = foot
        foot_total = foot + 2*mm
    else:
        foot_total = (att_h + 2*mm if att else 0) + (adv_h + 2*mm if adv else 0)
    total = hh + 3.5*mm + body + foot_total + 1.5*mm
    return dict(pad=pad, vw=vw, tw=tw, pt=pt, th=th, hh=hh, iw=iw, fields=fields, att=att,
                att_h=att_h, adv=adv, adv_h=adv_h, total=total, dual=dual, aw=aw, vw2=vw2)


def re_card_height(d):
    return _re_layout(d)["total"] + GAP


def render_re_card(c, y, d, ps):
    L = _re_layout(d)
    y = chk(c, y, L["total"] + GAP, ps)
    x0 = ML; top = y; pad = L["pad"]
    lbl, bcol = _RE_BADGE.get(d.get("badge", ""), (d.get("badge", "").upper(), SKY))
    # corpo
    bg(c, x0, top - L["total"], CW, L["total"], CARD, G200, 0.5)
    bg(c, x0, top - L["total"], 1.4*mm, L["total"], bcol)
    # cabeçalho
    bg(c, x0 + 1.4*mm, top - L["hh"], CW - 1.4*mm, L["hh"], NAVY_DK)
    xx = x0 + 1.4*mm + pad
    cod = (d.get("codigo", "") + ("  ·  " + d["disciplina"].upper() if d.get("disciplina") else ""))
    t(c, xx, top - 5.6*mm, cod, F_BOLD, 7, SKY)
    bx = xx + c.stringWidth(cod, F_BOLD, 7) + 3*mm
    bw = c.stringWidth(lbl, F_BOLD, 6) + 5*mm
    c.setFillColor(bcol); c.roundRect(bx, top - 7.2*mm, bw, 4.4*mm, 1.2*mm, fill=1, stroke=0)
    t(c, bx + bw/2, top - 6.0*mm, lbl, F_BOLD, 6, WHITE, align="center")
    L["pt"].drawOn(c, xx, top - 8.5*mm - L["th"])
    if L["vw"]:
        vx = x0 + CW - pad
        t(c, vx, top - 5.6*mm, d.get("rot_valor") or "ESTIMATIVA · MATERIAL", F_BOLD, 5.8, SKY, align="right")
        t(c, vx, top - 11.8*mm, d["valor"], F_BOLD, 13, WHITE, align="right")
        if d.get("faixa"):
            t(c, vx, top - 16*mm, d["faixa"], F_REG, 6.3, FAIXA_TXT, align="right")
    yy = top - L["hh"] - 3.5*mm
    for flbl, p, ph in L["fields"]:
        t(c, xx, yy - 2.3*mm, flbl.upper(), F_BOLD, 6, NAVY)
        p.drawOn(c, xx, yy - 3.4*mm - ph); yy -= 3.4*mm + ph + 2.0*mm
    ax, aw = xx, L["aw"]
    vx2 = xx + L["aw"] + 3*mm if L["dual"] else xx
    if L["att"]:
        bg(c, ax, yy - L["att_h"], aw, L["att_h"], _RE_ATT_BG)
        bg(c, ax, yy - L["att_h"], 0.9*mm, L["att_h"], WARN_COL)
        t(c, ax + 3.5*mm, yy - 4.2*mm, d.get("rot_atencao") or "PONTOS DE ATENÇÃO", F_BOLD, 6, WARN_COL)
        ya = yy - 6.2*mm
        for p, ph in L["att"]:
            c.setFillColor(WARN_COL); c.circle(ax + 4.6*mm, ya - 2.3*mm, 0.55*mm, fill=1, stroke=0)
            p.drawOn(c, ax + 6.5*mm, ya - ph); ya -= ph + 1.1*mm
        if not L["dual"]:
            yy -= L["att_h"] + 2*mm
    if L["adv"]:
        bg(c, vx2, yy - L["adv_h"], L["vw2"], L["adv_h"], _RE_ADV_BG)
        bg(c, vx2, yy - L["adv_h"], 0.9*mm, L["adv_h"], SKY)
        t(c, vx2 + 3.5*mm, yy - 4.2*mm, d.get("rot_avancar") or "PARA AVANÇAR", F_BOLD, 6, NAVY)
        _, aph = L["adv"].wrap(L["vw2"] - 7*mm, 999)
        L["adv"].drawOn(c, vx2 + 3.5*mm, yy - 6.2*mm - aph)
    return top - L["total"] - GAP
