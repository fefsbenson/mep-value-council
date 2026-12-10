# -*- coding: utf-8 -*-
"""
PADRÃO VISUAL v2 DAS PROPOSTAS TÉCNICAS — implementação de referência

Proposta de serviço técnico com plano, etapas e duas opções de contratação (8 páginas). A identidade (cores, fontes,
logo, nome da empresa, responsável técnico e contatos) vem da marca do pacote (`marca/marca.yaml` ou `MVC_MARCA`),
lida por `scripts/marca.py`; o layout é o mesmo para qualquer empresa.

COMO USAR: copiar este arquivo para a pasta do projeto (dentro do pacote, ex.: `data/projects/<obra>/proposta/`) como
`gerar_<NNN>_R00.py`, trocar o bloco de metadados (NUM, REV, OBRA, LOCAL, DEST, CARGO, CLIENTE, EMISSAO, VALIDA), o
bloco de valores (ETAPAS, DIARIA, PLANEJ, RELAT e as travas) e o conteúdo das páginas. NÃO mexer nas primitivas
(rcard, Clip, lt, sec, table, pbox, pbox_row, page_hdr, footer, capa): elas SÃO o padrão. Regras de layout em
`REFERENCE/design-system.md`; caso de estudo em `EXAMPLES/06-comissionamento-residencial.md`; conferência com
`TEMPLATES/validar_proposta.py`.

Revisão de uma proposta já emitida: copiar o gerador para `gerar_<NNN>_R01.py` e deixar o da R00 e o PDF da R00
intactos (a trava em main() recusa gravar o arquivo da revisão anterior).

Lei do Espaçamento: y é sempre o TOPO do bloco; tudo desce abaixo de y. Texto corrido em Paragraph.
Valores derivados dos dias e das diárias, com travas (assert) antes de salvar o PDF.
"""
import os, sys
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from reportlab.platypus import Paragraph, Table, TableStyle
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_JUSTIFY, TA_RIGHT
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


BRANCO, PRETO = "#FFFFFF", "#000000"
NAVY     = M["cor"]["primaria"]                               # círculos, checkbox, número do entregável
NAVY_DK  = M["cor"]["primaria_escura"]                        # cabeçalho, rodapé, faixas, caixas de valor
NAVY_MD  = _tom("primaria_clara", "primaria", BRANCO, 0.079)  # card da capa, losangos e fios sobre o escuro
COVER_DK = _tom("capa_fim", "primaria_escura", PRETO, 0.13)   # fim do degradê da capa
SKY      = M["cor"]["acento"]                                 # barras, filetes, rótulos, marcadores
SKY_BG   = _tom("acento_fundo", "acento", BRANCO, 0.861)      # card de destaque, bloco do número
SKY_LN   = _tom("acento_borda", "acento", BRANCO, 0.594)      # borda do card de destaque
SKY_TX   = _tom("acento_texto", "acento", BRANCO, 0.432)      # texto secundário sobre o escuro
OFF      = M["cor"]["fundo"]                                  # fundo das páginas internas
ZEBRA    = _tom("zebra", "acento", BRANCO, 0.948)             # linha alternada das tabelas
SHADOW   = _tom("sombra", "primaria", BRANCO, 0.861)          # sombra dos cards e tabelas
NUMC     = _tom("numero_secao", "primaria", BRANCO, 0.749)    # número grande da seção
G200     = _tom("borda", "primaria", BRANCO, 0.801)           # bordas
G400     = _tom("legenda", "primaria", BRANCO, 0.381)         # legendas
G600     = _tom("corpo", "primaria_escura", BRANCO, 0.125)    # texto corrido
LOSANGO  = _tom("capa_losango", "primaria", BRANCO, 0.38)     # losangos da capa (alpha 0,24)
FIO_CAPA = _tom("capa_fio", "primaria", BRANCO, 0.282)        # fios do card e dos metadados da capa
TX_CAPA  = _tom("capa_texto", "acento", BRANCO, 0.662)        # linha da obra no card da capa
WHITE    = colors.white

F, FB, FT = M["fonte"]["texto"], M["fonte"]["negrito"], M["fonte"]["titulo"]
if F != "Helvetica":   # fonte da marca: <b> dentro de Paragraph usa o negrito dela
    registerFontFamily(F, normal=F, bold=FB, italic=F, boldItalic=FB)

EMPRESA  = M["empresa"]                                       # rodapé e "Sobre esta Proposta"
EMP      = M.get("nome_curto") or EMPRESA                     # nome no corpo do texto
TAGLINE  = (M.get("descricao") or "").upper()                 # linha abaixo do logo na capa
CONTATO  = M["contato"].get("email") or M["contato"].get("site") or ""
CIDADE   = (M["contato"].get("cidade") or "").split("/")[0].strip()
RESP     = M["responsavel"]
LOGO     = M["logo"]["sobre_escuro"]                          # todos os logos da proposta ficam sobre o escuro

W, H   = A4
ML, MR = 22*mm, 22*mm
CW     = W - ML - MR
GAP    = 6*mm
SAFE_Y = 22*mm
Y0     = H - 36*mm          # topo do conteúdo nas páginas internas
RAD    = 2.2*mm             # raio dos cards
NP     = 8

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- metadados (caso fictício de exemplo)
PREF    = M.get("prefixo_proposta") or "PRP"   # prefixo do código da proposta (marca.yaml: prefixo_proposta)
NUM     = f"{PREF}-202612-014"
REV     = "R01"
OBRA    = "Residencial Exemplo"
LOCAL   = "Rua das Acácias, 100 — Centro — Cidade Exemplo/UF"
DEST    = "Ana Souza"
CARGO   = "Gerente de Obra — Construtora Exemplo"
CLIENTE = "Construtora Exemplo"     # empresa do destinatário
EMISSAO = "07/12/2026"
VALIDA  = "22/12/2026"
AUTOR   = RESP.get("nome") or ""    # "elaborado por" da capa
REV_ANT = "R00"                     # revisão anterior: o gerador não grava por cima dela
HDR2    = f"A. Souza  |  {CLIENTE} / {OBRA}"

# ---------------------------------------------------------------- etapas, dias e valores
# (rótulo, título, base de dimensionamento, dias Opção A, dias Opção B)
ETAPAS = [
    ("ETAPA 1", "Entrada, medição, gerador/QTA e áreas comuns",
     "Cerca de 28 quadros e 180 circuitos, mais os testes integrados", 3, 3),
    ("ETAPA 2", "Torre A e lojas", "16 quadros e 240 circuitos", 3, 3),
    ("ETAPA 3", "Torre B", "9 quadros e 130 circuitos", 2, 2),
    ("ETAPA 4", "Torre C", "5 quadros e 70 circuitos", 1, 1),
]
DIAS_A = sum(e[3] for e in ETAPAS)
DIAS_B = sum(e[4] for e in ETAPAS)

# diária: (1º dia de cada ida, dia adicional na mesma ida) — mesma régua da R00 (valores fictícios de exemplo)
DIARIA = {"A": (3800.0, 2400.0), "B": (5200.0, 3300.0)}
PLANEJ = {"A": 3000.0, "B": 3000.0}
RELAT  = {"A": 2800.0, "B": 4600.0}


def valor_etapa(op, dias):
    primeiro, adicional = DIARIA[op]
    return primeiro + adicional*(dias - 1)


def _dias_txt(da, db):
    if da == db:
        return f"{da} dia{'s' if da > 1 else ''} em campo"
    return f"{da} dia{'s' if da > 1 else ''} na Opção A, {db} na Opção B"


ITENS = [("Planejamento — kick-off, plano de comissionamento e fichas de verificação",
          PLANEJ["A"], PLANEJ["B"])]
