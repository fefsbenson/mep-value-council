"""Motor de levantamento da squad: das entregas das frentes aos valores da planilha (fase B da data/ARQUITETURA-ALVO.md).

Por que existe: cada obra reescrevia o próprio integrador (Obra U 896 linhas, Obra D 566, Obra P2 1.379) e as correções do
operador entravam editando código. Aqui fica a mecânica comum, igual em toda obra; o que é da obra vem da configuração.

Esteira (cada etapa é uma função sobre o Contexto; a ordem vem da configuração `motor.etapas`, com o padrão abaixo):
  carregar        lê `<levantamento>/<frente>/itens.json`, confere o contrato (falha listada, não corrigida), limpa a descrição,
                  normaliza a unidade, resolve as torres de cada linha e o arquivo (planilha) pela disciplina
  extras          entradas extras por frente (ex.: equipamentos dos apartamentos, fora do total)
  correcoes       o livro de correções (`correcoes` da obra): cada item tem um `tipo` registrado em REGRAS; sem tipo = troca de torres
  fora_do_total   classifica as linhas que vão para as seções FORA DO TOTAL (a 1ª regra que casa decide)
  travas          linha que casa com a trava e está no total para o motor (ex.: rede da concessionária)
  unidades        a mesma descrição com «pç» e «un» no mesmo arquivo vira «un»
Depois, por arquivo: `abas()` monta as linhas de cada aba de local (célula por folha, como a planilha) e `consolidada()` faz o
que a lista consolidada faz (SUMIF da descrição em cada aba, sem distinguir maiúscula), com o preço.

Extensão sem mexer neste arquivo: um módulo em scripts/motor/regras/ (carregado sozinho) registra
  @regra('tipo')          um tipo de correção do livro (função f(ctx, correcao))
  @etapa('nome')          uma etapa da esteira (função f(ctx)); a obra a liga em `motor.etapas`
  @gancho(ponto, 'nome')  um gancho num ponto do núcleo; a obra o liga em `motor.ganchos: [nome, ...]`. Pontos:
      chave_folha(ctx, x, local)            → chave da coluna de folha da linha (None = a padrão)
      pos_linha(ctx, A, local, linha_aba)   → ajusta uma linha da aba depois das células (ex.: tubo em barra, ROUNDUP)
      preco(ctx, A, desc, unid)             → registro de preço (dict com preco_unit) ou None para seguir a regra padrão
      pos_consolidada(ctx, A, linhas)       → ajusta as linhas da consolidada (ex.: coluna Disciplina)
      ler_entregue(ctx, A, xlsx)            → (provar.py) lê a planilha entregue que tem outro formato
Memorial de cabos: `motor.cabos.arquivos: [CAB]` manda o arquivo para scripts/motor/cabos.py (circuito × função).

Configuração: a da obra (o YAML do integrador) + uma camada do motor (`herda:` aponta a da obra; as chaves da camada prevalecem).
  motor.colunas      colunas da consolidada: [{nome, local, grupo?}] — grupo = lista de torres (fator = quantas torres da linha
                     caem no grupo); sem grupo, fator 1
  motor.torres       {campo, lista, atalhos: {"01-08": [...], ...}, locais: [locais em que a linha se repete por torre]}
  motor.celula       {acumular: 6, formato_g: 10} (Obra P2: a célula leva o texto .10g) ou {arredondar: 2} (preenchedor padrão)
  motor.precos       {chave: [arquivo, desc] | [desc, unid], arredondar_unit: 2, ...}

Uso: python3 scripts/motor/levantamento.py calcular CONFIG.yaml [--json SAIDA] [--so AF,HS]
"""
import argparse
import collections
import copy
import importlib
import json
import os
import pkgutil
import re
import sys
import unicodedata

import yaml

AQUI = os.path.dirname(os.path.abspath(__file__))
SQ = os.path.dirname(os.path.dirname(AQUI))
if os.path.dirname(AQUI) not in sys.path:   # scripts/ no caminho: o registro é sempre o módulo motor.registro, rode por onde rodar
    sys.path.insert(0, os.path.dirname(AQUI))
from motor.registro import REGRAS, ETAPAS, GANCHOS, regra, etapa, gancho, ganchos  # noqa: E402

ETAPAS_PADRAO = ['carregar', 'extras', 'correcoes', 'fora_do_total', 'travas', 'unidades']


