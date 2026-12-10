"""Escritor de bases do motor: a planilha no modelo do cliente (as bases da ConstrutoraC), com a formatação dele (fase B da
ARQUITETURA-ALVO). Substitui, por configuração, o preparar_bases.py e o pós-processo do integrador de cada obra.

Passos para cada arquivo da obra:
  1 preparar     cópia da base-modelo do cliente; uma aba por local com itens (cópia da aba-modelo, com o desenho do
                 cabeçalho); depois da coluna de quantidade, uma coluna por grupo de torres a mais (locais por torre) e a
                 coluna Zona; a caixa DISCIPLINA do cabeçalho com «disciplina · local»; as abas de `apagar` saem
  2 preencher    o planilha-base-preencher.py da squad escreve as folhas (código, título, repetições) e as linhas (seção, item,
                 quantidade por folha), a partir de motor.abas(); célula no formato da obra (motor.celula)
  3 multiplicar  abaixo da linha de repetições entram as linhas de nº de torres de cada grupo e a de total na obra; cada
                 coluna de total da aba vira SUMPRODUCT(quantidades; repetições; nº de torres do grupo) — nos locais sem
                 grupo, SUMPRODUCT(quantidades; total na obra); tubo em barra, ROUNDUP(… / 6 × 1,05) (multiplicador à vista,
                 R57.11)
  4 consolidar   a lista consolidada da base: uma linha por descrição × unidade, colunas por local (SUMIF na aba do local),
                 total, preço unitário, preço total = SE(preço vazio; ""; total × preço), TOTAL GERAL
  5 textos       considerações, menu e lista mestra (scripts/motor/bases_textos.py, quando existir)
  6 fechar       abas vazias e de modelo fora, pacote coletado e validado, salvo

Configuração: o bloco `bases` da obra (geometria de cada base, como os integradores já usavam) e, na camada do motor,
`motor.base` {modelos: pasta das bases-modelo, rotulos_aba: {coluna: rótulo}, linha_total: rótulo}.
Uso: python3 scripts/motor/bases.py CAMADA.yaml --saida PASTA [--so AF] [--excel --provar PASTA_ENTREGUE]
"""
import argparse
import collections
import json
import os
import re
import subprocess
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
if os.path.dirname(AQUI) not in sys.path:
    sys.path.insert(0, os.path.dirname(AQUI))
sys.path.insert(0, AQUI)
import levantamento as LV  # noqa: E402
from motor import pacote as PK  # noqa: E402

SQ = os.path.dirname(os.path.dirname(AQUI))
PREENCHER = os.path.join(SQ, 'scripts', 'planilha-base-preencher.py')


def nome_aba(b, local):
    return b['aba_local'].replace('{local}', local).replace('{LOCAL}', local.upper())


def grupos_do_local(ctx, local):
    return [c for c in ctx.m['colunas'] if c['local'] == local and c.get('grupo') is not None]


def geometria(ctx, b, local, n_folhas_total=None):
    """Colunas da aba por local (1 = A): totais (um por coluna do motor daquele local), zona, 1ª e última folha."""
    q = PK.N(b['cols']['qtd']); k_tot = max(1, len(grupos_do_local(ctx, local)))
    zona = q + k_tot; f0 = PK.N(b['folhas'][0]) + k_tot; fN = PK.N(b['folhas'][1]) + k_tot
    if n_folhas_total and fN - f0 + 1 < n_folhas_total:
        fN = f0 + n_folhas_total - 1
    return {'qtd': q, 'k_tot': k_tot, 'zona': zona, 'f0': f0, 'fN': fN}


