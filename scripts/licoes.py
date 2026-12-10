"""Lições da squad com busca: o que carrega no lugar de "ler o lessons-learned inteiro" (Onda 1 do PLANO-SQUAD-10X, 30/11/2026).

Por que existe: a ativação mandava ler `data/lessons-learned.md` inteiro (5.300 linhas, ~130 mil tokens, 747 regras). A leitura
para em 2.000 linhas: as Categorias 27 a 61 (481 regras: cabos, Obra A, Obra U, Obra P2...) nunca entravam. Este script indexa as
regras e entrega só o que a fase e a disciplina pedem, com o id para abrir a regra inteira.

Comandos:
  indice                                   grava data/licoes-indice.json (rodar depois de escrever regra nova)
  pacote --fase F --disciplina D [--max N]  regras da fase/disciplina, 1 linha cada (para brief, regra por fase, ativação)
  buscar "termos"  [--max N]               regras que mais casam com os termos (título pesa mais que o corpo)
  regra R59.2 [R61.4 ...]                  texto inteiro das regras
  decisoes "termos"                        decisões do operador entre obras (data/decisoes-operador.jsonl)
  fases                                    lista as fases e disciplinas conhecidas e quantas regras cada uma tem

Fases e disciplinas vêm de data/licoes-mapa.yaml (categoria → fases, disciplinas), mantido pela squad. Sem o mapa, ou para a
categoria que faltar nele, vale a heurística por palavra-chave abaixo (marcada "heuristica" no índice).
Uso: python scripts/licoes.py <comando> ...   (só biblioteca padrão; PyYAML opcional para o mapa)"""
import argparse
import json
import os
import re
import sys
import unicodedata

AQUI = os.path.dirname(os.path.abspath(__file__))
SQUAD = os.path.dirname(AQUI)
LICOES = os.path.join(SQUAD, 'data', 'lessons-learned.md')
INDICE = os.path.join(SQUAD, 'data', 'licoes-indice.json')
MAPA = os.path.join(SQUAD, 'data', 'licoes-mapa.yaml')
DECISOES = os.path.join(SQUAD, 'data', 'decisoes-operador.jsonl')

FASES = {
    'abertura': r'abertura|briefing|f0\b|invent[áa]rio|lista mestra|building\.yaml|fronteira',
    'levantamento': r'levantamento|levantar|contagem|contar|bloco|prancha|planta|detalhe|isom[ée]trico|multiplicador|frente',
    'integracao': r'integra|verificador|consolidad|itens\.json|planilha|excel|aba\b|coluna',
    'preco': r'pre[çc]o|precifica|sinapi|cota[çc][ãa]o|confian[çc]a|dashboard|or[çc]amento',
    'eap': r'\beap\b|rateio|lista global|perdas|verba',
    'analise': r'an[áa]lise cr[íi]tica|cart[ãa]o|pend[êe]ncia|documento [úu]nico|checklist de pend|\bac-|crivo|\bnl\b',
    'reengenharia': r'reengenharia|\bre-|economia|engenharia de valor|valida[çc][ãa]o das reeng',
    'entrega': r'entrega|e-mail|cliente|pasta da obra|drive|nome de entrega|pdf|relat[óo]rio',
    'revisao': r'revis[ãa]o r\+1|r\+1|reemit|comparativo|revis[ãa]o de projeto|\brn\+1',
    'projeto-eletrico': r'projeto el[ée]trico|unifilar|quadro de cargas|projetar',
    'quadro': r'quadro.*fabricante|miolo|barramento do quadro|precificar quadro|projeto de quadro',
    'provisoria': r'provis[óo]ria|canteiro',
    'laudo': r'laudo|eletromobilidade|recarga',
    'proposta': r'proposta|comercial|aditivo|honor[áa]rio',
    'operacao': r'sess[ãa]o|agente|handoff|brief|notifica|limite|retomar|m[áa]quina|sincroniz|commit|git',
}
DISCIPLINAS = {
    'eletrica': r'el[ée]tric|cabo|eletroduto|quadro|circuito|tomada|ilumina|lumin[áa]ria|barramento|spda|aterramento|nbr ?5410',
    'telecom': r'telecom|telefon|interfone|cftv|dados|tv\b|seguran[çc]a perimetral',
    'hidraulica': r'hidr[áa]ulic|[áa]gua fria|registro|conector|joelho|tubo|cpvc|pead|pex|reservat[óo]rio|barrilete|recalque|bomba|hidr[ôo]metro',
    'esgoto': r'esgoto|pluvial|sanit[áa]ri|caixa sifonada|ventila[çc][ãa]o|luva|jun[çc][ãa]o|gordura|drenagem',
    'incendio': r'inc[êe]ndio|hidrante|extintor|sprinkler|pci\b|alarme',
    'gas': r'\bg[áa]s\b|regulador|comg[áa]s|medidor de g',
    'climatizacao': r'climatiza|ar-condicionado|split|vrf|condensadora|evaporadora|exaust|hvac|frigor',
    'urbana': r'urbana|vi[áa]rio|subadutora|elevat[óo]ria|eee\b|saae|rede p[úu]blica',
}


