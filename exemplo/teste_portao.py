"""Teste do portão de entrega com uma obra fictícia: a R00 tem defeitos plantados e precisa ser REPROVADA; a R01
corrigida precisa ser APROVADA e ganhar o selo.

O portão (`scripts/portao.py`) é a última conferência antes de uma planilha ir para a pasta da obra. Este teste roda o
portão de verdade sobre duas planilhas de levantamento de água fria de uma obra que não existe ("Obra Exemplo"):

  R00, com 5 defeitos plantados:
    - "Tubo PVC soldável 25 ou 32 mm"   alternativa em vez de medida        (texto, T3)
    - "Registro de gaveta 0mm"          medida zerada                        (texto, T7)
    - quantidade "#REF!"                fórmula quebrada                     (texto, T8)
    - "Joelho 90° PVC soldável 25 mm"   o mesmo item com dois preços         (preço, regra A)
    - sem o arquivo da recontagem às cegas                                   (recontagem)
  R01, a mesma lista corrigida e com a recontagem.

Uso, na raiz do pacote:  python exemplo/teste_portao.py      (sai com 0 quando o portão se comporta como deve)
Tudo é gravado numa pasta temporária; o selo de teste não fica no pacote.
"""
import json, os, shutil, subprocess, sys, tempfile

import openpyxl

# no Windows o console e os tubos usam outra codificação; os textos da squad têm acento e símbolos
os.environ.setdefault("PYTHONUTF8", "1")
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAB = ["Item", "Local", "Descrição", "Unid.", "Qtde", "Preço Unit.", "Total"]
R00 = [
    [1, "Térreo", "Tubo PVC soldável 25 ou 32 mm", "m", 48, 9.80],
    [2, "Térreo", "Joelho 90° PVC soldável 25 mm", "un", 12, 1.90],
    [3, "Térreo", "Registro de gaveta 0mm", "un", 2, 58.00],
    [4, "Tipo", "Joelho 90° PVC soldável 25 mm", "un", 36, 2.70],
    [5, "Tipo", "Tê 90° PVC soldável 25 mm", "un", "#REF!", 3.10],
]
R01 = [
    [1, "Térreo", "Tubo PVC soldável 25 mm", "m", 48, 9.80],
    [2, "Térreo", "Joelho 90° PVC soldável 25 mm", "un", 12, 1.90],
    [3, "Térreo", "Registro de gaveta bruto 3/4\"", "un", 2, 58.00],
    [4, "Tipo", "Joelho 90° PVC soldável 25 mm", "un", 36, 1.90],
    [5, "Tipo", "Tê 90° PVC soldável 25 mm", "un", 24, 3.10],
]


def planilha(pasta, rev, linhas):
    os.makedirs(pasta, exist_ok=True)
    wb = openpyxl.Workbook(); ws = wb.active; ws.title = "LISTA DE MATERIAL · CONSOLIDADA"
    ws.append(CAB)
    for l in linhas:
        q, p = l[4], l[5]
        ws.append(l + ([round(q * p, 2)] if isinstance(q, (int, float)) else ["#REF!"]))
    wb.save(os.path.join(pasta, f"Levantamento - Hidráulica - Obra Exemplo - {rev}.xlsx"))


def portao(raiz, tmp, rev, pasta, recontagem=None):
    env = dict(os.environ, MVC_PYTHON=sys.executable, PYTHONUTF8="1", PYTHONIOENCODING="utf-8")
    cmd = [sys.executable, os.path.join(raiz, "scripts", "portao.py"), "--obra", "obra-exemplo", "--revisao", rev,
           "--planilhas", pasta] + (["--recontagem", recontagem] if recontagem else [])
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", env=env, cwd=tmp)
    return r.returncode, (r.stdout + r.stderr)


def main():
    tmp = tempfile.mkdtemp(prefix="mvc-portao-")
    # o portão grava o selo em data/projects/<obra>/portao/ da squad: o teste roda numa cópia descartável dos scripts
    sq = os.path.join(tmp, "squad")
    shutil.copytree(os.path.join(RAIZ, "scripts"), os.path.join(sq, "scripts"),
                    ignore=shutil.ignore_patterns("__pycache__"))
    for d in ("checklists", "data"):
        shutil.copytree(os.path.join(RAIZ, d), os.path.join(sq, d), ignore=shutil.ignore_patterns("projects"))
    planilha(os.path.join(tmp, "r00"), "R00", R00)
    planilha(os.path.join(tmp, "r01"), "R01", R01)
    rec = os.path.join(tmp, "recontagem-R01.md")
    open(rec, "w", encoding="utf-8").write("# Recontagem às cegas · Obra Exemplo R01\n\n" + "\n".join(
        f"- item {l[0]} ({l[2]}): contado {l[4]} {l[3]}, planilha {l[4]} {l[3]}, diferença 0" for l in R01) + "\n")
    falhas = []
    c0, s0 = portao(sq, tmp, "R00", os.path.join(tmp, "r00"))
    print(f"R00 (5 defeitos plantados): código {c0}")
    print("   " + "\n   ".join(l for l in s0.splitlines() if l.strip())[:1800])
    if c0 == 0:
        falhas.append("o portão APROVOU a R00, que tem defeitos")
    for marca in ("T3", "T7", "T8"):
        if marca not in s0:
            falhas.append(f"a R00 não acusou o defeito de texto {marca}")
    c1, s1 = portao(sq, tmp, "R01", os.path.join(tmp, "r01"), rec)
    print(f"\nR01 (corrigida, com recontagem): código {c1}")
    print("   " + "\n   ".join(l for l in s1.splitlines() if l.strip())[:1800])
    selo = os.path.join(sq, "data", "projects", "obra-exemplo", "portao", "R01.json")
    if c1 != 0:
        falhas.append("o portão REPROVOU a R01 corrigida")
    elif not os.path.exists(selo):
        falhas.append("a R01 passou, mas o selo não foi gravado")
    else:
        s = json.load(open(selo, encoding="utf-8"))
        print(f"\nselo: aprovado={s.get('aprovado')} · arquivos com sha256: {len(s.get('arquivos', s.get('sha256', {})))}")
    print("\nRESULTADO:", "OK — o portão reprova a R00 e aprova a R01" if not falhas else "FALHOU: " + "; ".join(falhas))
    print("pasta do teste:", tmp)
    sys.exit(1 if falhas else 0)


if __name__ == "__main__":
    main()