# ---------------------------------------------------------------- 1 preparar
def preparar(ctx, A, locais, n_folhas):
    cfg_a = ctx.cfg['arquivos'][A]; b = ctx.cfg['bases'][cfg_a['base']]
    pasta = ctx.cam((ctx.m.get('base') or {}).get('modelos') or ctx.cfg['caminhos']['modelo_bases'])
    pk = PK.Pacote(os.path.join(pasta, b['origem']))
    try:   # o limpador da squad (vínculos externos, nomes-lixo, painel de suplemento: R36.1), quando existir
        sys.path.insert(0, os.path.join(SQ, 'scripts'))
        import tempfile
        from xlsx_limpar_pacote import limpar_pacote
        tmp = tempfile.mktemp(suffix='.xlsx'); pk.salvar(tmp); limpar_pacote(tmp); pk = PK.Pacote(tmp); os.remove(tmp)
    except ImportError:
        pass
    disc = cfg_a.get('disciplina_cab', A); depois = b['depois_de']
    l1, l2 = b['linhas_cab']; lr = b['linha_rotulo']; unid = PK.N(b['cols']['unid'])
    rot = (ctx.m.get('base') or {}).get('rotulos_aba') or {}
    for loc in locais:
        g = geometria(ctx, b, loc, n_folhas); q = g['qtd']; ini = q + 1
        grupos = grupos_do_local(ctx, loc)
        def tr_aba(x, g=g, grupos=grupos):
            x = PK.inserir_colunas(x, ini, 1, fonte=unid, rotulos={lr: 'Zona'}, mesclar_como=[(l1, l2)] if l2 > l1 else None, larg_de=unid)
            for gi in range(len(grupos) - 1, 0, -1):   # colunas de total a mais: uma por grupo depois do primeiro
                x = PK.inserir_colunas(x, ini, 1, fonte=q, rotulos={lr: rot.get(grupos[gi]['nome'], grupos[gi]['nome'])},
                                       mesclar_como=[(l1, l2)] if l2 > l1 else None, larg_de=q)
            if grupos:
                x = PK.texto_celula(x, f'{PK.L(q)}{lr}', rot.get(grupos[0]['nome'], grupos[0]['nome']))
            extra = g['fN'] - (PK.N(b['folhas'][1]) + g['k_tot'])
            if extra > 0:   # mais folhas que a base tem colunas: alarga com o estilo da última folha
                x = PK.inserir_colunas(x, g['fN'] - extra + 1, extra, fonte=PK.N(b['folhas'][1]), larg_de=PK.N(b['folhas'][1]))
            for ref, t in (b.get('corrigir_cab') or {}).items():
                x = PK.texto_celula(x, ref, t)
            return PK.congelar(x, g['zona'], b['primeira'] - 1, f"{PK.L(g['f0'])}{b['primeira']}")
        def tr_des(d, loc=loc, k=g['k_tot']):
            d = PK.desloca_desenho(d, ini, k)
            return PK.texto_caixa(d, 'Header_DISCIPLINA', f'{disc} · {loc}')
        PK.copiar_aba(pk, b['aba_modelo'], nome_aba(b, loc), depois, tr_aba, tr_des); depois = nome_aba(b, loc)
    for nome in b.get('apagar') or []:
        if nome in [a['nome'] for a in pk.abas()]:
            PK.apagar_aba(pk, nome)
    return pk, b


# ---------------------------------------------------------------- 2 preencher (spec do planilha-base-preencher.py)
def ordem_torres(ctx):
    at = list(((ctx.m.get('torres') or {}).get('atalhos') or {}).keys())
    return {v: i for i, v in enumerate(at)}