# Onde cada fase trabalha: a regra da fase carrega quando o Claude lê ou edita um desses arquivos (frontmatter `paths:`).
SQ = '.'  # no pacote, os caminhos das regras são relativos à raiz
CAMINHOS = {
    'abertura': [f'tasks/levantar.md', f'data/projects/*/building.yaml',
                 f'data/projects/*/**/BRIEF-COMUM*.md'],
    'levantamento': [f'tasks/levantar.md', f'tasks/levantar-*.md', f'templates/brief-agente-levantamento.md',
                     f'data/projects/*/levantamento*/**/itens.json', f'data/projects/*/levantamento*/**/RELATORIO*.md'],
    'integracao': [f'data/projects/*/**/integracao/**', f'data/projects/*/**/integrar_*.py'],
    'preco': [f'tasks/precificar-*.md', f'data/projects/*/**/precos/**', f'scripts/lista-precos-coerentes.py'],
    'eap': [f'tasks/montar-eap.md', f'data/projects/*/**/eap*/**'],
    'analise': [f'tasks/relatar-analise-levantamento.md', f'data/projects/*/reports/analise*/**',
                f'scripts/analise-critica-crivo.py'],
    'reengenharia': [f'tasks/reengenhar.md', f'tasks/validar-reengenharias.md', f'tasks/generate-report.md',
                     f'agents/value-engineer.md', f'data/projects/*/**/reeng*/**'],
    'entrega': [f'checklists/entrega-levantamento-checklist.md', f'scripts/pagina-validacao-conferir.py',
                f'scripts/sanidade-texto.py'],
    'revisao': [f'tasks/revisar-levantamento.md', f'tasks/aplicar-revisao-operador.md',
                f'data/projects/*/revisao-operador*/**'],
    'projeto-eletrico': [f'tasks/projetar-eletrica.md', f'checklists/projeto-eletrico-checklist.md'],
    'quadro': [f'tasks/projetar-quadro.md', f'tasks/precificar-quadro.md'],
    'provisoria': [f'tasks/projetar-provisoria.md'],
    'laudo': [f'tasks/gerar-laudo-eletromobilidade.md'],
    'proposta': [f'tasks/gerar-proposta*.md', f'tasks/esclarecer-aditivo.md'],
}


def norm(s):
    return unicodedata.normalize('NFKD', str(s)).encode('ascii', 'ignore').decode().lower()


def ler_mapa():
    if not os.path.exists(MAPA):
        return {}
    try:
        import yaml
        m = yaml.safe_load(open(MAPA, encoding='utf-8')) or {}
    except Exception as e:  # mapa com erro não derruba a busca: avisa e segue pela heurística
        print(f'aviso: {MAPA} ilegível ({e}); usando a heurística', file=sys.stderr)
        return {}
    out = {}
    for k, v in (m.get('categorias', m) or {}).items():
        try:
            out[int(str(k).strip().lstrip('Cc').split()[0])] = v or {}
        except ValueError:
            continue
    return out


