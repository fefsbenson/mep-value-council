# -*- coding: utf-8 -*-
"""eletrica_entrega — memorial (md → PDF A4), planilha de material (xlsx) e PDF único do projeto elétrico autoral.

Formato (R43.26): memorial com capa, sumário real, seções 1 e 1.1, 11 pt / entrelinha 1,3, tabelas com cabeçalho
sombreado e números à direita, fórmulas com substituição numérica em linha própria ("$$ …"), cabeçalho e rodapé
discretos com "página x de y", bloco de assinatura e conferência automática de markdown não renderizado. Planilha com aba
Resumo como capa, lista com código, descrição técnica, un, qtd, origem e observação, uma cor de destaque, painel
congelado, filtro, zebra, totais em fórmula, A4 paisagem e a aba "Quadro de cargas" igual à da folha EL-03.
Nada de projeto fixo no código: os textos e números vêm do executor do projeto.
Task: tasks/projetar-eletrica.md · Caso de teste: data/projects/reforma-cliente-a-2703/eletrico/f8_entrega.py
"""
import re, subprocess

# ================================================================ memorial
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_RIGHT
from reportlab.platypus import (BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak,
                                NextPageTemplate, KeepTogether)
from reportlab.platypus.tableofcontents import TableOfContents
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas as rl_canvas
from reportlab.lib.fonts import addMapping

LIB = "/usr/share/fonts/truetype/liberation/"
pdfmetrics.registerFont(TTFont("Lib", LIB + "LiberationSans-Regular.ttf"))
pdfmetrics.registerFont(TTFont("LibB", LIB + "LiberationSans-Bold.ttf"))
addMapping("Lib", 0, 0, "Lib"); addMapping("Lib", 1, 0, "LibB"); addMapping("Lib", 0, 1, "Lib"); addMapping("Lib", 1, 1, "LibB")
CINZA = colors.HexColor("#555555")
S = dict(
    h1=ParagraphStyle("h1", fontName="LibB", fontSize=14, leading=18, spaceBefore=14, spaceAfter=6, keepWithNext=1),
    h2=ParagraphStyle("h2", fontName="LibB", fontSize=11.5, leading=15, spaceBefore=8, spaceAfter=4, keepWithNext=1),
    p=ParagraphStyle("p", fontName="Lib", fontSize=11, leading=14.3, spaceAfter=5),
    li=ParagraphStyle("li", fontName="Lib", fontSize=11, leading=14.3, leftIndent=14, bulletIndent=3, spaceAfter=3),
    eq=ParagraphStyle("eq", fontName="Lib", fontSize=10.5, leading=14, leftIndent=18, spaceBefore=3, spaceAfter=5,
                      backColor=colors.HexColor("#f2f2f2"), borderPadding=(3, 4, 3, 4)),
    td=ParagraphStyle("td", fontName="Lib", fontSize=8.6, leading=10.6),
    tdr=ParagraphStyle("tdr", fontName="Lib", fontSize=8.6, leading=10.6, alignment=TA_RIGHT),
    th=ParagraphStyle("th", fontName="LibB", fontSize=8.6, leading=10.6),
    toc1=ParagraphStyle("toc1", fontName="Lib", fontSize=11, leading=17),
    toc2=ParagraphStyle("toc2", fontName="Lib", fontSize=10, leading=13.5, leftIndent=16, textColor=CINZA),
)
NUM = re.compile(r"^[−\-]?[\d.,]+( ?(%|VA|A|V|m|mm²|un\.?|W))?$")


def _inline(s):
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace(" %", " %")
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)