def spec_aba(ctx, A, b, loc, linhas_aba, parte_xml, n_folhas):
    g = geometria(ctx, b, loc, n_folhas); ot = ordem_torres(ctx)
    chaves = sorted({k for la in linhas_aba for k in la['celulas']}, key=lambda k: (k[0], ot.get(k[2], 99) if len(k) > 2 else 0, k[1]))
    tit = collections.defaultdict(collections.Counter)
    for x in ctx.linhas:
        if x['arq'] == A and x['local'] == loc:
            k = (x['prancha'], x['mult'], x['torres']) if len(chaves and chaves[0]) > 2 else (x['prancha'], x['mult'])
            tit[k][x.get('folha_titulo') or ''] += 1
    folhas = [{'codigo': str(k[0]), 'titulo': (tit[k].most_common(1)[0][0] if tit[k] else str(k[0])),
               'mult': int(k[1]) if float(k[1]).is_integer() else k[1]} for k in chaves]
    fmt = (ctx.m.get('celula') or {})
    def q_txt(v):
        if v is None:
            return None
        v = LV.celula(ctx, v)
        return format(v, f".{fmt['formato_g']}g") if fmt.get('formato_g') else v
    fora = {r['id']: r for r in ctx.cfg.get('fora_do_total') or []}
    secoes = collections.OrderedDict()
    for la in linhas_aba:
        sec = la['secao']
        if sec.startswith('FORA:'):
            fid = sec[5:]; r = fora.get(fid) or {}
            ex = next((e for e in ctx.m.get('extras') or [] if e.get('fora') == fid), None)
            titulo = r.get('titulo') or (ex or {}).get('titulo') or f'FORA DO TOTAL · {fid}'
            nota = ((r.get('nota_por_arquivo') or {}).get(A) or r.get('nota') or (ex or {}).get('nota') or '')
            secoes.setdefault(titulo, []); sec = 'Nota: ' + nota if nota else titulo
        secoes.setdefault(sec, []).append({'desc': la['desc'], 'unid': la['unid'], 'calc': 'barra' if la['unid'] == 'br' else 'soma',
                                           'codigo': la.get('zona') or '', 'qtd': [q_txt(la['celulas'].get(k)) for k in chaves]})
    if not secoes:   # local sem itens (aba mantida): uma seção com o aviso da obra
        cfg_a = ctx.cfg['arquivos'][A]
        aviso = ((cfg_a.get('aviso') or {}).get(loc) or cfg_a.get('aviso_sem_itens') or ctx.cfg.get('aviso_sem_itens_padrao')
                 or f"Sem itens de {cfg_a.get('disciplina_cab', A)} neste local.")
        secoes[aviso] = []
    cols = dict(b['cols']); cols['codigo'] = PK.L(g['zona'])
    ms = b.get('mesclar_secao'); ms = ms.replace('{zona}', PK.L(g['zona'])) if ms else None
    return {'xml': parte_xml, 'c0': PK.L(g['f0']), 'cN': PK.L(g['fN']), 'cols': cols, 'cab': b['cab'], 'mult_linha': b['mult_linha'],
            'primeira': b['primeira'], 'modelo_secao': b['modelo_secao'], 'modelos_item': b['modelos_item'], 'mesclar_secao': ms,
            'folhas': folhas, 'secoes': [{'titulo': t, 'itens': its} for t, its in secoes.items()]}, chaves, g


