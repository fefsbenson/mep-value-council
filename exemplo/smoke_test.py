"""Teste de fumaça do pacote: roda as partes que NÃO dependem de PDF/DWG de obra, com dados fictícios.

Uso (de qualquer pasta):  python exemplo/smoke_test.py      → código 0 se tudo passar
Saídas em uma pasta temporária (impressa no fim). O desenho no CADCraft só roda se o binário existir (instalador ou $CADCRAFT_CLI).
"""
import json, os, shutil, subprocess, sys, tempfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCR = os.path.join(RAIZ, "scripts")
EX = os.path.join(RAIZ, "exemplo")
sys.path.insert(0, SCR)
sys.path.insert(0, EX)
OUT = tempfile.mkdtemp(prefix="mvc-smoke-")
res = []


def passo(nome, fn):
    try:
        det = fn()
        res.append((nome, "OK", det or ""))
    except Exception as e:                       # noqa: BLE001 — o teste relata e segue
        res.append((nome, "FALHOU", f"{type(e).__name__}: {e}"))


def run(*a):
    return subprocess.run([sys.executable, *a], capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=SCR,
                          env=dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8"))


def entrada_ok():
    r = run("eletrica_entrada.py", os.path.join(EX, "entrada-projeto.yaml"))
    assert r.returncode == 0, r.stdout + r.stderr
    return "13 itens, nenhum bloqueante em aberto"


def entrada_para():
    r = run("eletrica_entrada.py", os.path.join(RAIZ, "templates", "entrada-projeto-eletrico.yaml"))
    assert r.returncode == 1, "o modelo em branco deveria PARAR (itens a_confirmar)"
    return "modelo em branco para a task, como deve"


def nbr5410():
    r = run("nbr5410-dimensionar.py", "--teste")
    assert r.returncode == 0, r.stdout[-800:] + r.stderr[-800:]
    saida = os.path.join(OUT, "dimensionamento.json")
    r = run("nbr5410-dimensionar.py", os.path.join(EX, "circuitos-exemplo.yaml"), saida)
    assert r.returncode == 0 and os.path.exists(saida), r.stderr[-800:]
    return f"autoteste ok; 4 circuitos dimensionados → {os.path.basename(saida)}"


def memorial():
    import eletrica_entrega as EE
    import dados_exemplo as D
    pdf = os.path.join(OUT, "memorial-exemplo.pdf")
    n_tab, n_cru = EE.memorial(D.MD, pdf, D.META)
    assert os.path.getsize(pdf) > 5000 and n_cru == 0, (n_tab, n_cru)
    return f"{n_tab} tabela(s), 0 linha de markdown cru"


def planilha():
    import openpyxl
    import eletrica_entrega as EE
    import dados_exemplo as D
    x = os.path.join(OUT, "material-exemplo.xlsx")
    n = EE.planilha(x, D.E)
    abas = openpyxl.load_workbook(x).sheetnames
    assert n == 3 and len(abas) >= 3, (n, abas)
    return f"{n} itens, abas: {', '.join(abas)}"


def pdf_unico():
    import eletrica_entrega as EE
    a = os.path.join(OUT, "memorial-exemplo.pdf")
    d = os.path.join(OUT, "pdf-unico-exemplo.pdf")
    EE.pdf_unico([a, a], d)
    assert os.path.getsize(d) > os.path.getsize(a)
    return "dois PDFs unidos"


def trechos():
    import eletrica_pipeline as PL
    import dados_exemplo as D
    r = os.path.join(OUT, "f5_rotas.json")
    json.dump(D.ROTAS, open(r, "w"))
    n = PL.numerar_trechos(r, os.path.join(OUT, "f7_trechos.json"))
    t = json.load(open(os.path.join(OUT, "f7_trechos.json")))
    assert n == 4 and t["Q:QD"] == "T01" and t["R:SALA-01"] == "T04", t
    return "4 trechos numerados na ordem Q → T → R"


def cadcraft():
    import eletrica_cad
    try:
        cli = eletrica_cad.achar_cadcraft()
    except SystemExit:
        return "PULADO (rode python ferramentas/instalar.py ou defina CADCRAFT_CLI)"
    r = subprocess.run([cli, "--version"], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return r.stdout.strip()


for nome, fn in [("entrada mínima preenchida", entrada_ok), ("entrada mínima em branco para", entrada_para),
                 ("dimensionamento NBR 5410", nbr5410), ("memorial PDF", memorial), ("planilha xlsx", planilha),
                 ("PDF único", pdf_unico), ("numeração dos trechos", trechos), ("CADCraft (opcional)", cadcraft)]:
    passo(nome, fn)

w = max(len(n) for n, _, _ in res)
for n, s, d in res:
    print(f"[{s:6}] {n:<{w}}  {d}")
print("saídas em:", OUT)
falhas = [n for n, s, _ in res if s != "OK"]
if not falhas:
    shutil.rmtree(OUT, ignore_errors=True) if os.environ.get("MVC_SMOKE_LIMPAR") else None
sys.exit(1 if falhas else 0)
