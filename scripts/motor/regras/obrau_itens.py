"""Obra U (contrato das frentes por arquivo): o que o integrador da obra fazia depois de ler o itens.json e que o `carregar` do
núcleo não faz (obra-u/levantamento/r00/integracao/integrar_r00.py, estado da R01 de 21/11/2026).

Etapas (a obra liga em `motor.etapas`, nesta ordem, depois de `carregar`):
  obrau_itens        arquivo pela FRENTE (não pela disciplina); motivos de exclusão do integrador (zona fora da lista, cabo no
                     itens.json, laço de alarme no itens.json, `substituir` com nº de linhas declarado, `excluir_item_regex` sem
                     distinguir maiúscula, `excluir_obs_regex`); prancha curta; descrição do integrador (limpeza, texto de
                     estimado tirado, eletroduto com nome único material × Ø × instalação e atributos por arquivo, sufixo de
                     estimado); tubo sem Ø lido → Ø do tubo mais comum do mesmo sistema (estimado)
  obrau_unidade      a mesma descrição com duas unidades no arquivo vira «descrição (unidade)»
  obrau_secao        seção da aba = «PREFIXO · sistema» (prefixo por disciplina do arquivo) — agrupa as linhas da aba como a planilha
Deixa em `ctx.obrau` o que as outras etapas do Obra U usam (descrever, curta, parse_eletroduto, vista das frentes).
Lê o itens.json cru (mesma pasta congelada do `carregar`) para os campos que o núcleo já transformou."""
import collections
import json
import os
import re

from motor.registro import etapa


# ---------------------------------------------------------------- texto (igual ao integrador do Obra U)
def limpar(cfg, t):
    L = cfg.get('limpeza') or {}
    t = str(t or '').strip()
    for pad, rep in L.get('trocar', []):
        t = re.sub(pad, rep, t)
    for pad in L.get('remover', []):
        t = re.sub(pad, '', t)
    return re.sub(r'\s{2,}', ' ', t).strip(' ;,·—-')


def tira_estimado(t):
    t = re.sub(r'\s*—\s*ligação estimada de caixa sem eletroduto desenhado', '', t)
    t = re.sub(r'\s*[—-]\s*ESTIMADO\b[^—]*', '', t)
    t = re.sub(r'\s*\(?\bESTIMADO \(não desenhado[^)]*\)\)?', '', t)
    t = re.sub(r'\s*\((?:estimad[oa]|não desenhad[oa])[^)]*\)', '', t, flags=re.I)
    return re.sub(r'\s{2,}', ' ', t).strip(' ;,·—-')


def parse_eletroduto(t):
    """(material, Ø, instalação) de um texto de eletroduto ou de classe de trecho; None se não der para afirmar (regra L-07 da R01)."""
    s = re.sub(r'\s*(?:ou\s+|—\s*)?pead quando subterr[âa]neo', '', t.lower())
    if not re.match(r'\s*(eletroduto|aparente|embutido)', s):
        return None
    if re.search(r'\baço\b|galvaniz|zincad', s):
        return None
    m = re.search(r'ø\s*(\d+\s+\d/\d|\d/\d|\d+)\s*"', s) or re.search(r'(?<![\d/ø])(\d+\s+\d/\d|\d/\d|\d)\s*"', s)
    if not m:
        return None
    d = re.sub(r'\s+', ' ', m.group(1))
    if 'pead' in s:
        mat = None if 'pvc' in s else 'PEAD'
    elif 'rígido' in s or 'rigido' in s:
        mat = 'PVC rígido'
    elif 'metálico' in s or 'metalico' in s:
        mat = 'metálico flexível' if 'flexível' in s else 'metálico'
    elif 'pvc' in s and ('flexível' in s or 'corrugado' in s):
        mat = 'PVC flexível corrugado'
    elif 'pvc' not in s and 'embutido' in s:
        mat = 'PVC flexível corrugado'
    else:
        mat = None
    if mat is None:
        return None
    if re.search(r'embutido\s+(?:no|em)\s+piso\b', s):
        inst = 'embutido no piso'
    elif 'enterrad' in s or 'subterr' in s:
        inst = 'enterrado'
    elif 'embutido' in s:
        inst = 'embutido no teto ou parede'
    elif 'aparente' in s:
        inst = 'aparente no teto ou parede' if mat == 'PVC flexível corrugado' else 'aparente'
    else:
        inst = 'aparente' if mat == 'PVC rígido' else ('enterrado' if mat == 'PEAD' else None)
    return (mat, d, inst)


