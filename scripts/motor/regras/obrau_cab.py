"""Obra U: memorial de cabos (CAB) no motor, como o gerador da obra na R01 (obra-u/levantamento/r00/integracao/cabos_r00.py,
inalterado desde 19/11) e a frente de preços (precos/ele/cabos.py → precos_cabos.json, 18/11).

Por que não pelo scripts/motor/cabos.py: no Obra U a família vem de regex da especificação com padrão por frente, o local fora da lista
cai no local padrão da frente, os circuitos do QDC-D da ele-d2 saem (dono ele-d1), as SOBRAS (0,50 m por condutor por ponta de quadro,
pontas do alimentador = 2) ENTRAM no consolidado, e o preço é pago pela COMPRA (perda + rolo), não pela quantidade levantada.

O CAB passa pelo caminho dos itens do núcleo (uma linha por circuito × função, unid m, mult = repetições; sobras por local ×
especificação × bitola × função, mult 1) — a descrição é a da coluna «Descrição» do Consolidado de compra entregue. Um nome, vários
pontos (a obra liga `obrau_cab` em `motor.etapas` e em `motor.ganchos`):
  etapa obrau_cab          lê os cabos_*.json congelados e monta as linhas do CAB (contas do memorial: Σ trechos com 4 casas × repetições)
  chave_folha              uma coluna por linha (nada se junta numa célula)
  pos_linha                tira o arredondamento de 2 casas da célula (o memorial grava os trechos com 4 casas)
  preco                    preço de precos_cabos.json por especificação × bitola × função
  pos_consolidada          compra = ⌈levantado × (1 + perda)⌉ ao rolo até `rolo_ate_mm2`, metro inteiro acima; Total (R$) = compra × preço;
                           compra conferida contra a do JSON de preços (diferença vai a ctx.achados)
  ler_entregue (provar)    lê a aba «Consolidado de compra» entregue (Descrição e Unid. nas colunas auxiliares)
Configuração (camada): `motor.obrau_cab` {arquivo: CAB, precos: <json>, perda: 0.10, rolo_m: 100, rolo_ate_mm2: 10}."""
import collections
import glob
import json
import math
import os
import re

from motor.registro import etapa, gancho

FUN = [('fase', 'trechos_fase', 'fase_mm2'), ('neutro', 'trechos_neutro', 'neutro_mm2'), ('terra', 'trechos_terra', 'terra_mm2'),
       ('retorno', 'retornos', 'retorno_mm2')]


def _cfg(ctx):
    return ctx.m.get('obrau_cab') or {}


def _eh_cab(ctx, A):
    return bool(_cfg(ctx)) and A == _cfg(ctx).get('arquivo', 'CAB')


def num(v):
    try:
        x = float(v); return x if x == x else None
    except (TypeError, ValueError):
        return None


def lista(v):
    if v is None:
        return [], None
    if isinstance(v, (int, float)):
        return ([float(v)] if v else []), 'número solto em vez de lista'
    if not isinstance(v, list):
        return [], f'tipo {type(v).__name__}'
    out, prob = [], None
    for t in v:
        if isinstance(t, list):
            prob = 'lista aninhada'; out += [float(u) for u in t if num(u)]
        elif num(t) is None:
            prob = 'valor não numérico'
        elif float(t):
            out.append(float(t))
    return out, prob


def _limpa(cfg, t):
    t = str(t or '')
    t = re.sub(r'inferid([oa]s?)', r'estimad\1', t, flags=re.I).replace('?', '').replace('->', '→')
    for rx in cfg.get('tokens_proibidos') or []:
        t = re.sub(rx, '', t)
    return re.sub(r'\s{2,}', ' ', t).strip(' ;·,—-')


def _quadro(origem):
    t = str(origem or '').strip()
    t = re.split(r'\s*\(', t)[0].strip(); t = re.sub(r'^QD\s+', '', t)
    return t or 'não identificado'


def _familia(C, fr, esp):
    for pad, fam in C['familias']:
        if re.search(pad, str(esp or ''), re.I):
            return fam
    return C['familia_padrao_frente'].get(fr)


def _metros_formula(v):
    """O que a célula «=(t1+t2+…)*J» do memorial vale por repetição (trechos com 4 casas; fórmula longa vira o total com 4 casas)."""
    s = '(' + '+'.join(repr(round(t, 4)) for t in v) + ')'
    return sum(round(t, 4) for t in v) if len(s) < 6000 else round(sum(v), 4)


def desc_compra(C, esp, b, fn):
    return f"Cabo de cobre {esp} {b:g} mm² — {C['cores'][fn].lower()} ({fn})".replace('.', ',')


