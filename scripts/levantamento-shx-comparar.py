"""Compara a leitura gerada (shx_para_leitura.py) com a leitura do Map, aresta a aresta e nó a nó.

Arestas: igualdade exata da lista de nomes ("3: N F | MLS: F F T" do Map vira "3 MLS" para comparar).
Divisões (grupo com vários circuitos): a leitura gerada tem de trazer a MESMA divisão condutor a condutor
("3: N F | MLS: F F T"); "3 MLS" sem divisão conta como manual.
Nós: o rótulo lido tem de aparecer no rótulo do Map ("1A" em "1A", "(4)" em "tomada (4) entrada", "QD-TIPO-1");
a altura lida (só quando há "h=" no desenho) tem de bater com `altura` ou com algum valor de `altura_por_circuito`.

Uso: python3 comparar_leitura.py leitura_shx_A.yaml leitura_A.yaml
"""
import sys

import yaml

gerada = yaml.safe_load(open(sys.argv[1]))
gab = yaml.safe_load(open(sys.argv[2]))


def normal(c):
    c = str(c)
    if ":" in c:
        return " ".join(p.split(":")[0].strip() for p in c.split("|"))
    return c.strip()


ok_a = tot_a = 0
div_ok = div_tot = 0
partes = lambda c: sorted((p.split(":")[0].strip(), sorted(p.split(":")[1].split())) for p in str(c).split("|"))
print("ARESTAS")
for aresta, esp in gab.get("circuitos_por_tracinho", {}).items():
    lido = gerada["circuitos_por_tracinho"].get(aresta)
    esp_n = [normal(c) for c in esp]
    if lido is None:
        print(f"  --  {aresta:10s} esperado={esp_n} (anotação fora do filtro de distância ou ausente)")
        continue
    tot_a += 1
    for k, c in enumerate(esp):
        if ":" in str(c):
            div_tot += 1
            auto = k < len(lido) and ":" in str(lido[k])
            certo = auto and partes(lido[k]) == partes(c)
            div_ok += certo
            if not certo:
                print(f"  DIV {aresta:10s} esperado={c!r} lido={lido[k] if k < len(lido) else None!r}"
                      + ("" if auto else " (manual)"))
    ok = [normal(c) for c in lido] == esp_n
    ok_a += ok
    if not ok:
        print(f"  ERR {aresta:10s} esperado={esp_n} lido={lido}")
extra = set(gerada["circuitos_por_tracinho"]) - set(gab.get("circuitos_por_tracinho", {}))
print(f"  acerto: {ok_a}/{tot_a}" + (f" · divisões automáticas iguais: {div_ok}/{div_tot}" if div_tot else "")
      + (f" · arestas só na leitura gerada: {sorted(extra)}" if extra else ""))

ok_r = tot_r = ok_h = tot_h = 0
print("NÓS")
for sid, g in gab.get("nos", {}).items():
    lido = gerada["nos"].get(sid)
    if not lido:
        continue
    rot_g = str(g.get("rotulo", ""))
    if lido.get("rotulo"):
        tot_r += 1
        r = lido["rotulo"]
        ok = r in rot_g.replace("-", "-") or (r.startswith("QD") and r.replace(" ", "-") in rot_g)
        ok_r += ok
        if not ok:
            print(f"  ERR rótulo {sid}: lido={r!r} Map={rot_g!r}")
    if lido.get("altura") is not None:
        tot_h += 1
        alturas = {g.get("altura")} | set((g.get("altura_por_circuito") or {}).values())
        ok = any(v is not None and abs(v - lido["altura"]) < 0.011 for v in alturas)
        ok_h += ok
        if not ok:
            print(f"  ERR altura {sid}: lido={lido['altura']} Map={sorted(x for x in alturas if x is not None)} ({rot_g})")
print(f"  rótulos: {ok_r}/{tot_r} · alturas: {ok_h}/{tot_h}")
print("AVISOS:", *gerada.get("avisos", []), sep="\n  ")