def _tabela(tab):
    larg = [max(len(r[j]) if j < len(r) else 0 for r in tab) for j in range(len(tab[0]))]
    larg = [min(max(w + 2, 6), 44) for w in larg]
    tot = sum(larg)
    data = [[Paragraph(_inline(c), S["th"]) for c in tab[0]]]
    for r in tab[1:]:
        data.append([Paragraph(_inline(c), S["tdr"] if NUM.match(c.strip()) else S["td"]) for c in r])
    t = Table(data, repeatRows=1, hAlign="LEFT", colWidths=[(170 * mm) * w / tot for w in larg])
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#999999")),
                           ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#d9d9d9")),
                           ("VALIGN", (0, 0), (-1, -1), "TOP"),
                           ("LEFTPADDING", (0, 0), (-1, -1), 3), ("RIGHTPADDING", (0, 0), (-1, -1), 3),
                           ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]))
    return t


def _flow(md):
    """md → flowables. Ignora o que vem antes do 1º '## ' (título e linha de obra, que estão na capa)."""
    out, tab, inicio = [], [], False
    for ln in md.splitlines() + [""]:
        inicio = inicio or ln.startswith("## ")
        if not inicio:
            continue
        if ln.startswith("|"):
            cells = [c.strip() for c in ln.strip("|").split("|")]
            if not all(set(c) <= set("-: ") for c in cells):
                tab.append(cells)
            continue
        if tab:
            out += [_tabela(tab), Spacer(1, 6)]
            tab = []
        if ln.startswith("## "):
            out.append(Paragraph(_inline(ln[3:].replace(". ", " ", 1)), S["h1"]))
        elif ln.startswith("### "):
            out.append(Paragraph(_inline(ln[4:]), S["h2"]))
        elif ln.startswith("$$"):
            out.append(Paragraph(_inline(ln[2:].strip()).replace("  ", "&nbsp;&nbsp;"), S["eq"]))
        elif ln.startswith("- "):
            out.append(Paragraph(_inline(ln[2:]), S["li"], bulletText="•"))
        elif re.match(r"^\d+\. ", ln):
            n, rest = ln.split(" ", 1)
            out.append(Paragraph(_inline(rest), S["li"], bulletText=n))
        elif ln.startswith("  ") and out and ln.strip():
            prev = out.pop()
            out.append(Paragraph(prev.text + " " + _inline(ln.strip()), prev.style, bulletText=getattr(prev, "bulletText", None)))
        elif ln.strip():
            if out and isinstance(out[-1], Paragraph) and out[-1].style is S["p"] and not getattr(out[-1], "_fim", False):
                prev = out.pop()
                out.append(Paragraph(prev.text + " " + _inline(ln), S["p"]))
            else:
                out.append(Paragraph(_inline(ln), S["p"]))
        else:
            if out and isinstance(out[-1], Paragraph):
                out[-1]._fim = True
    return out


def markdown_cru(pdf):
    """Linhas do texto extraído com markdown não renderizado ('|' no início, '|---', '**', '## ', '$$')."""
    txt = subprocess.run(["pdftotext", "-layout", pdf, "-"], capture_output=True, text=True, check=True).stdout
    return [(i + 1, l.strip()[:60]) for i, l in enumerate(txt.splitlines())
            if l.strip().startswith("|") or "|---" in l or "**" in l or l.strip().startswith(("## ", "### ", "$$"))]


