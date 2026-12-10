"""Textos do documento escritos no modelo do cliente (bases): CONSIDERAÇÕES · EXCLUSÕES, MENU e LISTA MESTRA, e o pós-processo
do pacote (textos fixos da obra-modelo, textos compartilhados compactados, varredura de termos). Extraído do integrador do
Obra P2 R01 (levantamento-obra-p2/r00/integracao/integrar_r00.py, 28/11/2026): cartoes, consid_texto, indice_consid,
consid_blocos, menu_blocos, lista_mestra, lm_blocos, lm_celulas, textos_fixos, compactar_textos, varrer_pacote.

API (chamada por scripts/motor/bases.py):
  blocos(ctx, A, b, abas_local, locais_a, abas_xml) → {'listas_texto': [...], 'textos_celula': [...]}
        no formato do spec do scripts/planilha-base-preencher.py; b = cfg['bases'][base]; abas_local = {local: nome da aba};
        locais_a = locais com aba; abas_xml = {nome da aba: parte xml} da base preparada
  pos_pacote(ctx, A, pk)  textos fixos, compactação dos textos compartilhados e varredura de termos (termo achado: ctx.falha e PARA)
        pk: pacote com .p {parte: bytes}, .txt(parte) e .put(parte, texto)
Obra com outro desenho de textos: gancho `textos_blocos(ctx, A, b, abas_local, locais_a, abas_xml)` → dict (ou None para o padrão).

Configuração da obra (o YAML do integrador): nota, consideracoes_gerais, consideracoes_arquivo, exclusoes_gerais, exclusoes_arquivo,
cartoes {classes, disc_arquivo, disc_secao, reescrever, retirar, limpeza, proibidas, trava_quantidade_fora}, tokens_proibidos,
termos_cliente {proibidos, datas_permitidas}, textos, limpeza.titulo_folha, caminhos.inventario, obra {nome, titulo, cliente,
cidade, endereco, proprietario, rev, emissao}, fora_do_total[].titulo, arquivos.<A> {disciplina_cab, projetos_txt, material_txt},
bases.<b> {consid, menu, lista_mestra}. Camada do motor, `motor.textos`:
  cartoes_frente_arquivo   {frente: arquivo} quando o cartão não diz a disciplina
  consid_condicionais      [chave da obra com {texto, arquivos}] — entra no GERAL dos arquivos listados (Obra P2: consideracoes_14)
  menu_desc                {CONSID, CONS, LM, <local>: texto da descrição da aba}
  emoji_secao              [[regex, símbolo], ...] e emoji_padrao — considerações do tipo «ppci»
  lista_mestra             {disc_nomes: {COD: nome}, disc_regex, num_regex, coluna_rev, tipo, fase}
  desenho_trocas           [[regex, troca], ...] nas caixas de texto do cabeçalho (além de `textos`)
  autor, titulo_doc        propriedades do documento ('{obra}', '{rev}')
  fora_titulos             {id: título} das seções fora do total que não estão em `fora_do_total` (ex.: equipamentos_aptos)
  pos_pacote               passos de pos_pacote (padrão: [textos_fixos, compactar, varrer])
  varredura                {maiuscula: true (distingue maiúscula; padrão não), so_textos: true (só textos, não o XML inteiro)}
"""
import collections
import csv
import html
import os
import re
import unicodedata
from xml.sax.saxutils import escape

from motor.registro import ganchos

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



def _T(ctx):
    return ctx.m.get('textos') or {}


def limpar(t, regras):
    t = str(t if t is not None else '')
    for pad, rep in regras or []:
        t = re.sub(pad, rep, t)
    return t.strip(' ;,·-—')


def titulo_folha(ctx, t):
    L = ctx.cfg.get('limpeza') or {}
    return limpar(limpar(t, L.get('titulo_folha') or []), L.get('trocar') or [])


def _nz(t):
    return unicodedata.normalize('NFKD', str(t)).encode('ascii', 'ignore').decode()


def nome_arquivo(ctx, A):
    ob = ctx.cfg['obra']
    return ctx.cfg['arquivos'][A]['nome'].format(obra=ob['nome'], rev=ob['rev'])


