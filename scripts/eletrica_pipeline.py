# -*- coding: utf-8 -*-
"""eletrica_pipeline — roda o *projetar-eletrica de ponta a ponta, do zero, e fecha com os PORTÕES.

Ordem (do projeto-eletrica.json, chave "pipeline": [[pasta, comando], ...]):
  0. entrada mínima (eletrica_entrada): com item bloqueante "a_confirmar", PARA e devolve a lista — não desenha;
  1. base da arquitetura → geolocalização → F2 → F3 → F4 → F6 → F5 → numeração dos trechos → F8 material →
     folhas (desenhar.py) → entrega (memorial, planilha, PDF único);
  2. portões (eletrica_portoes): relatório aprovado/reprovado; código 1 se algum vermelho.
Placeholders nos comandos: {rev}, {pdf_arquitetura} (do projeto-eletrica.json).

Uso, na pasta eletrico/ do projeto:  python3 <squad>/scripts/eletrica_pipeline.py
"""
import json, os, subprocess, sys, time

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import eletrica_entrada as EN      # noqa: E402


def numerar_trechos(rotas="f5_rotas.json", saida="F7-desenho/f7_trechos.json", estavel=False):
    """T01… em ordem fixa: subida do quadro (Q:), troncos (T:) e ramais (R:), cada grupo em ordem alfabética.
    estavel=True (projeto-eletrica.json: "numeracao_trechos": "estavel"): revisão sobre projeto já entregue — os trechos
    que já tinham etiqueta ficam com ela e os novos recebem os números seguintes (ninguém é renumerado)."""
    rot = json.load(open(rotas))
    ks = [k for k in rot if k != "_hubs"]
    ordem = sorted(k for k in ks if k.startswith("Q:")) + sorted(k for k in ks if k.startswith("T:")) + sorted(k for k in ks if k.startswith("R:"))
    if estavel and os.path.exists(saida):
        ant = {k: v for k, v in json.load(open(saida)).items() if k in ks}
        prox = max([int(v[1:]) for v in ant.values()] or [0]) + 1
        num = dict(ant)
        for k in ordem:
            if k not in num:
                num[k] = f"T{prox:02d}"; prox += 1
        json.dump(num, open(saida, "w"), ensure_ascii=False, indent=0)
        return len(num)
    json.dump({k: f"T{n:02d}" for n, k in enumerate(ordem, 1)}, open(saida, "w"), ensure_ascii=False, indent=0)
    return len(ordem)


def rodar(pasta="."):
    os.chdir(pasta)
    raiz = os.getcwd()
    pj = json.load(open("projeto-eletrica.json", encoding="utf-8"))
    if EN.conferir("entrada-projeto.yaml"):
        print("PARADO: entrada mínima incompleta — devolver a lista acima ao operador (não desenhar).")
        return False
    for pasta_c, cmd in pj["pipeline"]:
        t0 = time.time()
        os.chdir(os.path.join(raiz, pasta_c))
        if cmd == "@numerar_trechos":
            n = numerar_trechos(os.path.join(raiz, "f5_rotas.json"), os.path.join(raiz, "F7-desenho", "f7_trechos.json"),
                                estavel=pj.get("numeracao_trechos") == "estavel")
            print(f"[ok] numeração dos trechos: {n}")
            continue
        c = os.path.expanduser(cmd.format(rev=pj["revisao"], pdf_arquitetura=os.path.expanduser(pj.get("pdf_arquitetura", ""))))
        r = subprocess.run(c, shell=True, capture_output=True, text=True)
        print(f"[{'ok' if r.returncode == 0 else 'ERRO'}] {pasta_c}: {cmd}  ({time.time() - t0:.0f} s)")
        if r.returncode:
            print(r.stdout[-1500:], r.stderr[-2500:])
            return False
    os.chdir(raiz)
    import eletrica_portoes as PT
    return PT.rodar(raiz)


if __name__ == "__main__":
    sys.exit(0 if rodar(sys.argv[1] if len(sys.argv) > 1 else ".") else 1)
