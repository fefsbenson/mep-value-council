"""Valor da Lista de Compra de um Memorial de Levantamento de Cabos (gerado pelos build_cabos_*.py: abas Levantamento,
Lista de Compra, Preços e Premissas), recalculado FORA do Excel pelas mesmas fórmulas: H por SUMPRODUCT sobre a aba
Levantamento; J com o fator de perdas e o rolo comercial (até 10 mm²); M = J × preço. Serve para cartão de dashboard, EAP
(compra com perda embutida = compra ÷ levantado − 1) e conferência. Origem: Obra M (18/10/2026, R31.26).
Uso: python3 memorial-cabos-custo.py MEMORIAL.xlsx [SAIDA.json]"""
import sys, re, math, json, os, warnings, openpyxl
warnings.filterwarnings("ignore")
wb = openpyxl.load_workbook(sys.argv[1]); ws = wb["Levantamento"]; lc = wb["Lista de Compra"]; pp = wb["Preços e Premissas"]
def cel(c, r):
    v = ws[f"{c}{r}"].value
    return ev(v, r) if isinstance(v, str) and v.startswith("=") else float(v or 0)
def ev(f, r):
    return eval(re.sub(r'\b([A-Z]{1,2})' + str(r) + r'\b', lambda m: repr(cel(m.group(1), r)), f[1:]))
val = {}
for r in range(10, ws.max_row + 1):
    if not ws[f"F{r}"].value: continue
    val[r] = {c: (ev(ws[f"{c}{r}"].value, r) if isinstance(ws[f"{c}{r}"].value, str) and ws[f"{c}{r}"].value.startswith("=") else float(ws[f"{c}{r}"].value or 0)) for c in "PQRT"}
perda = float(pp["C28"].value); rolo = float(pp["C29"].value)
def ref(s):   # 'Preços e Premissas'!D12 → valor
    m = re.match(r"='Preços e Premissas'!\$?([A-Z]+)\$?(\d+)", s); return float(pp[f"{m.group(1)}{m.group(2)}"].value or 0)
linhas = []; tot = 0.0
for r in range(9, 81):
    f = lc[f"H{r}"].value
    if not (isinstance(f, str) and "SUMPRODUCT" in f): continue
    tipo = re.search(r'\$F\$10:\$F\$\d+="([^"]+)"', f).group(1)
    cb, bit = re.search(r'\$([HJLU])\$10:\$[HJLU]\$\d+=([\d.]+)', f).groups(); vc = re.search(r'\*Levantamento!\$([PQRT])\$10', f).group(1)
    H = sum(v[vc] for rr, v in val.items() if ws[f"F{rr}"].value == tipo and ws[f"{cb}{rr}"].value is not None and abs(float(ws[f"{cb}{rr}"].value) - float(bit)) < 1e-9)
    D = float(lc[f"D{r}"].value); J = math.ceil(round(H * (1 + perda), 6) / rolo) * rolo if D <= 10 else math.ceil(round(H * (1 + perda), 6))
    L = ref(lc[f"L{r}"].value); M = J * L; tot += M
    linhas.append({"linha": r, "tipo": tipo, "bitola": D, "funcao": lc[f"G{r}"].value, "levantado_m": round(H, 2), "compra_m": J, "preco_m": L, "total": round(M, 2)})
out = {"total_compra_R$": round(tot, 2), "levantado_m": round(sum(x["levantado_m"] for x in linhas), 2), "compra_m": sum(x["compra_m"] for x in linhas),
       "perda": perda, "rolo_m": rolo, "linhas": linhas}
json.dump(out, open(sys.argv[2] if len(sys.argv) > 2 else "custo_cabos.json", "w"), ensure_ascii=False, indent=1)
print(f"cabos: levantado {out['levantado_m']:.2f} m · compra {out['compra_m']} m · R$ {out['total_compra_R$']:,.2f}")
