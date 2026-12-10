"""Obra U: cabos de frente que viram ITEM da planilha da disciplina (YAML `cabos_como_itens`), em vez de irem ao memorial de cabos.

Etapa `obrau_cabos_itens` (depois de `obrau_itens`). Dois modos, como o integrador da obra (integrar_r00.py da R01):
  laco               (PCI) um registro do cabos_<frente>.json = uma linha: qtd = trechos_fase (comprimento do cabo de 4 vias,
                     multiplicador 1), mult = repeticoes, local e zona do registro, descrição pela regra (seção lida na especificação
                     ou a adotada); prancha = 1º código do campo (faixas «002…014 + 042» expandidas) que a frente usa no local
  por_especificacao  (FOT) uma linha por registro × função com metros (bitola da função); sobras declaradas pela frente em linha própria
Linhas sem local/zona válidos, sem número ou com zero ficam de fora (e listadas), como no integrador."""
import collections
import glob
import json
import os
import re

from motor.registro import etapa


FUN_CABO = [('fase', 'trechos_fase', 'fase_mm2'), ('neutro', 'trechos_neutro', 'neutro_mm2'), ('terra', 'trechos_terra', 'terra_mm2'),
            ('retorno', 'retornos', 'retorno_mm2')]


def num(v):
    try:
        x = float(v); return x if x == x else None
    except (TypeError, ValueError):
        return None


def soma_trechos(v):
    if v is None or isinstance(v, (int, float)):
        return num(v)
    return sum(num(u) or 0 for t in v for u in (t if isinstance(t, list) else [t])) if isinstance(v, list) else num(v)


def expandir_pranchas(campo):
    out, pre, faixa = [], None, False
    for t in re.findall(r'\d{3}-[A-Z]{3}-P[A-Z]-\d{3}(?:-[A-Z0-9]+)?|\bP[A-Z]\b|\d{3}|…|\.\.\.', str(campo or '')):
        if len(t) > 3 and t[3] == '-':
            pre, faixa = t[:11], False; out.append(t)
        elif re.fullmatch(r'P[A-Z]', t):
            if pre:
                pre, faixa = pre[:8] + t + '-', False
        elif t in ('…', '...'):
            faixa = True
        elif pre:
            if faixa and out:
                a = int(re.search(r'-(\d{3})(?:-[A-Z0-9]+)?$', out[-1]).group(1)); out += [f'{pre}{n:03d}' for n in range(a + 1, int(t) + 1)]
            else:
                out.append(pre + t)
            faixa = False
    return out


def bitola_txt(b):
    return f'{b:g}'.replace('.', ',')


def espec_cabo(tipo, bitola):
    t = re.sub(r"\s*(?:—\s*)?\(?'[^']*'\)?\s*$", '', str(tipo or '').strip())
    t = re.sub(r',?\s*\d+(?:[.,]\d+)?\s*mm²', '', t).strip(' ,;—-')
    return f'{t}, {bitola_txt(bitola)} mm²'


def _arquivos(ctx, fr):
    return [a for a in sorted(glob.glob(os.path.join(ctx.lev, fr, 'cabos_*.json'))) if not re.search(r'superado|fronteira', os.path.basename(a))]


def _registros(arq):
    d = json.load(open(arq, encoding='utf-8'))
    return d if isinstance(d, list) else (d.get('circuitos') or d.get('cabos') or [])


