# -*- coding: utf-8 -*-
"""eletrica_entrada — ENTRADA MÍNIMA do *projetar-eletrica (antes da F1). Lê entrada-projeto.yaml (modelo em
templates/entrada-projeto-eletrico.yaml) e devolve os itens bloqueantes ainda "a_confirmar". Com algum, a task PARA e
devolve a lista ao operador, sem desenhar.

Uso:  python3 eletrica_entrada.py [entrada-projeto.yaml]   → código 0 (pode desenhar) ou 1 (parar; lista impressa)
"""
import sys
import yaml

SITUACOES = ("recebido", "premissa_declarada", "a_confirmar")


def conferir(path="entrada-projeto.yaml", imprimir=True):
    d = yaml.safe_load(open(path, encoding="utf-8"))
    abertos, invalidos = [], []
    for it in d["itens"]:
        s = it.get("situacao")
        if s not in SITUACOES:
            invalidos.append(it["id"])
        elif it.get("bloqueante") and s == "a_confirmar":
            abertos.append(it["id"])
        elif s in ("recebido", "premissa_declarada") and not str(it.get("fonte", "")).strip():
            invalidos.append(f"{it['id']} sem fonte")
    if imprimir:
        for it in d["itens"]:
            marca = "PARA" if it["id"] in abertos else ("?" if it["id"] in invalidos else "ok")
            print(f"[{marca:4}] {it['id']} · {it['situacao']:<18} · {it['item']}")
            if it["id"] in abertos:
                print(f"        pergunta: {it['pergunta']}")
        print(f"entrada: {len(abertos)} bloqueante(s) em aberto {abertos} · inválidos {invalidos}")
    return abertos + invalidos


if __name__ == "__main__":
    sys.exit(1 if conferir(sys.argv[1] if len(sys.argv) > 1 else "entrada-projeto.yaml") else 0)
