"""Obra U: textos do documento (MENU, CONSIDERAÇÕES · EXCLUSÕES, LISTA MESTRA) como o integrador da R01 os montava
(obra-u/levantamento/r00/integracao/integrar_r00.py, montar_arquivo). Gancho `textos_blocos` do scripts/motor/bases_textos.py:
o desenho é outro que o do Obra P2 — considerações fixas do YAML da obra (sem cartões), menu com todas as abas da base, lista mestra
com o inventário mais as pastas de Projeto Legal/pré-executivo (`caminhos.pranchas_extra`) e o tipo de projeto pelo código.

Liga-se com `obrau_textos` em `motor.ganchos`; o arquivo do Obra U mantém a aba do local sem itens (`motor.textos.local_vazio: manter`)."""
import collections
import csv
import glob
import os
import re

from motor.registro import gancho

def _marca_mod():
    """scripts/marca.py: nome e logo da marca configurada (/mvc-configurar-marca)."""
    import sys as _s
    _d = os.path.dirname(os.path.abspath(__file__))
    while _d != os.path.dirname(_d) and not os.path.exists(os.path.join(_d, 'marca.py')):
        _d = os.path.dirname(_d)
    if _d not in _s.path:
        _s.path.insert(0, _d)
    import marca
    return marca


EMPRESA = _marca_mod().nome_empresa()


DISC_COD = {'ELE': 'Elétrica', 'TEL': 'Telecomunicações', 'SPD': 'SPDA', 'LUM': 'Luminotécnico', 'IRR': 'Irrigação', 'HID': 'Hidráulica',
            'SAN': 'Sanitário', 'PIS': 'Piscinas', 'PCI': 'Prevenção e combate a incêndio', 'SPK': 'Sprinkler', 'FOT': 'Fotovoltaico'}
TIPO_COD = {'PE': 'Projeto Executivo', 'PL': 'Projeto Legal', 'PR': 'Projeto pré-executivo', 'AP': 'Anteprojeto'}


def titulo_coluna(ft):
    t = str(ft or '').strip()
    if re.match(r'019-[A-Z]{3}-', t) and ' — ' in t:
        t = t.split(' — ', 1)[1]
    t = re.sub(r'\s*·\s*vista .*$', '', t); t = re.sub(r',\s*1:\d+.*$', '', t)
    t = re.sub(r'\s*\((?:R\d\d|PDF|EXECUTIVO|sem arquivo)[^)]*\)', '', t); t = re.sub(r'\s*\(R\d\d\)\s*$', '', t)
    return re.sub(r'\s{2,}', ' ', t).strip(' -—·')


def inventario(ctx):
    """(revisões por código, arquivo por (código, revisão)) — inventário CSV + pastas de PDF «<código>-<sufixo>_Rnn.pdf»."""
    rev = collections.defaultdict(set); arq = {}
    p = ctx.cam(ctx.cfg['caminhos']['inventario'])
    if os.path.exists(p):
        for r in csv.DictReader(open(p, encoding='utf-8')):
            if '_PR provis' in r['arq']:
                continue
            c = r['cod_carimbo']; m = re.match(r'(019-[A-Z]{3}-P[EBR]-\d{3})', c); rv = re.search(r'_R(\d\d)', c)
            if m and rv:
                rev[m.group(1)].add('R' + rv.group(1)); arq[(m.group(1), 'R' + rv.group(1))] = os.path.basename(r['arq'])
    for pasta in ctx.cfg['caminhos'].get('pranchas_extra') or []:
        fs = [os.path.basename(f) for f in sorted(glob.glob(os.path.join(os.path.expanduser(pasta), '*.pdf')))]
        ms = [m_ for m_ in (re.match(r'(([A-Z0-9]{3}-[A-Z]{3}-[A-Z]{2}-\d{3})(?:-[A-Z0-9 ]+)?)_R(\d\d)\.pdf$', f) for f in fs) if m_]
        n_curta = collections.Counter(m_.group(2) for m_ in ms)
        for m_ in ms:
            for c in {m_.group(1)} | ({m_.group(2)} if n_curta[m_.group(2)] == 1 else set()):
                rev[c].add('R' + m_.group(3)); arq[(c, 'R' + m_.group(3))] = m_.group(0)
    return rev, arq