@etapa('obrau_cabos_itens')
def obrau_cabos_itens(ctx):
    N = ctx.obrau; cfg = ctx.cfg; LOCAIS, ZONAS = cfg['locais'], cfg['zonas']
    novas, res = [], {}
    for fr in sorted(N['CI_FR']):
        CI = N['CI_FR'][fr]; arq_pl = N['ARQ_FR'][fr]; vista = N['vista'].get(fr, [])
        itens_fr = [x for x in ctx.linhas if x['frente'] == fr]
        arqs = _arquivos(ctx, fr)
        if not arqs:
            ctx.falha(fr, 'sem cabos_*.json (cabo como item sem registro nesta rodada)', fr); continue
        k = [len(vista)]
        def linha(arq, j, item, unid, met, loc, zon, pr, ft, q, m, sistema, extra=None, sem_bitola=False):
            y = {'frente': fr, 'idx': k[0], 'origem': arq, 'registro': j, 'disciplina': CI['disciplina'], 'sistema': sistema,
                 'sistema_frente': sistema, 'local': loc, 'torres': '—', 'torres_set': frozenset(), 'zona': zon, 'prancha': pr,
                 'folha_titulo': ft, 'mult': m, 'item_raw': item, 'unid': unid, 'qtd': q, 'obs': '', 'metodo': met,
                 'confianca': CI['confianca'], 'arq': arq_pl, 'fora': None, 'cabo': extra or {}}
            k[0] += 1
            motivo = None
            if loc not in LOCAIS: motivo = 'local fora da lista'
            elif zon not in ZONAS: motivo = 'sem zona'
            elif sem_bitola: motivo = 'cabo sem bitola'
            elif q is None or m is None or m <= 0: motivo = 'qtd/mult inválido'
            elif q < 0: motivo = 'qtd negativa'
            elif q == 0: motivo = 'quantidade zero'
            if motivo:
                if motivo != 'quantidade zero':
                    ctx.falha(fr, f'cabo como item: {motivo}', f'{arq} #{j}')
                return
            y['item'] = N['descrever'](arq_pl, fr, item, met)
            novas.append(y)
        if CI.get('modo') == 'por_especificacao':
            ref = {}
            for arq in arqs:
                for j, x in enumerate(_registros(arq)):
                    met = x.get('metodo') if x.get('metodo') in cfg['contrato']['metodos'] else CI['metodo_padrao']
                    pr = str(x.get('prancha') or ''); tt = collections.Counter(y['folha_titulo'] for y in vista if y['prancha'] == pr)
                    ft = x.get('folha_titulo') or (tt.most_common(1)[0][0] if tt else 'Cabos')
                    ref.setdefault((x.get('grupo'), x.get('local')), (x.get('zona'), pr, ft))
                    sis = CI['sistema_por_grupo'].get(x.get('grupo'), CI['sistema_padrao'])
                    for fun, kt, kb in FUN_CABO:
                        q = soma_trechos(x.get(kt))
                        if not q:
                            continue
                        bit = num(x.get(kb)); item = espec_cabo(x.get('tipo'), bit) if bit is not None else str(x.get('tipo') or 'Cabo')
                        linha(os.path.basename(arq), j, item, CI['unid'], met, x.get('local'), x.get('zona'), pr, ft, round(q, 6),
                              num(x.get('repeticoes')), sis, {'funcao': fun, 'bitola': bit}, sem_bitola=bit is None)
            ps = os.path.join(ctx.lev, fr, 'sobras.json')
            if CI.get('sobras') == 'frente' and os.path.exists(ps):
                for j, s in enumerate(json.load(open(ps, encoding='utf-8'))):
                    zon, pr, ft = ref.get((s.get('grupo'), s.get('local')), (None, '', 'Cabos'))
                    bit = num(s.get('secao_mm2'))
                    item = (espec_cabo(s.get('tipo'), bit) if bit is not None else str(s.get('tipo') or 'Cabo')) + CI['sufixo_sobra']
                    sis = CI['sistema_por_grupo'].get(s.get('grupo'), CI['sistema_padrao'])
                    linha('sobras.json', j, item, CI['unid'], 'adotado (regra)', s.get('local'), zon, pr, ft, num(s.get('m')), 1.0, sis,
                          {'funcao': 'sobra', 'bitola': bit}, sem_bitola=bit is None)
        else:   # laço de alarme
            for arq in arqs:
                for j, x in enumerate(_registros(arq)):
                    q, m = soma_trechos(x.get('trechos_fase')), num(x.get('repeticoes'))
                    ms = re.search(CI['secao_regex'], str(x.get('especificacao') or ''), re.I)
                    sec = f"{ms.group(1)} × {ms.group(2).replace('.', ',')}" if ms else CI['secao_padrao']
                    loc, zon = x.get('local'), x.get('zona')
                    cods = [N['curta'](arq_pl, c) for c in expandir_pranchas(x.get('prancha'))]
                    usadas = {y['prancha'] for y in itens_fr if y['local'] == loc}
                    pr = next((c for c in cods if c in usadas), None)
                    if pr is None:
                        pr = cods[0] if cods else str(x.get('prancha') or '')
                        ctx.falha(fr, 'cabo do laço: nenhuma prancha do campo é usada pela frente no local (fica o 1º código)', f"{x.get('prancha')} · {loc}")
                    tt = collections.Counter(y['folha_titulo'] for y in vista if y['prancha'] == pr and y['local'] == loc) or \
                        collections.Counter(y['folha_titulo'] for y in vista if y['prancha'] == pr)
                    linha(os.path.basename(arq), j, CI['item'].format(secao=sec), CI['unid'], CI['metodo'], loc, zon, pr,
                          tt.most_common(1)[0][0] if tt else 'Laço de alarme e sirene', q, m, CI['sistema'])
        res[fr] = sum(1 for y in novas if y['frente'] == fr)
    ctx.linhas += novas
    ctx.correcoes.append({'id': 'obrau_cabos_itens', 'acao': 'cabos de frente como item da planilha', 'linhas_por_frente': res, 'delta': 0})
