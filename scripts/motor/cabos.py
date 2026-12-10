"""Memorial de cabos no motor: dos `cabos_*.json` das frentes à lista consolidada de compra, com preço (fase B da
data/ARQUITETURA-ALVO.md; antes, cada obra tinha o seu: Obra P2 cabos_memorial.py, Obra U cabos_r00.py, TAG motor próprio).

Contrato da frente (BRIEF-COMUM): um registro por circuito e trecho, com `trechos_fase`, `trechos_neutro`, `trechos_terra` (metros
que JÁ somam todos os condutores da função, R40.8) e `retornos` ([[rótulo, m], ...] ou [m, ...]), as bitolas `fase_mm2`, ...,
`especificacao`, `local`, `torres`, `repeticoes`, `obs`. Uma linha do memorial por circuito e função.

Contas (as da planilha): m por repetição = Σ trechos (4 casas); m num local = m por repetição × repetições; coluna de grupo de
torres = m num local × nº de torres da linha no grupo. Consolidado de compra: soma por isolação × bitola × função (o SUMIFS da
planilha não olha a cor). Lista de compra precificada: uma linha por chave, descrição «isolação — bitola mm² — função (cor)» (cabo
multipolar: só a isolação), preço da tabela de preços da obra pelo nome do arquivo de cabos e a descrição.

Configuração (da obra): `cabos` {familias: [[regex, família, isolação], ...], cores: {F, N, T, R}, funcoes: {F, N, T, R, C},
estimado_regex, limpeza}; `arquivos.<CAB>.frentes`; `contrato.cabos_campos`. Do motor: `motor.cabos.arquivos: [CAB]`.
"""
import collections
import json
import os
import re

FUN_CAMPO = [('F', 'trechos_fase', 'fase_mm2'), ('N', 'trechos_neutro', 'neutro_mm2'), ('T', 'trechos_terra', 'terra_mm2'), ('R', 'retornos', 'retorno_mm2')]


def _limpar(t, regras):
    t = str(t or '')
    for a, b in regras or []:
        t = re.sub(a, b, t)
    return t.strip(' ;,·-—')


def retornos_m(v):
    return [float(r[1]) if isinstance(r, (list, tuple)) else float(r) for r in (v or [])]


def familia(esp, fun, fams):
    """Família de compra pela especificação, por função: «…; PE <spec>» → proteção; «…; neutro + PE <spec>» → neutro e proteção."""
    base, so_t, so_n = esp, None, None
    m = re.search(r';\s*(neutro\s*\+\s*)?PE\b(.*)$', base, re.I)
    if m:
        base = base[:m.start()]; so_t = m.group(2); so_n = m.group(2) if m.group(1) else None
    m = re.search(r'\s\+\s*PE\s+(.*)$', base)
    if m:
        base = base[:m.start()]; so_t = m.group(1)
    alvo = (so_t if fun == 'T' else so_n if fun == 'N' else None) or base
    for rx, fam, txt in fams:
        if re.search(rx, alvo):
            return fam, txt
    return None, None


def linhas(ctx, A):
    """Uma linha por circuito e função, com o conjunto de torres de cada uma."""
    from motor.levantamento import torres_da_linha
    cfg = ctx.cfg; C = cfg['cabos']; fams = C['familias']; est = re.compile(C['estimado_regex']); lim = C.get('limpeza') or []
    K = cfg['contrato']
    out = []
    for fr in cfg['arquivos'][A]['frentes']:
        spec = cfg['frentes'][fr]
        p = os.path.join(ctx.lev, fr, spec.get('cabos', ''))
        if not spec.get('cabos') or not os.path.isfile(p):
            ctx.falha(fr, 'arquivo de cabos ausente', spec.get('cabos')); continue
        for i, r in enumerate(ctx.abrir_json(p)):
            falt = [c for c in K.get('cabos_campos') or [] if c not in r]
            if falt:
                ctx.falha(fr, 'cabos: campo faltando', f"[{i}] {', '.join(falt)}")
            loc = r.get('local'); tor = str(r.get('torres') or '—')
            if loc not in K['locais']:
                ctx.falha(fr, 'cabos: local fora da lista (NÃO integrado)', f'[{i}] {loc!r}'); continue
            ts = torres_da_linha(ctx, tor, loc)
            if ts is None:
                ctx.falha(fr, 'cabos: `torres` fora do padrão (NÃO integrado)', f'[{i}] {tor!r}'); continue
            rep = float(r.get('repeticoes') or 0)
            if rep <= 0:
                ctx.falha(fr, 'cabos: repeticoes ≤ 0 (NÃO integrado)', f'[{i}]'); continue
            esp = str(r.get('especificacao') or '')
            nd = bool(est.search(str(r.get('obs') or '')))
            for fun, campo, cb in FUN_CAMPO:
                tre = retornos_m(r.get(campo)) if fun == 'R' else [float(v) for v in (r.get(campo) or [])]
                if not tre:
                    continue
                b = r.get(cb)
                if b in (None, 0, ''):
                    ctx.falha(fr, f'cabos: bitola de {fun} não escrita (adotada a da fase)', f"[{i}] {r.get('grupo')} · {r.get('circ')}")
                    b = r.get('fase_mm2')
                fam, txt = familia(esp, fun, fams)
                if fam is None:
                    ctx.falha(fr, 'cabos: especificação sem família (NÃO integrado)', f'[{i}] {esp[:60]}'); continue
                f_ = 'C' if fam == 'cabo_pp' else fun
                out.append({'frente': fr, 'idx': i, 'local': loc, 'torres_set': ts, 'familia': fam, 'isolacao': txt, 'bitola': float(b),
                            'funcao': f_, 'cor': '—' if f_ == 'C' else C['cores'][fun], 'm_rep': round(sum(tre), 4), 'rep': rep,
                            'nao_desenhado': nd, 'circ': _limpar(r.get('circ'), lim), 'prancha': r.get('prancha')})
    return out


