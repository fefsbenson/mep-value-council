# -*- coding: utf-8 -*-
"""
Conferência do PDF de uma proposta técnica (Padrão Visual v2). Rodar SEMPRE antes de entregar.

Uso (da raiz do pacote):
  python .claude/skills/mvc-proposta-tecnica/TEMPLATES/validar_proposta.py "<pdf>" --num PRP-202612-014 --rev R01 \
      --valores "R$ 33.000,00:3;R$ 44.900,00:3;R$ 6.600,00:2" \
      --proibidos "30.000;6 dias" --presentes "Ana Souza;9 dias em campo"

Confere, página a página: palavra fora da margem de 22 mm, texto atravessando o rodapé, sobreposição de
palavras, rodapé (empresa, contato, código + revisão, "Página i / N"); no documento: cada valor esperado no mínimo
N vezes, termos proibidos (os padrão + os da revisão anterior), textos obrigatórios, a assinatura do responsável
técnico e glifos quebrados.

A empresa, o contato do rodapé e o signatário vêm da marca do pacote (marca/marca.yaml ou MVC_MARCA), a mesma que
o gerador usou. --email e --assinaturas "Nome;Cargo" substituem os da marca (proposta assinada por outra pessoa).
Sai com código 1 se algo falhar. Depois disto ainda é preciso olhar as páginas em imagem (pdftoppm -r 80).
"""
import argparse, os, re, sys
import pdfplumber

MM = 2.83465
PROIB_PADRAO = ["leiaute", "operador", " IA ", "inteligência artificial", "Claude", "(cid:", "<b>", "<br", "Olá"]


def marca():
    """A marca do pacote (scripts/marca.py), achando a raiz pela pasta com config.yaml; MVC_RAIZ força."""
    cands = [os.environ["MVC_RAIZ"]] if os.environ.get("MVC_RAIZ") else []
    for d in (os.path.dirname(os.path.abspath(__file__)), os.getcwd()):
        while True:
            cands.append(d)
            if os.path.dirname(d) == d:
                break
            d = os.path.dirname(d)
    for d in cands:
        if os.path.isfile(os.path.join(d, "config.yaml")) and os.path.isfile(os.path.join(d, "scripts", "marca.py")):
            sys.path.insert(0, os.path.join(d, "scripts"))
            from marca import bruto
            try:
                return bruto()
            except FileNotFoundError as e:
                raise SystemExit(f"{e}\nRode antes: python scripts/marca.py conferir")
    raise SystemExit("raiz do pacote não encontrada (pasta com config.yaml e scripts/marca.py); defina MVC_RAIZ")


def lista(s):
    return [x.strip() for x in (s or "").split(";") if x.strip()]


def main():
    M = marca()
    resp = M.get("responsavel") or {}
    contato = M.get("contato") or {}
    sig_marca = [x for x in (resp.get("nome"), resp.get("cargo")) if x]
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf"); ap.add_argument("--num", required=True); ap.add_argument("--rev", required=True)
    ap.add_argument("--valores", default=""); ap.add_argument("--proibidos", default="")
    ap.add_argument("--presentes", default=""); ap.add_argument("--margem-mm", type=float, default=22.0)
    ap.add_argument("--email", default=contato.get("email") or contato.get("site") or "")
    ap.add_argument("--assinaturas", default=";".join(sig_marca))
    a = ap.parse_args()
    ok = True
    ml = a.margem_mm * MM
    print(f"marca: {M['empresa']} | rodapé: {a.email or '(sem contato)'} | signatário: {a.assinaturas or '(vazio)'}")
    if not lista(a.assinaturas):
        ok = False
        print("  FALTA: responsavel.nome na marca (ou --assinaturas): a proposta sai sem signatário")
    with pdfplumber.open(a.pdf) as pdf:
        n = len(pdf.pages); full = ""
        print("páginas:", n)
        for i, p in enumerate(pdf.pages, 1):
            ws = p.extract_words(); txt = p.extract_text() or ""; full += "\n" + txt
            plano_p = re.sub(r"\s+", " ", txt)
            fora = [w for w in ws if w["x1"] > p.width - ml + 1.5 or w["x0"] < ml - 1.5]
            inv = [w for w in ws if w["top"] < p.height - 16*MM < w["bottom"]]
            sob = []
            for x in range(len(ws)):
                A = ws[x]
                for y in range(x + 1, len(ws)):
                    B = ws[y]
                    ix = min(A["x1"], B["x1"]) - max(A["x0"], B["x0"])
                    iy = min(A["bottom"], B["bottom"]) - max(A["top"], B["top"])
                    if ix > 1.0 and iy > 2.0:
                        sob.append((A["text"], B["text"]))
            rod = (a.email in txt and M["empresa"] in plano_p and f"Página {i} / {n}" in txt
                   and f"{a.num} {a.rev}" in plano_p)
            print(f"p{i}: {len(ws)} palavras | fora da margem {len(fora)} | atravessa o rodapé {len(inv)} | "
                  f"sobreposições {len(sob)} | rodapé {'ok' if rod else 'FALHA'}")
            for w in fora:
                print("   fora:", w["text"])
            for s in sob:
                print("   sobreposição:", s)
            ok = ok and not (fora or inv or sob) and rod
        plano = re.sub(r"\s+", " ", full)
        for item in lista(a.valores):
            k, _, m = item.rpartition(":")
            k, m = (k, int(m)) if k else (item, 1)
            c = full.count(k)
            print(f"  {k}: {c}× (mín. {m}) {'ok' if c >= m else 'FALTA'}")
            ok = ok and c >= m
        for k in PROIB_PADRAO + lista(a.proibidos):
            if k in full:
                ok = False
                print("  PROIBIDO presente:", repr(k), [l for l in full.splitlines() if k in l][:3])
        for k in lista(a.assinaturas) + lista(a.presentes):
            if k not in plano:
                ok = False
                print("  AUSENTE:", k)
    print("RESULTADO:", "APROVADO" if ok else "REPROVADO")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
