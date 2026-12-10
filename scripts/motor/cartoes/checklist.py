import os
# -*- coding: utf-8 -*-
"""Checklist de pendências em xlsx: uma linha por item do documento (AC) e por item não levantado (NL), com status, responsável,
prazo e observações para acompanhar as entregas dos projetistas; aba Resumo com contagens por projetista × status (fórmulas
COUNTIFS, recalculadas ao abrir: fullCalcOnLoad). Os itens saem do MESMO build do PDF (gerar.py grava checklist.json).

Origem: data/projects/construtora-i-obra-p/reports/analise-unica-r00/checklist.py (Obra P2 R00/R01), com obra, código e revisão vindos
da configuração em vez do meta.py da obra, e o autor da marca configurada gravado direto (antes era o xlsx_autor.py da obra, depois do
recálculo no Excel).
Uso como módulo: gerar_xlsx(itens, saida, obra=..., codigo=..., revisao=..., titulo=...)
"""
import openpyxl
from openpyxl.formatting.rule import CellIsRule, FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.worksheet.datavalidation import DataValidation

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


NAVY, NAVY_DK, SKY, TINT, LINE, G6, WHITE = "1F2A44", "16203A", "5EA5D9", "EAF3FB", "D6DCE8", "4A5568", "FFFFFF"
COR_CLASSE = {"Bloqueia": "FDE2E1", "Imprecisão": "FBF0D9", "Confirmação": "E3EFFA", "Sem efeito na quantidade": "EEF0F4",
              "Não levantado": "F3E8FB"}
STATUS = ["Aberto", "Enviado ao projetista", "Respondido", "Encerrado"]


def F(sz=9, b=False, c="1A202C", i=False):
    return Font(name="Arial", size=sz, bold=b, color=c, italic=i)