# ====================================================================== considerações
def consid_texto(ctx, t):
    """Consideração fixa: texto ou {chave, texto} — a chave dada fica no índice (C-17: texto novo, chave da rodada anterior)."""
    if isinstance(t, dict):
        ctx._chave_fixa[t['texto']] = t['chave']; return t['texto']
    return t


def cartoes(ctx):
    """Cartões das frentes (analise_critica.json) por arquivo e seção: consideração = título + efeito sobre as quantidades.
    `cartoes.reescrever` (C-09) troca o texto que ainda tem a frase antiga; `cartoes.retirar` tira a consideração."""
    if getattr(ctx, '_cartoes', None) is not None:
        return ctx._cartoes
    cfg = ctx.cfg; C = cfg.get('cartoes') or {}; RW = C.get('reescrever') or {}; RET = C.get('retirar') or {}
    padrao = _T(ctx).get('cartoes_frente_arquivo') or {}
    out = collections.defaultdict(lambda: collections.defaultdict(list)); c09, limpos, retirados = [], [], []
    for fr in cfg.get('frentes') or {}:
        p = os.path.join(ctx.lev, fr, 'analise_critica.json')
        if not os.path.exists(p):
            continue
        d = ctx.abrir_json(p); d = d if isinstance(d, list) else d.get('cartoes', [])
        for c in d:
            ef = c.get('efeito') or {}
            if ef.get('classe') not in C.get('classes', []):
                continue
            disc = str(c.get('disc') or '').upper(); A = (C.get('disc_arquivo') or {}).get(disc) or padrao.get(fr)
            if not A:
                ctx.falha(fr, 'cartão com disciplina sem arquivo', f"{c.get('id')}: {disc!r}"); continue
            t = str(c.get('titulo') or '').strip().rstrip('.'); e = str(ef.get('texto') or '').strip()
            if not t or not e:
                ctx.falha(fr, 'cartão sem título ou sem efeito.texto', str(c.get('id'))); continue
            txt = f'{t}. {e}'; cid = str(c.get('id'))
            if cid in RET:
                retirados.append(cid); continue
            if cid in RW:
                if re.search(RW[cid]['se_contiver'], txt):
                    txt = RW[cid]['texto']; c09.append(f"{cid} reescrito ({RW[cid].get('correcao', '')})")
                else:
                    c09.append(f"{cid} já coerente — mantido ({RW[cid].get('correcao', '')})")
            antes = txt
            for a_, b_ in C.get('limpeza') or []:
                txt = re.sub(a_, b_, txt)
            if txt != antes and re.search(r'decis|resposta', antes):
                limpos.append(cid)
            out[A][(C.get('disc_secao') or {}).get(disc, disc)].append((cid, txt))
    for cid in RW:
        if not any(x.startswith(cid + ' ') for x in c09):
            c09.append(f'{cid} não encontrado')
    ctx._cartoes = out
    ctx.correcoes.append({'id': 'textos_cartoes', 'acao': 'considerações a partir dos cartões', 'reescritos': c09, 'limpos': limpos,
                          'retirados': retirados, 'delta': 0})
    return out


def fora_titulos(ctx, A, locais_a):
    """Títulos das seções FORA DO TOTAL que aparecem nas abas do arquivo (na ordem dos locais e das regras), sem o prefixo."""
    ids = [r['id'] for r in ctx.cfg.get('fora_do_total') or []]
    extra = _T(ctx).get('fora_titulos') or {}
    ordem = ids + [k for k in extra if k not in ids]
    tit = {r['id']: r.get('titulo') for r in ctx.cfg.get('fora_do_total') or []}
    for k, v in extra.items():
        tit.setdefault(k, (ctx.cfg.get(v) or {}).get('titulo') if isinstance(v, str) and v in ctx.cfg else v)
    out = []
    for loc in locais_a:
        fs = sorted({x['fora'] for x in ctx.linhas if x['arq'] == A and x['local'] == loc and x['fora']}, key=lambda f: ordem.index(f) if f in ordem else 99)
        for f in fs:
            s = str(tit.get(f) or f).replace('FORA DO TOTAL · ', '')
            if s not in out:
                out.append(s)
    return out