for _i, (_l, _tit, _b, _da, _db) in enumerate(ETAPAS, 1):
    ITENS.append((f"Etapa {_i} — {_tit} ({_dias_txt(_da, _db)})",
                  valor_etapa("A", _da), valor_etapa("B", _db)))
ITENS.append(("Relatório final (na Opção B, com os laudos de ensaio e de termografia)",
              RELAT["A"], RELAT["B"]))

TOTAL_A = sum(i[1] for i in ITENS)
TOTAL_B = sum(i[2] for i in ITENS)
# Etapas 3 e 4 numa só ida: o 1º dia da Etapa 4 vira dia adicional da mesma mobilização
ECON_IDA_UNICA = {op: DIARIA[op][0] - DIARIA[op][1] for op in ("A", "B")}
VAR_A = TOTAL_A - ECON_IDA_UNICA["A"]
VAR_B = TOTAL_B - ECON_IDA_UNICA["B"]
SINAL_PCT = 0.20
SINAL_A = round(TOTAL_A * SINAL_PCT, 2)
SINAL_B = round(TOTAL_B * SINAL_PCT, 2)
SALDO_A = TOTAL_A - SINAL_A
SALDO_B = TOTAL_B - SINAL_B
TOTAL_A_R00 = 30000.0

# travas — falham antes de produzir PDF errado
assert [e[3] for e in ETAPAS] == [3, 3, 2, 1] and [e[4] for e in ETAPAS] == [3, 3, 2, 1]
assert DIAS_A == 9 and DIAS_B == 9, (DIAS_A, DIAS_B)
assert [i[1] for i in ITENS] == [3000.0, 8600.0, 8600.0, 6200.0, 3800.0, 2800.0], [i[1] for i in ITENS]
assert [i[2] for i in ITENS] == [3000.0, 11800.0, 11800.0, 8500.0, 5200.0, 4600.0], [i[2] for i in ITENS]
assert TOTAL_A == 33000.0, f"total A divergente: {TOTAL_A}"
assert TOTAL_B == 44900.0, f"total B divergente: {TOTAL_B}"
assert ECON_IDA_UNICA == {"A": 1400.0, "B": 1900.0}, ECON_IDA_UNICA
assert VAR_A == 31600.0 and VAR_B == 43000.0, (VAR_A, VAR_B)
assert SINAL_A == 6600.0 and SINAL_B == 8980.0, (SINAL_A, SINAL_B)
assert SALDO_A == 26400.0 and SALDO_B == 35920.0, (SALDO_A, SALDO_B)
assert TOTAL_A - TOTAL_A_R00 == 3000.0
assert sum(q for q in (28, 16, 9, 5)) == 58 and sum(q for q in (180, 240, 130, 70)) == 620   # = página 2


def fmt(v):
    return f"R$ {v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


# ---------------------------------------------------------------- primitivas
def bg(c, x, y, w, h, fill, sc=None, sw=0.5):
    c.setFillColor(fill)
    if sc:
        c.setStrokeColor(sc); c.setLineWidth(sw); c.rect(x, y, w, h, fill=1, stroke=1)
    else:
        c.rect(x, y, w, h, fill=1, stroke=0)


def rcard(c, x, y, w, h, fill=WHITE, stroke=G200, r=RAD, shadow=True, sw=0.5):
    """Card de cantos arredondados; (x, y) = canto inferior esquerdo."""
    if shadow:
        c.setFillColor(SHADOW); c.roundRect(x+0.35*mm, y-0.75*mm, w, h, r, fill=1, stroke=0)
    c.setFillColor(fill)
    if stroke is not None:
        c.setStrokeColor(stroke); c.setLineWidth(sw); c.roundRect(x, y, w, h, r, fill=1, stroke=1)
    else:
        c.roundRect(x, y, w, h, r, fill=1, stroke=0)


class Clip:
    """Recorta o desenho ao retângulo arredondado (faixas e barras dentro dos cards)."""
    def __init__(self, c, x, y, w, h, r=RAD):
        self.c, self.a = c, (x, y, w, h, r)

    def __enter__(self):
        self.c.saveState()
        p = self.c.beginPath(); p.roundRect(*self.a)
        self.c.clipPath(p, stroke=0, fill=0)

    def __exit__(self, *exc):
        self.c.restoreState()


def t(c, x, y, s, font, sz, color):
    c.setFillColor(color); c.setFont(font, sz); c.drawString(x, y, s)


def ct(c, x, y, s, font, sz, color):
    c.setFillColor(color); c.setFont(font, sz); c.drawCentredString(x, y, s)


def rt(c, x, y, s, font, sz, color):
    c.setFillColor(color); c.setFont(font, sz); c.drawRightString(x, y, s)


def fit(s, font, sz, largura, piso=6.5):
    """Corpo que faz s caber na largura (nome de empresa longo em título de card); não desce abaixo do piso."""
    while sz > piso and stringWidth(s, font, sz) > largura:
        sz -= 0.2
    return sz


def lw(s, font, sz, cs):
    return stringWidth(s, font, sz) + cs*(len(s) - 1)


def lt(c, x, y, s, font, sz, color, cs=0.8):
    """Rótulo com espaçamento entre letras."""
    c.setFillColor(color); c.setFont(font, sz); c.drawString(x, y, s, charSpace=cs)


def lct(c, x, y, s, font, sz, color, cs=0.8):
    lt(c, x - lw(s, font, sz, cs)/2, y, s, font, sz, color, cs)


def hline(c, x0, x1, y, color=G200, w=0.5):
    c.setStrokeColor(color); c.setLineWidth(w); c.line(x0, y, x1, y)


def diamond(c, cx, cy, r):
    p = c.beginPath(); p.moveTo(cx, cy+r); p.lineTo(cx+r, cy)
    p.lineTo(cx, cy-r); p.lineTo(cx-r, cy); p.close(); c.drawPath(p, stroke=1, fill=0)


def logo(c, x, y, w=36*mm, hmax=None):
    """Logo da marca com a base em y. Logo alto demais encolhe até hmax; sem logo, o nome da empresa em texto."""
    if not LOGO:
        sz = min(w/max(stringWidth(EMPRESA, FT, 10), 1)*10, (hmax or w/2.8)*0.8)
        t(c, x, y + 0.15*sz, EMPRESA, FT, sz, WHITE)
        return
    im = ImageReader(LOGO); iw, ih = im.getSize()
    if hmax and w*ih/iw > hmax:
        w = hmax*iw/ih
    c.drawImage(im, x, y, w, w*ih/iw, mask='auto')


def page_hdr(c):
    bg(c, 0, H-26*mm, W, 26*mm, NAVY_DK)
    bg(c, 0, H-26*mm, W, 0.7*mm, SKY)
    logo(c, ML, H-20*mm, 30*mm, hmax=13*mm)
    rt(c, W-MR, H-12.6*mm, f"{NUM}  {REV}", FB, 7.6, WHITE)
    rt(c, W-MR, H-16.8*mm, HDR2, F, 6.9, SKY_TX)


def footer(c, pg):
    bg(c, 0, 0, W, 16*mm, NAVY_DK)
    bg(c, 0, 16*mm-0.5*mm, W, 0.5*mm, SKY)
    t(c, ML, 6*mm, EMPRESA, F, 6.5, G400)
    ct(c, W*0.38, 6*mm, CONTATO, F, 6.5, SKY)
    ct(c, W*0.62, 6*mm, f"{NUM} {REV}", F, 6.5, G400)
    rt(c, W-MR, 6*mm, f"Página {pg} / {NP}", F, 6.5, G400)


