"""Registro único das extensões do motor: tipos de correção, etapas e ganchos (um módulo só, importado pelo núcleo e pelos
plugins de scripts/motor/regras/, para que todos registrem no mesmo lugar, rode a esteira por onde rodar).

Uso num plugin:  from motor.registro import regra, etapa, gancho
"""
import collections

REGRAS = {}
ETAPAS = {}
GANCHOS = collections.defaultdict(dict)   # ponto → nome → função


def regra(nome):
    def dec(f):
        REGRAS[nome] = f
        return f
    return dec


def etapa(nome):
    def dec(f):
        ETAPAS[nome] = f
        return f
    return dec


def gancho(ponto, nome):
    def dec(f):
        GANCHOS[ponto][nome] = f
        return f
    return dec


def ganchos(ctx, ponto):
    """Os ganchos do ponto que a obra ligou, na ordem de `motor.ganchos`. Gancho ligado sem módulo para a esteira."""
    ligados = ctx.m.get('ganchos') or []
    desconhecidos = [n for n in ligados if not any(n in GANCHOS[p] for p in list(GANCHOS))]
    if desconhecidos:
        raise SystemExit(f"PARADO: gancho(s) ligado(s) na obra sem módulo no motor: {desconhecidos}")
    for nome in ligados:
        f = GANCHOS[ponto].get(nome)
        if f is not None:
            yield f
