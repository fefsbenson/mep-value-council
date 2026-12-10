"""Auditoria de integridade de planilha de levantamento (task revisar-levantamento, Fase 6 e Fase 8).

Uso: python3 revisao-auditar-planilha.py PLANILHA.xlsx [--aba-consolidada "Lista de Material · Consolidada"]

Verifica, sem alterar nada:
  1. Vínculos externos: quantos existem e quais são usados por fórmulas (ex.: '[436]Aba'!C6 — a planilha
     lendo OUTRO arquivo, caso Obra T R02: a Consolidada lia uma cópia antiga em Downloads).
  2. Referências da consolidada: para cada fórmula 'Aba'!C<n>, a descrição da linha referenciada (col. A)
     tem de bater com a descrição da linha da consolidada. Divergência = referência deslocada (caso TAG: 23
     referências 21 linhas abaixo do item certo).
  3. Erros de fórmula nos valores em cache (#REF!, #VALUE!, #DIV/0!, #NAME?, #N/A, #NUM!).
Saída: relatório no terminal; código de saída 1 se houver qualquer problema.
"""
import re, sys
import openpyxl

path = sys.argv[1]
aba_cons = sys.argv[sys.argv.index("--aba-consolidada") + 1] if "--aba-consolidada" in sys.argv else None
f = openpyxl.load_workbook(path)
v = openpyxl.load_workbook(path, data_only=True)
problemas = 0

# 1 — vínculos externos
links = len(f._external_links)
usados = {}
for ws in f.worksheets:
    for row in ws.iter_rows():
        for c in row:
            if c.data_type == "f" and isinstance(c.value, str):   # só fórmula de verdade (texto "=..." não conta)
                for k in re.findall(r"\[(\d+)\]", c.value):
                    usados.setdefault(int(k), []).append(f"{ws.title}!{c.coordinate}")
print(f"[1] vínculos externos no arquivo: {links} | usados por fórmulas: {len(usados)}")
for k, cels in usados.items():
    alvo = "?"
    try:
        alvo = f._external_links[k - 1].file_link.Target
    except Exception:
        pass
    print(f"    [{k}] {alvo}  <- {len(cels)} fórmulas (ex.: {cels[0]})")
    problemas += 1

# 2 — referências da consolidada
norm = lambda s: re.sub(r"\s+", " ", str(s or "")).strip().lower()
abas = [aba_cons] if aba_cons else [ws.title for ws in f.worksheets if "consolid" in ws.title.lower()]
for nome in abas:
    cs = f[nome]; ok = 0; bad = []
    for r in range(1, cs.max_row + 1):
        fm, d = cs.cell(r, 3).value, cs.cell(r, 1).value
        if not (isinstance(fm, str) and fm.startswith("=")):
            continue
        for sh, rr in re.findall(r"'(?:\[\d+\])?([^'\]]+)'!C(\d+)", fm):
            if sh not in f.sheetnames:
                continue
            ref = f[sh].cell(int(rr), 1).value
            if norm(ref)[:35] != norm(d)[:35]:
                bad.append((r, str(d)[:50], sh, int(rr), str(ref)[:50]))
            else:
                ok += 1
    print(f"[2] {nome}: referências conferidas {ok} | divergentes {len(bad)}")
    for b in bad:
        print(f"    linha {b[0]} [{b[1]}] -> {b[2]}!C{b[3]} = [{b[4]}]")
    problemas += len(bad)

# 3 — erros de fórmula (cache)
errs = [(ws.title, c.coordinate, c.value) for ws in v.worksheets for row in ws.iter_rows() for c in row
        if isinstance(c.value, str) and c.value[:4] in ("#REF", "#VAL", "#DIV", "#NAM", "#N/A", "#NUM")]
print(f"[3] erros de fórmula: {len(errs)}")
for e in errs[:20]:
    print("    ", e)
problemas += len(errs)
print("RESULTADO:", "OK" if problemas == 0 else f"{problemas} problema(s)")
sys.exit(1 if problemas else 0)
