"""Painel de orçamento do motor: a aba «Dashboard · Orçamento» de cada planilha precificada (fase B da ARQUITETURA-ALVO).
Antes: dash_pm.py → dash_obrap2.py → dash_obrau.py e banner_*.py, uma cópia por obra; aqui o desenho é um só e o conteúdo de
cada planilha (cartões, rosca, nomes curtos da curva ABC, notas) é dado da obra (`motor.painel_de`, ex.: obrap2-painel.yaml).

O painel: banner (arte genérica, título da planilha e da obra) · orçamento de material e custo por unidade · dois cartões de
famílias · material por coluna da consolidada (um cartão por local; 4 por linha) · itens precificados, a preço zero, maior
família, pranchas · composição por família com barra · rosca e barras por família · curva ABC dos 15 maiores com Pareto ·
premissas. Tudo em fórmula sobre a lista consolidada da própria planilha (SUMIF da família, SUMPRODUCT quantidade × preço).

Montagem: o painel é escrito num arquivo temporário (openpyxl) e importado pelo Excel (scripts/revisao-apply-ops.ps1,
import_sheet, que religa as fórmulas à própria planilha). Conferência: depois de recalcular, o total do painel = TOTAL GERAL da
consolidada, e cada local e cada família = o que o motor calculou.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import time

import yaml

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


AQUI = os.path.dirname(os.path.abspath(__file__))
SQ = os.path.dirname(os.path.dirname(AQUI))
NOME = 'Dashboard · Orçamento'
LOGO = _marca_mod().logo('sobre_escuro')
FONTES = os.path.expanduser('~/.local/share/fonts')


def carregar(ctx):
    f = (ctx.m or {}).get('painel_de')
    return yaml.safe_load(open(f, encoding='utf-8')) if f else None


def textos_obra(ctx, P):
    v = {k: v for k, v in ctx.cfg.items() if isinstance(v, str)}
    v['fora'] = P.get('fora_txt', '')
    return v


# ---------------------------------------------------------------- banner
def banner(ctx, P, A, npr, emissao, saida_png):
    from PIL import Image, ImageDraw, ImageFont
    W, H = 2688, 760
    def vf(nome, size, var):
        f = ImageFont.truetype(os.path.join(FONTES, nome), size)
        try:
            f.set_variation_by_name(var)
        except Exception:
            pass
        return f
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
    for x in range(W):
        t = x / W; d.line([(x, 0), (x, H)], fill=(int(14 + 48 * t), int(22 + 59 * t), int(40 + 82 * t), 255))
    g = Image.new('RGBA', (W, H)); gd = ImageDraw.Draw(g)
    for x in range(0, W, 48):
        gd.line([(x, 0), (x, H)], fill=(142, 196, 232, 14 if x % 240 else 26))
    for y in range(0, H, 48):
        gd.line([(0, y), (W, y)], fill=(142, 196, 232, 14 if y % 240 else 26))
    im = Image.alpha_composite(im, g)
    t = Image.new('RGBA', (W, H)); td = ImageDraw.Draw(t)
    n_t = int((P.get('banner') or {}).get('torres_desenhadas') or 6); base, x0 = H - 60, 1480
    passo = min(142, int((W - x0 - 40) / max(n_t, 1)))
    for i in range(n_t):
        w, hh = int(passo * 0.83), 330 + (i % 3) * 40
        x = x0 + i * passo; y = base - hh; a = 70 + i * 12
        td.rectangle([x, y, x + w, base], outline=(142, 196, 232, min(a, 255)), width=3)
        for k in range(1, 15):
            yy = y + k * hh / 15; td.line([(x, yy), (x + w, yy)], fill=(142, 196, 232, min(a, 255) // 3), width=1)
    td.line([(x0 - 60, base), (W, base)], fill=(142, 196, 232, 120), width=3)
    im = Image.alpha_composite(im, t)
    v = Image.new('RGBA', (W, H)); vd = ImageDraw.Draw(v)
    for x in range(W):
        vd.line([(x, 0), (x, H)], fill=(14, 22, 40, int(235 * max(0.0, 1 - x / (W * 0.62)) ** 1.3)))
    im = Image.alpha_composite(im, v); d = ImageDraw.Draw(im)
    d.rectangle([0, H - 12, W, H], fill=(94, 165, 217, 255))
    if os.path.exists(LOGO):
        logo = Image.open(LOGO).convert('RGBA'); lw = 360
        logo = logo.resize((lw, int(logo.size[1] * lw / logo.size[0])), Image.LANCZOS); im.alpha_composite(logo, (114, 64))
        d = ImageDraw.Draw(im)
    pa = P['arquivos'][A]; ob = ctx.cfg['obra']; X = 120
    d.text((X, 232), f"DASHBOARD DE ORÇAMENTO  ·  {pa['titulo'].upper()}", font=vf('Inter-Variable.ttf', 34, 'SemiBold'), fill=(142, 196, 232, 255))
    d.text((X, 282), ob['nome'], font=vf('Sora-Variable.ttf', 96, 'Bold'), fill=(255, 255, 255, 255))
    linha_obra = '  ·  '.join(x for x in (ob.get('cliente'), ob.get('cidade'), f"{P.get('unidades')} {P.get('unidade_nome', 'unidades')}" if P.get('unidades') else None) if x)
    d.text((X, 412), linha_obra, font=vf('Inter-Variable.ttf', 40, 'Regular'), fill=(226, 232, 240, 255))
    d.rectangle([X, 492, X + 96, 498], fill=(94, 165, 217, 255))
    d.text((X, 522), pa.get('banner_sub', ''), font=vf('Inter-Variable.ttf', 30, 'Regular'), fill=(203, 213, 225, 255))
    d.text((X, 572), f'{npr} pranchas de projeto  ·  material para aquisição  ·  emissão {emissao}', font=vf('Inter-Variable.ttf', 28, 'Regular'), fill=(148, 163, 184, 255))
    im.convert('RGB').save(saida_png, optimize=True)


# ---------------------------------------------------------------- painel (arquivo temporário)
def montar(ctx, P, A, planilha, banner_png, saida, npr, emissao, rev):
    from openpyxl import Workbook, load_workbook
    from openpyxl.chart import BarChart, DoughnutChart, LineChart, Reference
    from openpyxl.chart.label import DataLabelList
    from openpyxl.chart.layout import Layout, ManualLayout
    from openpyxl.chart.series import DataPoint, SeriesLabel
    from openpyxl.chart.shapes import GraphicalProperties
    from openpyxl.drawing.image import Image as XLImage
    from openpyxl.drawing.line import LineProperties
    from openpyxl.drawing.spreadsheet_drawing import AnchorMarker, TwoCellAnchor
    from openpyxl.formatting.rule import CellIsRule, DataBarRule
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.worksheet.pagebreak import Break
    from openpyxl.utils import get_column_letter as CL
    pa = P['arquivos'][A]; tv = textos_obra(ctx, P)
    wb_src = load_workbook(planilha, read_only=True, data_only=False)
    CONS_NAME = next(n for n in wb_src.sheetnames if n.lower().startswith('lista de material')); cs = wb_src[CONS_NAME]
    rows = list(cs.iter_rows(values_only=True))
    HDR = next(i for i, r in enumerate(rows, 1) if r and r[0] == 'Descrição')
    TOT = next(i for i, r in enumerate(rows, 1) if r and str(r[0] or '').startswith('TOTAL GERAL'))
    FIRST, LAST = HDR + 1, TOT - 1
    hdr = [str(c or '') for c in rows[HDR - 1]]
    col = lambda nome: CL(hdr.index(nome) + 1)
    COLS_LOC = [c['nome'] for c in ctx.m['colunas']]
    COL = {'desc': col('Descrição'), 'unid': col('Unid.'), 'qtd': col('Qtde. Total'), 'preco': col('Preço Unit. (R$)'),
           'total': col('Preço Total (R$)'), 'fam': col('Família (aux.)'), **{n: col(n) for n in COLS_LOC}}
    from motor import familias as FM
    R_F = FM.carregar(ctx); FAMS_ALL = R_F['arquivos'][A]['ordem']
    fams_presentes = {r[hdr.index('Família (aux.)')] for r in rows[FIRST - 1:TOT - 1] if r[1]}
    assert None not in fams_presentes and fams_presentes <= set(FAMS_ALL), f'família inválida: {fams_presentes - set(FAMS_ALL)}'
    FAMS = [f for f in FAMS_ALL if f in fams_presentes]
    assert len(FAMS) <= 20, f'{A}: {len(FAMS)} famílias; o painel comporta 20 (auxiliares Y2:Z21, rosca a partir de Y27)'
    CONS = "'" + CONS_NAME.replace("'", "''") + "'"
    wb = Workbook(); ws = wb.active; ws.title = NOME; wb.create_sheet(CONS_NAME)
    ws.sheet_properties.tabColor = '3E517A'; ws.sheet_view.showGridLines = False; ws.sheet_view.zoomScale = 90
    NAVY, DEEP, INK, SKY, SKY2, BG, WHITE = '3E517A', '141E34', '1E293B', '5EA5D9', '8EC4E8', 'EEF2F7', 'FFFFFF'
    MUTED, LINE, ALT, PALE = '64748B', 'E2E8F0', 'F8FAFC', 'DCEAF7'
    fill = lambda c: PatternFill('solid', fgColor=c)
    F = lambda size=10, bold=False, color=INK, italic=False: Font(name='Calibri', size=size, bold=bold, color=color, italic=italic)
    thin = Side(style='thin', color=LINE); gap = Side(style='thick', color=BG)
    BRL, BRL0 = '"R$" #,##0.00', '"R$" #,##0'
    COLS = [chr(c) for c in range(ord('B'), ord('Q') + 1)]
    ws.column_dimensions['A'].width = 2.5; ws.column_dimensions['R'].width = 2.5
    for c in COLS:
        ws.column_dimensions[c].width = 11.3
    for r in range(1, 160):
        for c in ['A'] + COLS + ['R']:
            ws[f'{c}{r}'].fill = fill(BG)

    def box(rng, color=WHITE):
        if ':' not in rng:
            rng = f'{rng}:{rng}'
        for row in ws[rng]:
            for c in row:
                c.fill = fill(color)

    def merge(rng, value=None, font=None, align=None, fmt=None, color=None):
        if ':' in rng and rng.split(':')[0] != rng.split(':')[1]:
            ws.merge_cells(rng)
        c = ws[rng.split(':')[0]]
        if value is not None:
            c.value = value
        if font:
            c.font = font
        c.alignment = align or Alignment(vertical='center', horizontal='left', indent=1)
        if fmt:
            c.number_format = fmt
        if color:
            box(rng, color)
        return c

    def section(r, title, hint=None):
        ws.row_dimensions[r].height = 26
        merge(f'B{r}:K{r}', title, F(12, True, NAVY), Alignment(vertical='bottom', indent=0))
        for c in COLS:
            ws[f'{c}{r}'].border = Border(bottom=Side(style='medium', color=SKY))
        if hint:
            merge(f'L{r}:Q{r}', hint, F(9, False, MUTED, italic=True), Alignment(vertical='bottom', horizontal='right'))

    RNG = lambda k: f"{CONS}!${COL[k]}${FIRST}:${COL[k]}${LAST}"
    ITEM = f'({RNG("unid")}<>"")'
    FAM = lambda f: f'SUMIF({RNG("fam")},"{f}",{RNG("total")})'
    SOMA = lambda fs: '+'.join(FAM(f) for f in fs if f in FAMS) or '0'
    TOTAL_CONS = f"{CONS}!${COL['total']}${TOT}"
    UNID = P.get('unidades') or 1

    for r in range(1, 15):
        ws.row_dimensions[r].height = 21
    img = XLImage(banner_png); img.width, img.height = 1388, 392; ws.add_image(img, 'A1')
    for r, h in {15: 10, 16: 5, 17: 20, 18: 24, 19: 24, 20: 18, 21: 7}.items():
        ws.row_dimensions[r].height = h
    cards = [('B', 'E', 'ORÇAMENTO DE MATERIAL', f'={TOTAL_CONS}', 'Lista consolidada · sem mão de obra, BDI e frete', True),
             ('F', 'I', f"CUSTO MÉDIO POR {P.get('unidade_singular', 'APARTAMENTO').upper()}", f'=IFERROR(B18/{UNID},0)',
              f"Orçamento ÷ {UNID} {P.get('unidade_nome', 'unidades')}", False)]
    for (c0, c1), (lab, fams, sub) in zip([('J', 'M'), ('N', 'Q')], pa['cards']):
        cards.append((c0, c1, lab, f'={SOMA(fams)}', sub, False))
    for c0, c1, label, val, sub, hi in cards:
        box(f'{c0}16:{c1}21', DEEP if hi else WHITE); box(f'{c0}16:{c1}16', SKY if hi else NAVY)
        merge(f'{c0}17:{c1}17', label, F(9, True, SKY2 if hi else MUTED), Alignment(vertical='bottom', indent=1))
        merge(f'{c0}18:{c1}19', val, F(24, True, WHITE if hi else NAVY), Alignment(vertical='center', horizontal='left', indent=1), BRL)
        merge(f'{c0}20:{c1}20', sub, F(9, False, 'CBD5E1' if hi else MUTED), Alignment(vertical='top', indent=1, wrap_text=True))
        for r in range(16, 22):
            ws[f'{c0}{r}'].border = Border(left=gap); ws[f'{c1}{r}'].border = Border(right=gap)
    # material por local: um cartão por coluna da consolidada, 4 por linha
    merge('B23:Q23', 'MATERIAL POR LOCAL', F(9, True, NAVY), Alignment(vertical='bottom', indent=0))
    for r, h in {22: 7, 23: 20}.items():
        ws.row_dimensions[r].height = h
    LOCAL_CEL = {}
    faixas = [('B', 'E'), ('F', 'I'), ('J', 'M'), ('N', 'Q')]
    r0 = 24
    for i, c_ in enumerate(ctx.m['colunas']):
        if i and i % 4 == 0:
            r0 += 4
        c0, c1 = faixas[i % 4]
        for r, h in {r0: 17, r0 + 1: 24, r0 + 2: 16, r0 + 3: 4}.items():
            ws.row_dimensions[r].height = h
        box(f'{c0}{r0}:{c1}{r0 + 2}', WHITE)
        rot = (P.get('locais_rotulo') or {}).get(c_['nome'], c_['nome'].upper())
        merge(f'{c0}{r0}:{c1}{r0}', rot, F(8, True, MUTED), Alignment(vertical='bottom', indent=1))
        merge(f'{c0}{r0 + 1}:{c1}{r0 + 1}', f"=SUMPRODUCT({RNG(c_['nome'])},{RNG('preco')})", F(16, True, NAVY),
              Alignment(vertical='center', horizontal='left', indent=1), BRL0)
        LOCAL_CEL[c_['nome']] = f'{c0}{r0 + 1}'
        n_g = len(c_.get('grupo') or [])
        if n_g > 1:
            s = f'="Média por torre (÷ {n_g}): "&TEXT({c0}{r0 + 1}/{n_g},"R$ #.##0")&" · "&TEXT(IFERROR({c0}{r0 + 1}/$B$18,0),"0%")&" do orçamento"'
        else:
            sub = (P.get('locais_sub') or {}).get(c_['nome'], '')
            s = f'="{sub}{" · " if sub else ""}"&TEXT(IFERROR({c0}{r0 + 1}/$B$18,0),"0%")&" do orçamento"'
        merge(f'{c0}{r0 + 2}:{c1}{r0 + 2}', s, F(8, False, MUTED, italic=True), Alignment(vertical='top', indent=1))
        for r in range(r0, r0 + 3):
            ws[f'{c0}{r}'].border = Border(left=Side(style='thick', color=SKY)); ws[f'{c1}{r}'].border = Border(right=gap)
    m0 = r0 + 5   # indicadores
    for r, h in {m0 - 1: 7, m0: 17, m0 + 1: 24, m0 + 2: 16, m0 + 3: 4}.items():
        ws.row_dimensions[r].height = h
    QTD, PRE = RNG('qtd'), RNG('preco')
    AUXF = 2   # auxiliares da «maior família» e da rosca: colunas ocultas Y:Z (as T:W são da curva ABC; antes dividiam a coluna T e a rosca lia o 15º item da curva)
    minis = [('B', 'E', 'ITENS PRECIFICADOS', f'=COUNTIFS({RNG("unid")},"<>",{QTD},">0",{PRE},">0")', '0',
              f'="de "&COUNTIFS({RNG("unid")},"<>",{QTD},">0")&" itens com quantidade na lista consolidada"'),
             ('F', 'I', 'ITENS A PREÇO ZERO', f'=COUNTIFS({RNG("unid")},"<>",{QTD},">0",{PRE},0)', '0', 'Pontos e serviços · motivo na coluna Observação'),
             ('J', 'M', 'MAIOR FAMÍLIA', f'=INDEX(Y${AUXF}:Y${AUXF + 19},MATCH(MAX(Z${AUXF}:Z${AUXF + 19}),Z${AUXF}:Z${AUXF + 19},0))', None,
              f'=TEXT(IFERROR(MAX(Z${AUXF}:Z${AUXF + 19})/$B$18,0),"0%")&" do orçamento"'),
             ('N', 'Q', 'PRANCHAS ANALISADAS', int(npr), '0', 'Projeto executivo, revisão mais recente')]
    for c0, c1, label, val, fmt, sub in minis:
        box(f'{c0}{m0}:{c1}{m0 + 2}', WHITE)
        merge(f'{c0}{m0}:{c1}{m0}', label, F(8, True, MUTED), Alignment(vertical='bottom', indent=1))
        merge(f'{c0}{m0 + 1}:{c1}{m0 + 1}', val, F(16 if label != 'MAIOR FAMÍLIA' else 12, True, NAVY),
              Alignment(vertical='center', horizontal='left', indent=1, shrink_to_fit=True), fmt)
        merge(f'{c0}{m0 + 2}:{c1}{m0 + 2}', sub, F(8, False, MUTED, italic=True), Alignment(vertical='top', indent=1))
        for r in range(m0, m0 + 3):
            ws[f'{c0}{r}'].border = Border(left=Side(style='thick', color=SKY)); ws[f'{c1}{r}'].border = Border(right=gap)
    for i, f in enumerate(FAMS):
        ws[f'Y{AUXF + i}'] = f; ws[f'Z{AUXF + i}'] = f'={FAM(f)}'
    T0 = m0 + 5
    section(T0, f'COMPOSIÇÃO DO ORÇAMENTO POR FAMÍLIA DE MATERIAL  ·  {rev}', 'Detalhamento item a item → aba da lista consolidada')
    ws.row_dimensions[T0 + 1].height = 5
    H0 = T0 + 2; ws.row_dimensions[H0].height = 28
    for rng, t in [(f'B{H0}:F{H0}', 'Família de material'), (f'G{H0}', 'Itens'), (f'H{H0}', 'Preço zero'),
                   (f'I{H0}:K{H0}', 'Total (R$)'), (f'L{H0}', '% do orçamento'), (f'M{H0}:Q{H0}', 'Participação')]:
        merge(rng, t, F(9, True, WHITE), Alignment(vertical='center', horizontal='center', wrap_text=True), color=NAVY)
    R0 = H0 + 1; FCOL = RNG('fam')
    for k, nome in enumerate(FAMS):
        r = R0 + k; rowc = WHITE if k % 2 == 0 else ALT; ws.row_dimensions[r].height = 20
        merge(f'B{r}:F{r}', nome, F(10, True, INK), color=rowc)
        merge(f'G{r}', f'=COUNTIFS({FCOL},"{nome}",{QTD},">0")', F(9, False, MUTED), Alignment(horizontal='center', vertical='center'), '0', rowc)
        merge(f'H{r}', f'=COUNTIFS({FCOL},"{nome}",{QTD},">0",{PRE},0)', F(9, False, MUTED), Alignment(horizontal='center', vertical='center'), '0', rowc)
        merge(f'I{r}:K{r}', f'={FAM(nome)}', F(10, True, NAVY), Alignment(horizontal='right', vertical='center', indent=1), BRL0, rowc)
        merge(f'L{r}', f'=IFERROR(I{r}/$I${R0 + len(FAMS)},0)', F(10, False, INK), Alignment(horizontal='center', vertical='center'), '0.0%', rowc)
        merge(f'M{r}:Q{r}', f'=L{r}', F(1, False, rowc), Alignment(horizontal='left', vertical='center'), '0%', rowc)
        for c in COLS:
            ws[f'{c}{r}'].border = Border(bottom=thin)
    RT = R0 + len(FAMS); ws.row_dimensions[RT].height = 26
    merge(f'B{RT}:F{RT}', 'TOTAL DE MATERIAL', F(10, True, WHITE), color=INK)
    for c in ('G', 'H'):
        merge(f'{c}{RT}', f'=SUM({c}{R0}:{c}{RT - 1})', F(10, True, WHITE), Alignment(horizontal='center', vertical='center'), '0', INK)
    merge(f'I{RT}:K{RT}', f'=SUM(I{R0}:I{RT - 1})', F(11, True, WHITE), Alignment(horizontal='right', vertical='center', indent=1), BRL0, INK)
    merge(f'L{RT}', f'=SUM(L{R0}:L{RT - 1})', F(10, True, WHITE), Alignment(horizontal='center', vertical='center'), '0%', INK)
    merge(f'M{RT}:Q{RT}', None, color=INK)
    ws.conditional_formatting.add(f'M{R0}:M{RT - 1}', DataBarRule(start_type='num', start_value=0, end_type='num', end_value=1, color=SKY, showValue=False))
    G0 = RT + 2
    section(G0, 'ANÁLISE GRÁFICA')
    for r in range(G0 + 1, G0 + 18):
        ws.row_dimensions[r].height = 16 if len(FAMS) <= 8 else 15
    ws.row_dimensions[G0 + 1].height = 5
    box(f'B{G0 + 2}:Q{G0 + 17}', WHITE); ws.row_dimensions[G0 + 2].height = 22
    merge(f'B{G0 + 2}:F{G0 + 2}', 'Composição do orçamento', F(10, True, NAVY), Alignment(horizontal='center', vertical='center'), color=WHITE)
    merge(f'G{G0 + 2}:Q{G0 + 2}', f'Material por família · {rev} (R$)', F(10, True, NAVY), Alignment(horizontal='center', vertical='center'), color=WHITE)
    ws[f'G{G0 + 2}'].border = Border(left=Side(style='thin', color=LINE))
    anchor = lambda c0, r0_, c1, r1: TwoCellAnchor(_from=AnchorMarker(col=c0, row=r0_), to=AnchorMarker(col=c1, row=r1))

    def clean(ch):
        ch.graphical_properties = GraphicalProperties(ln=LineProperties(noFill=True)); return ch

    def labels(ch, **kw):
        ch.dataLabels = DataLabelList()
        for k in ('showVal', 'showPercent', 'showCatName', 'showSerName', 'showLegendKey', 'showLeaderLines'):
            setattr(ch.dataLabels, k, kw.get(k, False))
        return ch.dataLabels

    ROSCA = [(n, fs) for n, fs in pa['rosca'] if set(fs) & set(FAMS)]
    RA = AUXF + 25   # rosca: Y:Z, abaixo das famílias (até 20)
    for i, (nome, fams) in enumerate(ROSCA):
        ws[f'Y{RA + i}'] = nome; ws[f'Z{RA + i}'] = f'={SOMA(fams)}'
    d1 = DoughnutChart(holeSize=62); d1.visible_cells_only = False
    d1.add_data(Reference(ws, min_col=26, min_row=RA, max_row=RA + len(ROSCA) - 1), titles_from_data=False)
    d1.set_categories(Reference(ws, min_col=25, min_row=RA, max_row=RA + len(ROSCA) - 1))
    for i, c in enumerate([NAVY, SKY, 'B8C4D6', '8EC4E8', '1E293B'][:len(ROSCA)]):
        p = DataPoint(idx=i); p.graphicalProperties.solidFill = c; p.graphicalProperties.line.solidFill = WHITE; d1.series[0].dPt.append(p)
    labels(d1, showPercent=True); d1.legend.position = 'b'
    d1.layout = Layout(manualLayout=ManualLayout(layoutTarget='inner', xMode='edge', yMode='edge', x=0.2, y=0.03, w=0.6, h=0.62))
    d1.legend.layout = Layout(manualLayout=ManualLayout(xMode='edge', yMode='edge', x=0.02, y=0.70, w=0.96, h=0.28))
    d1.anchor = anchor(1, G0 + 2, 6, G0 + 17); ws.add_chart(clean(d1))
    b1 = BarChart(); b1.type = 'bar'; b1.grouping = 'clustered'
    b1.add_data(Reference(ws, min_col=9, min_row=R0, max_row=RT - 1), titles_from_data=False)
    b1.set_categories(Reference(ws, min_col=2, min_row=R0, max_row=RT - 1))
    b1.series[0].tx = SeriesLabel(v=f'Material {rev}')
    b1.series[0].graphicalProperties.solidFill = NAVY; b1.series[0].graphicalProperties.line.noFill = True
    b1.gapWidth = 45; b1.y_axis.numFmt = '#,##0'; b1.y_axis.majorGridlines = None; b1.y_axis.delete = True
    b1.x_axis.scaling.orientation = 'maxMin'; b1.x_axis.delete = False; b1.x_axis.tickLblPos = 'low'
    dl = labels(b1, showVal=True); dl.numFmt = '#,##0'; dl.position = 'outEnd'; b1.legend = None
    b1.layout = Layout(manualLayout=ManualLayout(layoutTarget='inner', xMode='edge', yMode='edge', x=0.40, y=0.06, w=0.46, h=0.92))
    b1.anchor = anchor(6, G0 + 2, 17, G0 + 17); ws.add_chart(clean(b1))
    A0 = G0 + 19
    section(A0, 'CURVA ABC  ·  15 ITENS DE MAIOR CUSTO', 'Classe A ≤ 80% · B ≤ 95% · C restante (acumulado sobre a lista consolidada)')
    ws.row_dimensions[A0 + 1].height = 5
    AH = A0 + 2; ws.row_dimensions[AH].height = 26
    for rng, t in [(f'B{AH}', '#'), (f'C{AH}:H{AH}', 'Item'), (f'I{AH}', 'Qtd.'), (f'J{AH}', 'Total (R$)'), (f'K{AH}', '% / Acum.'), (f'L{AH}', 'Classe')]:
        merge(rng, t, F(9, True, WHITE), Alignment(horizontal='center', vertical='center'), color=NAVY)
    NIT = sum(1 for r in rows[FIRST - 1:TOT - 1] if r[1]); TOP = min(15, NIT); TOTR, DESC = RNG('total'), RNG('desc')
    for k in range(TOP):
        r = AH + 1 + k; rowc = WHITE if k % 2 == 0 else ALT; ws.row_dimensions[r].height = 19
        ws[f'T{r}'] = f'=_xlfn.AGGREGATE(14,6,{TOTR}/{ITEM},{k + 1})'
        ws[f'U{r}'] = f'=_xlfn.AGGREGATE(15,6,(ROW({TOTR})-{FIRST - 1})/(({TOTR}=T{r})*{ITEM}),COUNTIF(T${AH + 1}:T{r},T{r}))'
        ws[f'V{r}'] = f'=T{r}/{TOTAL_CONS}'; ws[f'W{r}'] = f'=SUM(V${AH + 1}:V{r})'
        merge(f'B{r}', k + 1, F(9, True, MUTED), Alignment(horizontal='center', vertical='center'), '0', rowc)
        nome_abc = f'INDEX({DESC},U{r})'
        for de, para in pa.get('abc') or []:
            nome_abc = f'SUBSTITUTE({nome_abc},"{de}","{para}")'
        merge(f'C{r}:H{r}', f'=IFERROR(LEFT({nome_abc},84)&IF(LEN({nome_abc})>84,"…",""),"")', F(9, False, INK), Alignment(vertical='center', indent=1), color=rowc)
        merge(f'I{r}', f'=IFERROR(INDEX({QTD},U{r}),"")', F(9, False, INK), Alignment(horizontal='center', vertical='center'), '#,##0', rowc)
        merge(f'J{r}', f'=IFERROR(T{r},0)', F(9, True, NAVY), Alignment(horizontal='right', vertical='center'), BRL0, rowc)
        merge(f'K{r}', f'=IFERROR(TEXT(V{r},"0,0%")&" · "&TEXT(W{r},"0%"),"")', F(8, False, MUTED), Alignment(horizontal='center', vertical='center'), None, rowc)
        merge(f'L{r}', f'=IFERROR(IF(W{r}<=0.8,"A",IF(W{r}<=0.95,"B","C")),"")', F(10, True, NAVY), Alignment(horizontal='center', vertical='center'), None, rowc)
        for c in 'BCDEFGHIJKL':
            ws[f'{c}{r}'].border = Border(bottom=thin)
    AL = AH + TOP
    ws.conditional_formatting.add(f'L{AH + 1}:L{AL}', CellIsRule(operator='equal', formula=['"A"'], fill=PatternFill('solid', start_color=NAVY, end_color=NAVY), font=Font(color=WHITE, bold=True)))
    ws.conditional_formatting.add(f'L{AH + 1}:L{AL}', CellIsRule(operator='equal', formula=['"B"'], fill=PatternFill('solid', start_color=PALE, end_color=PALE), font=Font(color=NAVY, bold=True)))
    merge(f'B{AL + 1}:L{AL + 1}', f'=IFERROR("Os {TOP} itens somam "&TEXT(W{AL},"0%")&" da lista consolidada.","")', F(9, True, NAVY, italic=True),
          Alignment(vertical='center', indent=1), color=PALE)
    ws.row_dimensions[AL + 1].height = 22
    for c in 'TUVWYZ':
        ws.column_dimensions[c].hidden = True
    box(f'M{AH}:Q{AL + 1}', WHITE)
    merge(f'M{AH}:Q{AH}', f'Pareto · {TOP} maiores itens', F(10, True, NAVY), Alignment(horizontal='center', vertical='center'), color=WHITE)
    pb = BarChart(); pb.visible_cells_only = False
    pb.add_data(Reference(ws, min_col=20, min_row=AH + 1, max_row=AL), titles_from_data=False)
    pb.set_categories(Reference(ws, min_col=2, min_row=AH + 1, max_row=AL))
    pb.series[0].tx = SeriesLabel(v='Total (R$)')
    pb.series[0].graphicalProperties.solidFill = NAVY; pb.series[0].graphicalProperties.line.noFill = True
    pb.gapWidth = 40; pb.y_axis.numFmt = '#,##0'; pb.y_axis.majorGridlines = None; pb.y_axis.delete = False
    pb.y_axis.tickLblPos = 'none'; pb.y_axis.axId = 100; pb.x_axis.delete = False
    pl = LineChart(); pl.add_data(Reference(ws, min_col=23, min_row=AH + 1, max_row=AL), titles_from_data=False)
    pl.series[0].tx = SeriesLabel(v='% acumulado')
    pl.series[0].graphicalProperties.line.solidFill = SKY; pl.series[0].graphicalProperties.line.width = 28000; pl.series[0].smooth = True
    pl.y_axis.axId = 200; pl.y_axis.crosses = 'max'; pl.y_axis.numFmt = '0%'; pl.y_axis.majorGridlines = None
    pl.y_axis.scaling.min = 0; pl.y_axis.scaling.max = 1; pl.y_axis.delete = False
    pb += pl; pb.legend = None
    pb.anchor = anchor(12, AH, 17, AL + 1); ws.add_chart(clean(pb))
    N0 = AL + 3
    section(N0, 'PREMISSAS DO ORÇAMENTO'); ws.row_dimensions[N0 + 1].height = 5
    NOTAS = [('Base', P['base_txt'].format(n=npr, disc=pa['disc_txt'])), ('Preços', P['precos_txt'])] + \
            [(t, txt.format(**tv)) for t, txt in pa.get('notas') or []]
    for k, (t, txt) in enumerate(NOTAS):
        r = N0 + 2 + k; ws.row_dimensions[r].height = 28 if len(txt) < 200 else 38
        merge(f'B{r}:C{r}', t.upper(), F(9, True, WHITE), Alignment(horizontal='center', vertical='center'), color=NAVY if k % 2 == 0 else SKY)
        merge(f'D{r}:Q{r}', txt, F(9, False, INK), Alignment(wrap_text=True, vertical='center', indent=1), color=WHITE)
        for c in COLS:
            ws[f'{c}{r}'].border = Border(bottom=Side(style='thin', color=BG))
    FR = N0 + 2 + len(NOTAS) + 1
    ws.row_dimensions[FR - 1].height = 8; ws.row_dimensions[FR].height = 24
    merge(f'B{FR}:Q{FR}', f"{EMPRESA}  ·  Levantamento de Materiais  ·  {ctx.cfg['obra']['nome']}  ·  {pa['titulo']}  ·  {rev}  ·  {emissao}",
          F(9, True, WHITE), Alignment(horizontal='center', vertical='center'), color=DEEP)
    ws.print_area = f'A1:R{FR + 1}'
    ws.row_breaks.append(Break(id=T0 - 1)); ws.row_breaks.append(Break(id=A0 - 1))
    ws.page_setup.orientation = 'landscape'; ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0; ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.print_options.horizontalCentered = True
    ws.page_margins.left = ws.page_margins.right = 0.3; ws.page_margins.top = ws.page_margins.bottom = 0.25
    ws.page_margins.header = ws.page_margins.footer = 0.1
    wb.save(saida)
    return {'rosca': {n: (f'Z{RA + i}', fs) for i, (n, fs) in enumerate(ROSCA)}, 'maior': f'J{m0 + 1}', 'cons': CONS_NAME, 'locais': LOCAL_CEL, 'familias': {f: f'I{R0 + i}' for i, f in enumerate(FAMS)}, 'total': 'B18', 'fam_col': COL['fam'],
            'hdr': HDR, 'tot': TOT}


# ---------------------------------------------------------------- importar pelo Excel e conferir
def importar(planilha, painel_xlsx, info):
    """Importa a aba do painel para a planilha (revisao-apply-ops.ps1, import_sheet) e devolve o caminho atualizado."""
    win_tmp = f'/mnt/c/Users/Public/Documents/mep-painel-{os.getpid()}-{int(time.time())}'
    os.makedirs(win_tmp, exist_ok=True)
    W = lambda p: subprocess.run(['wslpath', '-w', p], capture_output=True, text=True).stdout.strip()
    try:
        src = os.path.join(win_tmp, 'src.xlsx'); dash = os.path.join(win_tmp, 'dash.xlsx'); out = os.path.join(win_tmp, 'out.xlsx')
        shutil.copy2(planilha, src); shutil.copy2(painel_xlsx, dash)
        ops = [{'type': 'import_sheet', 'from': W(dash), 'name': NOME, 'after': info['cons'], 'replace': True},
               {'type': 'col_width', 'sheet': info['cons'], 'col': info['fam_col'], 'width': 30, 'aux': True,
                'from_row': info['hdr'] + 1, 'to_row': info['tot'] - 1}] + (info.get('comentarios') or [])
        opsf = os.path.join(win_tmp, 'ops.json'); json.dump(ops, open(opsf, 'w', encoding='utf-8'), ensure_ascii=False)
        ps = os.path.join(SQ, 'scripts', 'revisao-apply-ops.ps1'); shutil.copy2(ps, os.path.join(win_tmp, 'ops.ps1'))
        import escrever as ES   # o roteiro copia Src para Out logo no início: o arquivo existir não prova nada; vale o «OK … import_sheet»
        ES.com_repeticao(lambda: ES.powershell(['-ExecutionPolicy', 'Bypass', '-File', W(os.path.join(win_tmp, 'ops.ps1')),
                                                '-Src', W(src), '-Out', W(out), '-Ops', W(opsf)]),
                         lambda rc, sai: rc == 0 and 'import_sheet:' in sai and os.path.exists(out), 'painel')
        shutil.copy2(out, planilha)
    finally:
        for f in os.listdir(win_tmp):
            os.remove(os.path.join(win_tmp, f))
        os.rmdir(win_tmp)


def conferir(ctx, A, planilha_recalculada, info, consolidada):
    """Painel recalculado × motor: total, cada local (Σ quantidade do local × preço) e cada família."""
    import openpyxl
    wb = openpyxl.load_workbook(planilha_recalculada, read_only=True, data_only=True); ws = wb[NOME]
    num = lambda ref: float(ws[ref].value or 0)
    prob = []
    tot_m = sum((l.get('preco_total') or 0) for l in consolidada)
    if abs(num(info['total']) - tot_m) > 0.05:
        prob.append(f"total: painel {num(info['total']):,.2f} × motor {tot_m:,.2f}")
    for nome, ref in info['locais'].items():
        v_m = sum(l['valores'].get(nome, 0) * (l.get('preco_unit') or 0) for l in consolidada)
        if abs(num(ref) - v_m) > 0.05:
            prob.append(f'{nome}: painel {num(ref):,.2f} × motor {v_m:,.2f}')
    for nome, (ref, fams) in (info.get('rosca') or {}).items():   # a rosca lê células auxiliares: conferir o que o gráfico mostra
        v_m = sum((l.get('preco_total') or 0) for l in consolidada if l.get('familia') in fams)
        if abs(num(ref) - v_m) > 0.05:
            prob.append(f'rosca {nome}: painel {num(ref):,.2f} × motor {v_m:,.2f}')
    por_fam = {}
    for l in consolidada:
        por_fam[l.get('familia')] = por_fam.get(l.get('familia'), 0) + (l.get('preco_total') or 0)
    maior = max(por_fam, key=por_fam.get) if por_fam else None
    if ws[info['maior']].value != maior:
        prob.append(f"maior família: painel {ws[info['maior']].value!r} × motor {maior!r}")
    for fam, ref in info['familias'].items():
        v_m = sum((l.get('preco_total') or 0) for l in consolidada if l.get('familia') == fam)
        if abs(num(ref) - v_m) > 0.05:
            prob.append(f'família {fam}: painel {num(ref):,.2f} × motor {v_m:,.2f}')
    return prob


def limpar_depois_do_excel(arq, autor):
    """Depois de salvar pelo Excel: sem caminho absoluto (x15ac:absPath), autor neutro, sem vínculo órfão; XML validado."""
    import pacote as PK
    pk = PK.Pacote(arq)
    wb = pk.txt('xl/workbook.xml')
    pk.put('xl/workbook.xml', re.sub(r'<mc:AlternateContent\b[^>]*>(?:(?!</mc:AlternateContent>).)*?x15ac:absPath.*?</mc:AlternateContent>', '', wb, flags=re.S))
    if 'docProps/core.xml' in pk.p:
        c = pk.txt('docProps/core.xml')
        for tag in ('dc:creator', 'cp:lastModifiedBy'):
            c = re.sub(r'<%s>.*?</%s>|<%s/>' % (tag, tag, tag), f'<{tag}>{autor}</{tag}>', c, flags=re.S)
        pk.put('docProps/core.xml', c)
    if 'docProps/app.xml' in pk.p:
        pk.put('docProps/app.xml', re.sub(r'<Company>.*?</Company>', '<Company></Company>', pk.txt('docProps/app.xml'), flags=re.S))
    PK.validar(pk); pk.salvar(arq)
    sys.path.insert(0, os.path.join(SQ, 'scripts'))
    from xlsx_limpar_pacote import limpar_pacote
    limpar_pacote(arq)


def aplicar(ctx, P, A, arq, consolidada):
    """Banner + painel num temporário + importação pelo Excel (com os comentários de composição dos quadros) + limpeza."""
    import tempfile
    ob = ctx.cfg['obra']
    npr = len({x['prancha'] for x in ctx.linhas if x['arq'] == A and x.get('prancha')})
    pasta = tempfile.mkdtemp(prefix='mep-painel-')
    try:
        png = os.path.join(pasta, f'banner_{A}.png'); banner(ctx, P, A, npr, ob.get('emissao', ''), png)
        dash = os.path.join(pasta, f'dash_{A}.xlsx')
        info = montar(ctx, P, A, arq, png, dash, npr, ob.get('emissao', ''), ob.get('rev', ''))
        info['npr'] = npr
        info['comentarios'] = comentarios_quadros(ctx, A, arq, info, consolidada)
        importar(arq, dash, info)
        limpar_depois_do_excel(arq, P.get('autor') or EMPRESA)
    finally:
        for f in os.listdir(pasta):
            os.remove(os.path.join(pasta, f))
        os.rmdir(pasta)
    return info


def comentarios_quadros(ctx, A, arq, info, consolidada):
    """Quadro montado: a composição adotada vai como comentário na célula do preço (precos.quadros → composicao_cliente)."""
    f = (ctx.cfg.get('precos') or {}).get('quadros')
    if not f:
        return []
    import openpyxl
    from openpyxl.utils import get_column_letter as CL
    Q = ctx.abrir_json(ctx.cam(f)) if hasattr(ctx, 'abrir_json') else json.load(open(ctx.cam(f), encoding='utf-8'))
    tipo = {l['desc']: l.get('tipo_quadro') for l in consolidada}
    ws = openpyxl.load_workbook(arq, read_only=True)[info['cons']]
    rows = list(ws.iter_rows(min_row=info['hdr'], max_row=info['tot'], values_only=True))
    hdr = [str(c or '') for c in rows[0]]; cp = CL(hdr.index('Preço Unit. (R$)') + 1)
    ops = []
    for i, r in enumerate(rows[1:], info['hdr'] + 1):
        t = tipo.get(r[0])
        if t and (Q.get(t) or {}).get('composicao_cliente'):
            ops.append({'type': 'comment', 'sheet': info['cons'], 'cell': f'{cp}{i}', 'comment': 'Quadro montado. ' + Q[t]['composicao_cliente']})
    return ops


def comparar_entregue(escrita, entregue):
    """A aba do painel recalculada × a entregue, célula a célula (valores; as colunas auxiliares ocultas T:W ficam de fora)."""
    import openpyxl
    a = openpyxl.load_workbook(escrita, read_only=True, data_only=True)
    b = openpyxl.load_workbook(entregue, read_only=True, data_only=True)
    if NOME not in b.sheetnames:
        return []
    if NOME not in a.sheetnames:
        return [f'a planilha escrita não tem a aba «{NOME}»']
    va = {(c.row, c.column): c.value for row in a[NOME].iter_rows() for c in row if c.value is not None and c.column < 20}
    vb = {(c.row, c.column): c.value for row in b[NOME].iter_rows() for c in row if c.value is not None and c.column < 20}
    prob = []
    for k in sorted(set(va) | set(vb)):
        x, y = va.get(k), vb.get(k)
        if isinstance(x, (int, float)) and isinstance(y, (int, float)):
            if abs(x - y) > 0.005:   # meio centavo (os valores vêm do mesmo Excel)
                prob.append(f'{openpyxl.utils.get_column_letter(k[1])}{k[0]}: escrita {x!r} × entregue {y!r}')
        elif x != y:
            prob.append(f'{openpyxl.utils.get_column_letter(k[1])}{k[0]}: escrita {str(x)[:70]!r} × entregue {str(y)[:70]!r}')
    return prob