@etapa('obrau_cab')
def obrau_cab(ctx):
    cfg = ctx.cfg; NC = _cfg(ctx); A = NC.get('arquivo', 'CAB'); C = cfg['cabos']; R = cfg['regras_integracao']
    LOCAIS = cfg['contrato']['locais']; ZONAS = cfg['zonas']
    pula, sb = R['qdcd']['frente_fora'], R['sobras']
    lin, perdidos, fora_qdcd = [], 0, 0
    for fr in cfg['arquivos'][A]['frentes']:
        arqs = [a for a in sorted(glob.glob(os.path.join(ctx.lev, fr, 'cabos_*.json'))) if not re.search(r'superado|fronteira', a)]
        if not arqs:
            ctx.falha(fr, 'sem cabos_*.json', fr); continue
        for arq in arqs:
            d = json.load(open(arq, encoding='utf-8')); d = d if isinstance(d, list) else (d.get('circuitos') or d.get('cabos') or [])
            for i, x in enumerate(d):
                fam = _familia(C, fr, x.get('especificacao'))
                if fam is None:
                    ctx.falha(fr, 'cabos: especificação sem família de compra', x.get('especificacao')); continue
                q = _limpa(cfg, _quadro(x.get('origem'))) or 'não identificado'
                if fr == pula and q.startswith('QDC-D'):   # QDC-D: dono é a ele-d1
                    fora_qdcd += 1; continue
                loc = x.get('local')
                if loc not in LOCAIS:
                    ctx.falha(fr, 'cabos: local fora da lista (local padrão da frente)', f"{loc!r} · {x.get('circ')}")
                    loc = C['local_padrao_frente'].get(fr)
                    if not loc:
                        perdidos += 1; continue
                rep = num(x.get('repeticoes'))
                if rep is None or rep <= 0:
                    ctx.falha(fr, 'cabos: repetições não numéricas (adotado 1)', x.get('circ')); rep = 1.0
                y = {'frente': fr, 'idx': f'{os.path.basename(arq)}#{i}', 'local': loc, 'zona': x.get('zona') if x.get('zona') in ZONAS else '—',
                     'prancha': str(x.get('prancha') or ''), 'esp': C['texto_familia'][fam][0], 'rep': rep, 'tipo': str(x.get('tipo') or ''),
                     'n_fases': num(x.get('n_fases')) or 1, 'n_paralelo': num(x.get('n_paralelo')) or 1, 'cpf': x.get('condutores_por_funcao') or {}}
                funs = {}
                for fn, kt, kb in FUN:
                    vals, prob = lista(x.get(kt))
                    if prob:
                        ctx.falha(fr, f'cabos fora do formato R40.8 ({prob})', f"{x.get('circ')} {kt}")
                    b = num(x.get(kb))
                    if sum(vals) > 0 and b is None:
                        ctx.falha(fr, 'cabos: metros sem bitola (fora do memorial)', f"{x.get('circ')} {fn}"); perdidos += 1; vals = []
                    if vals:
                        funs[fn] = ([round(v, 4) for v in vals], b)
                if funs:
                    y['funs'] = funs; lin.append(y)
    # linhas do memorial (circuito × função) e sobras (0,50 m por condutor por ponta, somadas por local × especificação × bitola × função)
    novas, sobras = [], collections.defaultdict(float)
    for y in lin:
        pontas = sb['pontas_alimentador'] if y['tipo'].startswith('Alimentador') else sb['pontas_circuito']
        for fn, (vals, b) in y['funs'].items():
            d = desc_compra(C, y['esp'], float(b), fn)
            novas.append({'frente': y['frente'], 'idx': y['idx'], 'disciplina': 'Elétrica', 'sistema': 'Cabos', 'sistema_frente': 'Cabos',
                          'local': y['local'], 'torres': '—', 'torres_set': frozenset(), 'zona': y['zona'], 'prancha': y['prancha'],
                          'folha_titulo': '', 'mult': y['rep'], 'item': d, 'item_raw': d, 'unid': 'm', 'qtd': _metros_formula(vals), 'obs': '',
                          'metodo': None, 'confianca': None, 'arq': A, 'fora': None, 'cab_chave': (y['esp'], float(b), fn)})
            cond = num(y['cpf'].get(fn)) or ({'fase': y['n_fases']}.get(fn, 1) * y['n_paralelo'])
            sobras[(y['local'], y['esp'], float(b), fn)] += round(sb['m_por_condutor'] * cond * pontas * y['rep'], 4)
    for (loc, esp, b, fn), m in sobras.items():
        d = desc_compra(C, esp, b, fn)
        novas.append({'frente': 'sobras', 'idx': f'sobra {loc} {esp} {b:g} {fn}', 'disciplina': 'Elétrica', 'sistema': 'Cabos', 'sistema_frente': 'Cabos',
                      'local': loc, 'torres': '—', 'torres_set': frozenset(), 'zona': '—', 'prancha': '—', 'folha_titulo': '', 'mult': 1.0,
                      'item': d, 'item_raw': d, 'unid': 'm', 'qtd': round(m, 4), 'obs': '', 'metodo': 'adotado (regra)', 'confianca': None,
                      'arq': A, 'fora': None, 'cab_chave': (esp, b, fn)})
    for k, x in enumerate(novas):
        x['_cab_n'] = k
    ctx.linhas += novas
    ctx.correcoes.append({'id': 'obrau_cab', 'acao': 'memorial de cabos do Obra U (circuito × função + sobras no total)', 'circuitos': len(lin),
                          'linhas': len(novas), 'sobras_m': round(sum(sobras.values()), 4), 'qdcd_fora': fora_qdcd, 'perdidos': perdidos, 'delta': 0})