def trava_qtd_fora(ctx, A, textos):
    """C-11: nenhuma consideração cita a quantidade de um item FORA DO TOTAL do arquivo (raiz da 1ª palavra + número igual à
    quantidade, com unidade de contagem a até 40 caracteres), salvo quando a mesma frase diz que o item está fora."""
    from motor.levantamento import total_obra
    CONT = r'(?:por torre|por caixa|por pavimento|por apto|por apartamento|na obra|un\b|unidades|peças|pç)'
    locais_t = set((ctx.m.get('torres') or {}).get('locais') or [])
    nz = lambda t: _nz(t).lower()
    alvos = []
    for x in ctx.linhas:
        if x['arq'] != A or not x['fora']:
            continue
        w = re.findall(r'[a-z]{4,}', nz(x['item']))[:1]
        if not w:
            continue
        nums = {x['qtd'], x['qtd'] * x['mult'], total_obra(x)}
        if x['local'] in locais_t:
            nums.add(x['qtd'] * x['mult'])
        alvos.append((w[0][:max(4, len(w[0]) - 1)], {f'{n:g}'.replace('.', ',') for n in nums if n}, x['item']))
    ok = []
    for t in textos:
        tn = nz(t)
        for raiz, nums, item in alvos:
            for m in re.finditer(r'\b' + re.escape(raiz) + r'\w*', tn):
                jan = tn[max(0, m.start() - 40): m.end() + 40]
                for n in nums:
                    if re.search(r'(?<![\d,])' + re.escape(n) + r'(?![\d,])\s*(?:\w+\s+){0,2}' + CONT, jan) or \
                            re.search(r'(?<![\d,])' + re.escape(n) + r'(?![\d,])\s+' + re.escape(raiz), jan):
                        ini = max(tn.rfind('. ', 0, m.start()), tn.rfind('; ', 0, m.start())) + 1
                        fim = min([i for i in (tn.find('. ', m.end()), tn.find('; ', m.end())) if i >= 0] + [len(tn)])
                        if re.search(r'fora do total|exclus|nao considerad|nao levad|a parte', tn[ini:fim + 1] + ' ' + jan):
                            ok.append(f'{A}: {item[:40]} — {n}'); continue
                        raise SystemExit(f'PARADO (C-11): consideração de {A} cita quantidade de item fora do total ({item[:50]} — {n}): {t[:160]}')
    return ok


def consideracoes(ctx, A, locais_a):
    """→ (seções de considerações [(título, [textos])], exclusões [textos])."""
    cfg = ctx.cfg; ctx._chave_fixa = getattr(ctx, '_chave_fixa', {})
    cards = cartoes(ctx)[A]
    geral = [consid_texto(ctx, t) for t in cfg.get('consideracoes_gerais') or []]
    for k in _T(ctx).get('consid_condicionais') or []:
        c = cfg.get(k) or {}
        if A in (c.get('arquivos') or []):
            geral.append(c['texto'])
    geral += [consid_texto(ctx, t) for t in (cfg.get('consideracoes_arquivo') or {}).get(A, [])]
    secs = [('GERAL', geral)] + [(sec, [t for _, t in sorted(lst)]) for sec, lst in cards.items()]
    C = cfg.get('cartoes') or {}
    if C.get('trava_quantidade_fora'):
        trava_qtd_fora(ctx, A, [t for _, ts in secs for t in ts])
    for rx in (C.get('proibidas') or {}).get(A) or []:
        ruins = [t for _, ts in secs for t in ts if re.search(rx, t)]
        if ruins:
            raise SystemExit(f'PARADO (C-09): consideração contraditória em {A}: {ruins[0][:160]}')
    exclus = list(cfg.get('exclusoes_gerais') or []) + list((cfg.get('exclusoes_arquivo') or {}).get(A, [])) + \
        [f'{s}: listados à parte, no fim da aba do local, fora do total.' for s in fora_titulos(ctx, A, locais_a)]
    indice_consid(ctx, A, secs, exclus)
    return secs, exclus