# ---------------------------------------------------------------- 3 multiplicadores à vista e totais por grupo
def multiplicar(ctx, pk, b, loc, chaves, g):
    a = pk.aba(nome_aba(b, loc)); parte = a['parte']; x = pk.txt(parte)
    R1 = b['mult_linha']; grupos = grupos_do_local(ctx, loc)
    todos_g = [c for c in ctx.m['colunas'] if c.get('grupo') is not None]
    n_aux = (len(todos_g) if todos_g else 0) + 1   # um por grupo da obra + total na obra
    x = deslocar_linhas(x, R1, n_aux)
    usadas = [PK.L(g['f0'] + i) for i in range(len(chaves))]
    c0, cu = PK.L(g['f0']), (usadas[-1] if usadas else PK.L(g['f0']))
    M = linhas_modelo(x); at1, est1, raw1 = M[R1]
    s_rot = est1.get(b['cols']['desc']); s_num = est1.get(c0)
    novas = []
    rot = (ctx.m.get('base') or {}).get('linha_total') or 'Total na obra = repetições × nº de torres'
    for i, gr in enumerate(todos_g):
        r = R1 + 1 + i; cel = [PK.cel_nova(f"{b['cols']['desc']}{r}", s_rot, f"Nº de torres · {gr['nome']}")]
        for j, k in enumerate(chaves):
            ts = LV.torres_da_linha(ctx, k[2], loc) if len(k) > 2 else frozenset()
            v = len((ts or frozenset()) & set(gr['grupo'])) if gr['local'] == loc else 0
            cel.append(f'<c r="{usadas[j]}{r}"{f" s={chr(34)}{s_num}{chr(34)}" if s_num else ""}><v>{v}</v></c>')
        novas.append(f'<row r="{r}" {at1}>' + ''.join(cel) + '</row>')
    rT = R1 + n_aux
    cel = [PK.cel_nova(f"{b['cols']['desc']}{rT}", s_rot, rot)]
    for j, _k in enumerate(chaves):
        c = usadas[j]
        f = f'{c}{R1}*(' + '+'.join(f'{c}{R1 + 1 + i}' for i in range(len(todos_g))) + ')' if (grupos and todos_g) else f'{c}{R1}'
        cel.append(f'<c r="{c}{rT}"{f" s={chr(34)}{s_num}{chr(34)}" if s_num else ""}><f>{f}</f></c>')
    novas.append(f'<row r="{rT}" {at1}>' + ''.join(cel) + '</row>')
    x = re.sub(r'(<row r="%d"[^>]*?(?:/>|>.*?</row>))' % R1, lambda m: m.group(1) + ''.join(novas), x, count=1, flags=re.S)
    # totais de cada linha de item: SUMPRODUCT à vista (e ROUNDUP para tubo em barra)
    q = g['qtd']; tot_cols = [PK.L(q + i) for i in range(g['k_tot'])]
    def linha(m):
        r = int(m.group(1)); corpo = m.group(0)
        if r < b['primeira'] + n_aux:
            return corpo
        un = re.search(r'<c r="%s%d"[^>]*?t="inlineStr"[^>]*><is><t[^>]*>([^<]*)</t>' % (b['cols']['unid'], r), corpo)
        if not un:
            return corpo
        barra = un.group(1) == 'br'
        for i, tc in enumerate(tot_cols):
            if grupos:
                f = f'SUMPRODUCT({c0}{r}:{cu}{r},{c0}${R1}:{cu}${R1},{c0}${R1 + 1 + todos_g.index(grupos[i])}:{cu}${R1 + 1 + todos_g.index(grupos[i])})'
            else:
                f = f'SUMPRODUCT({c0}{r}:{cu}{r},{c0}${rT}:{cu}${rT})'
            if barra:
                f = f'ROUNDUP(({f})/6*1.05,0)'
            corpo = re.sub(r'(<c r="%s%d"[^>]*?)(?:/>|>.*?</c>)' % (tc, r), lambda q_: f'{re.sub(r"\s*t=\"[^\"]*\"", "", q_.group(1))}><f>{f}</f></c>', corpo, count=1, flags=re.S)
        return corpo
    x = re.sub(r'<row r="(\d+)"[^>]*?(?:/>|>.*?</row>)', linha, x, flags=re.S)
    x = PK.ocultar_colunas(x, g['f0'] + len(chaves), g['fN'])   # folhas sem uso ocultas
    ult = max(int(m_) for m_ in re.findall(r'<row r="(\d+)"', x))
    pk.put(parte, x)
    PK.area_impressao(pk, nome_aba(b, loc), cu, ult)
    PK.pagina(pk, nome_aba(b, loc), 'landscape', (1, b['primeira'] - 1 + n_aux))
    return n_aux


def deslocar_linhas(x, apos, k):
    def row(m):
        r = int(m.group(1))
        if r <= apos:
            return m.group(0)
        s = re.sub(r'^<row r="\d+"', f'<row r="{r + k}"', m.group(0))
        s = re.sub(r'<c r="([A-Z]+)%d"' % r, lambda c: f'<c r="{c.group(1)}{r + k}"', s)
        return re.sub(r'(<f>)(.*?)(</f>)', lambda q: q.group(1) + re.sub(r'(?<![A-Z$])(\$?[A-Z]{1,3}\$?)(\d+)(?!\d)',
                      lambda z: z.group(1) + str(int(z.group(2)) + k if int(z.group(2)) > apos else int(z.group(2))), q.group(2)) + q.group(3), s)
    x = re.sub(r'<row r="(\d+)"[^>]*?(?:/>|>.*?</row>)', row, x, flags=re.S)
    def mc(m):
        (ca, ra), (cb, rb) = (re.match(r'([A-Z]+)(\d+)', p).groups() for p in m.group(1).split(':'))
        ra, rb = int(ra), int(rb)
        return f'<mergeCell ref="{ca}{ra + k if ra > apos else ra}:{cb}{rb + k if rb > apos else rb}"/>'
    return re.sub(r'<mergeCell ref="([A-Z]+\d+:[A-Z]+\d+)"/>', mc, x)


