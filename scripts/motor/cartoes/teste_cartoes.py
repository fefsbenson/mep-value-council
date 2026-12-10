# -*- coding: utf-8 -*-
"""Autoteste do esquema e do crivo dos cartões (casos fixos; validador precisa acusar o ruim e aceitar o bom).

Casos: cartão bom passa; sem prova, sem citação, divergência com 1 fonte, divergência só com a lista do projetista, retirado
sem marca, ajuste sem marca, código fora de sequência, ordem de efeito trocada, crivo com «sem efeito» — cada um com o seu ERRO.
Os dois validadores (jsonschema, quando instalado, e o interno) precisam dar o mesmo veredito em cada caso.
Uso: python scripts/motor/cartoes/teste_cartoes.py   (sai com 1 se algum caso não se comportar como esperado)
"""
import copy
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import esquema as ESQ  # noqa: E402

BOM = {
    "id": "AC-HID-01", "disciplina": "HID", "origens": ["HTA-17"], "pranchas": ["HID 0202 R01"],
    "titulo": "Apartamento tipo: planta e isométrico dão Ø25 e Ø20 ao mesmo trecho",
    "texto": {"constatacao": "A planta dá \"Ø25\" e o isométrico dá \"Ø20\" ao mesmo trecho.", "onde": "HID 0202 R01; HID 0302 R01",
              "por_que_importa": "O diâmetro comprado muda conforme a folha adotada.", "entrega": "Definir o diâmetro do trecho."},
    "efeito_levantamento": {"classe": "confirmacao", "texto": "O levantamento adota o detalhe (Ø20).", "registro": "Planilha de Água Fria · consideração 3"},
    "prova": {"citacoes": [{"texto": "Ø25", "folha": "HID 0202 R01"}],
              "recortes": [{"caminho": __file__, "folha": "HID 0202 R01", "legenda": "HID 0202 R01 — trecho com \"Ø25\"", "regiao": None}]},
    "fontes": [{"tipo": "planta", "documento": "HID 0202 — planta tipo"}, {"tipo": "isometrico", "documento": "HID 0302 — isométrico"}],
    "crivo": {"escopo": "sim: água fria", "falha": "divergência: planta Ø25 e isométrico Ø20", "leitura": "HID 0202 e HID 0302",
              "efeito": "compatibilização: o projetista corrige", "tipo": "divergencia"},
    "pacote": "HID", "decisao": {"acao": "mantem", "marca": None, "anotacao": "mantido sem marcação do operador"}}


def caso(nome, mut, espera_erro):
    c = copy.deepcopy(BOM)
    mut(c)
    vered = {}
    for motor in ("interno", "jsonschema"):
        try:
            vered[motor] = bool(ESQ.validar_cartao(c, motor=motor))
        except ImportError:
            pass
    ok = all(v == espera_erro for v in vered.values()) and len(set(vered.values())) == 1
    return ok, f"{'ok   ' if ok else 'FALHA'} {nome}: erro={vered}"


def setp(caminho, valor):
    def f(c):
        o = c
        for k in caminho[:-1]:
            o = o[k]
        if valor is KeyError:
            del o[caminho[-1]]
        else:
            o[caminho[-1]] = valor
    return f


CASOS = [
    ("cartão bom", lambda c: None, False),
    ("sem prova", setp(["prova"], KeyError), True),
    ("sem citação", setp(["prova", "citacoes"], []), True),
    ("sem recorte", setp(["prova", "recortes"], []), True),
    ("divergência com 1 fonte", setp(["fontes"], [{"tipo": "planta", "documento": "HID 0202"}]), True),
    ("divergência só com a lista do projetista", setp(["fontes"], [{"tipo": "lista_projetista", "documento": "lista A"},
                                                                   {"tipo": "lista_projetista", "documento": "lista B"}]), True),
    ("divergência lista + 1 desenho", setp(["fontes"], [{"tipo": "lista_projetista", "documento": "lista"},
                                                        {"tipo": "planta", "documento": "HID 0202"}]), True),
    ("crivo com «sem efeito»", setp(["crivo", "efeito"], "sem efeito"), True),
    ("crivo fora de escopo", setp(["crivo", "escopo"], "não: cabeamento"), True),
    ("ajuste sem marca", setp(["decisao"], {"acao": "ajusta", "marca": None, "anotacao": "squad ajustou"}), True),
    ("retirado sem marca", lambda c: c.update(id="HTA-17", decisao={"acao": "retira", "marca": None, "anotacao": "refiltro"}, motivo="critério"), True),
    ("retirado com marca", lambda c: c.update(id="HTA-17", decisao={"acao": "retira", "marca": "A07", "anotacao": "pedido A07"}, motivo="A07"), False),
    ("documento ausente sem prova", setp(["crivo", "tipo"], "documento_ausente"), True),
    ("id fora do padrão", setp(["id"], "HID-1"), True),
]


def main():
    falhas = 0
    for nome, mut, esp in CASOS:
        ok, msg = caso(nome, mut, esp)
        falhas += not ok
        print(msg)
    # ordem e sequência (conferência fora do esquema)
    a, b = copy.deepcopy(BOM), copy.deepcopy(BOM)
    b["id"] = "AC-HID-03"
    e1, _, _ = ESQ.conferir({"cartoes": [a, b]}, ler_imagens=False)
    b["id"] = "AC-HID-02"; a["efeito_levantamento"]["classe"] = "sem_efeito"
    e2, _, _ = ESQ.conferir({"cartoes": [a, b]}, ler_imagens=False)
    for nome, e in (("código fora de sequência", e1), ("ordem do efeito trocada", e2)):
        ok = any("sequência" in x or "ordem" in x for x in e)
        falhas += not ok
        print(f"{'ok   ' if ok else 'FALHA'} {nome}: {e[:1]}")
    # crivo da squad com o cartão bom e um retirado sem marca
    r = copy.deepcopy(BOM); r.update(id="HTA-09", decisao={"acao": "retira", "marca": None, "anotacao": "refiltro"}, motivo="critério: sem efeito")
    man, ret, _ = ESQ.rodar_crivo({"cartoes": [copy.deepcopy(BOM), r]})
    ok = not man and len(ret) == 1
    falhas += not ok
    print(f"{'ok   ' if ok else 'FALHA'} crivo: bom passa, retirado sem marca acusado ({man}, {ret})")
    print("autoteste:", "OK" if not falhas else f"{falhas} FALHA(S)")
    sys.exit(1 if falhas else 0)


if __name__ == "__main__":
    main()