def indice_consid(ctx, A, secs, exclus):
    """C-12: arquivo × número × chave estável (cartão = id; texto fixo = chave dada ou 1ªs palavras) em ctx.indice_consid."""
    chave_txt = lambda t: re.sub(r'[^a-z0-9]+', '-', _nz(t).lower()).strip('-')[:60]
    nome = nome_arquivo(ctx, A); ids = {txt: cid for lst in cartoes(ctx)[A].values() for cid, txt in lst}
    idx = ctx.__dict__.setdefault('indice_consid', [])
    n = 0
    for sec, ts in secs:
        for t in ts:
            n += 1
            idx.append({'arquivo': nome, 'tipo': 'consideracao', 'numero': n, 'secao': sec,
                        'chave': ids.get(t) or ctx._chave_fixa.get(t) or 'texto:' + chave_txt(t), 'texto': t})
    for i, t in enumerate(exclus, 1):
        idx.append({'arquivo': nome, 'tipo': 'exclusao', 'numero': i, 'secao': 'EXCLUSÕES', 'chave': 'texto:' + chave_txt(t), 'texto': t})


def consid_blocos(ctx, b, secs, exclus):
    """Blocos da aba CONSIDERAÇÕES · EXCLUSÕES por tipo de base (linhas-modelo da própria base)."""
    k = b['consid']; nota = ctx.cfg['nota']; tp = k['tipo']; T = _T(ctx)
    def sec_texto(secs_, mod_sec, mods, emoji=None):
        bl, n = [], 0
        for t, txts in secs_:
            if emoji is not None:
                bl.append({'modelo': mod_sec, 'valores': {'B': emoji.get(t, T.get('emoji_padrao', '•')), 'C': t}})
            else:
                bl.append({'modelo': mod_sec, 'valores': {'B': t}, 'mesclar': 'B:C'})
            lin = []
            for x in txts:
                n += 1; lin.append({'B': n, 'C': x})
            bl.append({'modelos': mods, 'altura_por_texto': ['C', 115], 'altura_min': 15, 'linhas': lin})
        return bl
    plano = [x for _, xs in secs for x in xs]
    if tp == 'secoes':
        return (sec_texto(secs, k['sec'], k['itens']) + [{'modelo': k['vazio'], 'valores': {}}, {'modelo': k['exc_cab'], 'valores': {'B': 'EXCLUSÕES'}, 'mesclar': 'B:C'},
                {'modelo': k['exc_sub'], 'valores': {'B': 'Itens não levantados:'}, 'mesclar': 'B:C'}, {'modelo': k['exc_th'], 'valores': {'B': 'Nº', 'C': 'ITEM EXCLUÍDO'}}]
                + sec_texto([('GERAL', exclus)], k['exc_sec'], k['exc_itens']) + [{'modelo': k['nota_vazio'], 'valores': {}}, {'modelo': k['nota'], 'valores': {'B': 'NOTA', 'C': nota}}])
    if tp == 'ppci':
        emo = {}
        for t, _ in secs:
            emo[t] = next((s for rx, s in T.get('emoji_secao') or [] if re.search(rx, t)), T.get('emoji_padrao', '•'))
        return (sec_texto(secs, k['sec'], k['itens'], emoji=emo) + [{'modelo': k['vazio'], 'valores': {}}, {'modelo': k['exc_cab'], 'valores': {'B': 'EXCLUSÕES'}},
                {'modelo': k['exc_th'], 'valores': {'B': 'Nº', 'C': 'DESCRIÇÃO'}}, {'modelos': k['exc_itens'], 'altura_por_texto': ['C', 115], 'altura_min': 15,
                'linhas': [{'B': i + 1, 'C': x} for i, x in enumerate(exclus)]}, {'modelo': k['fim'], 'valores': {}}])
    if tp == 'af':
        return [{'modelos': k['itens'], 'primeiro_ultimo': True, 'altura_por_texto': ['C', 110], 'altura_min': 30, 'linhas': [{'B': i + 1, 'C': x} for i, x in enumerate(plano)]},
                {'modelo': k['exc_vazio'], 'valores': {}}, {'modelo': k['exc_cab'], 'valores': {'B': 'EXCLUSÕES'}, 'mesclar': 'B:C'}, {'modelo': k['exc_sub'], 'valores': {}, 'mesclar': 'B:C'},
                {'modelo': k['exc_th'], 'valores': {'B': 'Nº', 'C': 'ITEM EXCLUÍDO'}},
                {'modelos': k['exc_itens'], 'altura_por_texto': ['C', 110], 'altura_min': 30, 'linhas': [{'B': i + 1, 'C': x} for i, x in enumerate(exclus)]},
                {'modelo': k['nota_vazio'], 'valores': {}}, {'modelo': k['nota'], 'valores': {'B': 'NOTA', 'C': nota}}]
    ce = k['exc_cab']   # hs
    return [{'modelos': [k['primeiro']] + k['meio'] + [k['ultimo']], 'primeiro_ultimo': True, 'altura_por_texto': ['C', 110], 'altura_min': 24,
             'linhas': [{'B': i + 1, 'C': x} for i, x in enumerate(plano)]},
            {'modelo': ce[0], 'valores': {}}, {'modelo': ce[1], 'valores': {'B': 'EXCLUSÕES'}, 'mesclar': 'B:C'}, {'modelo': ce[2], 'valores': {}, 'mesclar': 'B:C'},
            {'modelo': ce[3], 'valores': {'B': 'Nº', 'C': 'ITEM EXCLUÍDO'}},
            {'modelos': [k['exc_primeiro']] + k['exc_meio'] + [k['exc_ultimo']], 'primeiro_ultimo': True, 'altura_por_texto': ['C', 110], 'altura_min': 30,
             'linhas': [{'B': i + 1, 'C': x} for i, x in enumerate(exclus)]},
            {'modelo': k['nota'] - 1, 'valores': {}}, {'modelo': k['nota'], 'valores': {'B': 'NOTA', 'C': nota}}]