def gerar_xlsx(itens, saida, obra, codigo, revisao, titulo, autor=None):
    fino = Side(style="thin", color=LINE); BOX = Border(left=fino, right=fino, top=fino, bottom=fino)
    TOPO = Alignment(wrap_text=True, vertical="top")
    wb = openpyxl.Workbook()
    ws = wb.active; ws.title = "Checklist"
    ws.sheet_view.showGridLines = False
    cols = [("Nº", 5), ("Código", 12), ("Seção", 20), ("Item", 46), ("Classificação", 15),
            ("Onde", 30), ("Projetista do pacote", 26), ("Entrega solicitada / informação necessária", 60),
            ("Status", 17), ("Responsável", 16), ("Prazo", 11), ("Encerrado em", 12), ("Observações", 36)]
    for i, (_, w) in enumerate(cols, 1):
        ws.column_dimensions[L(i)].width = w
    ws.merge_cells("A1:M1"); ws["A1"] = titulo
    ws["A1"].font = F(14, True, WHITE); ws["A1"].fill = PatternFill("solid", fgColor=NAVY_DK); ws["A1"].alignment = Alignment(vertical="center", indent=1)
    ws.row_dimensions[1].height = 30
    ws.merge_cells("A2:M2")
    ws["A2"] = (f"Acompanhamento das entregas do {codigo} (Análise Crítica de Projeto e do Levantamento, {revisao}). Uma linha por "
                "item: códigos AC dos itens do documento e NL dos itens não levantados por falta de informação. "
                "Preencha Status, Responsável, Prazo, Encerrado em e Observações; o Resumo se atualiza sozinho.")
    ws["A2"].font = F(9, c=G6, i=True); ws["A2"].alignment = Alignment(wrap_text=True, vertical="top", indent=1); ws.row_dimensions[2].height = 30
    H = 4
    for i, (t, _) in enumerate(cols, 1):
        c = ws.cell(H, i, t); c.font = F(9, True, WHITE); c.fill = PatternFill("solid", fgColor=NAVY if i <= 8 else "2C5F8A")
        c.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center"); c.border = BOX
    ws.row_dimensions[H].height = 32
    r = H + 1
    for n, x in enumerate(itens, 1):
        vals = [n, x["cod"], x["secao"], x["titulo"], x["classe"], x["onde"], x["projetista"], x["entrega"], "Aberto", "", None, None, ""]
        for i, v in enumerate(vals, 1):
            c = ws.cell(r, i, v); c.font = F(9, i == 2); c.alignment = TOPO; c.border = BOX
        ws.cell(r, 5).fill = PatternFill("solid", fgColor=COR_CLASSE.get(x["classe"], "FFFFFF"))
        ws.cell(r, 11).number_format = "dd/mm/yyyy"; ws.cell(r, 12).number_format = "dd/mm/yyyy"
        r += 1
    ULT = r - 1
    dv = DataValidation(type="list", formula1='"' + ",".join(STATUS) + '"', allow_blank=False, showErrorMessage=True,
                        errorTitle="Status", error="Escolha um status da lista.")
    ws.add_data_validation(dv); dv.add(f"I{H + 1}:I{ULT}")
    dvd = DataValidation(type="date", operator="greaterThan", formula1="DATE(2026,1,1)", allow_blank=True)
    ws.add_data_validation(dvd); dvd.add(f"K{H + 1}:L{ULT}")
    rng = f"A{H + 1}:M{ULT}"
    ws.conditional_formatting.add(rng, FormulaRule(formula=[f'$I{H + 1}="Encerrado"'], fill=PatternFill("solid", fgColor="E8F6EE"), font=Font(color="6B7A8F")))
    ws.conditional_formatting.add(f"I{H + 1}:I{ULT}", CellIsRule(operator="equal", formula=['"Enviado ao projetista"'], fill=PatternFill("solid", fgColor="FBF0D9")))
    ws.conditional_formatting.add(f"I{H + 1}:I{ULT}", CellIsRule(operator="equal", formula=['"Respondido"'], fill=PatternFill("solid", fgColor="E3EFFA")))
    ws.conditional_formatting.add(f"K{H + 1}:K{ULT}", FormulaRule(formula=[f'AND($K{H + 1}<>"",$K{H + 1}<TODAY(),$I{H + 1}<>"Encerrado")'],
                                                                  fill=PatternFill("solid", fgColor="FDE2E1"), font=Font(color="B42318", bold=True)))
    ws.auto_filter.ref = f"A{H}:M{ULT}"
    ws.freeze_panes = f"E{H + 1}"
    ws.page_setup.orientation = "landscape"; ws.page_setup.paperSize = ws.PAPERSIZE_A3
    ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0; ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.print_title_rows = f"{H}:{H}"

    rs = wb.create_sheet("Resumo", 0)
    rs.sheet_view.showGridLines = False
    for i, w in enumerate([3, 40, 12, 14, 20, 13, 12, 12, 16], 1):
        rs.column_dimensions[L(i)].width = w
    rs.merge_cells("B2:I2"); rs["B2"] = "CHECKLIST DE PENDÊNCIAS · RESUMO"; rs["B2"].font = F(16, True, NAVY)
    rs.merge_cells("B3:I3"); rs["B3"] = f"{obra} · {codigo} · atualiza conforme a aba Checklist é preenchida"
    rs["B3"].font = F(9, c=G6, i=True)
    K = "Checklist!"
    cards = [("Itens no checklist", f"=COUNTA({K}B{H + 1}:B{ULT})"),
             ("Em aberto", f'=COUNTIF({K}I{H + 1}:I{ULT},"Aberto")'),
             ("Com o projetista", f'=COUNTIF({K}I{H + 1}:I{ULT},"Enviado ao projetista")'),
             ("Encerrados", f'=COUNTIF({K}I{H + 1}:I{ULT},"Encerrado")'),
             ("Prazo vencido", f'=COUNTIFS({K}K{H + 1}:K{ULT},"<"&TODAY(),{K}I{H + 1}:I{ULT},"<>Encerrado")')]
    for j, (t, f) in enumerate(cards):
        col = [2, 4, 5, 6, 9][j]
        a = rs.cell(5, col, t); a.font = F(8, True, WHITE); a.fill = PatternFill("solid", fgColor=NAVY); a.alignment = Alignment(horizontal="center", wrap_text=True)
        b = rs.cell(6, col, f); b.font = F(20, True, NAVY); b.alignment = Alignment(horizontal="center"); b.fill = PatternFill("solid", fgColor=TINT)
    rs.row_dimensions[5].height = 24; rs.row_dimensions[6].height = 34
    rs.cell(8, 2, "Concluído"); rs.cell(8, 2).font = F(9, True, NAVY)
    rs.cell(8, 3, "=IFERROR(F6/B6,0)").number_format = "0%"; rs.cell(8, 3).font = F(11, True, NAVY)
    rs.merge_cells("D8:I8"); rs["D8"] = '=REPT("█",ROUND(C8*40,0))&REPT("░",40-ROUND(C8*40,0))'; rs["D8"].font = Font(name="Consolas", size=10, color=SKY)
    cab = ["Projetista", "Itens", "Bloqueiam", "Aberto", "Enviado", "Respondido", "Encerrado", "Prazo vencido"]
    for i, t in enumerate(cab, 2):
        c = rs.cell(10, i, t); c.font = F(9, True, WHITE); c.fill = PatternFill("solid", fgColor=NAVY); c.alignment = Alignment(horizontal="center", wrap_text=True); c.border = BOX
    projs = sorted({x["projetista"] for x in itens if x["projetista"] != "—"}, key=lambda p: -sum(1 for x in itens if x["projetista"] == p))
    rr = 11
    for pj in projs:
        q = f'{K}G{H + 1}:G{ULT},$B{rr}'
        linha = [pj, f"=COUNTIF({K}G{H + 1}:G{ULT},$B{rr})", f'=COUNTIFS({q},{K}E{H + 1}:E{ULT},"Bloqueia")',
                 f'=COUNTIFS({q},{K}I{H + 1}:I{ULT},"Aberto")', f'=COUNTIFS({q},{K}I{H + 1}:I{ULT},"Enviado ao projetista")',
                 f'=COUNTIFS({q},{K}I{H + 1}:I{ULT},"Respondido")', f'=COUNTIFS({q},{K}I{H + 1}:I{ULT},"Encerrado")',
                 f'=COUNTIFS({q},{K}K{H + 1}:K{ULT},"<"&TODAY(),{K}I{H + 1}:I{ULT},"<>Encerrado")']
        for i, v in enumerate(linha, 2):
            c = rs.cell(rr, i, v); c.font = F(9, i == 2); c.border = BOX; c.alignment = Alignment(horizontal="left" if i == 2 else "center")
        rr += 1
    for i, v in enumerate(["Total"] + [f"=SUM({L(i)}11:{L(i)}{rr - 1})" for i in range(3, 10)], 2):
        c = rs.cell(rr, i, v); c.font = F(9, True, WHITE); c.fill = PatternFill("solid", fgColor=SKY); c.border = BOX; c.alignment = Alignment(horizontal="left" if i == 2 else "center")
    rr += 2
    rs.cell(rr, 2, "Classificação (efeito nas quantidades)").font = F(9, True, NAVY); rr += 1
    for cl in ["Bloqueia", "Imprecisão", "Confirmação", "Sem efeito na quantidade", "Não levantado"]:
        a = rs.cell(rr, 2, cl); a.fill = PatternFill("solid", fgColor=COR_CLASSE[cl]); a.font = F(9); a.border = BOX
        b = rs.cell(rr, 3, f'=COUNTIF({K}E{H + 1}:E{ULT},B{rr})'); b.font = F(9, True); b.border = BOX; b.alignment = Alignment(horizontal="center")
        rr += 1
    rs.cell(rr + 1, 2, ("Classificação pelo efeito no levantamento: Bloqueia = sem a informação não há quantidade para o trecho; Imprecisão = "
                        "há quantidade por premissa que pode mudar; Confirmação = quantidade não muda ou muda pouco; Sem efeito = correção de "
                        "projeto sem mudar quantidades; Não levantado = fora das quantidades por falta de informação.")).font = F(8, c=G6, i=True)
    rs.merge_cells(start_row=rr + 1, start_column=2, end_row=rr + 1, end_column=9); rs.cell(rr + 1, 2).alignment = Alignment(wrap_text=True)
    rs.row_dimensions[rr + 1].height = 36
    wb.calculation.fullCalcOnLoad = True
    autor = autor or EMPRESA
    wb.properties.creator = autor
    wb.properties.lastModifiedBy = autor
    wb.save(saida)
    return {"linhas": len(itens), "projetistas": len(projs)}
