# -*- coding: utf-8 -*-
"""Lê por OCR (tesseract, português) o texto de cada figura que vai num documento ao cliente e acusa termos internos:
loja, data de pesquisa, "operador", revisão de planilha, variante, código interno, "links internos", "sob cotação".
Uso: python scripts/figuras-termos-ocr.py PASTA_OU_ARQUIVOS... [--extra "regex1|regex2"]
Sai com código 1 se achar algo. Figura desenhada por script é texto ao cliente tanto quanto o parágrafo (R49.9)."""
import glob, os, re, subprocess, sys, tempfile
PADRAO = (r"levantamento\s+R[O0]\d|planilha\s+R[O0]\d|\(R[O0]\d\)|varejo|sob cota|cota[çc][ãa]o|/20\d\d|\boperador\b(?!a)|valida[çc][ãa]o|rodada|"
          r"links? internos?|Magazine|Mercado Livre|Amazon|Leroy|Zoom\b|variante [AB]\b|\bvar\. ?[AB]\b|HC-\d|\b(?:AL|LEV)-[A-Z]{2,4}-\d|sugest[ãa]o do|Vira sugest")
args = [a for a in sys.argv[1:] if not a.startswith("--")]
if "--extra" in sys.argv: PADRAO += "|" + sys.argv[sys.argv.index("--extra") + 1]
arqs = []
for a in args:
    arqs += sorted(glob.glob(os.path.join(a, "*.jpg")) + glob.glob(os.path.join(a, "*.png"))) if os.path.isdir(a) else [a]
ruins = 0
with tempfile.TemporaryDirectory() as tmp:
    for f in arqs:
        base = os.path.join(tmp, "o")
        r = subprocess.run(["tesseract", f, base, "-l", "por", "--psm", "11"], capture_output=True, timeout=180)
        if r.returncode: print("FALHA no OCR:", f); ruins += 1; continue
        txt = open(base + ".txt", encoding="utf-8", errors="ignore").read()
        ach = sorted({m.group(0) for m in re.finditer(PADRAO, txt, flags=re.I)})
        if ach: ruins += 1; print(f"{os.path.basename(f)}: {ach}")
print(f"{len(arqs)} figuras lidas · {ruins} com termo interno")
sys.exit(1 if ruins else 0)