def memorial(md, pdf, meta):
    """meta: titulo, obra, rev_data ("Revisão R01 · 04/11/2026"), capa_titulo (2 linhas), capa_sub, capa_sub2, capa (pares),
    assinatura_texto; opcionais (identidade do emissor, quando o operador decide quem assina): empresa, rt, registro, art,
    logo (PNG). Sem eles, capa e assinatura ficam neutras. Gera o PDF, confere markdown cru (assert) e devolve
    (n_tabelas, n_markdown_cru)."""
    W, H = A4

    class NumCanvas(rl_canvas.Canvas):
        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            self._estados = []

        def showPage(self):
            self._estados.append(dict(self.__dict__))
            self._startPage()

        def save(self):
            n = len(self._estados)
            for e in self._estados:
                self.__dict__.update(e)
                if self._pageNumber > 1:
                    self.saveState()
                    self.setFont("Lib", 8); self.setFillColor(CINZA)
                    self.drawString(20 * mm, H - 12 * mm, meta["titulo"])
                    self.drawRightString(W - 20 * mm, H - 12 * mm, meta["rev_data"])
                    self.setStrokeColor(colors.HexColor("#bbbbbb")); self.setLineWidth(0.4)
                    self.line(20 * mm, H - 13.5 * mm, W - 20 * mm, H - 13.5 * mm)
                    self.line(20 * mm, 14.5 * mm, W - 20 * mm, 14.5 * mm)
                    self.drawString(20 * mm, 10.5 * mm, meta["obra"])
                    self.drawRightString(W - 20 * mm, 10.5 * mm, f"página {self._pageNumber} de {n}")
                    self.restoreState()
                super().showPage()
            super().save()

    def capa(c, doc):
        c.saveState()
        if meta.get("logo"):
            c.drawImage(meta["logo"], 20 * mm, H - 32 * mm, width=62 * mm, height=18 * mm, preserveAspectRatio=True,
                        anchor="sw", mask="auto")
        c.setFillColor(colors.HexColor("#222222")); c.rect(20 * mm, H - 95 * mm, 2.5 * mm, 50 * mm, stroke=0, fill=1)
        c.setFont("LibB", 24)
        c.drawString(28 * mm, H - 58 * mm, meta["capa_titulo"][0]); c.drawString(28 * mm, H - 69 * mm, meta["capa_titulo"][1])
        c.setFont("Lib", 14); c.drawString(28 * mm, H - 81 * mm, meta["capa_sub"])
        c.setFont("Lib", 11); c.setFillColor(CINZA); c.drawString(28 * mm, H - 91 * mm, meta["capa_sub2"])
        y = H - 140 * mm
        for k, v in meta["capa"]:
            c.setFont("LibB", 9); c.setFillColor(CINZA); c.drawString(28 * mm, y, k.upper())
            c.setFont("Lib", 11); c.setFillColor(colors.black); c.drawString(75 * mm, y, v)
            y -= 9 * mm
        c.restoreState()

    class Doc(BaseDocTemplate):
        def afterFlowable(self, fl):
            if isinstance(fl, Paragraph) and fl.style.name in ("h1", "h2") and getattr(fl, "_toc", True):
                self.notify("TOCEntry", (0 if fl.style.name == "h1" else 1, re.sub("<.*?>", "", fl.text), self.page))

    def assinatura():
        linhas = [["Responsável técnico", meta.get("rt", "")], ["Registro profissional (CREA/CFT)", meta.get("registro", "")],
                  ["Empresa", meta.get("empresa", "")], ["ART / TRT nº", meta.get("art", "")], ["Local e data", ""], ["Assinatura", ""]]
        t = Table(linhas, colWidths=[60 * mm, 110 * mm], rowHeights=[9 * mm] * 5 + [16 * mm])
        t.setStyle(TableStyle([("FONT", (0, 0), (-1, -1), "Lib", 9.5), ("TEXTCOLOR", (0, 0), (0, -1), CINZA),
                               ("LINEBELOW", (1, 0), (1, -1), 0.5, colors.black), ("VALIGN", (0, 0), (-1, -1), "BOTTOM")]))
        return KeepTogether([Spacer(1, 10), Paragraph("Responsável técnico", S["h1"]),
                             Paragraph(meta["assinatura_texto"], S["p"]), Spacer(1, 4), t])

    doc = Doc(pdf, pagesize=A4, title=meta["titulo"], author=meta.get("empresa", ""),
              leftMargin=20 * mm, rightMargin=20 * mm, topMargin=20 * mm, bottomMargin=20 * mm)
    fr = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="f")
    doc.addPageTemplates([PageTemplate(id="capa", frames=[fr], onPage=capa), PageTemplate(id="corpo", frames=[fr])])
    toc = TableOfContents(levelStyles=[S["toc1"], S["toc2"]], dotsMinLevel=0)
    tit = Paragraph("Sumário", S["h1"]); tit._toc = False
    historia = [NextPageTemplate("corpo"), PageBreak(), tit, toc, PageBreak()] + _flow(md) + [assinatura()]
    doc.multiBuild(historia, canvasmaker=NumCanvas)
    crus = markdown_cru(pdf)
    n_tab = sum(1 for f in historia if isinstance(f, Table))
    n_md = len(re.findall(r"^\|[-: |]+\|$", md, re.M))
    assert not crus, crus
    assert n_tab == n_md, (n_tab, n_md)              # tabelas renderizadas = tabelas do markdown (assinatura fica no KeepTogether)
    return n_tab, len(crus)


