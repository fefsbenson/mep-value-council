#!/usr/bin/env python3
"""
Gerador de Lista Mestra de Projetos — MEP Value Engineering Council

Varre uma pasta de pranchas (PDF), parseia a nomenclatura e emite XLSX
nas cores da marca configurada (primária e acento — R13.1).

Uso:
    python3 gerar-lista-mestra.py "<pasta>" "<saida.xlsx>" "<nome-obra>"

Princípios aplicados (lessons-learned):
  R10.1  — nomes citados literalmente do arquivo; nada inferido sem marcação
  R12.1  — variantes de nome NÃO são duplicatas por padrão (md5 confirma)
  R12.3  — inferência de disciplina/tipo marcada COMO inferência
  R15.5  — o conselho levanta; decisões de revisão vigente ficam com o operador
"""
import sys, os, re, hashlib
from pathlib import Path
from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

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


# ── Cores da marca configurada (R13.1) ────────────────────────────────────────
NAVY = _marca_mod().hex_cor("primaria", "3E527A")
SKY = _marca_mod().hex_cor("acento", "5EA5D9")
WHITE = "FFFFFF"
GRAY_BG = "F5F7FA"
WARN_BG = "FEF3C7"
WARN_TX = "92400E"

DISC = {
    "ELE":  ("Instalações Elétricas", "FEF3C7", "92400E"),
    "SPDA": ("SPDA",                  "EDE9FE", "5B21B6"),
    "TEL":  ("Telecomunicações",      "D1FAE5", "065F46"),
    "HID":  ("Hidráulica",            "DBEAFE", "1E40AF"),
    "HSA":  ("Hidrossanitária",       "CFFAFE", "155E75"),
    "PCI":  ("Incêndio",              "FEE2E2", "991B1B"),
}

# PJB-ELE-PE-101-IMPLANTAÇÃO_A_R01.pdf
PAT = re.compile(r"^(?P<obra>[A-Z]+)-(?P<disc>[A-Z]+)-(?P<fase>[A-Z]+)-(?P<num>\d+)[-_](?P<desc>.+?)[-_]?(?P<rev>R\d{2})?$", re.I)


def parse(fname: str) -> dict:
    stem = Path(fname).stem
    flag_copia = bool(re.search(r"copiar", stem, re.I))
    clean = re.sub(r"\s*copiar\s*\d*", "", stem, flags=re.I).strip()
    m = PAT.match(clean)
    if not m:
        return {"obra": "", "disc": "", "fase": "", "num": "", "desc": clean,
                "rev": "", "parse_ok": False, "copia": flag_copia, "arquivo": fname}
    g = m.groupdict()
    desc = (g["desc"] or "").strip(" -_")
    rev = g["rev"] or ""
    if not rev:  # revisão colada na descrição (ex.: "..._TA__R01")
        mr = re.search(r"[-_](R\d{2})$", desc, re.I)
        if mr:
            rev = mr.group(1).upper()
            desc = desc[: mr.start()].strip(" -_")
    return {"obra": g["obra"].upper(), "disc": g["disc"].upper(), "fase": g["fase"].upper(),
            "num": g["num"], "desc": desc.replace("_", " ").strip(), "rev": rev.upper(),
            "parse_ok": True, "copia": flag_copia, "arquivo": fname}


def md5(p: Path) -> str:
    h = hashlib.md5()
    with open(p, "rb") as f:
        for blk in iter(lambda: f.read(1 << 20), b""):
            h.update(blk)
    return h.hexdigest()


def coletar(base: Path) -> list:
    rows = []
    for pdf in sorted(base.rglob("*.pdf")):
        r = parse(pdf.name)
        r["pasta"] = str(pdf.parent.relative_to(base))
        r["kb"] = round(pdf.stat().st_size / 1024)
        r["md5"] = md5(pdf)
        r["path"] = pdf
        rows.append(r)
    return rows


def anotar(rows: list) -> list:
    """Marca anomalias SEM resolvê-las — decisão é do operador (R15.5)."""
    by_hash, by_code = {}, {}
    for r in rows:
        by_hash.setdefault(r["md5"], []).append(r)
        if r["parse_ok"]:
            by_code.setdefault(f'{r["disc"]}-{r["num"]}', []).append(r)

    for r in rows:
        obs = []
        if len(by_hash[r["md5"]]) > 1:
            obs.append("DUPLICATA REAL (conteúdo idêntico)")
        if r["copia"]:
            obs.append('nome contém "Copiar" — conteúdo é único, renomear')
        if r["parse_ok"]:
            grupo = by_code[f'{r["disc"]}-{r["num"]}']
            if len(grupo) > 1:
                outros = [x["desc"][:28] for x in grupo if x is not r]
                obs.append(f'código repetido com: {"; ".join(outros)}')
        else:
            obs.append("nomenclatura fora do padrão — não parseada")
        if not r["rev"]:
            obs.append("sem revisão no nome")
        r["obs"] = " · ".join(obs)
        r["pendencia"] = bool(obs)
    return rows