def nome_eletroduto(e, atrib=()):
    mat, d, inst = e
    base = {'PVC flexível corrugado': 'Eletroduto de PVC flexível corrugado', 'PVC rígido': 'Eletroduto de PVC rígido',
            'PEAD': 'Eletroduto de PEAD', 'metálico': 'Eletroduto metálico', 'metálico flexível': 'Eletroduto metálico flexível'}[mat]
    return f'{base} Ø{d}"' + ''.join(f', {a}' for a in atrib) + (f' — {inst}' if inst else '')


def descricao(ctx, arq, fr, item, metodo):
    cfg = ctx.cfg
    t = limpar(cfg, item)
    est = metodo == 'estimado (não desenhado)'
    if est:
        t = tira_estimado(t)
    if cfg.get('eletroduto_canonico') and re.match(r'(?i)eletroduto', t):
        e = parse_eletroduto(t)
        at = [lab for pad, lab in ((cfg['arquivos'].get(arq) or {}).get('eletroduto_atributos') or []) if re.search(pad, t, re.I)]
        if e:
            t = nome_eletroduto(e, at)
        else:
            ctx.falha(fr, 'eletroduto fora do padrão (material × Ø × instalação não legíveis no texto)', t[:110])
    if est:
        t += cfg['estimado_sufixo']
    return t


def curta(cfg, arq, pr):
    pc = (cfg['arquivos'].get(arq) or {}).get('prancha_curta')
    m_ = re.match(r'^(\d{3}-[A-Z]{3}-P[A-Z]-\d{3})-[A-Z0-9]+$', pr) if pc is not None else None
    return m_.group(1) if m_ and not any(re.search(p_, pr) for p_ in pc.get('manter', [])) else pr


def _cru(ctx, fr):
    p = os.path.join(ctx.lev, fr, 'itens.json')
    if not os.path.exists(p):
        return []
    d = json.load(open(p, encoding='utf-8'))
    return d if isinstance(d, list) else d.get('itens', [])


# ---------------------------------------------------------------- etapas
@etapa('obrau_itens')
def obrau_itens(ctx):
    cfg = ctx.cfg
    ARQ_FR = {fr: k for k, A in cfg['arquivos'].items() if k != 'CAB' for fr in A.get('frentes', [])}
    CIS = cfg.get('cabos_como_itens') or []
    CIS = [CIS] if isinstance(CIS, dict) else CIS
    CI_FR = {fr: r_ for r_ in CIS for fr in r_['frentes']}
    ZONAS = cfg['zonas']; SUF = cfg['estimado_sufixo']
    cru = {fr: _cru(ctx, fr) for fr in sorted(ARQ_FR)}
    # vista de TODAS as linhas da frente (inclusive as que não entram): prancha curta, local e título — usada pelos cabos como item
    vista = {fr: [{'prancha': curta(cfg, ARQ_FR[fr], str(x.get('prancha') or '')), 'local': x.get('local'), 'folha_titulo': x.get('folha_titulo')}
                  for x in xs] for fr, xs in cru.items()}
    ctx.obrau = {'ARQ_FR': ARQ_FR, 'CI_FR': CI_FR, 'vista': vista, 'parse_eletroduto': parse_eletroduto,
                 'descrever': lambda arq, fr, item, metodo: descricao(ctx, arq, fr, item, metodo),
                 'curta': lambda arq, pr: curta(cfg, arq, pr), 'limpar': lambda t: limpar(cfg, t)}
    subst = cfg.get('substituir') or []; cont = collections.Counter()
    x_it, x_obs = cfg.get('excluir_item_regex') or [], cfg.get('excluir_obs_regex') or []
    fca = (cfg.get('regras_integracao') or {}).get('fora_da_compra_regex')
    novas, por_fr = [], collections.OrderedDict()
    for x in ctx.linhas:
        por_fr.setdefault(x['frente'], []).append(x)
    for fr, xs in por_fr.items():
        if fr not in ARQ_FR:
            ctx.falha(fr, 'frente sem arquivo (fora do integrador)', f'{len(xs)} linhas'); continue
        arq = ARQ_FR[fr]; kept = []
        for x in xs:
            r = cru[fr][x['idx']]; it = str(r.get('item') or '')
            if r.get('zona') not in ZONAS:
                ctx.falha(fr, 'linha sem zona (ou zona fora da lista)', f"{r.get('zona')!r} · {it[:60]}"); continue
            if re.match(r'(?i)\s*cabo\b', it) and r.get('disciplina') in ('Elétrica',):
                ctx.falha(fr, 'linha de cabo no itens.json (cabos vão ao cabos_*.json)', it[:60]); continue
            if fr in CI_FR and CI_FR[fr].get('modo', 'laco') == 'laco' and re.match(r'(?i)\s*cabo\b.*\bla[çc]o\b', it):
                ctx.falha(fr, 'cabo do laço no itens.json (vem do cabos_*.json)', it[:60]); continue
            sm = next((s for s in subst if s['frente'] == fr and re.search(s['item_regex'], it)), None)
            if sm:
                cont[(fr, sm['item_regex'])] += 1; continue
            if any(re.search(p, it, re.I) for p in x_it) or any(re.search(p, str(r.get('obs') or ''), re.I) for p in x_obs):
                continue
            x['arq'] = arq
            x['prancha'] = curta(cfg, arq, str(r.get('prancha') or ''))
            x['folha_titulo'] = r.get('folha_titulo')
            x['sistema_frente'] = str(r.get('sistema') or '').strip() or 'Geral'
            x['item'] = descricao(ctx, arq, fr, r.get('item'), r.get('metodo'))
            if fca and re.search(fca, it, re.I):
                x['sem_diam'] = True
            kept.append(x)
        # tubo sem Ø lido: Ø do tubo mais comum do mesmo sistema na mesma folha (ou no sistema), como estimado
        base = lambda d: d[:-len(SUF)] if d.endswith(SUF) else d
        for y in [y for y in kept if y.get('sem_diam')]:
            c = collections.Counter()
            for alvo in ([z for z in kept if z['prancha'] == y['prancha'] and z['sistema_frente'] == y['sistema_frente']],
                         [z for z in kept if z['sistema_frente'] == y['sistema_frente']]):
                c = collections.Counter()
                for z in alvo:
                    if not z.get('sem_diam') and z['unid'] == 'm' and re.match(r'(?i)tubo\b', z['item']):
                        c[base(z['item'])] += z['qtd'] * z['mult']
                if c:
                    break
            d_ = c.most_common(1)[0][0] if c else 'Tubo (Ø não lido no projeto)'
            y['item'] = d_ + SUF; y['metodo'] = 'estimado (não desenhado)'
        novas += kept
    for s in subst:
        if cont[(s['frente'], s['item_regex'])] != s['esperado']:
            ctx.falha(s['frente'], 'substituição: nº de linhas diferente do declarado', f"{s['item_regex']}: {s['esperado']} × {cont[(s['frente'], s['item_regex'])]}")
    ctx.correcoes.append({'id': 'obrau_itens', 'acao': 'linhas no padrão do integrador do Obra U', 'linhas': len(novas),
                          'substituidas': sum(cont.values()), 'tubo_sem_diametro': sum(1 for y in novas if y.get('sem_diam')), 'delta': 0})
    ctx.linhas = novas