def construir():
    linhas = open(LICOES, encoding='utf-8').read().split('\n')
    mapa = ler_mapa()
    regras, cat, cat_titulo, atual = [], None, '', None
    for n, l in enumerate(linhas, 1):
        m = re.match(r'^## Categoria (\d+)\s*[—:-]\s*(.*)', l)
        if m or l.startswith('## '):
            if atual: regras.append(atual); atual = None
            if m: cat, cat_titulo = int(m.group(1)), m.group(2).strip()
            else: cat, cat_titulo = None, l[3:].strip()
            continue
        m = re.match(r'^- \*\*R(\d+)\.(\d+)\b(.*)', l)
        if m:
            if atual: regras.append(atual)
            resto = m.group(3)
            t = re.match(r'\s*[—–-]\s*(.+?)\*\*', resto) or re.match(r'\*\*\s*\*\*(.+?)\*\*', resto) or re.match(r'\*\*\s*(.+?)(?:\.|:|$)', resto)
            titulo = (t.group(1) if t else resto).strip(' *.:—')
            atual = {'id': f'R{m.group(1)}.{m.group(2)}', 'categoria': cat, 'categoria_titulo': cat_titulo, 'linha': n,
                     'titulo': re.sub(r'\s+', ' ', titulo)[:200], 'texto': [l]}
            continue
        if atual is not None:
            if l.strip() == '---':
                regras.append(atual); atual = None
            else:
                atual['texto'].append(l)
    if atual: regras.append(atual)
    for r in regras:
        texto = '\n'.join(r['texto']).rstrip()
        r['texto'] = texto
        mo = re.search(r'\(([^()]*?(?:20\d\d|/\d\d)[^()]*)\)\s*$', r['categoria_titulo'] or '')
        r['obra'] = mo.group(1) if mo else ''
        me = re.search(r'\*Mecanismo:\*\s*(.+)', texto)
        r['mecanismo'] = re.sub(r'\s+', ' ', me.group(1))[:200] if me else ''
        m = mapa.get(r['categoria']) if r['categoria'] is not None else None
        alvo = norm(r['titulo'] + ' ' + (r['categoria_titulo'] or '') + ' ' + texto[:600])
        if m:
            r['fases'], r['disciplinas'], r['origem_tags'] = list(m.get('fases', [])), list(m.get('disciplinas', [])), 'mapa'
        else:
            r['fases'] = [f for f, rx in FASES.items() if re.search(rx, alvo)]
            r['disciplinas'] = [d for d, rx in DISCIPLINAS.items() if re.search(rx, alvo)]
            r['origem_tags'] = 'heuristica'
    return regras