def gerar(rows: list, out: Path, obra: str, base: Path):
    wb = Workbook()

    # ══ Aba 1: Lista Mestra ══
    ws = wb.active
    ws.title = "Lista Mestra"

    thin = Side(style="thin", color="D4DCE8")
    bd = Border(left=thin, right=thin, top=thin, bottom=thin)

    # Capa
    ws.merge_cells("A1:H1")
    c = ws["A1"]; c.value = "LISTA MESTRA DE PROJETOS"
    c.font = Font(name="Calibri", size=18, bold=True, color=WHITE)
    c.fill = PatternFill("solid", fgColor=NAVY)
    c.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[1].height = 38

    ws.merge_cells("A2:H2")
    c = ws["A2"]; c.value = obra
    c.font = Font(name="Calibri", size=11, bold=True, color=WHITE)
    c.fill = PatternFill("solid", fgColor=SKY)
    c.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[2].height = 22

    ws.merge_cells("A3:H3")
    c = ws["A3"]
    c.value = f"{EMPRESA}   |   {len(rows)} pranchas   |   {datetime.now():%d/%m/%Y}"
    c.font = Font(name="Calibri", size=9, color="6B7280")
    c.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[3].height = 18

    hdr = ["#", "Disciplina", "Código", "Descrição", "Rev.", "Arquivo", "KB", "Observações"]
    for j, h in enumerate(hdr, 1):
        c = ws.cell(row=5, column=j, value=h)
        c.font = Font(name="Calibri", size=10, bold=True, color=WHITE)
        c.fill = PatternFill("solid", fgColor=NAVY)
        c.alignment = Alignment(horizontal="center", vertical="center")
        c.border = bd
    ws.row_dimensions[5].height = 26

    ordem = {"ELE": 1, "SPDA": 2, "TEL": 3, "HID": 4, "HSA": 5, "PCI": 6}
    rows.sort(key=lambda r: (ordem.get(r["disc"], 9), r["num"], r["desc"]))

    for i, r in enumerate(rows, 1):
        ln = 5 + i
        nome, bg, tx = DISC.get(r["disc"], (r["disc"] or "—", "E5E7EB", "374151"))
        codigo = f'{r["obra"]}-{r["disc"]}-{r["fase"]}-{r["num"]}' if r["parse_ok"] else "—"
        vals = [i, nome, codigo, r["desc"], r["rev"] or "—", r["arquivo"], r["kb"], r["obs"]]
        for j, v in enumerate(vals, 1):
            c = ws.cell(row=ln, column=j, value=v)
            c.font = Font(name="Calibri", size=9)
            c.border = bd
            c.alignment = Alignment(vertical="center",
                                    horizontal="center" if j in (1, 5, 7) else "left",
                                    wrap_text=(j == 8))
            if i % 2 == 0:
                c.fill = PatternFill("solid", fgColor=GRAY_BG)
        # disciplina colorida
        c = ws.cell(row=ln, column=2)
        c.fill = PatternFill("solid", fgColor=bg)
        c.font = Font(name="Calibri", size=9, bold=True, color=tx)
        # pendência em WARN (R13.10)
        if r["pendencia"]:
            c = ws.cell(row=ln, column=8)
            c.fill = PatternFill("solid", fgColor=WARN_BG)
            c.font = Font(name="Calibri", size=8, color=WARN_TX)

    for col, w in zip("ABCDEFGH", (5, 22, 22, 40, 7, 46, 8, 44)):
        ws.column_dimensions[col].width = w
    ws.freeze_panes = "A6"
    ws.auto_filter.ref = f"A5:H{5+len(rows)}"

    # ══ Aba 2: Resumo ══
    ws2 = wb.create_sheet("Resumo")
    ws2.merge_cells("A1:D1")
    c = ws2["A1"]; c.value = "RESUMO POR DISCIPLINA"
    c.font = Font(name="Calibri", size=14, bold=True, color=WHITE)
    c.fill = PatternFill("solid", fgColor=NAVY)
    c.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws2.row_dimensions[1].height = 32

    for j, h in enumerate(["Disciplina", "Pranchas", "Com pendência", "Revisões"], 1):
        c = ws2.cell(row=3, column=j, value=h)
        c.font = Font(name="Calibri", size=10, bold=True, color=WHITE)
        c.fill = PatternFill("solid", fgColor=SKY)
        c.alignment = Alignment(horizontal="center", vertical="center")
        c.border = bd
    ws2.row_dimensions[3].height = 22

    agg = {}
    for r in rows:
        d = r["disc"] or "—"
        a = agg.setdefault(d, {"n": 0, "pend": 0, "revs": set()})
        a["n"] += 1
        a["pend"] += 1 if r["pendencia"] else 0
        if r["rev"]:
            a["revs"].add(r["rev"])

    ln = 4
    for d in sorted(agg, key=lambda x: ordem.get(x, 9)):
        a = agg[d]
        nome, bg, tx = DISC.get(d, (d, "E5E7EB", "374151"))
        for j, v in enumerate([nome, a["n"], a["pend"], ", ".join(sorted(a["revs"])) or "—"], 1):
            c = ws2.cell(row=ln, column=j, value=v)
            c.font = Font(name="Calibri", size=10)
            c.border = bd
            c.alignment = Alignment(horizontal="center" if j > 1 else "left", vertical="center")
        c = ws2.cell(row=ln, column=1)
        c.fill = PatternFill("solid", fgColor=bg)
        c.font = Font(name="Calibri", size=10, bold=True, color=tx)
        ln += 1

    for j, v in enumerate(["TOTAL", len(rows), sum(1 for r in rows if r["pendencia"]), ""], 1):
        c = ws2.cell(row=ln, column=j, value=v)
        c.font = Font(name="Calibri", size=10, bold=True, color=WHITE)
        c.fill = PatternFill("solid", fgColor=NAVY)
        c.border = bd
        c.alignment = Alignment(horizontal="center" if j > 1 else "left", vertical="center")

    for col, w in zip("ABCD", (28, 12, 16, 22)):
        ws2.column_dimensions[col].width = w

    # ══ Aba 3: Pendências ══
    pend = [r for r in rows if r["pendencia"]]
    ws3 = wb.create_sheet("Pendências")
    ws3.merge_cells("A1:C1")
    c = ws3["A1"]; c.value = f"PENDÊNCIAS DE NOMENCLATURA E REVISÃO ({len(pend)})"
    c.font = Font(name="Calibri", size=14, bold=True, color=WHITE)
    c.fill = PatternFill("solid", fgColor=NAVY)
    c.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws3.row_dimensions[1].height = 32

    ws3.merge_cells("A2:C2")
    c = ws3["A2"]
    c.value = ("Itens levantados pelo conselho. A decisão sobre qual prancha é a vigente "
               "cabe ao operador/projetista — nenhum arquivo foi descartado.")
    c.font = Font(name="Calibri", size=9, italic=True, color="6B7280")
    c.alignment = Alignment(horizontal="left", vertical="center", indent=1, wrap_text=True)
    ws3.row_dimensions[2].height = 28

    for j, h in enumerate(["Arquivo", "Disciplina", "Observação"], 1):
        c = ws3.cell(row=4, column=j, value=h)
        c.font = Font(name="Calibri", size=10, bold=True, color=WHITE)
        c.fill = PatternFill("solid", fgColor=SKY)
        c.alignment = Alignment(horizontal="center", vertical="center")
        c.border = bd
    ws3.row_dimensions[4].height = 22

    for i, r in enumerate(pend, 1):
        ln = 4 + i
        nome = DISC.get(r["disc"], (r["disc"] or "—",))[0]
        for j, v in enumerate([r["arquivo"], nome, r["obs"]], 1):
            c = ws3.cell(row=ln, column=j, value=v)
            c.font = Font(name="Calibri", size=9)
            c.border = bd
            c.alignment = Alignment(vertical="center", wrap_text=(j == 3))
            if j == 3:
                c.fill = PatternFill("solid", fgColor=WARN_BG)
                c.font = Font(name="Calibri", size=9, color=WARN_TX)

    for col, w in zip("ABC", (50, 22, 60)):
        ws3.column_dimensions[col].width = w
    ws3.freeze_panes = "A5"

    out.parent.mkdir(parents=True, exist_ok=True)
    wb.save(out)
    return len(rows), len(pend)


if __name__ == "__main__":
    base = Path(sys.argv[1])
    out = Path(sys.argv[2])
    obra = sys.argv[3] if len(sys.argv) > 3 else base.name
    rows = anotar(coletar(base))
    n, p = gerar(rows, out, obra, base)
    print(f"OK  {n} pranchas  |  {p} com pendência  ->  {out}")