@etapa('obrau_unidade')
def obrau_unidade(ctx):
    """R31.21 no Obra U: a mesma descrição com duas unidades no arquivo é desambiguada pela unidade (e listada)."""
    por = collections.defaultdict(set)
    for x in ctx.linhas:
        por[(x['arq'], x['item'])].add(x['unid'])
    for x in ctx.linhas:
        us = por[(x['arq'], x['item'])]
        if len(us) > 1:
            ctx.falha(x['frente'], 'descrição igual com unidade diferente (desambiguada pela unidade)', f"{x['item'][:80]} · {sorted(us)}")
            x['item'] = f"{x['item']} ({x['unid']})"


@etapa('obrau_secao')
def obrau_secao(ctx):
    """Seção da aba como a do integrador: «PREFIXO · sistema» (prefixo = `arquivos.<A>.secao[disciplina]`; vazio = só o sistema)."""
    lim = ctx.obrau['limpar']
    for x in ctx.linhas:
        pre = (ctx.cfg['arquivos'][x['arq']].get('secao') or {}).get(x['disciplina'], x['disciplina'])
        s = lim(x.get('sistema_frente') or x['sistema'])
        x['sistema'] = f'{pre} · {s}' if pre else s


@etapa('obrau_ordem')
def obrau_ordem(ctx):
    """Linhas na ordem em que o integrador do Obra U as percorria ao montar o arquivo: local (ordem da obra), disciplina (ordem do
    arquivo), seção, descrição, zona. Não muda valor; decide qual é a «1ª linha» de cada descrição, de onde o motor tira o
    contexto da família (o integrador guardava a seção da 1ª vez que via a descrição nessa ordem)."""
    loc = {l: i for i, l in enumerate(ctx.cfg['contrato']['locais'])}; zon = {z: i for i, z in enumerate(ctx.cfg.get('zonas') or [])}
    def chave(x):
        od = {d: i for i, d in enumerate(ctx.cfg['arquivos'][x['arq']].get('ordem_disciplinas') or [])}
        return (loc.get(x['local'], 99), od.get(x['disciplina'], 99), x.get('sistema_frente', x['sistema']), x['item'], zon.get(x['zona'], 99))
    for i, x in enumerate(ctx.linhas):
        x.setdefault('_ordem0', i)   # ordem de leitura (o integrador contava os títulos de folha nela: desempate do mais comum)
    ctx.linhas.sort(key=chave)