def sec(c, y, title, sub=None, num=None):
    """Título de seção. y = TOPO do bloco; devolve o y da linha de base do bloco."""
    yb = y - (13*mm if sub else 9.8*mm)
    bg(c, ML, yb + 1.8*mm, 1.6*mm, y - yb - 1.8*mm, SKY)
    t(c, ML+5*mm, y-5.7*mm, title, FT, 13, NAVY_DK)
    if sub:
        t(c, ML+5*mm, y-10.7*mm, sub, F, 7.4, G400)
    if num is not None:
        rt(c, W-MR, yb + 2.6*mm, f"{num:02d}", FB, 24, NUMC)
    hline(c, ML, W-MR, yb, G200, 0.5)
    return yb


# ---------------------------------------------------------------- texto (Paragraph)
SYM = {"≥ ": '<font face="Symbol">≥</font>&nbsp;',
       "Ω": '<font face="Symbol">Ω</font>'}


def mk(s):
    for k, v in SYM.items():
        s = s.replace(k, v)
    return s


def ps(name, sz=7.8, lead=None, color=G600, font=F, al=TA_LEFT):
    return ParagraphStyle(name, fontName=font, fontSize=sz, leading=lead or sz*1.38,
                          textColor=color, alignment=al)


ST_BODY  = ps("body", 8.1, 11.8, al=TA_JUSTIFY)
ST_DESC  = ps("desc", 7.8, 11, al=TA_LEFT)
ST_SMALL = ps("small", 7.3, 9.7)
ST_CELL  = ps("cell", 7.7, 10)
ST_CELLB = ps("cellb", 7.7, 10, NAVY_DK, FB)
ST_CELLR = ps("cellr", 7.9, 10, NAVY_DK, FB, TA_RIGHT)
ST_HEAD  = ps("head", 7.5, 9.4, WHITE, FB)
ST_HEADR = ps("headr", 7.5, 9.4, WHITE, FB, TA_RIGHT)
ST_TOTL  = ps("totl", 8.2, 10, WHITE, FB)
ST_TOTR  = ps("totr", 8.6, 10, WHITE, FB, TA_RIGHT)
ST_CTITW = ps("ctitw", 7.9, 9.9, WHITE, FB)
ST_COVER = ps("cover", 8.2, 12.2, al=TA_JUSTIFY)


def P(s, st):
    return Paragraph(mk(s), st)


def para(c, x, ytop, w, s, st):
    """Desenha Paragraph com o topo em ytop; devolve a altura usada."""
    p = P(s, st)
    _, h = p.wrapOn(c, w, 1000)
    p.drawOn(c, x, ytop - h)
    return h


def ph(c, w, s, st):
    _, h = P(s, st).wrapOn(c, w, 1000)
    return h


def pbox_h(c, w, texto, st=ST_DESC):
    return 4.5*mm + 4.2*mm + ph(c, w-12*mm, texto, st) + 3.8*mm


def pbox(c, y, titulo, texto, fill=WHITE, bar=SKY, st=ST_DESC, x=ML, w=CW, h=None):
    """Card com barra lateral, título e Paragraph. y = topo; devolve o y da base."""
    bh = h or pbox_h(c, w, texto, st)
    branco = fill is WHITE
    rcard(c, x, y-bh, w, bh, fill, G200 if branco else SKY_LN, shadow=branco)
    with Clip(c, x, y-bh, w, bh):
        bg(c, x, y-bh, 1.4*mm, bh, bar)
    t(c, x+6*mm, y-6.7*mm, titulo, FB, 8.6, NAVY_DK)
    para(c, x+6*mm, y-8.7*mm, w-12*mm, texto, st)
    return y - bh


def pbox_row(c, y, itens, gp=5*mm):
    """Cards lado a lado com a mesma altura. itens = [(título, texto, fill)]."""
    n = len(itens)
    w = (CW - (n-1)*gp)/n
    bh = max(pbox_h(c, w, tx) for _, tx, _ in itens)
    for i, (tit, tx, fill) in enumerate(itens):
        pbox(c, y, tit, tx, fill=fill, x=ML + i*(w+gp), w=w, h=bh)
    return y - bh


def circ(c, x, y, n, r=4.5*mm, fill=NAVY):
    c.setFillColor(fill); c.circle(x, y, r, fill=1, stroke=0)
    ct(c, x, y-2.2, f"{n:02d}", FB, 6.5, WHITE)   # AP-04


def table(c, y, data, widths, head_rows=1, total_row=False, zebra=True, pad=3.2):
    """Tabela recortada em cantos arredondados, com sombra leve. y = topo."""
    assert abs(sum(widths) - CW) < 0.5, ("largura da tabela", sum(widths), CW)   # AP-09
    tb = Table(data, colWidths=widths)
    n = len(data)
    last = n - 1 if total_row else n
    sty = [
        ("BACKGROUND", (0, 0), (-1, head_rows-1), NAVY_DK),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), pad), ("BOTTOMPADDING", (0, 0), (-1, -1), pad),
        ("LEFTPADDING", (0, 0), (-1, -1), 7), ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("LINEBELOW", (0, head_rows), (-1, last-2 if last-2 >= head_rows else head_rows), 0.4, G200),
    ]
    for r in range(head_rows, last):
        sty.append(("BACKGROUND", (0, r), (-1, r),
                    ZEBRA if (zebra and (r - head_rows) % 2) else WHITE))
    if total_row:
        sty.append(("BACKGROUND", (0, n-1), (-1, n-1), NAVY_DK))
    tb.setStyle(TableStyle(sty))
    _, h = tb.wrapOn(c, CW, 1000)
    c.setFillColor(SHADOW); c.roundRect(ML+0.35*mm, y-h-0.75*mm, CW, h, RAD, fill=1, stroke=0)
    with Clip(c, ML, y-h, CW, h):
        tb.drawOn(c, ML, y - h)
    c.setStrokeColor(G200); c.setLineWidth(0.5); c.roundRect(ML, y-h, CW, h, RAD, fill=0, stroke=1)
    return y - h


def inner(c, pg):
    bg(c, 0, 0, W, H, OFF)
    page_hdr(c)


def close(c, pg, y):
    assert y >= SAFE_Y, f"página {pg}: conteúdo abaixo do limite (y={y/mm:.1f} mm)"
    footer(c, pg)
    c.showPage()
    return y