def carregar():
    if not os.path.exists(INDICE) or os.path.getmtime(INDICE) < os.path.getmtime(LICOES) or \
            (os.path.exists(MAPA) and os.path.getmtime(INDICE) < os.path.getmtime(MAPA)):
        regras = construir()
        json.dump(regras, open(INDICE, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
        return regras
    return json.load(open(INDICE, encoding='utf-8'))


# Nomes que os comandos e as frentes usam × nomes do mapa (data/licoes-mapa.yaml). Sem isto, `--disciplina hvac`, `pci-gas`,
# `viario` ou `telecom` voltavam vazios, porque o mapa diz climatizacao, incendio/gas, urbana e eletrica (30/11/2026).
ALIAS_DISCIPLINA = {
    'hvac': ['climatizacao'], 'ar-condicionado': ['climatizacao'], 'climatização': ['climatizacao'],
    'pci': ['incendio'], 'pci-gas': ['incendio', 'gas'], 'incêndio': ['incendio'], 'sprinkler': ['incendio'],
    'viario': ['urbana'], 'viário': ['urbana'], 'implantacao': ['urbana'],
    'telecom': ['eletrica'], 'cftv': ['eletrica'], 'sdai': ['eletrica', 'incendio'], 'cabos': ['eletrica'],
    'fotovoltaico': ['eletrica'], 'elétrica': ['eletrica'], 'hidráulica': ['hidraulica'], 'pluvial': ['esgoto', 'hidraulica'],
}
# Disciplina com poucas regras próprias cai para a disciplina-mãe quando a fase não tem nenhuma (SPDA tem 8, nenhuma de levantamento).
MAE_DISCIPLINA = {'spda': 'eletrica', 'luminotecnico': 'eletrica', 'esgoto': 'hidraulica'}


def disciplinas_do_pedido(disciplina):
    d = (disciplina or '').strip().lower()
    return ALIAS_DISCIPLINA.get(d, [d]) if d else []


def relevancia(r, fase, disciplina):
    """O mapa marca a CATEGORIA; dentro dela, a regra cuja própria letra fala da fase vem antes (título vale mais que o corpo).
    Sem isso, uma categoria com uma regra de preço punha as outras sete no pacote de preço, à frente das de preço."""
    t, c = norm(r['titulo']), norm(r['texto'][:900])
    pts = 0
    for rx in ([FASES.get(fase)] if fase else []) + ([DISCIPLINAS.get(disciplina)] if disciplina else []):
        if not rx: continue
        rx = norm(rx)
        pts += 3 if re.search(rx, t) else (1 if re.search(rx, c) else 0)
    return pts


def linha(r):
    obra = f" · {r['obra']}" if r['obra'] else ''
    mec = ' · [mecanismo]' if r['mecanismo'] else ''
    return f"- {r['id']} — {r['titulo']}{obra}{mec}"


def pontos(r, termos):
    t, c = norm(r['titulo']), norm(r['texto'])
    return sum(3 * t.count(x) + min(c.count(x), 5) for x in termos)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    sub.add_parser('indice'); sub.add_parser('fases')
    p = sub.add_parser('pacote'); p.add_argument('--fase', default=''); p.add_argument('--disciplina', default='')
    p.add_argument('--max', type=int, default=40); p.add_argument('--recentes', action='store_true', help='mais recentes primeiro (padrão)')
    b = sub.add_parser('buscar'); b.add_argument('termos'); b.add_argument('--max', type=int, default=15)
    g = sub.add_parser('regra'); g.add_argument('ids', nargs='+')
    d = sub.add_parser('decisoes'); d.add_argument('termos', nargs='?', default='')
    rg = sub.add_parser('regras'); rg.add_argument('--saida', default=os.path.join(os.path.dirname(os.path.dirname(SQUAD)), '.claude', 'rules'))
    rg.add_argument('--max', type=int, default=30)
    a = ap.parse_args()

    if a.cmd == 'indice':
        regras = construir()
        json.dump(regras, open(INDICE, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
        cats = {r['categoria'] for r in regras if r['categoria'] is not None}
        heur = sum(1 for r in regras if r['origem_tags'] == 'heuristica')
        print(f"{len(regras)} regras em {len(cats)} categorias → {INDICE} ({heur} com fase/disciplina pela heurística, "
              f"{len(regras) - heur} pelo mapa)")
        return
    regras = carregar()
    if a.cmd == 'fases':
        for nome, chave in (('fase', 'fases'), ('disciplina', 'disciplinas')):
            cont = {}
            for r in regras:
                for x in r[chave]: cont[x] = cont.get(x, 0) + 1
            print(f"{nome}s: " + ', '.join(f'{k} {v}' for k, v in sorted(cont.items(), key=lambda kv: -kv[1])))
    elif a.cmd == 'pacote':
        # Com disciplina, o pacote traz as regras dela E as gerais da fase: antes trazia só as dela, e a frente de climatização
        # recebia 11 regras de levantamento sem nenhuma das 146 gerais (escala, revisão vigente, dono de cada trecho...).
        # As da disciplina ganham 2 pontos de relevância, então vêm primeiro quando empatam com uma geral.
        discs = disciplinas_do_pedido(a.disciplina)
        da_fase = [r for r in regras if not a.fase or a.fase in r['fases']]
        proprias = lambda ds: [r for r in da_fase if any(d in r['disciplinas'] for d in ds)]
        if discs and not proprias(discs) and discs[0] in MAE_DISCIPLINA:
            print(f"aviso: nenhuma regra de «{discs[0]}» na fase «{a.fase or 'todas'}»; usando «{MAE_DISCIPLINA[discs[0]]}»",
                  file=sys.stderr)
            discs = [MAE_DISCIPLINA[discs[0]]]
        if discs and discs != [(a.disciplina or '').strip().lower()]:
            print(f"(disciplina «{a.disciplina}» lida como {', '.join(discs)})", file=sys.stderr)
        sel = [r for r in da_fase if not discs or any(d in r['disciplinas'] for d in discs + ['geral'])]

        def pontos_pacote(r):
            rel = max([relevancia(r, a.fase, d) for d in discs] or [relevancia(r, a.fase, '')])
            return rel + (2 if any(d in r['disciplinas'] for d in discs) else 0)
        sel.sort(key=lambda r: (-pontos_pacote(r), -(r['categoria'] or 0), r['linha']))
        for r in sel[:a.max]: print(linha(r))
        if len(sel) > a.max:
            print(f"… e mais {len(sel) - a.max} (use --max ou `buscar`); texto inteiro: python scripts/licoes.py regra ID")
    elif a.cmd == 'buscar':
        termos = [norm(x) for x in re.split(r'\s+', a.termos) if len(x) > 2]
        sel = sorted(((pontos(r, termos), r) for r in regras), key=lambda x: (-x[0], -(x[1]['categoria'] or 0)))
        for p_, r in [x for x in sel if x[0] > 0][:a.max]: print(linha(r))
    elif a.cmd == 'regra':
        por_id = {r['id']: r for r in regras}
        for i in a.ids:
            r = por_id.get(i.upper())
            print(f"### {i} (linha {r['linha']}, Categoria {r['categoria']}: {r['categoria_titulo']})\n{r['texto']}\n" if r else f"{i}: não achei")
    elif a.cmd == 'regras':
        # um arquivo por fase, com `paths:`: carrega sozinho quando se mexe nos arquivos daquela fase (mesma mecânica do JARVIS)
        os.makedirs(a.saida, exist_ok=True)
        for fase, caminhos in CAMINHOS.items():
            sel = sorted([r for r in regras if fase in r['fases']], key=lambda r: (-relevancia(r, fase, ''), -(r['categoria'] or 0), r['linha']))
            fm = '---\npaths:\n' + ''.join(f'  - "{c}"\n' for c in caminhos) + '---\n'
            corpo = (f"# Squad de instalações · lições da fase «{fase}» (gerado por scripts/licoes.py regras — não editar à mão)\n\n"
                     f"Carrega quando se mexe nos arquivos desta fase. São as {min(len(sel), a.max)} regras mais relevantes da fase (a própria letra fala da fase; depois, as mais recentes), de "
                     f"{len(sel)}; o texto inteiro de cada uma: `python {SQ}/scripts/licoes.py regra ID`. Outras: `licoes.py buscar "
                     f"\"termos\"`. Decisão do operador: `licoes.py decisoes \"termos\"`. Prevalência quando duas colidem: decisão do "
                     f"operador > regra de obra > regra geral.\n\n" + '\n'.join(linha(r) for r in sel[:a.max]) + '\n')
            open(os.path.join(a.saida, f'mep-licoes-{fase}.md'), 'w', encoding='utf-8').write(fm + corpo)
        print(f"{len(CAMINHOS)} arquivos mep-licoes-*.md em {a.saida}")
    elif a.cmd == 'decisoes':
        if not os.path.exists(DECISOES):
            sys.exit(f'{DECISOES} ainda não existe (a squad está montando, Onda 1.6)')
        termos = [norm(x) for x in a.termos.split() if len(x) > 2]
        for l in open(DECISOES, encoding='utf-8'):
            if not l.strip(): continue
            x = json.loads(l)
            if not termos or all(t in norm(json.dumps(x, ensure_ascii=False)) for t in termos):
                esc = x.get('escopo', '')
                aviso = ' [vale SÓ para esta obra: não aplicar em outra]' if esc == 'só esta' else (f' [{esc}]' if esc else '')
                print(f"- {x.get('data', '')} · {x.get('obra', '')} · {x.get('tema', '')}{aviso}: «{x.get('frase') or x.get('decisao', '')}»")


if __name__ == '__main__':
    main()