# ====================================================================== menu
def menu_blocos(ctx, b, abas, cfg_a):
    """abas = [(nome da aba, chave)] com chave CONSID, CONS, LM ou o local."""
    m = b['menu']; c = m['col']; D = _T(ctx).get('menu_desc') or {}; locais = ctx.cfg['contrato']['locais']; idx = []
    for i, (nome, chave) in enumerate(abas):
        v = {c['n']: i + 1, c['aba']: nome, c['disc']: cfg_a['disciplina_cab'] if chave not in ('CONSID', 'LM') else 'Geral'}
        if 'mat' in c:
            v[c['mat']] = cfg_a['material_txt'] if chave in locais else ('Consolidado' if chave == 'CONS' else '—')
        if 'sist' in c:
            v[c['sist']] = cfg_a['disciplina_cab'] if chave in locais + ['CONS'] else '—'
        idx.append(v)
    blocos = [{'modelos': m['indice'], 'linhas': idx}]
    if m.get('mesclar_indice'):
        blocos = [{'modelo': m['indice'][i % 2], 'valores': v, 'mesclar': m['mesclar_indice']} for i, v in enumerate(idx)]
    blocos += [{'modelo': m['espaco'], 'valores': {}}, {'modelo': m['cab_desc'], 'valores': {c['n']: 'DESCRIÇÃO DAS PLANILHAS'}, 'mesclar': m['mesclar_cab']}]
    for nome, chave in abas:
        if chave not in D:
            raise SystemExit(f'PARADO: motor.textos.menu_desc sem a descrição da aba «{chave}»')
        blocos.append({'modelo': m['desc'], 'valores': {c['n']: nome.upper(), c['aba']: D[chave]}, 'mesclar': m['mesclar_desc']})
        blocos.append({'modelo': m['espaco_desc'], 'valores': {}})
    return blocos