# ================================================================ PÁGINA 1 — CAPA
def page1(c):
    top = 262
    c.saveState()
    p = c.beginPath(); p.rect(0, 0, W, H); c.clipPath(p, stroke=0, fill=0)
    c.linearGradient(0, H, W, top, (NAVY, COVER_DK), extend=True)
    c.setStrokeColor(LOSANGO); c.setStrokeAlpha(0.24); c.setLineWidth(0.9)
    cx, cy = W-56*mm, H-226
    for r in (94*mm, 68*mm, 42*mm):
        diamond(c, cx, cy, r)
    c.restoreState()

    logo(c, ML, H-95, 62*mm, hmax=26*mm)
    lt(c, ML, H-133, TAGLINE, F, 7.2, SKY_TX, 0.9)
    hline(c, ML, W-MR, H-148, NAVY_MD, 0.6)

    lt(c, ML, H-178, "PROPOSTA TÉCNICA COMERCIAL", FB, 7.8, SKY, 1.3)
    t(c, ML, H-214, "Comissionamento", FT, 25, WHITE)
    t(c, ML, H-245, "das Instalações Elétricas", FT, 25, SKY)
    bg(c, ML, H-262, 44, 2.2, SKY)
    t(c, ML, H-282, "Entrada  ·  Medição  ·  Gerador e QTA  ·  Áreas comuns  ·  Torres A, B e C",
      F, 8.6, SKY_TX)

    by, bh = H-452, 90
    lt(c, ML, by+bh+9, "DESTINADO A", FB, 6.6, SKY, 1.2)
    c.saveState()
    c.setFillAlpha(0.86); c.setFillColor(NAVY_MD); c.roundRect(ML, by, CW, bh, 3*mm, fill=1, stroke=0)
    c.restoreState()
    with Clip(c, ML, by, CW, bh, 3*mm):
        bg(c, ML, by, 1.8*mm, bh, SKY)
    t(c, ML+20, by+bh-28, DEST, FB, 15, WHITE)
    t(c, ML+20, by+bh-46, CARGO, F, 8.6, SKY)
    hline(c, ML+20, W-MR-20, by+27, FIO_CAPA, 0.5)
    t(c, ML+20, by+13, f"{OBRA} — {LOCAL}", F, 8, TX_CAPA)

    my = by - 34
    for i, (lbl, val) in enumerate([("PROPOSTA", f"{NUM}  {REV}"), ("EMISSÃO", EMISSAO),
                                    ("VÁLIDA ATÉ", VALIDA), ("ELABORADO POR", AUTOR)]):
        xi = ML + i*(CW/4)
        if i:
            hline(c, xi-9, xi-9, my-20, FIO_CAPA, 0.5)
            c.line(xi-9, my-20, xi-9, my+8)
        lt(c, xi, my, lbl, FB, 6, SKY, 1.0)
        t(c, xi, my-16, val, FB, fit(val, FB, 8.4, CW/4 - 12), WHITE)   # nome longo encolhe

    bg(c, 0, 0, W, top, WHITE)
    bg(c, 0, top-2.6, W, 2.6, SKY)
    y = top - 36
    t(c, ML, y, "Sobre esta Proposta", FT, 11.5, NAVY_DK)
    bg(c, ML, y-7.2, 42, 1.6, SKY)
    txt = (f"A <b>{EMPRESA}</b> apresenta esta proposta técnica à <b>{CLIENTE}</b> "
           "para o <b>comissionamento das instalações elétricas</b> do empreendimento "
           f"<b>{OBRA}</b>: entrada de energia, medição, grupo gerador e QTA, áreas comuns e as "
           f"Torres A, B e C. O comissionamento é conduzido pela {EMP} <b>em etapas, com uma "
           "mobilização por torre</b> e uma para a entrada, a medição, o gerador e as áreas comuns. "
           "São oferecidas <b>duas modalidades de execução dos ensaios</b>: na Opção A, a instaladora "
           f"executa os ensaios e a {EMP} acompanha e valida; na Opção B, a própria {EMP} "
           "executa os ensaios com instrumentos calibrados. O plano foi montado a partir da "
           "<b>leitura do projeto executivo de elétrica</b>.")
    h = para(c, ML, y-18, CW, txt, ST_COVER)
    assert y - 18 - h > 16*mm + 4*mm, "capa: texto invade o rodapé"
    footer(c, 1)
    c.showPage()


# ================================================================ PÁGINA 2 — NÚMEROS
TORRES = [("TORRE A", "16 + 3", "apartamentos + lojas", "Níveis +1 a +6"),
          ("TORRE B", "6", "apartamentos", "Níveis –2 a +3"),
          ("TORRE C", "4", "apartamentos", "Níveis –1 ao térreo")]

NUMEROS = [
    ("31", "Medidores", "26 apartamentos, 3 lojas e 2 unidades de condomínio."),
    ("380/220 V", "Entrada em baixa tensão", "Concessionária local; QGP de 400 A com DPS classe I."),
    ("2", "Centros de medição", "QMC1 com 16 medidores e QMC2 com 15 medidores."),
    ("115 kVA", "Grupo gerador diesel", "92 kW, com QTA que transfere os quadros gerais do condomínio."),
    ("58", "Quadros elétricos", "Cerca de 58 quadros e 620 circuitos ativos."),
    ("24", "Recarga veicular", "Tomadas de recarga com controlador de demanda."),
    ("4 + 1", "Transporte vertical", "4 elevadores e 1 plataforma."),
    ("3", "Sistemas de bombas", "Incêndio, elevatória de esgoto e piscina."),
    ("150", "Iluminação de emergência", "Pontos de iluminação distribuídos em 16 circuitos."),
    ("6", "Aterramento", "Malha de aterramento com 6 hastes e BEP."),
]


def page2(c):
    inner(c, 2)
    y = sec(c, Y0, "O EMPREENDIMENTO EM NÚMEROS", "O que será comissionado", num=1)
    y -= GAP
    h = para(c, ML, y, CW,
             "O comissionamento abrange as <b>três torres</b> residenciais, as lojas, as unidades "
             "do condomínio e toda a infraestrutura elétrica comum, da entrada de energia aos "
             "quadros das unidades.", ST_BODY)
    y -= h + 4.5*mm

    gp = 5*mm
    tw = (CW - 2*gp)/3
    th = 31*mm
    for i, (lbl, big, unid, niv) in enumerate(TORRES):
        x = ML + i*(tw+gp)
        rcard(c, x, y-th, tw, th, NAVY_DK, None)
        with Clip(c, x, y-th, tw, th):
            bg(c, x, y-0.9*mm, tw, 0.9*mm, SKY)
            c.setStrokeColor(NAVY_MD); c.setLineWidth(0.8)
            for r in (17*mm, 11*mm):
                diamond(c, x+tw-7*mm, y-th/2-2*mm, r)
        lt(c, x+6*mm, y-7.6*mm, lbl, FB, 7, SKY, 1.0)
        t(c, x+6*mm, y-17.4*mm, big, FB, 20, WHITE)
        t(c, x+6*mm, y-22.4*mm, unid, F, 7.2, SKY_TX)
        t(c, x+6*mm, y-27.2*mm, niv, FB, 7.2, WHITE)
    y -= th + GAP

    cw2 = (CW - gp)/2
    chh = 19*mm
    nb = 27*mm
    for i, (val, tit, desc) in enumerate(NUMEROS):
        col, row = i % 2, i // 2
        x = ML + col*(cw2+gp)
        yt = y - row*(chh + 3.6*mm)
        rcard(c, x, yt-chh, cw2, chh)
        with Clip(c, x, yt-chh, cw2, chh):
            bg(c, x, yt-chh, nb, chh, SKY_BG)
            bg(c, x+nb-0.5*mm, yt-chh, 0.5*mm, chh, SKY)
        sz = 12 if stringWidth(val, FB, 13.5) > nb - 5*mm else 13.5
        ct(c, x+nb/2, yt-chh/2-sz*0.35, val, FB, sz, NAVY_DK)
        tx = x + nb + 4.5*mm
        t(c, tx, yt-5.8*mm, tit, FB, 8.5, NAVY_DK)
        dh = para(c, tx, yt-7.8*mm, cw2-nb-8*mm, desc, ST_SMALL)
        assert 7.8*mm + dh < chh - 1*mm, f"card {tit}: texto não cabe"
    rows = (len(NUMEROS)+1)//2
    y -= rows*chh + (rows-1)*3.6*mm + GAP

    y = pbox(c, y, "Base do plano",
             "Projeto executivo de elétrica (projetista contratado pela obra), 38 pranchas, revisões "
             "vigentes até 30/10/2026. Os quantitativos acima são os indicados no projeto e serão "
             "confirmados em campo na verificação pré-funcional de cada etapa.", fill=SKY_BG)
    return close(c, 2, y)