def _consid(cfg, A, b):
    cs = b['consid']; nota = cfg['nota']; base = cfg['arquivos'][A]['base']
    cz = cfg['consideracoes'][base if base in cfg['consideracoes'] else A]
    if cs['tipo'] == 'secoes':
        def st(secs_, mod, mods):
            out, n = [], 0
            for t_, xs in secs_:
                out.append({'modelo': mod, 'valores': {'B': t_}, 'mesclar': 'B:C'}); ls = []
                for x_ in xs:
                    n += 1; ls.append({'B': n, 'C': x_})
                out.append({'modelos': mods, 'altura_por_texto': ['C', 115], 'altura_min': 14.4, 'linhas': ls})
            return out
        return (st(cz['secoes'], cs['sec'], cs['itens']) + [{'modelo': cs['fim_consid'], 'valores': {}}, {'modelo': cs['exc_cab'], 'valores': {'B': 'EXCLUSÕES'}, 'mesclar': 'B:C'},
                {'modelo': cs['exc_sub'], 'valores': {'B': 'Itens não levantados:'}, 'mesclar': 'B:C'}, {'modelo': cs['exc_th'], 'valores': {'B': 'Nº', 'C': 'ITEM EXCLUÍDO'}}]
                + st(cz.get('exclusoes') or [], cs['exc_sec'], cs['exc_itens']) + [{'modelo': cs['nota_vazio'], 'valores': {}}, {'modelo': cs['nota'], 'valores': {'B': 'NOTA', 'C': nota}}])
    if cs['tipo'] == 'hs':
        exc_ = cz.get('exclusoes') or ['—']; mods_c = [cs['primeiro']] + cs['meio'] + [cs['ultimo']]
        if cz.get('secoes'):   # uma tabela por seção, cabeçalho «Nº | SEÇÃO» pela linha-modelo sec_cab, numeração contínua
            bl, n_ = [], 0
            for t_sec, xs in cz['secoes']:
                bl += [{'modelo': cs['sec_cab'], 'valores': {'B': 'Nº', 'C': t_sec}},
                       {'modelos': mods_c, 'primeiro_ultimo': True, 'altura_por_texto': ['C', 110], 'altura_min': 24, 'linhas': [{'B': n_ + i + 1, 'C': t_} for i, t_ in enumerate(xs)]}]
                n_ += len(xs)
        else:
            bl = [{'modelos': mods_c, 'primeiro_ultimo': True, 'altura_por_texto': ['C', 110], 'altura_min': 24,
                   'linhas': [{'B': i + 1, 'C': t_} for i, t_ in enumerate(cz['consideracoes'] or [nota])]}]
        return bl + [{'modelo': cs['exc_cab'][0], 'valores': {}}, {'modelo': cs['exc_cab'][1], 'valores': {'B': 'EXCLUSÕES'}, 'mesclar': 'B:C'},
                     {'modelo': cs['exc_cab'][2], 'valores': {}, 'mesclar': 'B:C'}, {'modelo': cs['exc_cab'][3], 'valores': {'B': 'Nº', 'C': 'ITEM EXCLUÍDO'}},
                     {'modelos': [cs['exc_primeiro']] + cs['exc_meio'] + [cs['exc_ultimo']], 'primeiro_ultimo': True, 'altura_por_texto': ['C', 110], 'altura_min': 30,
                      'linhas': [{'B': i + 1, 'C': t_} for i, t_ in enumerate(exc_)]},
                     {'modelo': cs['nota'] - 1, 'valores': {}}, {'modelo': cs['nota'], 'valores': {'B': 'NOTA', 'C': nota}}]
    cons_, exc_ = cz['consideracoes'] or [nota], cz.get('exclusoes') or ['—']
    return [{'modelos': cs['itens'], 'primeiro_ultimo': True, 'altura_por_texto': ['C', 110], 'altura_min': 30, 'linhas': [{'B': i + 1, 'C': t_} for i, t_ in enumerate(cons_)]},
            {'modelo': cs['exc_vazio'], 'valores': {}}, {'modelo': cs['exc_cab'], 'valores': {'B': 'EXCLUSÕES'}, 'mesclar': 'B:C'}, {'modelo': cs['exc_sub'], 'valores': {}, 'mesclar': 'B:C'},
            {'modelo': cs['exc_th'], 'valores': {'B': 'Nº', 'C': 'ITEM EXCLUÍDO'}},
            {'modelos': cs['exc_itens'], 'altura_por_texto': ['C', 110], 'altura_min': 30, 'linhas': [{'B': i + 1, 'C': t_} for i, t_ in enumerate(exc_)]},
            {'modelo': cs['nota_vazio'], 'valores': {}}, {'modelo': cs['nota'], 'valores': {'B': 'NOTA', 'C': nota}}]