def linhas_modelo(x):
    out = {}
    for m in re.finditer(r'<row r="(\d+)"([^>]*?)(?:/>|>(.*?)</row>)', x, re.S):
        est = {}
        for c in re.finditer(r'<c r="([A-Z]+)\d+"([^>]*?)(?:/>|>.*?</c>)', m.group(3) or '', re.S):
            s = re.search(r'\bs="(\d+)"', c.group(2)); est[c.group(1)] = s.group(1) if s else None
        out[int(m.group(1))] = (re.sub(r'\s*spans="[^"]*"', '', m.group(2)).strip(), est, m.group(0))
    return out


# ---------------------------------------------------------------- 4 consolidada
def consolidar(ctx, pk, b, A, abas_local, totais_aba, cons):
    k = b['consolidada']; a = pk.aba(k['aba']); parte = a['parte']; x = pk.txt(parte); M = linhas_modelo(x)
    cab_at, cab_est, _ = M[k['cab']]; its = [M[i] for i in k['itens']]; cat = M.get(k['cat']) if k.get('cat') else None
    s_q = cab_est.get('C')
    cols = ctx.m['colunas']; nq = len(cols)
    com_fam = any('familia' in l for l in cons)
    rot = ['Descrição', 'Unid.'] + [c['nome'] for c in cols] + ['Qtde. Total', 'Preço Unit. (R$)', 'Preço Total (R$)'] + \
          (['Família (aux.)', 'Observação'] if com_fam else [])
    out = [M[r][2] for r in sorted(M) if r <= k['manter_ate']]
    out = [re.sub(r'(<c [^>]*>)(<f[^>]*>.*?</f>|<f[^>]*/>)<v>[^<]*</v>', r'\1\2', o, flags=re.S) for o in out]
    r = k['manter_ate'] + 1; hdr = r
    cab_at2 = re.sub(r'\s*(?:ht|customHeight)="[^"]*"', '', cab_at) + ' ht="33" customHeight="1"'   # rótulos longos em 2 linhas
    out.append(f'<row r="{r}" {cab_at2.strip()}>' + ''.join(PK.cel_nova(f'{PK.L(i + 1)}{r}', cab_est.get('A') if i == 0 else s_q, t) for i, t in enumerate(rot)) + '</row>')
    r += 1
    cQ = 3 + nq; cP = cQ + 1; cT = cP + 1
    ordem = ctx.cfg['arquivos'][A].get('ordem_disciplinas') or []
    tem_cat = bool(k.get('cat'))
    blocos = collections.OrderedDict()
    for lin in cons:
        blocos.setdefault(lin.get('disciplina', '') if tem_cat else '', []).append(lin)
    for disc in sorted(blocos, key=lambda d: ordem.index(d) if d in ordem else 99):
        if tem_cat and cat and disc:
            c_at, c_est, _ = cat
            out.append(f'<row r="{r}" {c_at}>' + PK.cel_nova(f'A{r}', c_est.get('A'), disc.upper()) + '</row>'); r += 1
        for j, lin in enumerate(blocos[disc]):
            at, est, _ = its[j % len(its)]; sA, sB, sC = est.get('A'), est.get('B'), est.get('C') or s_q
            cel = [PK.cel_nova(f'A{r}', sA, lin['desc']), PK.cel_nova(f'B{r}', sB, lin['unid'])]
            for i, c in enumerate(cols):
                ref = f'{PK.L(3 + i)}{r}'
                if (c['local'], c['nome']) in totais_aba:
                    aba, col = totais_aba[(c['local'], c['nome'])]; R = "'" + aba.replace("'", "''") + "'"
                    f = f"SUMIF({R}!${b['cols']['desc']}$1:${b['cols']['desc']}$5000,$A{r},{R}!${col}$1:${col}$5000)"
                    cel.append(f'<c r="{ref}"{f" s={chr(34)}{sC}{chr(34)}" if sC else ""}><f>{PK.esc(f)}</f></c>')
                else:
                    cel.append(f'<c r="{ref}"{f" s={chr(34)}{sC}{chr(34)}" if sC else ""}/>')
            cel.append(f'<c r="{PK.L(cQ)}{r}"{f" s={chr(34)}{sC}{chr(34)}" if sC else ""}><f>SUM(C{r}:{PK.L(cQ - 1)}{r})</f></c>')
            pu = lin.get('preco_unit')
            cel.append(f'<c r="{PK.L(cP)}{r}"{f" s={chr(34)}{sC}{chr(34)}" if sC else ""}' + (f'><v>{pu}</v></c>' if pu is not None else '/>'))
            cel.append(f'<c r="{PK.L(cT)}{r}"{f" s={chr(34)}{sC}{chr(34)}" if sC else ""}><f>{PK.esc(f"IF({PK.L(cP)}{r}=\"\",\"\",{PK.L(cQ)}{r}*{PK.L(cP)}{r})")}</f></c>')
            if com_fam:
                cel.append(PK.cel_nova(f'{PK.L(cT + 1)}{r}', sB, lin.get('familia') or ''))
                cel.append(PK.cel_nova(f'{PK.L(cT + 2)}{r}', sB, lin.get('obs') or ''))
            out.append(f'<row r="{r}" {at}>' + ''.join(cel) + '</row>'); r += 1
    fim = r - 1
    mt = M.get(k.get('total')); t_at, t_est, _ = mt if mt else (cab_at, cab_est, '')
    out.append(f'<row r="{r}" {t_at}>' + PK.cel_nova(f'A{r}', t_est.get('A'), 'TOTAL GERAL')
               + f'<c r="{PK.L(cT)}{r}"><f>SUM({PK.L(cT)}{hdr + 1}:{PK.L(cT)}{fim})</f></c></row>')
    x = re.sub(r'<sheetData>.*?</sheetData>|<sheetData/>', lambda _: '<sheetData>' + ''.join(out) + '</sheetData>', x, flags=re.S)
    # mesclas do topo (título) ficam; com mesclar_titulo, vão até a última coluna da lista (o título não encosta no logo)
    merges = [m_ for m_ in re.findall(r'<mergeCell ref="([^"]+)"/>', x) if int(re.search(r'(\d+)$', m_).group(1)) <= k['manter_ate']]
    if k.get('mesclar_titulo'):
        merges = [re.sub(r'^([A-Z]+)(\d+):[A-Z]+(\d+)$', lambda q_: f'{q_.group(1)}{q_.group(2)}:{PK.L(cT + (2 if com_fam else 0))}{q_.group(3)}', m_) for m_ in merges]
    x = re.sub(r'<mergeCells\b.*?</mergeCells>|<mergeCells[^>]*/>', '', x, flags=re.S)
    if merges:
        bloco = f'<mergeCells count="{len(merges)}">' + ''.join(f'<mergeCell ref="{m_}"/>' for m_ in merges) + '</mergeCells>'
        x = x.replace('</sheetData>', '</sheetData>' + bloco, 1)
    x = re.sub(r'<conditionalFormatting .*?</conditionalFormatting>', '', x, flags=re.S)
    x = re.sub(r'<dataValidations .*?</dataValidations>', '', x, flags=re.S)
    cU = cT + (2 if com_fam else 0)
    x = re.sub(r'<dimension ref="[^"]*"/>', f'<dimension ref="A1:{PK.L(cU)}{r}"/>', x)
    x = re.sub(r'<autoFilter [^>]*/>|<autoFilter .*?</autoFilter>', '', x, flags=re.S)
    wA = re.search(r'<col min="1" max="\d+" width="([\d.]+)"', x); wA = min(float(wA.group(1)), 90) if wA else 60
    larg = ''.join(f'<col min="{3 + i}" max="{3 + i}" width="{max(15, min(len(c["nome"]) + 3, 40))}" customWidth="1"/>' for i, c in enumerate(cols))
    x = re.sub(r'<cols>.*?</cols>', f'<cols><col min="1" max="1" width="{wA}" customWidth="1"/><col min="2" max="2" width="9" customWidth="1"/>'
                                    f'{larg}<col min="{cQ}" max="{cQ}" width="15" customWidth="1"/><col min="{cP}" max="{cT}" width="17" customWidth="1"/>'
                                    + (f'<col min="{cT + 1}" max="{cT + 1}" width="30" customWidth="1"/><col min="{cT + 2}" max="{cT + 2}" width="60" customWidth="1"/>' if com_fam else '')
                                    + '</cols>', x, flags=re.S)
    x = re.sub(r'<sheetView\b.*?</sheetView>|<sheetView\b[^>]*/>',
               f'<sheetView showGridLines="0" workbookViewId="0"><pane ySplit="{hdr}" topLeftCell="A{hdr + 1}" activePane="bottomLeft" state="frozen"/>'
               f'<selection pane="bottomLeft" activeCell="A{hdr + 1}" sqref="A{hdr + 1}"/></sheetView>', x, count=1, flags=re.S)
    pk.put(parte, x)
    PK.area_impressao(pk, k['aba'], PK.L(cT + (2 if com_fam else 0)), r)
    PK.pagina(pk, k['aba'], 'landscape', (hdr, hdr))