# ================================================================ PÁGINA 3 — PLANO
FASES = [
    ("Planejamento",
     "Reunião de kick-off, leitura do projeto executivo e dos manuais dos fabricantes e elaboração do "
     "plano de comissionamento, com as <b>fichas de verificação por quadro e por sistema</b>, os "
     "<b>critérios de aceitação</b> e o <b>checklist de prontidão</b> de cada etapa."),
    ("Verificação pré-funcional",
     "Inspeção visual e documental de cada quadro e sistema: identificação, conformidade do montado "
     "com o diagrama unifilar, seções dos condutores e proteções, DPS e dispositivos DR (IDR), "
     "equipotencialização e BEP."),
    ("Ensaios",
     "Ensaios conforme a <b>NBR 5410, seção 7</b>: continuidade dos condutores de proteção, resistência "
     "de isolamento, seccionamento automático da alimentação e dispositivos DR, polaridade e "
     "sequência de fases; medição da resistência de aterramento."),
    ("Testes funcionais e integrados",
     "Simulação de falta de rede com partida do gerador, transferência e retorno pelo QTA, "
     "intertravamento e verificação da carga transferida frente à capacidade do gerador; iluminação "
     "de emergência e autonomia; bombas; elevadores e plataforma; recarga veicular e controlador de "
     "demanda; relé horário e fotocélula."),
    ("Pendências e reteste",
     "Lista de pendências emitida ao fim de cada etapa e reverificação dos itens corrigidos."),
    ("Relatório final",
     "Dossiê elétrico com os registros de verificação e de ensaio por quadro e por sistema."),
]


def page3(c):
    inner(c, 3)
    y = sec(c, Y0, "ESCOPO E PLANO DE COMISSIONAMENTO",
            "Seis fases, da leitura do projeto ao dossiê elétrico", num=2)
    y -= GAP + 1*mm
    tx, tw = ML + 14*mm, CW - 14*mm
    centers = []
    for i, (tit, desc) in enumerate(FASES, 1):
        centers.append(y - 4.5*mm)
        t(c, tx, y-5.6*mm, tit, FB, 10, NAVY_DK)
        h = para(c, tx, y-8.6*mm, tw, desc, ST_DESC)
        y -= 8.6*mm + h + 8.4*mm
    hline(c, ML+4.5*mm, ML+4.5*mm, centers[0], SKY, 0.8)
    c.line(ML+4.5*mm, centers[0], ML+4.5*mm, centers[-1])
    for i, cy in enumerate(centers, 1):
        c.setFillColor(OFF); c.circle(ML+4.5*mm, cy, 5.4*mm, fill=1, stroke=0)
        circ(c, ML+4.5*mm, cy, i)
    y -= 2*mm

    y = sec(c, y, "ABRANGÊNCIA")
    y -= GAP
    abr = [("Entrada e medição", "Entrada em baixa tensão, QGP e centros de medição QMC1 e QMC2."),
           ("Gerador e QTA", "Grupo gerador diesel, QTA e quadros gerais transferidos."),
           ("Áreas comuns", "Quadros do condomínio, bombas, elevadores, recarga e emergência."),
           ("Torres A, B e C", "Alimentadores, prumadas e QDs dos apartamentos e das lojas.")]
    gp = 4*mm
    aw = (CW - 3*gp)/4
    hmax = max(ph(c, aw-8*mm, d, ST_SMALL) for _, d in abr)
    ah = 5*mm + 4.8*mm + hmax + 3.6*mm
    for i, (tit, d) in enumerate(abr):
        x = ML + i*(aw+gp)
        rcard(c, x, y-ah, aw, ah)
        with Clip(c, x, y-ah, aw, ah):
            bg(c, x, y-0.9*mm, aw, 0.9*mm, SKY)
        t(c, x+4*mm, y-6.4*mm, tit, FB, 8.1, NAVY_DK)
        para(c, x+4*mm, y-9.4*mm, aw-8*mm, d, ST_SMALL)
    y -= ah + 4*mm
    h = para(c, ML, y, CW, "<b>Disciplina:</b> somente instalações elétricas. As demais disciplinas "
             "não fazem parte desta proposta.", ST_SMALL)
    y -= h
    return close(c, 3, y)


# ================================================================ PÁGINA 4 — MATRIZ
MATRIZ = [
    ("QGP e centros de medição (QMC1 e QMC2)",
     "Inspeção e conformidade com o unifilar; DPS classe I; resistência de isolamento; continuidade "
     "do PE; sequência de fases.",
     "Isolamento ≥ 1 MΩ a 500 Vcc; PE contínuo em todos os pontos; sequência de fases conforme o projeto.",
     "NBR 5410, seção 7 e Tabela 60"),
    ("Malha de aterramento e BEP",
     "Medição da resistência de aterramento; continuidade das ligações ao BEP e das equipotencializações.",
     "Resistência de aterramento conforme o projeto; ligações contínuas.",
     "NBR 5419-3 · NBR 5410"),
    ("Alimentadores e prumadas",
     "Resistência de isolamento; continuidade do PE; medição da queda de tensão nos alimentadores longos.",
     "Isolamento ≥ 1 MΩ a 500 Vcc; queda de tensão dentro do limite da norma.",
     "NBR 5410, Tabela 60"),
    ("Quadros do condomínio",
     "Inspeção e conformidade com o unifilar; DPS; dispositivos DR; isolamento; polaridade.",
     "DR de 30 mA disparando com corrente de até 30 mA e no tempo da norma; isolamento ≥ 1 MΩ.",
     "NBR 5410, seção 7"),
    ("QDs dos apartamentos e das lojas",
     "Identificação dos circuitos; dispositivos DR; continuidade do PE; polaridade das tomadas.",
     "DR de 30 mA disparando com até 30 mA no tempo da norma; PE contínuo; polaridade correta.",
     "NBR 5410, seção 7"),
    ("Gerador e QTA",
     "Falta de rede, partida do gerador, transferência e retorno; intertravamento; carga transferida "
     "× capacidade do gerador.",
     "Transferência e retorno conforme o projeto e o fabricante; carga transferida dentro da "
     "capacidade do gerador.",
     "Projeto · fabricante"),
    ("Iluminação de emergência",
     "Funcionamento dos 150 pontos nos 16 circuitos; ensaio de autonomia.",
     "Autonomia conforme a NBR 10898.",
     "NBR 10898:2023"),
    ("Recarga veicular",
     "Proteções, DR e aterramento dos pontos de recarga; atuação do controlador de demanda.",
     "Recarga conforme a NBR 17019 e o projeto.",
     "NBR 17019:2022"),
    ("Motores (bombas, elevadores, exaustores e portões)",
     "Sequência de fases e sentido de rotação; proteções; partida; corrente de operação.",
     "Operação conforme o projeto e o fabricante; proteções compatíveis com a corrente medida.",
     "NBR 5410 · fabricante"),
]


def page4(c):
    inner(c, 4)
    y = sec(c, Y0, "MATRIZ DE TESTES E CRITÉRIOS DE ACEITAÇÃO",
            "O que é verificado em cada sistema e o que define a aprovação", num=3)
    y -= GAP
    wd = [CW*0.19, CW*0.32, CW*0.30, CW*0.19]
    data = [[P("Sistema", ST_HEAD), P("Verificação / ensaio", ST_HEAD),
             P("Critério de aceitação", ST_HEAD), P("Referência", ST_HEAD)]]
    for s, v, cr, ref in MATRIZ:
        data.append([P(s, ST_CELLB), P(v, ST_CELL), P(cr, ST_CELL), P(ref, ST_CELL)])
    y = table(c, y, data, wd, pad=6.6)
    y -= GAP
    y = pbox(c, y, "Mesmos critérios nas duas modalidades",
             "Na <b>Opção A</b>, os ensaios são executados pela instaladora, com os instrumentos dela, e a "
             f"{EMP} acompanha em campo 100 % dos quadros gerais e do condomínio, os testes integrados "
             "e uma amostra de 30 % dos quadros das unidades, validando 100 % dos registros. Na "
             f"<b>Opção B</b>, a {EMP} executa os ensaios em 100 % dos quadros e circuitos, com "
             "instrumentos próprios calibrados, e acrescenta a termografia dos quadros gerais e do "
             "condomínio. Os critérios de aceitação são os mesmos.", fill=SKY_BG)
    return close(c, 4, y)