# ====================================================================== configuração
def mesclar(base, camada):
    out = copy.deepcopy(base)
    for k, v in (camada or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = mesclar(out[k], v)
        else:
            out[k] = copy.deepcopy(v)
    return out


def ler_config(caminho):
    """Lê a configuração; `herda:` (relativo a este arquivo) traz a da obra, e as chaves daqui prevalecem. Os caminhos da obra
    continuam relativos à pasta da configuração da obra (`_raiz`)."""
    caminho = os.path.abspath(caminho)
    c = yaml.safe_load(open(caminho, encoding='utf-8')) or {}
    raiz = os.path.dirname(caminho)
    m_ = c.get('motor') or {}
    for k in ('familias_de', 'painel_de'):   # arquivo apontado por uma camada: relativo à camada que o declarou
        if m_.get(k) and not os.path.isabs(m_[k]):
            m_[k] = os.path.normpath(os.path.join(raiz, m_[k]))
    if c.get('herda'):
        pai_cam = os.path.normpath(os.path.join(raiz, c['herda']))
        pai = ler_config(pai_cam)
        c = mesclar(pai, {k: v for k, v in c.items() if k != 'herda'})
        c.setdefault('_raiz', pai['_raiz'])
    else:
        c['_raiz'] = raiz
    c['_arquivo'] = caminho
    return c


class Contexto:
    def __init__(self, cfg):
        self.cfg = cfg
        self.raiz = cfg['_raiz']
        self.linhas = []
        self.falhas = collections.defaultdict(lambda: collections.defaultdict(list))   # frente → regra → [detalhes]
        self.correcoes = []      # o que cada correção fez (id, ação, resultado, delta)
        self.faltam = []         # (frente, arquivo esperado)
        self.achados = []        # o que o motor viu e o operador deve saber (não para a esteira)
        self.lidos = set()       # todo arquivo de dado que o motor leu (a esteira usa esta lista como as entradas do cálculo)
        self.m = cfg.get('motor') or {}

    def abrir_json(self, p):
        """Lê um JSON de dado e registra que leu (plugins: usar sempre esta função para ler dado da obra)."""
        self.lidos.add(os.path.abspath(p))
        return json.load(open(p, encoding='utf-8'))

    def cam(self, p):
        return p if os.path.isabs(p) else os.path.normpath(os.path.join(self.raiz, p))

    def falha(self, frente, regra, det):
        self.falhas[frente][regra].append(det)

    @property
    def lev(self):
        return self.cam(self.cfg['caminhos']['levantamento'])


# ====================================================================== texto
def limpar(t, regras):
    t = str(t if t is not None else '')
    for pad, rep in regras or []:
        t = re.sub(pad, rep, t)
    return t.strip(' ;,·-—')


def familia_palavra(t):
    w = re.findall(r'[a-z]+', unicodedata.normalize('NFKD', str(t)).encode('ascii', 'ignore').decode().lower())
    return w[0] if w else ''


# ====================================================================== torres
def torres_da_linha(ctx, valor, local):
    """Conjunto de torres em que a linha vale (só nos locais que se repetem por torre). None = fora do padrão."""
    T = ctx.m.get('torres') or {}
    if local not in (T.get('locais') or []):
        return frozenset()
    v = str(valor or '').strip()
    at = T.get('atalhos') or {}
    if v in at:
        return frozenset(at[v])
    ts = [t.strip() for t in v.split(',')]
    lista = T.get('lista') or []
    if len(ts) > 1 and all(t in lista for t in ts) and len(set(ts)) == len(ts):
        return frozenset(ts)
    return None


def n_torres(x):
    return len(x['torres_set']) if x['torres_set'] else 1


def total_obra(x):
    return x['qtd'] * x['mult'] * (len(x['torres_set']) if x['torres_set'] else 1)


# ====================================================================== plugins (o registro está em motor/registro.py)
def carregar_plugins():
    pasta = os.path.join(AQUI, 'regras')
    if not os.path.isdir(pasta):
        return
    for m in pkgutil.iter_modules([pasta]):
        importlib.import_module(f'motor.regras.{m.name}')


# ====================================================================== etapas
@etapa('carregar')
def carregar(ctx):
    cfg = ctx.cfg; C = cfg['contrato']; U = cfg.get('unidades') or {}; UM = U.get('mapa') or {}
    limp = (cfg.get('limpeza') or {}).get('trocar') or []
    for fr, spec in cfg['frentes'].items():
        for e in cfg.get('entregaveis_frente') or []:
            if not os.path.exists(os.path.join(ctx.lev, fr, e)):
                ctx.faltam.append((fr, e))
        p = os.path.join(ctx.lev, fr, spec['itens'])
        if not os.path.exists(p):
            continue
        d = ctx.abrir_json(p)
        if isinstance(d, dict):
            ctx.falha(fr, 'itens.json não é lista (usada a chave «itens»)', 'estrutura'); d = d.get('itens', [])
        for i, x in enumerate(d):
            ref = f"[{i}] {str(x.get('item'))[:70]}"
            falt = [c for c in C['campos'] if c not in x]
            if falt:
                ctx.falha(fr, 'campo faltando', f"{ref}: {', '.join(falt)}")
            disc, loc = x.get('disciplina'), x.get('local')
            if disc not in C['disciplinas']:
                ctx.falha(fr, 'disciplina fora da lista (linha NÃO integrada)', f'{ref}: {disc!r}'); continue
            if loc not in C['locais']:
                ctx.falha(fr, 'local fora da lista (linha NÃO integrada)', f'{ref}: {loc!r}'); continue
            try:
                qtd, mult = float(x.get('qtd')), float(x.get('mult'))
            except (TypeError, ValueError):
                ctx.falha(fr, 'qtd/mult não numérico (linha NÃO integrada)', ref); continue
            if qtd <= 0 or mult <= 0:
                ctx.falha(fr, 'qtd ou mult ≤ 0 (linha NÃO integrada)', f'{ref}: qtd {qtd} mult {mult}'); continue
            tor = str(x.get('torres') or '').strip()
            ts = torres_da_linha(ctx, tor, loc)
            if ts is None:
                ctx.falha(fr, '`torres` fora do padrão (linha NÃO integrada)', f'{ref}: {tor!r}'); continue
            if not ts and tor and tor not in (C.get('torres_fora') or ['—']):
                ctx.falha(fr, '`torres` preenchido fora dos locais por torre (ignorado)', f'{ref}: local {loc}, torres {tor!r}')
            for campo, chave in (('zona', 'zonas'), ('metodo', 'metodos'), ('confianca', 'confiancas')):
                if C.get(chave) and x.get(campo) not in C[chave]:
                    ctx.falha(fr, f'{campo} fora da lista', f'{ref}: {x.get(campo)!r}')
            if C.get('prancha_regex') and not re.match(C['prancha_regex'], str(x.get('prancha') or '')):
                ctx.falha(fr, 'prancha fora do padrão', f"{ref}: {x.get('prancha')!r}")
            item = limpar(x.get('item'), limp)
            arq = cfg['disciplina_arquivo'][disc]
            u0 = str(x.get('unid') or '').strip(); u = UM.get(u0, u0)
            if u0 == 'pç' or u == 'pç':
                base_a = cfg['arquivos'][arq].get('base', arq)
                manter = familia_palavra(item) in ((U.get('pc_familias') or {}).get(base_a) or [])
                u = 'pç' if manter else 'un'
                ctx.correcoes.append({'id': '_pc', 'frente': fr, 'acao': '«pç» mantido' if manter else '«pç» → «un»'})
            elif u != u0:
                ctx.falha(fr, f'unidade «{u0}» → «{u}» (um nome por unidade)', ref)
            if U.get('validas') and u not in U['validas']:
                ctx.falha(fr, 'unidade fora da lista', f'{ref}: {u0!r}')
            if cfg.get('excluir_item_regex') and any(re.search(rx, item) for rx in cfg['excluir_item_regex']):
                ctx.falha(fr, 'linha excluída por regra do YAML', ref); continue
            ctx.linhas.append({'frente': fr, 'idx': i, 'disciplina': disc, 'sistema': limpar(x.get('sistema'), limp) or disc,
                               'local': loc, 'torres': tor if ts else '—', 'torres_set': ts, 'zona': x.get('zona'),
                               'prancha': str(x.get('prancha')), 'folha_titulo': x.get('folha_titulo'), 'mult': mult,
                               'item': item, 'item_raw': x.get('item'), 'unid': u, 'qtd': qtd, 'obs': str(x.get('obs') or ''),
                               'metodo': x.get('metodo'), 'confianca': x.get('confianca'), 'arq': arq, 'fora': None})


@etapa('extras')
def extras(ctx):
    """Entradas extras por frente, declaradas em `motor.extras`: {chave_na_frente, arquivo, local, sistema, unid, fora, campos}.
    Obra P2: equipamentos dos apartamentos (`equipamentos_unidades_referencia.json`), seção fora do total da Climatização."""
    limp = (ctx.cfg.get('limpeza') or {}).get('trocar') or []
    for ex in ctx.m.get('extras') or []:
        for fr, spec in ctx.cfg['frentes'].items():
            if ex['chave_na_frente'] not in spec:
                continue
            p = os.path.join(ctx.lev, fr, spec[ex['chave_na_frente']])
            if not os.path.exists(p):
                ctx.faltam.append((fr, spec[ex['chave_na_frente']])); continue
            tit = {x['prancha']: x['folha_titulo'] for x in ctx.linhas if x['frente'] == fr}
            for i, e in enumerate(ctx.abrir_json(p)):
                ts = torres_da_linha(ctx, str(e.get('torres')), ex['local'])
                if not ts:
                    ctx.falha(fr, 'extra com `torres` fora do padrão (NÃO integrado)', f"[{i}] {e.get('item', '')[:60]}"); continue
                q, m = float(e[ex['campos']['qtd']]), float(e['mult'])
                if 'qtd_por_torre' in e and abs(q * m - float(e['qtd_por_torre'])) > 1e-6:
                    ctx.falha(fr, 'extra: qtd × mult ≠ qtd_por_torre', f'[{i}]')
                if 'qtd_total' in e and abs(q * m * len(ts) - float(e['qtd_total'])) > 1e-6:
                    ctx.falha(fr, 'extra: qtd_total ≠ por torre × nº de torres', f'[{i}]')
                ctx.linhas.append({'frente': fr, 'idx': f'eq{i}', 'disciplina': ex['disciplina'], 'sistema': ex['sistema'],
                                   'local': ex['local'], 'torres': e['torres'], 'torres_set': ts, 'zona': ex.get('zona'),
                                   'prancha': e['prancha'], 'folha_titulo': tit.get(e['prancha'], e['prancha']), 'mult': m,
                                   'item': limpar(e['item'], limp), 'item_raw': e['item'], 'unid': ex.get('unid', 'un'), 'qtd': q,
                                   'obs': e.get(ex['campos'].get('obs', 'obs'), ''), 'metodo': e.get('metodo'), 'confianca': 'A',
                                   'arq': ex['arquivo'], 'fora': ex.get('fora')})


@etapa('correcoes')
def correcoes(ctx):
    for c in ctx.cfg.get('correcoes') or []:
        tipo = c.get('tipo') or 'torres'
        f = REGRAS.get(tipo)
        if f is None:
            raise SystemExit(f"PARADO: correção {c.get('id')} com tipo «{tipo}» sem regra no motor (scripts/motor/regras/)")
        f(ctx, c)


@etapa('fora_do_total')
def fora_do_total(ctx):
    regras = []
    for r in ctx.cfg.get('fora_do_total') or []:
        if not r.get('campo'):
            continue
        pares = [(c, re.compile(rx)) for c, rx in r['campo'].items()] if isinstance(r['campo'], dict) else [(r['campo'], re.compile(r['regex']))]
        regras.append((r, pares))
    for x in ctx.linhas:
        if x['fora']:
            continue
        for r, pares in regras:
            if any(rx.search(str(x.get(c) or '')) for c, rx in pares):
                x['fora'] = r['id']; break


@etapa('travas')
def travas(ctx):
    for nome, T in (ctx.m.get('travas') or {}).items():
        casa = lambda x: any(re.search(rx, str(x.get(c) or '')) for c, rx in T['campos'].items())
        no_total = [x for x in ctx.linhas if not x['fora'] and casa(x)]
        if no_total:
            raise SystemExit(f"PARADO ({nome}): {T.get('mensagem', 'linha no total que deveria estar fora')}: "
                             f"{[(x['frente'], x['idx'], x['item'][:60]) for x in no_total]}")


@etapa('unidades')
def unidades(ctx):
    por = collections.defaultdict(list)
    for x in ctx.linhas:
        por[(x['arq'], x['item'])].append(x)
    for (_a, _it), xs in por.items():
        if {'pç', 'un'} <= {x['unid'] for x in xs}:
            for x in xs:
                if x['unid'] == 'pç':
                    x['unid'] = 'un'


# ====================================================================== tipos de correção do Obra P2 (o livro antigo)
def _soma(xs):
    return round(sum(x['qtd'] * x['mult'] for x in xs), 3)


@regra('torres')
def r_torres(ctx, c):
    alvo = [x for x in ctx.linhas if x['frente'] == c['frente'] and all(x.get(k) == v for k, v in c['filtro'].items())]
    assert len(alvo) == c['esperado_linhas'], f"{c['id']}: {len(alvo)} linhas (esperado {c['esperado_linhas']})"
    q = _soma(alvo)
    assert abs(q - c['esperado_qtd_x_mult']) < 0.005, f"{c['id']}: Σ qtd × mult = {q} (esperado {c['esperado_qtd_x_mult']})"
    assert all(x['torres'] == c['esperado_torres_antes'] for x in alvo), f"{c['id']}: torres ≠ {c['esperado_torres_antes']}"
    antes = round(sum(total_obra(x) for x in alvo), 3)
    ts = torres_da_linha(ctx, c['torres_depois'], alvo[0]['local'])
    for x in alvo:
        x.update(torres=c['torres_depois'], torres_set=ts, corrigida=c['id'])
    depois = round(sum(total_obra(x) for x in alvo), 3)
    ctx.correcoes.append({'id': c['id'], 'acao': f"torres {c['esperado_torres_antes']} → {c['torres_depois']}", 'linhas': len(alvo),
                          'antes': antes, 'depois': depois, 'delta': round(depois - antes, 3)})


@regra('verificar')
def r_verificar(ctx, c):
    sem = [x for x in ctx.linhas if x['frente'] == c['frente_sem'] and re.search(c['regex_sem'], x['item'] + ' ' + x['sistema'])]
    com = [x for x in ctx.linhas if x['frente'] == c['frente_com'] and x['local'] == c['local_com'] and x['unid'] == 'm'
           and re.search(c['regex_com'], x['item'])]
    m_com = round(sum(x['qtd'] * x['mult'] for x in com), 2)
    assert not sem, f"{c['id']}: a {c['frente_sem']} tem {c.get('descricao')}: {[x['item'] for x in sem]}"
    assert abs(m_com - c['esperado_m_com']) <= c['tolerancia_m'], f"{c['id']}: {m_com} m (esperado {c['esperado_m_com']})"
    ctx.correcoes.append({'id': c['id'], 'acao': 'verificação de fronteira', 'resultado': f'{m_com} m na {c["frente_com"]}', 'delta': 0})


@regra('fronteira_nao_somar')
def r_fronteira(ctx, c):
    caminho = os.path.join(ctx.lev, c['arquivo'])
    if not os.path.exists(caminho):   # é conferência (não muda valor): sem o arquivo, fica listada e a esteira segue
        ctx.falha(c.get('frente', '?'), f"{c['id']}: arquivo da fronteira ausente, conferência não feita", c['arquivo'])
        ctx.achados.append(f"{c['id']}: {c['arquivo']} ausente; a fronteira não foi conferida")
        return
    fj = ctx.abrir_json(caminho)
    mesmas = [(e['o_que'][:60], x['item'][:60]) for e in fj for x in ctx.linhas
              if x['frente'] == c['frente'] and x['prancha'] == e['prancha'] and abs(x['qtd'] - float(e['medido_m'])) < 0.005]
    assert not mesmas, f"{c['id']}: a {c['frente']} somou trecho declarado em {c['arquivo']}: {mesmas}"
    ctx.correcoes.append({'id': c['id'], 'acao': 'fronteira não somada', 'resultado': f'{len(fj)} trechos de {c["dono"]}', 'delta': 0})


@regra('mover_fora')
def r_mover_fora(ctx, c):
    alvo = [x for x in ctx.linhas if x['frente'] == c['frente'] and re.search(c['filtro_item'], x['item'])]
    assert len(alvo) == c['esperado_linhas'], f"{c['id']}: {len(alvo)} linhas (esperado {c['esperado_linhas']})"
    if 'esperado_qtd_x_mult' in c:
        q = _soma(alvo); assert abs(q - c['esperado_qtd_x_mult']) < 0.005, f"{c['id']}: Σ = {q}"
    qu = collections.defaultdict(float)
    for x in alvo:
        qu[x['unid']] += x['qtd'] * x['mult']
    for u_, v_ in (c.get('esperado_por_unid') or {}).items():
        assert abs(qu[u_] - v_) < 0.005, f"{c['id']}: Σ {u_} = {qu[u_]} (esperado {v_})"
    if c.get('ja_fora'):
        assert all(re.search(r'(?i)FORA DO TOTAL', x['obs']) for x in alvo), f"{c['id']}: linha sem «FORA DO TOTAL» na frente"
    d = c.get('conferir_dono')
    if d:
        dono = [x for x in ctx.linhas if x['frente'] == d['frente'] and re.search(d['filtro_item'], x['item'])]
        qd = _soma(dono)
        assert dono and abs(qd - d['esperado_qtd_x_mult']) < 0.005, f"{c['id']}: dono {d['frente']} com {qd}"
    antes = 0.0 if c.get('ja_fora') else round(sum(total_obra(x) for x in alvo if not x['fora']), 3)
    for x in alvo:
        x.update(fora=c['fora'], corrigida=c['id'])
    ctx.correcoes.append({'id': c['id'], 'acao': f"{len(alvo)} linha(s) para fora do total ({c['fora']})", 'antes': antes, 'depois': 0,
                          'delta': -antes})


@regra('eletroduto_tabela')
def r_eletroduto_tabela(ctx, c):
    """A polegada de cada eletroduto (PVC rígido e aço) vem da tabela de equivalência do projeto a partir do Ø em mm.
    Assert: metros por (material, Ø mm, unidade) iguais antes e depois."""
    pvc = {int(k): v for k, v in c['pvc_mm_pol'].items()}; aco = {int(k): v for k, v in c['aco_mm_pol'].items()}
    antes, depois, mud = collections.defaultdict(float), collections.defaultdict(float), 0
    for x in ctx.linhas:
        if x['frente'] not in c['frentes']:
            continue
        m = re.search(c['padrao'], x['item'])
        if not m or re.search(c['pula'], x['item']):
            continue
        mat = 'aço' if re.search(c['aco'], x['item']) else 'PVC'; mm = int(m.group(2)); tab = aco if mat == 'aço' else pvc
        if mm not in tab:
            raise SystemExit(f"PARADO ({c['id']}): Ø{mm} mm de {mat} fora da tabela do projeto: {x['item']}")
        antes[(mat, mm, x['unid'])] += total_obra(x)
        novo = x['item'][:m.start()] + f'Ø{tab[mm]}" (Ø{mm}mm)' + x['item'][m.end():]
        if novo != x['item']:
            x.update(item=novo, corrigida=c['id']); mud += 1
        m2 = re.search(c['padrao'], x['item']); depois[(mat, int(m2.group(2)), x['unid'])] += total_obra(x)
    for k in set(antes) | set(depois):
        assert abs(antes[k] - depois[k]) < 1e-6, f"{c['id']}: {k} antes {antes[k]} × depois {depois[k]}"
    ctx.correcoes.append({'id': c['id'], 'acao': 'eletrodutos pela tabela de equivalência do projeto', 'linhas': mud, 'delta': 0})


# ====================================================================== abas e consolidada
def celula(ctx, v):
    C = ctx.m.get('celula') or {}
    if v is None:
        return None
    if C.get('arredondar') is not None:
        return round(v, C['arredondar'])
    if C.get('formato_g'):
        return float(format(v, f".{C['formato_g']}g"))
    return v


def nome_saida(ctx, x, desc_total):
    if not x['fora']:
        return x['item']
    return x['item'] if x['item'] not in desc_total else f"{x['item']}{ctx.m.get('sufixo_fora', ' — fora do total')}"


def abas(ctx, A):
    """Linhas de cada aba de local do arquivo A, como a planilha as tem: (seção, descrição, unidade, zona) → células por folha.
    Devolve {local: [{'desc', 'unid', 'secao', 'zona', 'fora', 'valores': {coluna_do_local: valor}}]}."""
    T = ctx.m.get('torres') or {}; locais_t = set(T.get('locais') or [])
    acum = (ctx.m.get('celula') or {}).get('acumular')
    meus = [x for x in ctx.linhas if x['arq'] == A]
    cfg_a = ctx.cfg['arquivos'][A]
    ordem = {d: i for i, d in enumerate(cfg_a.get('ordem_disciplinas') or [])}
    out = {}
    for loc in ctx.cfg['contrato']['locais']:
        lx = [x for x in meus if x['local'] == loc]
        if not lx:
            continue
        no_total = sorted([x for x in lx if not x['fora']], key=lambda x: ordem.get(x['disciplina'], 99))
        desc_total = {x['item'] for x in no_total}
        chave_f = (lambda x: (x['prancha'], x['mult'], x['torres'])) if loc in locais_t else (lambda x: (x['prancha'], x['mult']))
        def secao(x):
            s = x['sistema']
            if cfg_a.get('prefixar_disciplina') and not s.lower().startswith(x['disciplina'].lower()):
                s = f"{x['disciplina']} · {s}"
            return s
        rows = collections.OrderedDict()
        for x in no_total + [x for x in lx if x['fora']]:
            d = nome_saida(ctx, x, desc_total); x['desc_saida'] = d
            sec = secao(x) if not x['fora'] else ('FORA:' + str(x['fora']))
            r = rows.setdefault((sec, d, x['unid'], x['zona']), {'cel': collections.OrderedDict(), 'fora': bool(x['fora']), 'linhas': []})
            k = next((kk for kk in (f(ctx, x, loc) for f in ganchos(ctx, 'chave_folha')) if kk is not None), None) or chave_f(x)
            v = (r['cel'].get(k) or 0) + x['qtd']
            r['cel'][k] = round(v, acum) if acum is not None else v
            r['linhas'].append(x)
        lst = []
        for (sec, d, u, z), r in rows.items():
            vals = collections.defaultdict(float)
            for k, q in r['cel'].items():
                q = celula(ctx, q)
                mult = k[1]
                if loc in locais_t:
                    ts = torres_da_linha(ctx, k[2], loc)
                    for col in ctx.m['colunas']:
                        if col['local'] == loc and col.get('grupo') is not None:
                            vals[col['nome']] += q * mult * len(ts & set(col['grupo']))
                else:
                    for col in ctx.m['colunas']:
                        if col['local'] == loc and col.get('grupo') is None:
                            vals[col['nome']] += q * mult
            la = {'secao': sec, 'desc': d, 'unid': u, 'zona': z, 'fora': r['fora'], 'valores': dict(vals), 'celulas': dict(r['cel']),
                  'frentes': sorted({x['frente'] for x in r['linhas']})}
            for f in ganchos(ctx, 'pos_linha'):
                f(ctx, A, loc, la)
            lst.append(la)
        out[loc] = lst
    return out


def _criterio_sumif(desc):
    """O SUMIF do Excel não distingue maiúscula e trata * e ? como curinga (~ escapa)."""
    if not re.search(r'[*?]', desc):
        return lambda s: s.casefold() == desc.casefold()
    rx = ''
    i = 0
    while i < len(desc):
        ch = desc[i]
        if ch == '~' and i + 1 < len(desc):
            rx += re.escape(desc[i + 1]); i += 2; continue
        rx += '.*' if ch == '*' else ('.' if ch == '?' else re.escape(ch)); i += 1
    r = re.compile('^' + rx + '$', re.I | re.S)
    return lambda s: bool(r.match(s))


def precos_da_obra(ctx):
    P = ctx.m.get('precos') or {}
    pc = ctx.cfg.get('precos') or {}
    if not (P or pc.get('ativo')):
        return None
    caminho = ctx.cam(P.get('itens') or pc['itens'])
    chave = P.get('chave') or ['arquivo', 'desc']
    tab = {}
    for x in ctx.abrir_json(caminho):
        tab[tuple(x[k] for k in chave)] = x
    return tab


def nome_arquivo(ctx, A):
    ob = ctx.cfg['obra']
    return ctx.cfg['arquivos'][A]['nome'].format(obra=ob['nome'], rev=ob['rev'])


def consolidada(ctx, A, abas_a=None, precos=None):
    """Uma linha por descrição × unidade NO TOTAL do arquivo; cada coluna = SUMIF da descrição na aba do local (como a planilha).
    Com preços: preço unitário arredondado a `arredondar_unit` casas e total = quantidade × preço."""
    abas_a = abas_a if abas_a is not None else abas(ctx, A)
    meus = [x for x in ctx.linhas if x['arq'] == A and not x['fora']]
    cfg_a = ctx.cfg['arquivos'][A]
    ordem = cfg_a.get('ordem_disciplinas') or []
    vistos = {}
    itens = []
    for x in sorted(meus, key=lambda x: ordem.index(x['disciplina']) if x['disciplina'] in ordem else 99):
        if x['item'] in vistos:
            if vistos[x['item']] != x['unid']:
                raise SystemExit(f"{A}: descrição com duas unidades: {x['item']} ({vistos[x['item']]} × {x['unid']})")
            continue
        vistos[x['item']] = x['unid']; itens.append((x['disciplina'], x['item'], x['unid']))
    P = ctx.m.get('precos') or {}
    nome_arq = nome_arquivo(ctx, A)
    from motor import familias as FM
    REGRAS_F = FM.carregar(ctx)
    contexto = {}
    for x in ctx.linhas:   # contexto da família: «disciplina · sistema» da 1ª linha no total (a ordem das frentes)
        if x['arq'] == A and not x['fora'] and x['item'] not in contexto:
            contexto[x['item']] = f"{x['disciplina']} · {x['sistema']}"
    limp = (ctx.cfg.get('limpeza') or {}).get('trocar') or []
    lobs = (ctx.cfg.get('precos') or {}).get('limpeza_obs') or []
    linhas = []
    for disc, d, u in sorted(itens, key=lambda t: (ordem.index(t[0]) if t[0] in ordem else 99, t[1], t[2])):
        casa = _criterio_sumif(d)
        vals = {}
        for col in ctx.m['colunas']:
            vals[col['nome']] = sum(r['valores'].get(col['nome'], 0.0) for r in abas_a.get(col['local'], []) if casa(r['desc']))
        tot = sum(vals.values())
        lin = {'disciplina': disc, 'desc': d, 'unid': u, 'valores': vals, 'total': tot}
        if precos is not None:
            chave = tuple({'arquivo': nome_arq, 'desc': d, 'unid': u}[k] for k in (P.get('chave') or ['arquivo', 'desc']))
            pr = next((pp for pp in (f(ctx, A, d, u) for f in ganchos(ctx, 'preco')) if pp is not None), None) or precos.get(chave)
            if pr is None:
                lin['preco_unit'] = None; lin['preco_total'] = None
                ctx.achados.append(f'{A}: sem preço: {d}')
            else:
                pu = round(float(pr['preco_unit']), P.get('arredondar_unit', 2))
                lin['preco_unit'] = pu; lin['preco_total'] = tot * pu
                if pr.get('tipo_quadro'):
                    lin['tipo_quadro'] = pr['tipo_quadro']
                if not float(pr['preco_unit']):   # preço zero: o motivo vai na Observação, sem códigos internos
                    t = pr.get('obs') or ''
                    for a_, b_ in lobs:
                        t = re.sub(a_, b_, t)
                    lin['obs'] = limpar(t, limp)
        if REGRAS_F is not None:
            lin['familia'] = FM.familia(REGRAS_F, A, d, contexto.get(d, ''))
        linhas.append(lin)
    for f in ganchos(ctx, 'pos_consolidada'):
        f(ctx, A, linhas)
    return linhas


def rodar(cfg, so=None):
    carregar_plugins()
    ctx = Contexto(cfg)
    for e in (ctx.m.get('etapas') or ETAPAS_PADRAO):
        ETAPAS[e](ctx)
    precos = precos_da_obra(ctx)
    arquivos = [a for a in cfg['arquivos'] if a not in (ctx.m.get('fora_do_motor') or [])]
    res = {}
    cab_arqs = (ctx.m.get('cabos') or {}).get('arquivos') or []
    for A in arquivos:
        if so and A not in so:
            continue
        if A in cab_arqs:   # memorial de cabos: circuito × função → consolidado de compra (scripts/motor/cabos.py)
            from motor import cabos as CB
            res[A] = {'arquivo': nome_arquivo(ctx, A), 'consolidada': CB.consolidada(ctx, A, precos), 'abas': {},
                      'memorial': ctx.memorial_cabos[A]}
            continue
        ab = abas(ctx, A)
        res[A] = {'arquivo': nome_arquivo(ctx, A), 'consolidada': consolidada(ctx, A, ab, precos), 'abas': ab}
    return ctx, res


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    c = sub.add_parser('calcular'); c.add_argument('config'); c.add_argument('--json'); c.add_argument('--so')
    a = ap.parse_args()
    cfg = ler_config(a.config)
    ctx, res = rodar(cfg, a.so.split(',') if a.so else None)
    for A, r in res.items():
        tot = sum((l.get('preco_total') or 0) for l in r['consolidada'])
        print(f"{A}: {len(r['consolidada'])} itens na consolidada · R$ {tot:,.2f}")
    print(f"falhas de contrato: { {fr: {rg: len(v) for rg, v in d.items()} for fr, d in ctx.falhas.items()} }")
    if a.json:
        json.dump({'arquivos': res, 'falhas': {fr: dict(d) for fr, d in ctx.falhas.items()}, 'correcoes': ctx.correcoes,
                   'achados': ctx.achados}, open(a.json, 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=list)


if __name__ == '__main__':
    main()