# ---------------------------------------------------------------- tudo
def escrever_arquivo(ctx, A, r, saida, textos_ligados=True):
    cfg_a = ctx.cfg['arquivos'][A]
    abas_m = r['abas']
    manter = ((ctx.m.get('textos') or {}).get('local_vazio') or 'apagar') == 'manter'   # Obra U: a aba do local sem itens fica, com o aviso
    locais = [l for l in ctx.cfg['contrato']['locais'] if abas_m.get(l) or manter]
    n_folhas = max((len({k for la in abas_m.get(l, []) for k in la['celulas']}) for l in locais), default=1)
    pk, b = preparar(ctx, A, locais, n_folhas)
    import tempfile
    base_tmp = tempfile.mktemp(suffix='.xlsx'); pk.salvar(base_tmp)
    abas_xml = {a['nome']: a['parte'] for a in PK.Pacote(base_tmp).abas()}
    lev, metas = [], {}
    for loc in locais:
        spec, chaves, g = spec_aba(ctx, A, b, loc, abas_m.get(loc, []), abas_xml[nome_aba(b, loc)], n_folhas)
        lev.append(spec); metas[loc] = (chaves, g)
    textos = {}
    if textos_ligados:
        try:
            from motor import bases_textos as BT
        except ImportError:
            BT = None
        if BT is not None:
            textos = BT.blocos(ctx, A, b, {l: nome_aba(b, l) for l in locais}, locais, abas_xml) or {}
    sp = {'modelo': base_tmp, 'saida': tempfile.mktemp(suffix='.xlsx'), 'textos': ctx.cfg.get('textos') or [], 'levantamento': lev, **textos}
    sp_arq = tempfile.mktemp(suffix='.json'); json.dump(sp, open(sp_arq, 'w', encoding='utf-8'), ensure_ascii=False)
    rp = subprocess.run([sys.executable, PREENCHER, sp_arq], capture_output=True, text=True)
    if rp.returncode != 0 or not os.path.exists(sp['saida']):
        raise SystemExit(f'{A}: o preenchedor não gerou a planilha\n{rp.stdout[-800:]}\n{rp.stderr[-800:]}')
    pk = PK.Pacote(sp['saida'])
    totais = {}
    for loc in locais:
        chaves, g = metas[loc]
        multiplicar(ctx, pk, b, loc, chaves, g)
        grupos = grupos_do_local(ctx, loc)
        for i, c in enumerate(grupos or [c for c in ctx.m['colunas'] if c['local'] == loc]):
            totais[(loc, c['nome'])] = (nome_aba(b, loc), PK.L(g['qtd'] + i))
    consolidar(ctx, pk, b, A, {l: nome_aba(b, l) for l in locais}, totais, r['consolidada'])
    if textos_ligados:
        try:
            from motor import bases_textos as BT
        except ImportError:
            BT = None
        if BT is not None and hasattr(BT, 'pos_pacote'):
            BT.pos_pacote(ctx, A, pk)
    pk.p.pop('xl/calcChain.xml', None)
    PK.coletar(pk); PK.app_xml(pk); PK.validar(pk)
    out = os.path.join(saida, r['arquivo']); pk.salvar(out)
    for p in (base_tmp, sp['saida'], sp['saida'] + '.linhas.json', sp_arq):
        if os.path.exists(p):
            os.remove(p)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('config'); ap.add_argument('--saida', required=True); ap.add_argument('--so')
    ap.add_argument('--excel', action='store_true'); ap.add_argument('--provar')
    ap.add_argument('--sem-textos', action='store_true', help='não escreve considerações, menu e lista mestra (bases_textos.py)')
    ap.add_argument('--sem-painel', action='store_true', help='não monta a aba «Dashboard · Orçamento» (painel.py; precisa do Excel)')
    a = ap.parse_args()
    cfg = LV.ler_config(a.config)
    ctx, res = LV.rodar(cfg, a.so.split(',') if a.so else None)
    os.makedirs(a.saida, exist_ok=True)
    feitos = []
    for A, r in res.items():
        if r.get('memorial') is not None or not r.get('abas'):
            print(f'{A}: memorial de cabos/sem abas — no formato padrão do motor (escrever.py)'); continue
        feitos.append(escrever_arquivo(ctx, A, r, a.saida, textos_ligados=not a.sem_textos)); print(f'{A}: {os.path.basename(feitos[-1])}')
    paineis = {}
    if a.excel and not a.sem_painel and (ctx.m or {}).get('painel_de'):
        import painel as PN
        P = PN.carregar(ctx)
        for A, r in res.items():
            arq = os.path.join(a.saida, r['arquivo'])
            if os.path.exists(arq) and A in (P.get('arquivos') or {}):
                paineis[A] = PN.aplicar(ctx, P, A, arq, r['consolidada']); print(f'{A}: painel «{PN.NOME}» importado pelo Excel')
    if a.excel:
        import escrever as ES
        for l in ES.recalcular_excel(a.saida):
            print('  ' + l)
    if a.provar:
        import escrever as ES
        so = {A: r for A, r in res.items() if os.path.exists(os.path.join(a.saida, r['arquivo']))}
        ruim = ES.provar_escritas(so, a.saida, a.provar, ctx)
        if paineis:
            import painel as PN
            for A, info in paineis.items():
                prob = PN.conferir(ctx, A, os.path.join(a.saida, res[A]['arquivo']), info, res[A]['consolidada'])
                prob += PN.comparar_entregue(os.path.join(a.saida, res[A]['arquivo']), os.path.join(a.provar, res[A]['arquivo']))
                print(f"{'OK    ' if not prob else 'FALHA '}  {A}: painel = motor (total, locais, famílias) e = painel entregue, célula a célula"
                      + ''.join(f'\n          {p}' for p in prob[:8]))
                ruim += bool(prob)
        print('PROVA DA BASE OK: a planilha no modelo do cliente, recalculada pelo Excel, dá a entregue item a item' if not ruim
              else f'PROVA DA BASE FALHOU em {ruim} arquivo(s)')
        sys.exit(1 if ruim else 0)


if __name__ == '__main__':
    main()