# ====================================================================== lista mestra
def lista_mestra(ctx, A):
    """Pranchas usadas no arquivo: código, título lido pelas frentes, revisão e arquivo do inventário."""
    LM = _T(ctx).get('lista_mestra') or {}
    inv = list(csv.DictReader(open(ctx.cam(ctx.cfg['caminhos']['inventario']), encoding='utf-8')))
    getattr(ctx, 'lidos', set()).add(os.path.abspath(ctx.cam(ctx.cfg['caminhos']['inventario'])))
    tit = collections.defaultdict(collections.Counter)
    for x in ctx.linhas:
        if x['arq'] == A:
            tit[str(x['prancha'])][titulo_folha(ctx, x.get('folha_titulo'))] += 1
    nomes = LM.get('disc_nomes') or {}; col_rev = LM.get('coluna_rev', 'rev_arq')
    out = []
    for p in sorted(tit):
        r = next((r for r in inv if os.path.basename(r['arq']).startswith(p + '-R') and r['arq'].lower().endswith('.pdf')), None)
        if r is None:
            r = next((r for r in inv if os.path.basename(r['arq']).startswith(p + '-R')), None)
        md = re.search(LM.get('disc_regex', r'^[^.]+\.([^.]+)'), p); mn = re.search(LM.get('num_regex', r'^(?:[^.]+\.){3}([^.]+)'), p)
        disc = md.group(1) if md else p
        out.append({'codigo': p, 'num': mn.group(1) if mn else '', 'titulo': tit[p].most_common(1)[0][0], 'rev': (r or {}).get(col_rev, ''),
                    'arquivo': os.path.basename((r or {}).get('arq', '')), 'disciplina': nomes.get(disc, disc)})
    return out


def lm_blocos(ctx, b, lm):
    k = b['lista_mestra']; c = k['cols']; LM = _T(ctx).get('lista_mestra') or {}; lin = []
    for i, o in enumerate(lm):
        v = {c['n']: i + 1}
        for campo, col in c.items():
            if campo == 'n':
                continue
            v[col] = {'disciplina': o['disciplina'], 'disc': o['disciplina'], 'codigo': o['codigo'], 'num': o['num'], 'titulo': o['titulo'],
                      'rev': o['rev'], 'arquivo': o['arquivo'], 'tipo': LM.get('tipo', 'Projeto Executivo'), 'pacote': o['disciplina'],
                      'fase': LM.get('fase', 'Executivo'), 'folha': f'{i + 1:02d}/{len(lm):02d}'}[campo]
        lin.append(v)
    return [{'modelos': k['modelos'], 'linhas': lin}]


def lm_celulas(ctx, b, lm, cfg_a):
    k = b['lista_mestra']; OB = ctx.cfg['obra']; out = {}
    ident = f"Obra: {OB['nome']}  |  Cliente: {OB['cliente']}  |  {OB['cidade']}"
    for ref, t in (k.get('celulas') or {}).items():
        out[ref] = t.format(titulo=OB['titulo'], TITULO=OB['titulo'].upper(), id=ident, projetos=cfg_a['projetos_txt'], n=len(lm),
                            endereco=OB.get('endereco', ''), cliente=OB['cliente'], proprietario=OB.get('proprietario', OB['cliente']))
    return out


# ====================================================================== API: blocos
def blocos(ctx, A, b, abas_local, locais_a, abas_xml):
    g = next((x for x in (f(ctx, A, b, abas_local, locais_a, abas_xml) for f in ganchos(ctx, 'textos_blocos')) if x is not None), None)
    if g is not None:
        return g
    cfg_a = ctx.cfg['arquivos'][A]
    secs, exclus = consideracoes(ctx, A, locais_a)
    lm = lista_mestra(ctx, A)
    abas = [(b['consid']['aba'], 'CONSID')] + [(abas_local[l], l) for l in locais_a] + [(b['consolidada']['aba'], 'CONS'), (b['lista_mestra']['aba'], 'LM')]
    return {'listas_texto': [{'xml': abas_xml[b['consid']['aba']], 'manter_ate': b['consid']['manter_ate'], 'blocos': consid_blocos(ctx, b, secs, exclus)},
                             {'xml': abas_xml[b['menu']['aba']], 'manter_ate': b['menu']['manter_ate'], 'blocos': menu_blocos(ctx, b, abas, cfg_a)},
                             {'xml': abas_xml[b['lista_mestra']['aba']], 'manter_ate': b['lista_mestra']['manter_ate'], 'blocos': lm_blocos(ctx, b, lm)}],
            'textos_celula': [{'xml': abas_xml[b['lista_mestra']['aba']], 'celulas': lm_celulas(ctx, b, lm, cfg_a)}]}


