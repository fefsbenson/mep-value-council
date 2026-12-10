#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Orçamento de mão de obra por serviço (execução de obra, Categoria 17).

Entrada: YAML com `parametros` (custos de equipe, impostos, lucro por mês) e `servicos`
(pavimento, disciplina, serviço, dias de oficial e de ajudante, fração já executada).
Saída: planilha com FÓRMULAS (o operador edita dias, custos e equipe e o preço recalcula)
e o mesmo cálculo impresso, feito em Python, para conferência independente (R17.11).

Conta:
  custo direto  = dias líquidos de oficial × custo/dia + dias líquidos de ajudante × custo/dia + verba
                  (verba = custo que não é dia de equipe: laudo, ensaio de terceiro, ART)
  prazo (meses) = maior entre dias de oficial / (oficiais × dias úteis) e o mesmo para ajudante
  preço         = (direto + encarregado × prazo + indiretos + lucro/mês × prazo) / (1 − impostos)
  preço do serviço = custo direto do serviço × (preço / direto)

Uso: python3 scripts/orcamento-mo.py ENTRADA.yaml SAIDA.xlsx
"""
import sys
from collections import OrderedDict

import yaml
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

NAVY, SKY, CINZA = "3E527A", "5EA5D9", "F2F4F8"
MOEDA, NUM1, PCT = 'R$ #,##0.00', '#,##0.0', '0.0%'
FINA = Side(style="thin", color="C9CED8")
BORDA = Border(left=FINA, right=FINA, top=FINA, bottom=FINA)


def calcular(d):
    """Mesma conta das fórmulas, em Python. Devolve dict com totais e preço por serviço."""
    p = d["parametros"]
    du = p["dias_uteis_mes"]
    cd_of, cd_aj = p["custo_mes"]["oficial"] / du, p["custo_mes"]["ajudante"] / du
    linhas, hd_of, hd_aj, direto = [], 0.0, 0.0, 0.0
    for s in d["servicos"]:
        f = 1 - float(s.get("executado", 0) or 0)
        lo, la = s["hd_of"] * f, s["hd_aj"] * f
        c = lo * cd_of + la * cd_aj + float(s.get("verba", 0) or 0) * f
        linhas.append((lo, la, c))
        hd_of, hd_aj, direto = hd_of + lo, hd_aj + la, direto + c
    eq = p["equipe"]
    meses = max(hd_of / (eq["oficiais"] * du), hd_aj / (eq["ajudantes"] * du))
    enc = p["custo_mes"]["encarregado"] * eq["encarregados"] * meses
    ind = direto * p.get("indiretos_pct", 0)
    lucro = p["lucro_mes"] * meses
    preco = (direto + enc + ind + lucro) / (1 - p["impostos"])
    k = preco / direto if direto else 0
    return dict(hd_of=hd_of, hd_aj=hd_aj, direto=direto, meses=meses, encarregado=enc, indiretos=ind,
                lucro=lucro, impostos=preco * p["impostos"], preco=preco, k=k,
                por_servico=[c * k for _, _, c in linhas])


def _cab(ws, linha, textos, larguras=None):
    for i, t in enumerate(textos, 1):
        c = ws.cell(row=linha, column=i, value=t)
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor=NAVY)
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = BORDA
    for i, w in enumerate(larguras or [], 1):
        ws.column_dimensions[get_column_letter(i)].width = w


def gerar(d, saida):
    p, wb = d["parametros"], Workbook()

    # ── Premissas ───────────────────────────────────────────────────────────
    wp = wb.active
    wp.title = "Premissas"
    wp["A1"] = d.get("titulo", "Orçamento de mão de obra")
    wp["A1"].font = Font(bold=True, size=14, color=NAVY)
    wp["A2"] = d.get("subtitulo", "")
    prem = [
        ("Custo mensal do oficial (R$)", p["custo_mes"]["oficial"], MOEDA),
        ("Custo mensal do ajudante (R$)", p["custo_mes"]["ajudante"], MOEDA),
        ("Custo mensal do encarregado (R$)", p["custo_mes"]["encarregado"], MOEDA),
        ("Dias úteis por mês", p["dias_uteis_mes"], "0"),
        ("Oficiais na equipe", p["equipe"]["oficiais"], "0"),
        ("Ajudantes na equipe", p["equipe"]["ajudantes"], "0"),
        ("Encarregados", p["equipe"]["encarregados"], "0"),
        ("Indiretos sobre o custo direto (%)", p.get("indiretos_pct", 0), PCT),
        ("Impostos sobre a nota (%)", p["impostos"], PCT),
        ("Lucro por mês de obra (R$)", p["lucro_mes"], MOEDA),
    ]
    _cab(wp, 4, ["Premissa (células amarelas são editáveis)", "Valor"], [48, 20, 70])
    for i, (rot, val, fmt) in enumerate(prem, 5):
        wp.cell(row=i, column=1, value=rot).border = BORDA
        c = wp.cell(row=i, column=2, value=val)
        c.number_format, c.border = fmt, BORDA
        c.fill = PatternFill("solid", fgColor="FFF4C2")
    P = {k: f"Premissas!$B${i}" for i, k in enumerate(
        ["of", "aj", "enc", "du", "n_of", "n_aj", "n_enc", "ind", "imp", "lucro"], 5)}
    for i, nota in enumerate(d.get("notas", []), 17):
        wp.cell(row=i, column=1, value=nota).alignment = Alignment(wrap_text=True, vertical="top")
        wp.merge_cells(start_row=i, start_column=1, end_row=i, end_column=3)
        wp.row_dimensions[i].height = 15 * (1 + len(nota) // 130)

    # ── Serviços ────────────────────────────────────────────────────────────
    ws = wb.create_sheet("Serviços")
    cab = ["Item", "Pavimento", "Disciplina", "Serviço", "O que inclui", "Fonte", "Forma",
           "Dias oficial", "Dias ajudante", "Verba (R$)", "Já executado", "Dias oficial a fazer",
           "Dias ajudante a fazer", "Custo direto (R$)", "Preço (R$)", "Observação"]
    _cab(ws, 1, cab, [7, 16, 14, 38, 60, 11, 20, 9, 9, 12, 9, 10, 10, 15, 15, 50])
    ws.row_dimensions[1].height = 32
    ws.freeze_panes = "E2"
    n = len(d["servicos"])
    ult = n + 1
    for i, s in enumerate(d["servicos"], 2):
        vals = [s.get("item", i - 1), s["pav"], s["disc"], s["servico"], s.get("inclui", ""),
                s.get("fonte", ""), s.get("forma", ""), s["hd_of"], s["hd_aj"],
                float(s.get("verba", 0) or 0), float(s.get("executado", 0) or 0)]
        for j, v in enumerate(vals, 1):
            c = ws.cell(row=i, column=j, value=v)
            c.border = BORDA
            c.alignment = Alignment(wrap_text=True, vertical="top")
        for col in (8, 9, 10, 11):
            ws.cell(row=i, column=col).fill = PatternFill("solid", fgColor="FFF4C2")
        ws.cell(row=i, column=10).number_format = MOEDA
        ws.cell(row=i, column=11).number_format = "0%"
        f = {12: f"=H{i}*(1-K{i})", 13: f"=I{i}*(1-K{i})",
             14: f"=L{i}*{P['of']}/{P['du']}+M{i}*{P['aj']}/{P['du']}+J{i}*(1-K{i})",
             15: f"=N{i}*Resumo!$B$13"}
        for col, form in f.items():
            c = ws.cell(row=i, column=col, value=form)
            c.border = BORDA
            c.number_format = MOEDA if col >= 14 else NUM1
        c = ws.cell(row=i, column=16, value=s.get("obs", ""))
        c.border, c.alignment = BORDA, Alignment(wrap_text=True, vertical="top")
    tot = ult + 1
    ws.cell(row=tot, column=4, value="TOTAL").font = Font(bold=True)
    for col in (8, 9, 12, 13, 14, 15):
        L = get_column_letter(col)
        c = ws.cell(row=tot, column=col, value=f"=SUM({L}2:{L}{ult})")
        c.font, c.number_format = Font(bold=True), (MOEDA if col >= 14 else NUM1)
    ws.auto_filter.ref = f"A1:P{ult}"

    # ── Resumo ──────────────────────────────────────────────────────────────
    wr = wb.create_sheet("Resumo", 0)
    wr["A1"] = d.get("titulo", "Orçamento de mão de obra")
    wr["A1"].font = Font(bold=True, size=14, color=NAVY)
    wr["A2"] = d.get("subtitulo", "")
    S = "Serviços"
    comp = [
        ("Dias de oficial a fazer", f"='{S}'!L{tot}", NUM1),
        ("Dias de ajudante a fazer", f"='{S}'!M{tot}", NUM1),
        ("Prazo de obra com a equipe (meses)",
         f"=MAX(B4/({P['n_of']}*{P['du']}),B5/({P['n_aj']}*{P['du']}))", NUM1),
        ("Custo direto de mão de obra e verbas (R$)", f"='{S}'!N{tot}", MOEDA),
        ("Encarregado (R$)", f"={P['enc']}*{P['n_enc']}*B6", MOEDA),
        ("Indiretos (R$)", f"=B7*{P['ind']}", MOEDA),
        ("Lucro (R$)", f"={P['lucro']}*B6", MOEDA),
        ("Impostos (R$)", f"=B12*{P['imp']}", MOEDA),
        ("PREÇO TOTAL (R$)", f"=(B7+B8+B9+B10)/(1-{P['imp']})", MOEDA),
        ("Fator preço ÷ custo direto", "=IF(B7=0,0,B12/B7)", "0.000"),
        ("Faturamento médio por mês (R$)", "=IF(B6=0,0,B12/B6)", MOEDA),
    ]
    _cab(wr, 3, ["Composição do preço", "Valor"], [44, 20, 18, 18, 18, 18, 18, 18])
    for i, (rot, form, fmt) in enumerate(comp, 4):
        a, b = wr.cell(row=i, column=1, value=rot), wr.cell(row=i, column=2, value=form)
        a.border = b.border = BORDA
        b.number_format = fmt
        if rot.startswith("PREÇO"):
            a.font = b.font = Font(bold=True, color="FFFFFF")
            a.fill = b.fill = PatternFill("solid", fgColor=SKY)
    pavs = list(OrderedDict.fromkeys(s["pav"] for s in d["servicos"]))
    discs = list(OrderedDict.fromkeys(s["disc"] for s in d["servicos"]))
    l0 = 17
    wr.cell(row=l0 - 1, column=1, value="Preço por pavimento e disciplina (R$)").font = Font(bold=True, color=NAVY)
    _cab(wr, l0, ["Pavimento"] + discs + ["Total"])
    for i, pv in enumerate(pavs, l0 + 1):
        wr.cell(row=i, column=1, value=pv).border = BORDA
        for j, dc in enumerate(discs, 2):
            c = wr.cell(row=i, column=j,
                        value=f"=SUMIFS('{S}'!$O$2:$O${ult},'{S}'!$B$2:$B${ult},$A{i},'{S}'!$C$2:$C${ult},{get_column_letter(j)}${l0})")
            c.number_format, c.border = MOEDA, BORDA
        c = wr.cell(row=i, column=len(discs) + 2, value=f"=SUM(B{i}:{get_column_letter(len(discs) + 1)}{i})")
        c.number_format, c.border, c.font = MOEDA, BORDA, Font(bold=True)
    lt = l0 + len(pavs) + 1
    wr.cell(row=lt, column=1, value="Total").font = Font(bold=True)
    for j in range(2, len(discs) + 3):
        L = get_column_letter(j)
        c = wr.cell(row=lt, column=j, value=f"=SUM({L}{l0 + 1}:{L}{lt - 1})")
        c.number_format, c.font, c.border = MOEDA, Font(bold=True), BORDA
    wb.save(saida)


def main():
    entrada, saida = sys.argv[1], sys.argv[2]
    d = yaml.safe_load(open(entrada, encoding="utf-8"))
    r = calcular(d)
    assert len(r["por_servico"]) == len(d["servicos"])
    assert abs(sum(r["por_servico"]) - r["preco"]) < 0.01, "soma dos serviços não fecha com o preço"
    gerar(d, saida)
    print(f"serviços: {len(d['servicos'])}")
    print(f"dias de oficial: {r['hd_of']:.1f} · dias de ajudante: {r['hd_aj']:.1f} · prazo: {r['meses']:.2f} meses")
    for k in ("direto", "encarregado", "indiretos", "lucro", "impostos", "preco"):
        print(f"{k:12s} R$ {r[k]:>14,.2f}")
    print(f"fator preço/direto: {r['k']:.3f}")
    por = OrderedDict()
    for s, v in zip(d["servicos"], r["por_servico"]):
        por[(s["pav"], s["disc"])] = por.get((s["pav"], s["disc"]), 0) + v
    for (pv, dc), v in por.items():
        print(f"  {pv:28s} {dc:16s} R$ {v:>12,.2f}")
    print(f"planilha: {saida}")


if __name__ == "__main__":
    main()