# ================================================================ PÁGINA 5 — ETAPAS E PRAZOS
def _exec_txt():
    partes = []
    for i, (_l, _t, _b, da, db) in enumerate(ETAPAS, 1):
        d = f"{da}" if da == db else f"{da} (Opção A) ou {db} (Opção B)"
        partes.append(f"{d} na Etapa {i}")
    return ("Em dias úteis consecutivos dentro de cada etapa: " + ", ".join(partes[:-1]) +
            " e " + partes[-1] + ".")


PRAZOS = [
    ("Plano de comissionamento",
     "Em até 10 dias úteis após o kick-off e o recebimento das revisões vigentes do projeto."),
    ("Agendamento de cada etapa",
     "Com 10 dias corridos de antecedência, mediante o checklist de prontidão da etapa."),
    ("Execução de cada etapa", _exec_txt()),
    ("Relatório parcial de cada etapa",
     "Em até 7 dias úteis nas Etapas 1 e 2 e em até 5 dias úteis nas Etapas 3 e 4, após a conclusão "
     "da etapa. Na Opção A, o prazo conta do recebimento dos registros de ensaio da instaladora."),
    ("Relatório final", "Em até 10 dias úteis após a última etapa."),
]


def page5(c):
    inner(c, 5)
    y = sec(c, Y0, "ETAPAS EM CAMPO E PRAZOS",
            "Uma mobilização por torre e uma para a infraestrutura comum", num=4)
    y -= GAP
    gp = 5*mm
    ew = (CW - 3*gp)/4
    iw = ew - 8*mm
    hmax = max(ph(c, iw, e[1], ST_CTITW) for e in ETAPAS)
    smax = max(ph(c, iw, e[2], ST_SMALL) for e in ETAPAS)
    eh_top = 9.6*mm + hmax + 3.6*mm
    eh_body = 3.6*mm + smax + 3*mm + 12.6*mm
    eh = eh_top + eh_body
    for i, (lbl, tit, base, da, db) in enumerate(ETAPAS):
        x = ML + i*(ew+gp)
        rcard(c, x, y-eh, ew, eh)
        with Clip(c, x, y-eh, ew, eh):
            bg(c, x, y-eh_top, ew, eh_top, NAVY_DK)
            bg(c, x, y-0.9*mm, ew, 0.9*mm, SKY)
        lt(c, x+4*mm, y-6.7*mm, lbl, FB, 6.8, SKY, 0.9)
        para(c, x+4*mm, y-9.6*mm, iw, tit, ST_CTITW)
        yy = y - eh_top - 3.6*mm
        para(c, x+4*mm, yy, iw, base, ST_SMALL)
        yy -= smax + 3*mm
        hline(c, x+4*mm, x+ew-4*mm, yy, G200, 0.5)
        for k, (op, d) in enumerate((("Opção A", da), ("Opção B", db))):
            yb = yy - 5.2*mm - k*5.2*mm
            t(c, x+4*mm, yb, op, F, 7.4, G600)
            rt(c, x+ew-4*mm, yb, f"{d} dia{'s' if d > 1 else ''}", FB, 8.2, NAVY_DK)
        if i < len(ETAPAS)-1:   # seta de sequência
            ax, ay = x + ew + 1.2*mm, y - eh_top/2
            c.setFillColor(SKY)
            p = c.beginPath(); p.moveTo(ax, ay+2*mm); p.lineTo(ax+2.6*mm, ay)
            p.lineTo(ax, ay-2*mm); p.close(); c.drawPath(p, fill=1, stroke=0)
    y -= eh + 4.5*mm

    sh = 12.5*mm
    rcard(c, ML, y-sh, CW, sh, NAVY_DK, None)
    with Clip(c, ML, y-sh, CW, sh):
        bg(c, ML, y-sh, 2*mm, sh, SKY)
    lt(c, ML+7*mm, y-7.6*mm, "TOTAL DE DIAS EM CAMPO", FB, 7.6, SKY, 1.0)
    rt(c, W-MR-7*mm, y-7.9*mm, f"Opção B:  {DIAS_B} dias", FB, 10.5, WHITE)
    rt(c, W-MR-52*mm, y-7.9*mm, f"Opção A:  {DIAS_A} dias", FB, 10.5, WHITE)
    y -= sh + 4.5*mm

    y = pbox(c, y, "Como os dias foram dimensionados",
             "Em cada etapa, a verificação pré-funcional alcança todos os quadros e os ensaios são "
             f"feitos quadro a quadro. Na Opção A, a {EMP} acompanha os ensaios executados pela "
             f"instaladora; na Opção B, engenheiro e técnico da {EMP} executam os ensaios. O tempo "
             "em campo acompanha o volume de quadros e circuitos de cada etapa e é o mesmo nas duas "
             "opções: muda quem executa os ensaios e a equipe mobilizada.")
    y -= GAP + 1.5*mm

    y = sec(c, y, "PRAZOS")
    y -= GAP
    data = [[P("Marco", ST_HEAD), P("Prazo", ST_HEAD)]]
    for m, pz in PRAZOS:
        data.append([P(m, ST_CELLB), P(pz, ST_CELL)])
    y = table(c, y, data, [CW*0.32, CW*0.68], pad=5.2)
    y -= GAP
    y = pbox_row(c, y, [
        ("Etapas 3 e 4 na mesma ida",
         "Se as Torres B e C ficarem prontas ao mesmo tempo, as Etapas 3 e 4 podem ser feitas "
         "numa única mobilização, com redução do valor da proposta (ver Investimento).", SKY_BG),
        ("Prontidão de cada etapa",
         "Cada etapa é liberada em campo mediante o checklist de prontidão definido no plano. "
         "Etapa não liberada no dia por falta de prontidão gera nova mobilização, orçada à parte.",
         WHITE)])
    return close(c, 5, y)


# ================================================================ PÁGINA 6 — INVESTIMENTO
OPCOES = [
    ("OPÇÃO A", "Acompanhamento e validação",
     f"A instaladora executa os ensaios com os instrumentos dela; a {EMP} planeja, acompanha em "
     "campo, valida os registros e emite o relatório.",
     ["Acompanhamento de 100 % dos quadros gerais e do condomínio",
      "Acompanhamento dos testes integrados",
      "Amostra de 30 % dos quadros das unidades acompanhada em campo",
      "Validação de 100 % dos registros e emissão do relatório"],
     f"{DIAS_A} dias em campo", "Equipe: engenheiro"),
    ("OPÇÃO B", f"Ensaios executados pela {EMP}",
     f"Engenheiro e técnico da {EMP} executam os ensaios com instrumentos próprios calibrados: "
     "testador de instalações (DR e impedância de laço), megômetro, terrômetro, termovisor, "
     "sequencímetro, multímetro e alicate True RMS e analisador de energia.",
     ["100 % dos quadros e circuitos ensaiados",
      "Termografia dos quadros gerais e do condomínio",
      "Medição da resistência de aterramento",
      "Laudos de ensaio no relatório final"],
     f"{DIAS_B} dias em campo", "Equipe: engenheiro e técnico"),
]


