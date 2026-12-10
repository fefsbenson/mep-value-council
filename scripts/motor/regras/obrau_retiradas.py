"""Obra U: trecho contado duas vezes (alimentador da ele-alim × frente dona da folha) — retirado da frente (YAML `dedup`), e as
fronteiras com a ele-alim declaradas pelo coordenador (YAML `regras_integracao.fronteiras_alim`). Igual ao integrador da R01.

Etapas (depois de `obrau_cabos_itens`, antes de `obrau_unidade`):
  obrau_retiradas   para cada «RETIRAR (ele-x)» dos arquivos de dedup: confere no registro de trechos da frente (json_l, json_calc,
                    pkl_cors) se ela já tirou; se ainda conta, tira os metros da linha de eletroduto da frente na mesma folha com o
                    mesmo material e Ø (instalação compatível; zona do trecho primeiro; a maior linha). Confere a soma declarada.
  obrau_fronteiras  se a ele-alim tem a linha do trecho e a frente soma, tira os metros declarados da maior linha da frente que casa"""
import collections
import json
import os
import pickle
import re

from motor.registro import etapa


def registro(ctx, fr, folha):
    """(contados, não contados, arquivo) do registro de trechos da frente; None se a frente não tem registro."""
    reg = ctx.cfg['dedup']['registro'].get(fr)
    if not reg:
        return None
    for pad in reg.get('arquivos') or [reg['arquivo']]:
        p = os.path.join(ctx.lev, pad.format(folha=folha))
        if not os.path.exists(p):
            continue
        if reg['tipo'] == 'json_l':
            d = json.load(open(p)); return ({str(t['trecho']) for t in d.get('trechos', [])}, {str(t['trecho']) for t in d.get('fronteira_alim', [])}, p)
        if reg['tipo'] == 'json_calc':
            ts = json.load(open(p)).get('trechos', [])
            return ({str(t['id']) for t in ts if not t.get('alimentador')}, {str(t['id']) for t in ts if t.get('alimentador')}, p)
        if reg['tipo'] == 'pkl_cors':
            cs = pickle.load(open(p, 'rb')).get('cors', [])   # registro da própria frente, na pasta congelada da obra
            return ({str(c['id']) for c in cs if c.get('unidade') != 'ALIMENTADOR'}, {str(c['id']) for c in cs if c.get('unidade') == 'ALIMENTADOR'}, p)
    return None


def zona_do_trecho(z):
    z = str(z or '')
    if z.upper().startswith('LJ') or z.lower() == 'comercial':
        return 'comercial'
    if re.match(r'^(AP)?\d{3}[A-F]?$', z, re.I):
        return 'residencial'
    return 'comum'


@etapa('obrau_retiradas')
def obrau_retiradas(ctx):
    D = ctx.cfg['dedup']; tol = float(D.get('tolerancia_m', 0.02)); pe = ctx.obrau['parse_eletroduto']
    por_fr = collections.defaultdict(list)
    for y in ctx.linhas:
        por_fr[y['frente']].append(y)
    soma, out = collections.defaultdict(float), []
    for dfile in D['arquivos']:
        for x in json.load(open(os.path.join(ctx.lev, dfile))):
            mm = re.match(r'RETIRAR \((ele-[a-z0-9]+)\)$', str(x.get('decisao') or ''))
            if not mm or mm.group(1) == 'ele-alim':
                continue
            fr, folha = mm.group(1), str(x['folha']); tid = str(x.get('trecho_frente') or '::').split(':')[-1]
            met = float(x.get('metros_trecho_frente') or 0); soma[(fr, folha)] += met
            reg = registro(ctx, fr, folha)
            if reg is None:
                ok = True
            elif tid in reg[1] and tid not in reg[0]:
                ok = False   # a frente já retirou
            elif tid in reg[0]:
                ok = True
            else:
                ok = False; ctx.falha(fr, 'trecho a retirar não encontrado no registro da frente', x.get('trecho_frente'))
            r = {'frente': fr, 'folha': folha, 'trecho': x.get('trecho_frente'), 'metros': met, 'retirado': 0.0}
            if ok:
                cls = str(x.get('classe_frente') or '')
                for pad, rep in D.get('classe_trocar', []):
                    cls = re.sub(pad, rep, cls)
                e = pe(cls); zt = zona_do_trecho(x.get('zona_frente'))
                cand = [y for y in por_fr.get(fr, []) if y['prancha'].endswith('-' + folha) and y['unid'] == 'm' and y['metodo'] != 'estimado (não desenhado)'
                        and e is not None and pe(y['item']) is not None and pe(y['item'])[:2] == e[:2] and (e[2] is None or pe(y['item'])[2] == e[2])]
                cz = [y for y in cand if y['zona'] == zt] or cand
                alvo = max(cz, key=lambda y: (y['qtd'], y['idx'])) if cz else None
                if alvo is None or alvo['qtd'] + tol < met:
                    ctx.falha(fr, 'trecho a retirar sem linha de eletroduto correspondente', f"{folha} {x.get('classe_frente')}")
                else:
                    tira = min(met, alvo['qtd'])
                    alvo['qtd'] = round(alvo['qtd'] - tira, 6); alvo['retirada'] = round(alvo.get('retirada', 0) + tira, 6); r['retirado'] = tira
            out.append(r)
    for fr, fol in D['declarado'].items():
        for folha, dec in fol.items():
            got = round(soma.get((fr, str(folha)), 0.0), 3)
            if abs(got - float(dec)) > tol:
                ctx.falha(fr, 'retirada declarada ≠ soma dos trechos RETIRAR do arquivo', f'{folha}: declarado {dec} × arquivo {got}')
    ctx.correcoes.append({'id': 'obrau_retiradas', 'acao': 'trechos em dobro retirados da frente (dedup ele-alim)', 'trechos': len(out),
                          'metros': round(sum(r['retirado'] for r in out), 4), 'delta': -round(sum(r['retirado'] for r in out), 4)})


@etapa('obrau_fronteiras')
def obrau_fronteiras(ctx):
    tirado = 0.0
    for f in (ctx.cfg.get('regras_integracao') or {}).get('fronteiras_alim') or []:
        alim = [y for y in ctx.linhas if y['frente'] == 'ele-alim' and y['prancha'] == f['prancha'] and re.search(f['alim_regex'], str(y['item_raw']))]
        if alim and f['a_frente_soma']:
            cand = [y for y in ctx.linhas if y['frente'] == f['frente'] and y['prancha'] == f['prancha'] and re.search(f['item_frente_regex'], str(y['item_raw']))
                    and y['zona'] == f.get('zona', y['zona']) and y['qtd'] >= f['metros_frente']]
            if cand:
                a = max(cand, key=lambda y: y['qtd']); a['qtd'] = round(a['qtd'] - f['metros_frente'], 6)
                a['retirada'] = round(a.get('retirada', 0) + f['metros_frente'], 6); tirado += f['metros_frente']
            else:
                ctx.falha(f['frente'], 'fronteira com a ele-alim: linha da frente não achada', f['assunto'])
        else:
            ctx.falha(f['frente'], 'fronteira com a ele-alim a conferir (nada retirado)', f['assunto'])
    ctx.correcoes.append({'id': 'obrau_fronteiras', 'acao': 'fronteiras com a ele-alim', 'metros': tirado, 'delta': -tirado})
