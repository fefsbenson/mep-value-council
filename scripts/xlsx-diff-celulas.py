# -*- coding: utf-8 -*-
"""Compara duas planilhas célula a célula pelos VALORES gravados pelo Excel (o que o operador alterou em relação à nossa emissão).
Uso: python scripts/xlsx-diff-celulas.py NOSSA.xlsx DO_OPERADOR.xlsx [--max 40] [--formulas]
--formulas: compara o que está gravado (constante ou texto da fórmula), para conferir planilha/EAP REGERADA contra a anterior.
Fórmula de matriz (ArrayFormula) é comparada pelo texto e pelo intervalo: comparada como objeto, toda fórmula de matriz sai
diferente (EAP R01 do Obra A: 1.019 "diferenças" falsas × 222 reais — lessons-learned R55.8).
Só lê os dois arquivos. Mostra, por aba: abas a mais ou a menos, colunas ocultas no arquivo do operador e as células diferentes
(nossa → operador). Antes de aceitar uma coluna apagada como "não faz sentido", conferir o que a coluna é de fato na lista mestra."""
import sys, warnings
import openpyxl
from openpyxl.worksheet.formula import ArrayFormula
warnings.filterwarnings("ignore")
a_arq, b_arq = sys.argv[1:3]
mx = int(sys.argv[sys.argv.index("--max") + 1]) if "--max" in sys.argv else 40
FORM = "--formulas" in sys.argv
norm = lambda v: f"{{{v.text}}} @{v.ref}" if isinstance(v, ArrayFormula) else v
A = openpyxl.load_workbook(a_arq, data_only=not FORM); B = openpyxl.load_workbook(b_arq, data_only=not FORM)
so_a = [s for s in A.sheetnames if s not in B.sheetnames]; so_b = [s for s in B.sheetnames if s not in A.sheetnames]
if so_a: print("abas só na nossa:", so_a)
if so_b: print("abas só na do operador:", so_b)
total = 0
for nome in A.sheetnames:
    if nome not in B.sheetnames: continue
    wa, wb = A[nome], B[nome]
    ocultas = [k for k, v in wb.column_dimensions.items() if v.hidden and not wa.column_dimensions[k].hidden]
    dif = []
    for r in range(1, max(wa.max_row, wb.max_row) + 1):
        for c in range(1, max(wa.max_column, wb.max_column) + 1):
            x, y = norm(wa.cell(r, c).value), norm(wb.cell(r, c).value)
            if x != y and not (isinstance(x, (int, float)) and isinstance(y, (int, float)) and abs(x - y) < 1e-6):
                dif.append((wa.cell(r, c).coordinate, x, y))
    if not dif and not ocultas: continue
    total += len(dif)
    print(f"\n[{nome}] {len(dif)} células diferentes" + (f" · colunas ocultadas pelo operador: {ocultas}" if ocultas else ""))
    for coord, x, y in dif[:mx]:
        print(f"   {coord}: {str(x)[:70]!r} → {str(y)[:70]!r}")
    if len(dif) > mx: print(f"   … mais {len(dif) - mx}")
print(f"\ntotal de células diferentes: {total}")
