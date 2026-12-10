"""Família de material de cada linha da consolidada (coluna «Família (aux.)», que o painel de orçamento agrupa), por regras
de DADO da obra, não por código (antes: familias_pm.py → familias_obrap2.py → familias_obrau.py, uma cópia por obra).

Regras (YAML da obra, apontado por `motor.familias_de`):
  predicados: {nome: CONDIÇÃO}                      condições com nome, para reusar (ex.: gas)
  arquivos:
    <A>: {ordem: [família, ...], regras: [{familia: F, se: CONDIÇÃO}, ...], padrao: F}
A primeira regra que casa decide; sem regra, `padrao`. CONDIÇÃO é um dict com UMA chave:
  desc_busca: regex (procura na descrição, minúscula) · desc_inicia_rx: regex no começo · desc_inicia: texto · desc_contem: texto
  ctx_inicia: texto (contexto = «disciplina · sistema» da 1ª linha no total, minúsculo) · ctx_contem: texto
  texto_busca: regex em «descrição contexto» · qualquer: [CONDIÇÃO, ...] · todas: [CONDIÇÃO, ...] · pred: nome
"""
import os
import re

import yaml


def carregar(ctx):
    f = (ctx.m or {}).get('familias_de')
    if not f:
        return None
    base = os.path.dirname(ctx.cfg.get('_arquivo') or '.')
    return yaml.safe_load(open(f if os.path.isabs(f) else os.path.join(base, f), encoding='utf-8'))


def casa(cond, d, c, P):
    (op, v), = cond.items()
    if op == 'qualquer':
        return any(casa(x, d, c, P) for x in v)
    if op == 'todas':
        return all(casa(x, d, c, P) for x in v)
    if op == 'pred':
        return casa(P[v], d, c, P)
    if op == 'desc_busca':
        return re.search(v, d) is not None
    if op == 'desc_inicia_rx':
        return re.match(v, d) is not None
    if op == 'desc_inicia':
        return d.startswith(v)
    if op == 'desc_contem':
        return v in d
    if op == 'ctx_inicia':
        return c.startswith(v)
    if op == 'ctx_contem':
        return v in c
    if op == 'texto_busca':
        return re.search(v, d + ' ' + c) is not None
    raise SystemExit(f'condição de família desconhecida: {op}')


def familia(R, A, desc, contexto=''):
    if not R or A not in (R.get('arquivos') or {}):
        return None
    d, c = (desc or '').lower(), (contexto or '').lower()
    cfg = R['arquivos'][A]; P = R.get('predicados') or {}
    for r in cfg.get('regras') or []:
        if casa(r['se'], d, c, P):
            return r['familia']
    return cfg.get('padrao')