@gancho('chave_folha', 'obrau_cab')
def _chave(ctx, x, local):
    return (x['prancha'], x['mult'], f"cab#{x['_cab_n']}") if '_cab_n' in x and _eh_cab(ctx, x['arq']) else None


@gancho('pos_linha', 'obrau_cab')
def _linha(ctx, A, local, la):
    if not _eh_cab(ctx, A):
        return
    tot = sum(q * k[1] for k, q in la['celulas'].items())
    for c in list(la['valores']):
        la['valores'][c] = tot


def _precos(ctx):
    if getattr(ctx, '_obrau_cab_precos', None) is None:
        J = json.load(open(ctx.cam(_cfg(ctx)['precos']), encoding='utf-8'))
        ctx._obrau_cab_precos = {(x['especificacao'], float(x['bitola_mm2']), x['funcao']): x for x in J['linhas']}
        C = ctx.cfg['cabos']
        ctx._obrau_cab_desc = {desc_compra(C, e, b, f): (e, b, f) for (e, b, f) in ctx._obrau_cab_precos}
    return ctx._obrau_cab_precos


@gancho('preco', 'obrau_cab')
def _preco(ctx, A, desc, unid):
    if not _eh_cab(ctx, A):
        return None
    P = _precos(ctx); k = ctx._obrau_cab_desc.get(desc)
    if k is None:
        ctx.achados.append(f'{A}: cabo sem preço: {desc}'); return None
    return {'preco_unit': round(float(P[k]['preco_unit']), 2), 'origem': 'precos_cabos'}


@gancho('pos_consolidada', 'obrau_cab')
def _consolidada(ctx, A, linhas):
    if not _eh_cab(ctx, A):
        return
    NC = _cfg(ctx); P = _precos(ctx)
    for lin in linhas:
        k = ctx._obrau_cab_desc.get(lin['desc'])
        if k is None or lin.get('preco_unit') is None:
            continue
        m = lin['total'] * (1 + NC['perda'])
        compra = math.ceil(round(m, 6) / NC['rolo_m']) * NC['rolo_m'] if k[1] <= NC['rolo_ate_mm2'] else math.ceil(round(m, 6))
        if compra != P[k]['compra_m']:
            ctx.achados.append(f"{A}: compra calculada {compra} m × JSON de preços {P[k]['compra_m']} m: {lin['desc']}")
        lin['levantado_m'] = lin['total']; lin['compra_m'] = compra
        lin['preco_total'] = compra * lin['preco_unit']


@gancho('ler_entregue', 'obrau_cab')
def _ler(ctx, A, xlsx):
    if not _eh_cab(ctx, A):
        return None
    import openpyxl
    wb = openpyxl.load_workbook(xlsx, read_only=True, data_only=True)
    ws = wb['Consolidado de compra']
    cab, out, tg = None, collections.OrderedDict(), None
    for row in ws.iter_rows(values_only=True):
        if cab is None:
            if row and str(row[0] or '').strip() == 'Especificação':
                cab = [str(c or '').strip() for c in row]
            continue
        r = dict(zip(cab, row))
        d, u = r.get('Descrição'), r.get('Unid.')
        if isinstance(d, str) and d.strip().upper() == 'TOTAL GERAL':
            tg = r.get('Total (R$)')
        if isinstance(d, str) and u not in (None, '') and d.strip().upper() != 'TOTAL GERAL':
            out[(d, str(u))] = r
    wb.close()
    return cab, out, tg