def desc_cabo(iso, bit, fun_txt, cor, FUN):
    if fun_txt == FUN['C']:
        return iso
    return f"{iso} — {bit:g} mm² — {fun_txt} ({cor})".replace(f'{bit:g} mm²', f'{bit:g}'.replace('.', ',') + ' mm²')


def valores_linha(ctx, x):
    """As colunas da consolidada para uma linha do memorial (como a planilha: m num local, × nº de torres do grupo)."""
    t = x['m_rep'] * x['rep']
    v = {}
    for col in ctx.m['colunas']:
        if col['local'] != x['local']:
            continue
        if col.get('grupo') is not None:
            v[col['nome']] = t * len(x['torres_set'] & set(col['grupo']))
        else:
            v[col['nome']] = t
    return v


def consolidada(ctx, A, precos=None):
    FUN = ctx.cfg['cabos']['funcoes']
    L = linhas(ctx, A)
    if not hasattr(ctx, 'memorial_cabos'):
        ctx.memorial_cabos = {}
    ctx.memorial_cabos[A] = L   # as linhas do memorial, para o gerador da planilha (scripts/motor/escrever.py)
    chaves = sorted({(x['isolacao'], x['bitola'], FUN[x['funcao']], x['cor']) for x in L}, key=lambda k: (k[0], k[1], 'FNPRC'.index(k[2][0])))
    soma = collections.defaultdict(lambda: collections.defaultdict(float))   # o SUMIFS da planilha: isolação × bitola × função
    for x in L:
        for col, val in valores_linha(ctx, x).items():
            soma[(x['isolacao'], x['bitola'], FUN[x['funcao']])][col] += val
    from motor.levantamento import nome_arquivo
    nome_arq = nome_arquivo(ctx, A)
    P = ctx.m.get('precos') or {}
    out = []
    for iso, bit, fun, cor in chaves:
        d = desc_cabo(iso, bit, fun, cor, FUN)
        vals = {col['nome']: soma[(iso, bit, fun)].get(col['nome'], 0.0) for col in ctx.m['colunas']}
        tot = sum(vals.values())
        lin = {'desc': d, 'unid': 'm', 'valores': vals, 'total': tot, 'isolacao': iso, 'bitola': bit, 'funcao': fun, 'cor': cor}
        if precos is not None:
            chave = tuple({'arquivo': nome_arq, 'desc': d, 'unid': 'm'}[k] for k in (P.get('chave') or ['arquivo', 'desc']))
            pr = precos.get(chave)
            if pr is None or pr.get('preco_unit') is None:
                lin['preco_unit'] = None; lin['preco_total'] = None; ctx.achados.append(f'{A}: cabo sem preço: {d}')
            else:
                pu = round(float(pr['preco_unit']), P.get('arredondar_unit', 2)); lin['preco_unit'] = pu; lin['preco_total'] = tot * pu
        out.append(lin)
    from motor import familias as FM
    R = FM.carregar(ctx)
    if R is not None:
        for lin in out:
            lin['familia'] = FM.familia(R, A, lin['desc'], '')
    return out