def page6(c):
    inner(c, 6)
    y = sec(c, Y0, "DUAS MODALIDADES E INVESTIMENTO",
            "Escolha da forma de execução dos ensaios", num=5)
    y -= GAP
    gp = 6*mm
    ow = (CW - gp)/2
    iw = ow - 10*mm
    hh = 15.5*mm

    def body_h(o):
        h = ph(c, iw, o[2], ST_SMALL) + 3*mm
        for b in o[3]:
            h += ph(c, iw-4*mm, b, ST_SMALL) + 1.7*mm
        return h
    bh = hh + 4.2*mm + max(body_h(o) for o in OPCOES) + 9.4*mm
    for i, (lbl, tit, desc, bul, dias, equipe) in enumerate(OPCOES):
        x = ML + i*(ow+gp)
        rcard(c, x, y-bh, ow, bh)
        with Clip(c, x, y-bh, ow, bh):
            bg(c, x, y-hh, ow, hh, NAVY_DK)
            bg(c, x, y-0.9*mm, ow, 0.9*mm, SKY)
        lt(c, x+5*mm, y-6.3*mm, lbl, FB, 6.9, SKY, 1.0)
        t(c, x+5*mm, y-11.9*mm, tit, FB, fit(tit, FB, 10.2, ow-10*mm), WHITE)
        yy = y - hh - 4.2*mm
        yy -= para(c, x+5*mm, yy, iw, desc, ST_SMALL) + 3*mm
        for b in bul:
            c.setFillColor(SKY); c.circle(x+5.9*mm, yy-1.75*mm, 0.85*mm, fill=1, stroke=0)
            yy -= para(c, x+9*mm, yy, iw-4*mm, b, ST_SMALL) + 1.7*mm
        hline(c, x+5*mm, x+ow-5*mm, y-bh+8.4*mm, G200, 0.5)
        t(c, x+5*mm, y-bh+3.4*mm, dias, FB, 7.6, NAVY_DK)
        rt(c, x+ow-5*mm, y-bh+3.4*mm, equipe, F, 7.2, G600)
    y -= bh + GAP

    data = [[P("Composição do investimento", ST_HEAD), P("Opção A", ST_HEADR),
             P("Opção B", ST_HEADR)]]
    for d, a, b in ITENS:
        data.append([P(d, ST_CELL), P(fmt(a), ST_CELLR), P(fmt(b), ST_CELLR)])
    data.append([P("TOTAL", ST_TOTL), P(fmt(TOTAL_A), ST_TOTR), P(fmt(TOTAL_B), ST_TOTR)])
    y = table(c, y, data, [CW*0.62, CW*0.19, CW*0.19], total_row=True, pad=3.9)
    y -= GAP

    th = 28*mm
    for i, (lbl, sub, v, sn, sd) in enumerate((
            ("VALOR TOTAL  ·  OPÇÃO A", "Acompanhamento e validação", TOTAL_A, SINAL_A, SALDO_A),
            ("VALOR TOTAL  ·  OPÇÃO B", f"Ensaios executados pela {EMP}", TOTAL_B, SINAL_B, SALDO_B))):
        x = ML + i*(ow+gp)
        rcard(c, x, y-th, ow, th, NAVY_DK, None)
        with Clip(c, x, y-th, ow, th):
            bg(c, x, y-th, 2*mm, th, SKY)
        lt(c, x+7*mm, y-6.8*mm, lbl, FB, 7.2, SKY, 0.9)
        t(c, x+7*mm, y-10.8*mm, sub, F, 6.7, SKY_TX)
        rt(c, x+ow-6*mm, y-17.6*mm, fmt(v), FB, 18, WHITE)
        hline(c, x+7*mm, x+ow-6*mm, y-21*mm, NAVY_MD, 0.5)
        s1, s2 = f"Sinal (20 %): {fmt(sn)}", f"Saldo (80 %): {fmt(sd)}"
        assert (stringWidth(s1, F, 6.8) + stringWidth(s2, F, 6.8)
                < ow - 13*mm - 4*mm), "sinal e saldo não cabem na mesma linha"
        t(c, x+7*mm, y-25*mm, s1, F, 6.8, SKY_TX)
        rt(c, x+ow-6*mm, y-25*mm, s2, F, 6.8, SKY_TX)
    y -= th + GAP

    y = pbox(c, y, "Etapas 3 e 4 numa única ida",
             "Se as Torres B e C ficarem prontas juntas e as Etapas 3 e 4 forem feitas na mesma "
             f"mobilização, os valores totais passam a <b>{fmt(VAR_A)}</b> na Opção A e "
             f"<b>{fmt(VAR_B)}</b> na Opção B.", fill=SKY_BG)
    return close(c, 6, y)


# ================================================================ PÁGINA 7 — ENTREGÁVEIS
ENTREG = [
    ("Plano de comissionamento e fichas de verificação",
     "Fases, critérios de aceitação, fichas de verificação por quadro e por sistema e checklist de "
     "prontidão de cada etapa."),
    ("Relatório parcial por etapa, com a lista de pendências",
     "Registros de verificação e de ensaio da etapa e lista de pendências para correção e reteste."),
    ("Relatório final / dossiê elétrico",
     "Consolidação dos registros por quadro e por sistema e situação final das pendências; na "
     "Opção B, com os laudos de ensaio e de termografia."),
    ("ART do comissionamento",
     "Anotação de Responsabilidade Técnica do serviço de comissionamento."),
]

NORMAS = [
    ("NBR 5410:2004", "Instalações elétricas de baixa tensão"),
    ("NBR 5419:2015", "Proteção contra descargas atmosféricas"),
    ("NBR 10898:2023", "Sistema de iluminação de emergência"),
    ("NBR 17019:2022", "Instalações para recarga de veículos elétricos"),
    ("NBR 15572:2013", "Termografia de equipamentos elétricos"),
    ("NR-10", "Segurança em instalações e serviços em eletricidade"),
]


def page7(c):
    inner(c, 7)
    y = sec(c, Y0, "ENTREGÁVEIS", "O que você receberá", num=6)
    y -= GAP
    nbw = 16*mm
    tx = ML + nbw + 5*mm
    tw = CW - nbw - 5*mm - 6*mm
    for i, (tit, desc) in enumerate(ENTREG, 1):
        if i > 1:
            y -= 3.2*mm
        bh = 4.5*mm + 4.2*mm + ph(c, tw, desc, ST_DESC) + 3.8*mm
        rcard(c, ML, y-bh, CW, bh)
        with Clip(c, ML, y-bh, CW, bh):
            bg(c, ML, y-bh, nbw, bh, SKY_BG)
            bg(c, ML+nbw-0.5*mm, y-bh, 0.5*mm, bh, SKY)
        ct(c, ML+nbw/2, y-bh/2-4.4, f"{i:02d}", FB, 13, NAVY)
        t(c, tx, y-6.7*mm, tit, FB, 8.6, NAVY_DK)
        para(c, tx, y-8.7*mm, tw, desc, ST_DESC)
        y -= bh
    y -= 2*GAP

    y = sec(c, y, "BASE NORMATIVA APLICADA")
    y -= GAP
    gp = 6*mm
    nw = (CW - gp)/2
    nh = 11.4*mm
    for i, (n, d) in enumerate(NORMAS):
        col, row = i % 2, i // 2
        x = ML + col*(nw+gp)
        yt = y - row*(nh + 3.2*mm)
        rcard(c, x, yt-nh, nw, nh)
        with Clip(c, x, yt-nh, nw, nh):
            bg(c, x, yt-nh, 1.2*mm, nh, SKY)
        t(c, x+5*mm, yt-4.8*mm, n, FB, 8.1, NAVY_DK)
        t(c, x+5*mm, yt-8.8*mm, d, F, 7, G600)
    rows = (len(NORMAS)+1)//2
    y -= rows*nh + (rows-1)*3.2*mm + 2*GAP

    y = sec(c, y, "RESPONSABILIDADES DA OBRA")
    y -= GAP
    resp = [("Documentação", "Revisões vigentes do projeto executivo, com os diagramas unifilares e os "
                             "quadros de cargas de todos os quadros, e manuais dos fabricantes, para o "
                             "plano e as fichas."),
            ("Prontidão", "Cada etapa liberada conforme o checklist de prontidão, agendada com 10 dias "
                          "corridos de antecedência."),
            ("Ensaios na Opção A", "Execução dos ensaios pela instaladora, com os instrumentos dela, "
                                   f"acompanhada e validada pela {EMP}.")]
    gp3 = 4*mm
    rw = (CW - 2*gp3)/3
    hmax = max(ph(c, rw-8*mm, d, ST_SMALL) for _, d in resp)
    rh = 5*mm + 4.8*mm + hmax + 3.6*mm
    for i, (tit, d) in enumerate(resp):
        x = ML + i*(rw+gp3)
        rcard(c, x, y-rh, rw, rh)
        with Clip(c, x, y-rh, rw, rh):
            bg(c, x, y-0.9*mm, rw, 0.9*mm, SKY)
        t(c, x+4*mm, y-6.4*mm, tit, FB, 8.1, NAVY_DK)
        para(c, x+4*mm, y-9.4*mm, rw-8*mm, d, ST_SMALL)
    y -= rh
    return close(c, 7, y)