@gancho('textos_blocos', 'obrau_textos')
def obrau_textos(ctx, A, b, abas_local, locais_a, abas_xml):
    cfg = ctx.cfg; Aa = cfg['arquivos'][A]; OB = cfg['obra']; locais = cfg['contrato']['locais']
    abas_l = {l: abas_local.get(l) or b['aba_local'].replace('{local}', l).replace('{LOCAL}', l.upper()) for l in locais}   # o escritor só passa os locais com aba
    # MENU: todas as abas da base, menos o próprio menu
    mn = b['menu']; co = mn['col']; ab = [a for a in abas_xml if a != mn['aba']]
    desc_aba = {**{abas_l[l]: (Aa['disciplina_cab'], f"Levantamento de {Aa['disciplina_cab']} — {l}: uma coluna por prancha (quantidade de uma repetição e multiplicador), zona de cada item.") for l in locais},
                b['consid']['aba']: ('Geral', 'Premissas adotadas no levantamento e itens excluídos.'),
                b['consolidada']['aba']: ('Todas', 'Lista consolidada: uma linha por descrição, quantidade por local e total.'),
                b['lista_mestra']['aba']: ('Todas', 'Pranchas do projeto executivo usadas no levantamento.')}
    idx_l = [{co['n']: i + 1, co['aba']: a_, co['disc']: desc_aba.get(a_, ('—', ''))[0], co['mat']: 'Materiais por prancha' if a_ in abas_l.values() else '—'} for i, a_ in enumerate(ab)]
    menu = [{'modelos': mn['indice'], 'linhas': idx_l, **({'mesclar': mn['mesclar_indice']} if mn.get('mesclar_indice') else {})},
            {'modelo': mn['espaco_indice'], 'valores': {}},
            {'modelo': mn['cab_desc'], 'valores': {co['n']: 'DESCRIÇÃO DAS PLANILHAS'}, 'mesclar': mn['mesclar_cab']}]
    for a_ in ab:
        menu += [{'modelo': mn['desc'], 'valores': {co['n']: a_.upper(), co['aba']: desc_aba.get(a_, ('', ''))[1]}, 'mesclar': mn['mesclar_desc']},
                 {'modelo': mn['espaco_desc'], 'valores': {}}]
    # LISTA MESTRA
    lm = b['lista_mestra']; lc = lm['cols']; REVS, ARQS = inventario(ctx)
    tits = collections.defaultdict(collections.Counter)
    for y in sorted(ctx.linhas, key=lambda y: y.get('_ordem0', 0)):   # na ordem de leitura: o desempate do título mais comum é o do integrador
        if y['arq'] == A:
            tits[y['prancha']][titulo_coluna(y.get('folha_titulo'))] += 1
    for p in sorted(p for p in tits if not re.match(r'[A-Z0-9]{3}-[A-Z]{3}-', p)):
        ctx.falha(A, 'prancha que não é código de folha (fora da lista mestra)', p)
    lin = []
    for i, p in enumerate(sorted(p for p in tits if re.match(r'[A-Z0-9]{3}-[A-Z]{3}-', p))):
        cod = re.match(r'(019-[A-Z]{3}-P[EBR]-\d{3})', p); cod = cod.group(1) if cod else p
        rv = sorted(REVS.get(cod, set())); r_ = rv[-1] if rv else '—'
        v = {lc['n']: i + 1, lc['codigo']: p, lc['titulo']: tits[p].most_common(1)[0][0], lc['rev']: r_, lc['arquivo']: ARQS.get((cod, r_), '—'),
             lc['disciplina']: DISC_COD.get(p.split('-')[1], p.split('-')[1])}
        if 'tipo' in lc:
            v[lc['tipo']] = TIPO_COD.get((re.match(r'[A-Z0-9]{3}-[A-Z]{3}-([A-Z]{2})-', p) or [None, 'PE'])[1], 'Projeto Executivo')
        if 'num' in lc:
            v[lc['num']] = (re.findall(r'\d{3}', p) or [''])[-1]
        if 'pacote' in lc:
            v[lc['pacote']] = Aa['disciplina_cab']
        lin.append(v)
    ident = f"Obra: {OB['nome']}  |  Cliente: {OB['cliente']}  |  {OB['cidade']}"
    tcel = [{'xml': abas_xml[lm['aba']], 'celulas': {lm['celula_titulo']: f"{ident}  |  Projetos: {Aa['projetos_txt']}"}}] if lm.get('celula_titulo') else \
           [{'xml': abas_xml[lm['aba']], 'celulas': {'A2': OB['titulo'], 'A3': f"{EMPRESA}   |   {len(lin)} prancha{'s' if len(lin) != 1 else ''} de {Aa['projetos_txt']}"}}]
    cs = b['consid']
    return {'listas_texto': [{'xml': abas_xml[mn['aba']], 'manter_ate': mn['manter_ate'], 'blocos': menu},
                             {'xml': abas_xml[cs['aba']], 'manter_ate': cs['manter_ate'], 'blocos': _consid(cfg, A, b)},
                             {'xml': abas_xml[lm['aba']], 'manter_ate': lm['manter_ate'], 'blocos': [{'modelos': lm['modelos'], 'linhas': lin}]}],
            'textos_celula': tcel}