# ====================================================================== pós-processo do pacote
def textos_fixos(ctx, pk):
    """Obra-modelo → esta obra em desenhos, estilos e propriedades (o preenchedor troca só desenhos e textos compartilhados)."""
    cfg = ctx.cfg; T = _T(ctx); OB = cfg['obra']
    for n in list(pk.p):
        if not (n.startswith('xl/drawings/drawing') or n in ('xl/styles.xml', 'xl/sharedStrings.xml', 'docProps/app.xml')) or not n.endswith('.xml'):
            continue
        t = pk.txt(n)
        for a_, b_ in cfg.get('textos') or []:
            t = t.replace(escape(a_), escape(b_))
        for a_, b_ in T.get('desenho_trocas') or []:
            t = re.sub(a_, b_, t)
        if n.startswith('xl/drawings/drawing'):   # caixa DATA do cabeçalho: qualquer data da obra-modelo → emissão desta revisão
            t = re.sub(r"<xdr:(?:twoCellAnchor|oneCellAnchor)\b(?:(?!</xdr:(?:twoCellAnchor|oneCellAnchor)>).)*?name=\"[^\"]*DATA[^\"]*\".*?</xdr:(?:twoCellAnchor|oneCellAnchor)>",
                       lambda m: re.sub(r'\d{2}/\d{2}/\d{4}', OB['emissao'], m.group(0)), t, flags=re.S)
        pk.put(n, t)
    if 'docProps/core.xml' in pk.p:
        c = pk.txt('docProps/core.xml'); autor = T.get('autor', EMPRESA)
        tit = T.get('titulo_doc', 'Levantamento · {obra} · {rev}').format(obra=OB['nome'], rev=OB['rev'])
        for tag, val in (('dc:creator', autor), ('cp:lastModifiedBy', autor), ('dc:title', tit), ('dc:subject', ''), ('dc:description', ''),
                         ('cp:keywords', ''), ('cp:category', '')):
            c = re.sub(r'<%s>.*?</%s>|<%s/>' % (tag, tag, tag), f'<{tag}>{escape(val)}</{tag}>', c, flags=re.S)
        pk.put('docProps/core.xml', c)
    if 'xl/workbook.xml' in pk.p:   # caminho absoluto do arquivo de origem sai
        pk.put('xl/workbook.xml', re.sub(r'<mc:AlternateContent\b[^>]*>(?:(?!</mc:AlternateContent>).)*?x15ac:absPath.*?</mc:AlternateContent>', '',
                                         pk.txt('xl/workbook.xml'), flags=re.S))


def compactar_textos(pk):
    """sharedStrings só com os textos usados (os da obra-modelo saem do pacote), índices renumerados. → nº de textos tirados."""
    if 'xl/sharedStrings.xml' not in pk.p:
        return 0
    sst = pk.txt('xl/sharedStrings.xml'); sis = re.findall(r'<si>.*?</si>|<si/>', sst, re.S)
    folhas = [n for n in pk.p if re.match(r'xl/worksheets/sheet\d+\.xml$', n)]
    usados = sorted({int(v) for n in folhas for v in re.findall(r'<c\b[^>]*\bt="s"[^>]*>\s*<v>(\d+)</v>', pk.txt(n))})
    mp = {o: i for i, o in enumerate(usados)}
    for n in folhas:
        pk.put(n, re.sub(r'(<c\b[^>]*\bt="s"[^>]*>\s*<v>)(\d+)(</v>)', lambda m: m.group(1) + str(mp[int(m.group(2))]) + m.group(3), pk.txt(n)))
    cab = re.match(r'(.*?<sst\b[^>]*>)', sst, re.S).group(1)
    cab = re.sub(r'\s(?:count|uniqueCount)="\d+"', '', cab).replace('<sst ', f'<sst count="{len(usados)}" uniqueCount="{len(usados)}" ', 1)
    pk.put('xl/sharedStrings.xml', cab + ''.join(sis[o] for o in usados) + '</sst>')
    return len(sis) - len(usados)