# ================================================================ PÁGINA 8 — CONDIÇÕES E ACEITE
COND = [
    ("Forma de Pagamento",
     f"Sinal de 20 % do valor da opção escolhida no aceite (Opção A: {fmt(SINAL_A)}; Opção B: "
     f"{fmt(SINAL_B)}). Saldo de 80 % faturado por etapa, proporcional ao valor de cada etapa de "
     "campo e do relatório final, em 15 DDL após cada entrega."),
    ("Execução dos Testes",
     "Opção A: ensaios executados pela instaladora, com os instrumentos dela, acompanhados e "
     f"validados pela {EMP}. Opção B: ensaios executados pela {EMP}, com engenheiro, técnico e "
     "instrumentos próprios calibrados."),
    ("Inclusos no Valor",
     "Deslocamentos, passagens, estadia, ART, plano de comissionamento e relatórios."),
    ("Não Inclusos",
     "Correções das instalações, fornecimento de materiais, energização pela concessionária, "
     "combustível do gerador e banco de carga para ensaio e comissionamento de outras disciplinas."),
    ("Prontidão e Mobilização Adicional",
     "Etapa não liberada no dia agendado por falta de prontidão gera nova mobilização, orçada à "
     "parte; reteste fora da etapa também é orçado à parte."),
    ("Validade da Proposta",
     f"Válida até {VALIDA} — 15 dias corridos a partir da emissão ({EMISSAO})."),
]


def page8(c):
    inner(c, 8)
    y = sec(c, Y0, "CONDIÇÕES COMERCIAIS", "O que rege a contratação", num=7)
    y -= GAP
    for k in range(0, len(COND), 2):
        if k:
            y -= 3.6*mm
        y = pbox_row(c, y, [(tit, tx, WHITE) for tit, tx in COND[k:k+2]], gp=5*mm)
    y -= 2*GAP

    y = sec(c, y, "ACEITE E ASSINATURA")
    y -= GAP
    y -= para(c, ML, y, CW, "Ao assinar abaixo, o contratante confirma o recebimento e a concordância "
              "com todos os termos desta proposta técnica comercial e assinala a opção escolhida.",
              ST_DESC) + 4*mm

    gp = 6*mm
    ow = (CW - gp)/2
    oh = 20*mm
    for i, (lbl, tit, v, d) in enumerate((("OPÇÃO A", "Acompanhamento e validação", TOTAL_A, DIAS_A),
                                          ("OPÇÃO B", f"Ensaios executados pela {EMP}", TOTAL_B, DIAS_B))):
        x = ML + i*(ow+gp)
        rcard(c, x, y-oh, ow, oh)
        with Clip(c, x, y-oh, ow, oh):
            bg(c, x, y-0.9*mm, ow, 0.9*mm, SKY)
        c.setStrokeColor(NAVY); c.setLineWidth(1); c.setFillColor(WHITE)
        c.roundRect(x+5*mm, y-oh/2-3.2*mm, 6.4*mm, 6.4*mm, 0.9*mm, fill=1, stroke=1)
        tx = x + 15.5*mm
        sz = fit(tit, FB, 8.8, x + ow - 4*mm - tx - 0.1)
        assert stringWidth(tit, FB, sz) < x + ow - 4*mm - tx
        lt(c, tx, y-6.2*mm, lbl, FB, 6.6, SKY, 1.0)
        t(c, tx, y-10.9*mm, tit, FB, sz, NAVY_DK)
        t(c, tx, y-15.6*mm, f"{fmt(v)}  ·  {d} dias em campo", F, 7.5, G600)
    y -= oh + 6*mm

    gp3 = 8*mm
    hh, cb = 7.4*mm, 38*mm
    # contratada: o responsável técnico da marca (marca.yaml, responsavel)
    partes = [("CONTRATANTE", DEST, CARGO),
              ("CONTRATADA", RESP.get("nome") or "", RESP.get("cargo") or "")]
    cw3 = (CW - (len(partes)-1)*gp3)/len(partes)
    for i, (papel, nome, cargo) in enumerate(partes):
        xi = ML + i*(cw3+gp3)
        rcard(c, xi, y-cb, cw3, cb)
        with Clip(c, xi, y-cb, cw3, cb):
            bg(c, xi, y-hh, cw3, hh, NAVY_DK)
        lct(c, xi+cw3/2, y-4.9*mm, papel, FB, 6.6, SKY, 1.0)
        ly = y - 23.5*mm
        hline(c, xi+6*mm, xi+cw3-6*mm, ly, G400, 0.6)
        ct(c, xi+cw3/2, ly-3.6*mm, "Assinatura", F, 6.5, G400)
        ct(c, xi+cw3/2, ly-8.6*mm, nome, FB, 7.6, NAVY_DK)
        ct(c, xi+cw3/2, ly-12.2*mm, cargo, F, 6.6, G600)
    y -= cb + 6.5*mm
    ct(c, W/2, y, f"{CIDADE}, {EMISSAO}" if CIDADE else EMISSAO, F, 7.5, G400)
    y -= 2*mm
    return close(c, 8, y)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, f"{NUM} - {OBRA} - {REV}.pdf")
    assert not LOGO or os.path.exists(LOGO), f"logo ausente: {LOGO} (confira com: python scripts/marca.py conferir)"
    assert REV == REV_ANT or not os.path.basename(out).endswith(f"{REV_ANT}.pdf"), \
        f"a {REV_ANT} não é regravada por este gerador"
    c = canvas.Canvas(out, pagesize=A4)
    c.setTitle(f"Proposta Técnica — {EMP} / {CLIENTE} / {OBRA} — Comissionamento das Instalações Elétricas")
    c.setAuthor(EMPRESA)
    pages = [page1, page2, page3, page4, page5, page6, page7, page8]
    assert len(pages) == NP
    sobra = {}
    for n, f in enumerate(pages, 1):
        y = f(c)
        if y is not None:
            sobra[n] = round((y - SAFE_Y)/mm, 1)
    c.save()
    print("OK:", out)
    print(f"  Opção A {fmt(TOTAL_A)} (variante {fmt(VAR_A)}; sinal {fmt(SINAL_A)}; {DIAS_A} dias) | "
          f"Opção B {fmt(TOTAL_B)} (variante {fmt(VAR_B)}; sinal {fmt(SINAL_B)}; {DIAS_B} dias) | {NP} páginas")
    print(f"  Opção A × R00: {fmt(TOTAL_A_R00)} → {fmt(TOTAL_A)} (+{fmt(TOTAL_A - TOTAL_A_R00)}, "
          f"+{100*(TOTAL_A/TOTAL_A_R00 - 1):.1f} %)")
    print("  sobra até o limite inferior (mm) por página:", sobra)


if __name__ == "__main__":
    main()