# ================================================================ planilha
def planilha(path, E):
    """E: dict do projeto (ver f8_entrega.py do caso de teste): cabecalho, rev_data, rodape, lista_titulo, lista_nota,
    itens [(grupo, código, descrição, un, qtd, origem, obs)], grupos_total, condutores (rows da F8), quadro_nome, circuitos (F6),
    fp, fp_padrao, v_fn, asterisco, demanda_titulo, demanda [(desc, VA, fator)], cenarios [(nome, rótulo, [índices])], demanda_nota,
    totais_fixos [(rótulo, valor, formato)], nota_quadro, info [(rótulo, valor)], resumo [(item, qtd, un)], origem [linhas]."""
    from openpyxl import Workbook
    from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
    from openpyxl.utils import get_column_letter
    from openpyxl.cell.rich_text import CellRichText, TextBlock
    from openpyxl.cell.text import InlineFont
    DEST = "1F4E79"                                       # cor de destaque única
    F_CAB = Font(bold=True, color="FFFFFF"); P_CAB = PatternFill("solid", fgColor=DEST)
    P_ZEB = PatternFill("solid", fgColor="F2F2F2"); P_GRP = PatternFill("solid", fgColor="D6E1EC")
    FINO = Side(style="thin", color="BFBFBF"); BORDA = Border(left=FINO, right=FINO, top=FINO, bottom=FINO)
    FMT = {"m": '#,##0.0', "m²": '#,##0.00', "un": '#,##0', "VA": '#,##0', "W": '#,##0', "A": '#,##0.0', "%": '0.00'}
    CINZA_F = Font(italic=True, size=9, color="595959")

    def cab(ws, r, cols, larg, c0=1):
        for j, (c, w) in enumerate(zip(cols, larg), c0):
            x = ws.cell(r, j, c); x.font = F_CAB; x.fill = P_CAB; x.border = BORDA
            x.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            ws.column_dimensions[get_column_letter(j)].width = w
        ws.row_dimensions[r].height = 30

    def impressao(ws, titulo, linha_cab):
        ws.page_setup.orientation = "landscape"; ws.page_setup.paperSize = ws.PAPERSIZE_A4
        ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0; ws.sheet_properties.pageSetUpPr.fitToPage = True
        ws.print_options.horizontalCentered = True
        ws.page_margins.left = ws.page_margins.right = 0.5; ws.page_margins.top = ws.page_margins.bottom = 0.6
        ws.oddHeader.left.text = f"{E['cabecalho']} · {titulo}"; ws.oddHeader.right.text = E["rev_data"]
        ws.oddFooter.left.text = E["rodape"]; ws.oddFooter.right.text = "página &P de &N"
        if linha_cab:
            ws.print_title_rows = f"{linha_cab}:{linha_cab}"

    wb = Workbook()
    # ---------------------------------------------------------------- Lista de material
    ws = wb.create_sheet("Lista de material")
    ws.cell(1, 1, E["lista_titulo"]).font = Font(bold=True, size=13, color=DEST)
    ws.cell(2, 1, E["lista_nota"]).font = CINZA_F
    cab(ws, 4, ["Código", "Descrição técnica", "Un.", "Qtd.", "Origem", "Observação"], [10, 78, 7, 11, 11, 52])
    r, grupo, lin_tot = 5, None, {}
    for g, cod, desc, un, q, org, obs in E["itens"]:
        if g != grupo:
            grupo = g
            ws.cell(r, 1, g.upper()).font = Font(bold=True, color=DEST)
            for j in range(1, 7):
                ws.cell(r, j).fill = P_GRP; ws.cell(r, j).border = BORDA
            r += 1
        for j, v in enumerate([cod, desc, un, q, org, obs], 1):
            x = ws.cell(r, j, v); x.border = BORDA
            x.alignment = Alignment(vertical="top", wrap_text=j in (2, 6),
                                    horizontal="right" if j == 4 else "center" if j in (1, 3, 5) else "left")
            if r % 2 == 0:
                x.fill = P_ZEB
        ws.cell(r, 4).number_format = FMT[un]
        lin_tot.setdefault((g, un), []).append(r)
        r += 1
    r += 1
    ws.cell(r, 2, "TOTAIS").font = Font(bold=True, color=DEST); r += 1
    for (g, un), rs in lin_tot.items():
        if un == "m" or g in E["grupos_total"]:
            ws.cell(r, 2, f"{g} ({un})").font = Font(bold=True)
            x = ws.cell(r, 4, f"=SUM({','.join(f'D{k}' for k in rs)})"); x.font = Font(bold=True); x.number_format = FMT[un]
            ws.cell(r, 3, un).alignment = Alignment(horizontal="center")
            for j in range(2, 5):
                ws.cell(r, j).border = BORDA
            r += 1
    ws.freeze_panes = "C5"; ws.auto_filter.ref = f"A4:F{r - 1}"
    impressao(ws, "Lista de material", 4)
    # ---------------------------------------------------------------- Condutores por função
    wc = wb.create_sheet("Condutores por função")
    cab(wc, 1, ["Seção (mm²)", "Função", "Cor", "Rede modelada (m)", "Sobra 10 % (m)", "Compra (m)", "Rolos de 100 m", "Origem"],
        [12, 18, 15, 17, 15, 14, 14, 12])
    for i, rr in enumerate(E["condutores"], 2):
        vals = [rr["secao"], rr["funcao"], rr["cor"], rr["rede_m"], round(rr["compra_m"] - rr["rede_m"], 1), rr["compra_m"],
                rr["rolos_100m"], "estimado"]
        for j, v in enumerate(vals, 1):
            x = wc.cell(i, j, v); x.border = BORDA
            x.number_format = {1: '0.0', 4: '#,##0.0', 5: '#,##0.0', 6: '#,##0.0', 7: '0'}.get(j, "General")
            if i % 2 == 0:
                x.fill = P_ZEB
    n = len(E["condutores"]) + 1
    wc.cell(n + 1, 3, "Total").font = Font(bold=True)
    for j in (4, 5, 6):
        L = get_column_letter(j); x = wc.cell(n + 1, j, f"=SUM({L}2:{L}{n})"); x.font = Font(bold=True); x.number_format = '#,##0.0'
    wc.freeze_panes = "A2"; wc.auto_filter.ref = f"A1:H{n}"
    impressao(wc, "Condutores por função", 1)
    # ---------------------------------------------------------------- Quadro de cargas (igual à EL-03)
    wq = wb.create_sheet("Quadro de cargas")
    wq.cell(1, 1, f"Quadro de cargas — {E['quadro_nome']}").font = Font(bold=True, size=13, color=DEST)
    cab(wq, 3, ["Circ.", "Descrição", "Tensão (V)", "Esquema", "Pot. (W)", "FP", "Pot. (VA)", "Disjuntor", "Condutor (mm²)",
                "ΔV (%)", "DR", "Fase A (VA)", "Fase B (VA)", "Fase C (VA)"], [7, 60, 10, 10, 10, 7, 11, 13, 12, 9, 12, 12, 12, 12])
    circs = sorted(E["circuitos"], key=lambda c: c["n"])
    for i, c in enumerate(circs, 4):
        fp = E["fp"].get(c["n"], E["fp_padrao"])
        por = {k: (c["va"] / len(c["fases"]) if k in c["fases"] else 0) for k in "ABC"}
        vals = [c["n"], c["descricao"], c["tensao"], "F+N+T" if c["tensao"] == E["v_fn"] else "F+F+T", f"=G{i}*F{i}", fp, c["va"],
                c["disjuntor"].split(" (")[0] + ("*" if c["n"] in E["asterisco"] else ""), c["secao_F"], c["dv_pct"],
                "AC (existente)" if "IDR" in c["dr"] else "tipo A (novo)", por["A"] or None, por["B"] or None, por["C"] or None]
        for j, v in enumerate(vals, 1):
            x = wq.cell(i, j, v); x.border = BORDA
            x.number_format = {5: '#,##0', 6: '0.00', 7: '#,##0', 9: '0.0', 10: '0.00', 12: '#,##0', 13: '#,##0', 14: '#,##0'}.get(j, "General")
            x.alignment = Alignment(horizontal="left" if j == 2 else "center" if j in (1, 3, 4, 8, 11) else "right")
            if i % 2 == 0:
                x.fill = P_ZEB
    u = 3 + len(circs)
    for k, (rot, fm) in enumerate(((E.get("rot_pot_fase", "Potência por fase (VA)"), "=SUM({L}4:{L}%d)" % u),
                                   (E.get("rot_corr_fase", f"Corrente por fase a {E['v_fn']} V (A)"), "={L}%d/%d" % (u + 1, E["v_fn"])))):
        rr = u + 1 + k
        wq.cell(rr, 11, rot).font = Font(bold=True); wq.cell(rr, 11).alignment = Alignment(horizontal="right")
        for j, L in enumerate("LMN", 12):
            x = wq.cell(rr, j, fm.format(L=L)); x.font = Font(bold=True); x.border = BORDA
            x.number_format = '#,##0' if k == 0 else '0.0'
    wq.cell(u + 1, 6, "Total (VA)").font = Font(bold=True)
    x = wq.cell(u + 1, 7, f"=SUM(G4:G{u})"); x.font = Font(bold=True); x.number_format = '#,##0'
    r0 = u + 5
    cab(wq, r0, ["", E["demanda_titulo"], "Instalada (VA)", "Fator", "Demandada (VA)"], [7, 60, 10, 10, 10])
    for k, (a, b, fd) in enumerate(E["demanda"], r0 + 1):
        wq.cell(k, 2, a).border = BORDA
        for j, v, fm in ((3, b, '#,##0'), (4, fd, '0.00'), (5, f"=C{k}*D{k}", '#,##0')):
            x = wq.cell(k, j, v); x.number_format = fm; x.border = BORDA
    k = r0 + 1 + len(E["demanda"])
    lin_dem = {}
    for nome, rot, idx in E["cenarios"]:
        wq.cell(k, 2, rot).font = Font(bold=True)
        x = wq.cell(k, 5, "=" + "+".join(f"E{r0 + 1 + i}" for i in idx)); x.font = Font(bold=True); x.number_format = '#,##0'
        lin_dem[nome] = k; k += 1
    wq.cell(k, 2, E["demanda_nota"]).font = CINZA_F
    r1 = k + 2
    cab(wq, r1, ["", "Totais do painel", "Valor"], [7, 60, 10])
    tot = [("Potência total (VA)", f"=G{u + 1}", '#,##0')]
    tot += [(f"Potência total demandada — {nm} (VA)", f"=E{lin_dem[nm]}", '#,##0') for nm, _r, _i in E["cenarios"]]
    tot += [(f"Corrente total (A) = P ÷ (√3 × {E['v_ff']})", f"=C{r1 + 1}/(SQRT(3)*{E['v_ff']})", '0.0')]
    tot += [(f"Corrente demandada — {nm} (A)", f"=C{r1 + 2 + i}/(SQRT(3)*{E['v_ff']})", '0.0') for i, (nm, _r, _i) in enumerate(E["cenarios"])]
    tot += E["totais_fixos"]
    for k2, (a, v, fm) in enumerate(tot, r1 + 1):
        wq.cell(k2, 2, a).border = BORDA
        x = wq.cell(k2, 3, v); x.border = BORDA; x.font = Font(bold=True)
        if fm:
            x.number_format = fm
    wq.cell(k2 + 2, 2, E["nota_quadro"]).font = CINZA_F
    wq.freeze_panes = "C4"; wq.auto_filter.ref = f"A3:N{u}"
    impressao(wq, "Quadro de cargas", 3)
    # ---------------------------------------------------------------- Resumo (capa)
    wr = wb["Sheet"]; wr.title = "Resumo"
    wr.sheet_view.showGridLines = False
    for col, w in (("A", 3), ("B", 60), ("C", 16), ("D", 8)):
        wr.column_dimensions[col].width = w
    wr.cell(2, 2, "LISTA DE MATERIAL").font = Font(bold=True, size=20, color=DEST)
    wr.cell(3, 2, "Instalações elétricas de baixa tensão — NBR 5410:2004").font = Font(size=12, color="595959")
    if E.get("logo"):                                    # identidade do emissor (opcional; o operador decide quem assina)
        from openpyxl.drawing.image import Image as XLImage
        lg = XLImage(E["logo"]); k_ = 46 / lg.height; lg.height, lg.width = 46, int(lg.width * k_)
        wr.add_image(lg, "C2")
    for i, (a, b) in enumerate(E["info"], 5):
        wr.cell(i, 2).value = CellRichText([TextBlock(InlineFont(b=True, sz=9, color="595959"), f"{a.upper()}   "), b])
    r = 5 + len(E["info"]) + 1
    cab(wr, r, ["Totais de compra", "Qtd.", "Un."], [60, 16, 8], c0=2)
    for i, (a, b, un) in enumerate(E["resumo"], r + 1):
        wr.cell(i, 2, a).border = BORDA
        x = wr.cell(i, 3, round(b, 2) if isinstance(b, float) else b); x.border = BORDA; x.alignment = Alignment(horizontal="right")
        x.font = Font(bold=True)
        if not isinstance(b, str):
            x.number_format = FMT[un]
        wr.cell(i, 4, un).border = BORDA; wr.cell(i, 4).alignment = Alignment(horizontal="center")
        if i % 2 == 0:
            for j in (2, 3, 4):
                wr.cell(i, j).fill = P_ZEB
    r = r + len(E["resumo"]) + 2
    wr.cell(r, 2, "ORIGEM DAS QUANTIDADES").font = Font(bold=True, size=9, color=DEST)
    for k, s in enumerate(E["origem"], 1):
        wr.cell(r + k, 2, s).font = Font(size=9)
    wr.cell(r + len(E["origem"]) + 2, 2, "Abas: Lista de material · Condutores por função · Quadro de cargas").font = CINZA_F
    impressao(wr, "Resumo", None)
    wr.page_setup.orientation = "portrait"
    wb.save(path)
    return len(E["itens"])


# ================================================================ PDF único
def pdf_unico(pdfs, destino):
    subprocess.run(["pdfunite", *pdfs, destino], check=True)
    out = subprocess.run(["pdfinfo", destino], capture_output=True, text=True, check=True).stdout
    return int(re.search(r"Pages:\s+(\d+)", out).group(1))