def termos(ctx, t):
    V = _T(ctx).get('varredura') or {}; fl = 0 if V.get('maiuscula') else re.I
    return [m.group(0) for rx in ctx.cfg.get('tokens_proibidos') or [] for m in re.finditer(rx, t, fl)]


def termos_texto(ctx, s):
    """M-09: nada de decisão, pedido ao projetista, resposta, aprovação ou rodada no texto ao cliente; «R0x» só como revisão de
    projeto (célula só com a revisão ou arquivo «…-R0x.pdf») ou rótulo da revisão do levantamento; data só a permitida."""
    M = ctx.cfg.get('termos_cliente') or {}; REV = ctx.cfg['obra']['rev']; out = []
    for rx in M.get('proibidos') or []:
        out += [m.group(0) for m in re.finditer(rx, s, re.I)]
    for m in re.finditer(r'\bR0[1-9]\b', s):
        if m.group(0) == REV and re.search(r'(?:Revis[ãa]o|·)\s*' + REV + r'\b', s):
            continue
        if s.strip() != m.group(0) and not re.search(r'-R0[1-9]\.\w{2,4}$', s.strip()):
            out.append(m.group(0))
    for m in re.finditer(r"\b\d{1,2}/\d{1,2}/(?:19|20)\d{2}\b|\b(?:de|em|dia|até|desde)\s+(?:[0-2]?\d|3[01])/(?:0?[1-9]|1[0-2])\b(?![/\d])(?!\s*[\x22”″'])", s, re.I):
        if not any(re.search(a, s) for a in M.get('datas_permitidas') or []):
            out.append(m.group(0))
    return out


def varrer_pacote(ctx, pk):
    """Termos proibidos em todo o XML do pacote (o tema fica fora) + M-09 em cada texto de célula, desenho e comentário."""
    achados = collections.Counter(); M = ctx.cfg.get('termos_cliente')
    for n, bt in pk.p.items():
        if n.endswith(('.xml', '.rels', '.vml')) and not n.startswith('xl/theme/'):
            x = bt.decode('utf-8', 'ignore') if isinstance(bt, bytes) else str(bt)
            alvo = [html.unescape(x)]
            if (_T(ctx).get('varredura') or {}).get('so_textos'):   # só os textos (células, caixas, propriedades) — não os atributos
                alvo = [html.unescape(s) for s in re.findall(r'<(?:t|a:t|vt:lpstr)\b[^>]*>(.*?)</(?:t|a:t|vt:lpstr)>', x, re.S)]
            for s in alvo:
                for t in termos(ctx, s):
                    achados[(n, t)] += 1
            if M:
                for s_ in re.findall(r'<(?:t|a:t)\b[^>]*>([^<]*)</(?:t|a:t)>', x):
                    for t in termos_texto(ctx, html.unescape(s_)):
                        achados[(n, f'M-09: {t} «{html.unescape(s_)[:90]}»')] += 1
    return achados


def pos_pacote(ctx, A, pk, passos=None):
    passos = passos or _T(ctx).get('pos_pacote') or ['textos_fixos', 'compactar', 'varrer']
    res = {}
    if 'textos_fixos' in passos:
        textos_fixos(ctx, pk)
    if 'compactar' in passos:
        res['textos_removidos'] = compactar_textos(pk)
    if 'varrer' in passos:
        ach = varrer_pacote(ctx, pk); res['termos'] = dict(ach)
        if ach:
            for (n, t), k in ach.items():
                ctx.falha('textos', f'{A}: termo proibido no pacote', f'{n}: {t} (×{k})')
            raise SystemExit(f'PARADO: {A} com termos proibidos no pacote: {dict(list(ach.items())[:12])}')
    return res
