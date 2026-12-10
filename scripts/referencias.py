"""Confere que os arquivos vivos da squad só citam o que existe (Onda 4.2 do PLANO-SQUAD-10X, 30/11/2026).

Por que existe: a auditoria 4.3 achou o coordenador ligando 5 comandos a tasks que nenhuma obra usa, o config.yaml sem 8 tasks
vivas e especialistas apontando para templates de um fluxo morto. Depois de mover o morto para archive/, uma referência
quebrada só apareceria quando uma frente tropeçasse nela. Este script acha antes.

O que confere (arquivos vivos = agents, tasks, workflows, checklists, templates, config.yaml, README.md, data/licoes-nucleo.md e
a skill do coordenador em .claude/skills/mvc-council-chief/SKILL.md; histórico como CHANGELOG, lessons-learned,
AUDITORIA e PLANO fica de fora, porque registra o passado de propósito):
  1 arquivo   todo caminho da squad citado (tasks/…, agents/…, templates/…, checklists/…, workflows/…, scripts/…, data/…) existe
  2 deps      toda dependência do bloco YAML de cada agente existe
  3 comando   todo `*comando` citado existe no coordenador (tabela da skill e commands do agente) ou nos commands de um especialista
  4 config    toda task de tasks/ está no config.yaml, e todo arquivo do config existe
  5 deriva    skill e agente do coordenador têm o mesmo conjunto de comandos e o mesmo texto de trabalho (o corpo depois do
              frontmatter da skill = o corpo depois do bloco YAML do agente)
  6 motor     programa NOVO dentro de data/projects/ que repete uma função do motor (integrar, verificar, cartoes, recorte,
              fotos, consolidar, gerar_eap, cabos, preços...): a necessidade vira módulo em scripts/motor/regras/. Os que já
              existiam em 30/11/2026 estão em data/motor/duplicacao-aceita.txt
Uso: python3 scripts/referencias.py [--so 1,3]. Sai 0 sem problema; 1 com a lista do que está quebrado."""
import argparse
import glob
import os
import re
import sys

import yaml

SQ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAIZ = SQ  # no pacote, a raiz do Claude Code é a própria squad
SKILL = os.path.join(RAIZ, '.claude', 'skills', 'mvc-council-chief', 'SKILL.md')
AGENTE = os.path.join(SQ, 'agents', 'council-chief.md')
PASTAS = ('tasks', 'agents', 'templates', 'checklists', 'workflows', 'scripts', 'data')
EXT = r'(?:md|ya?ml|py|sh|html|json|jsonl|csv|txt|mjs|js)'
# caminho da squad: ou com o prefixo , ou começando numa das pastas sem nada colado antes
RE_ARQ = re.compile(r'(?:|(?<![\w./~-]))((?:' + '|'.join(PASTAS) + r')/[\w./-]+?\.' + EXT + r')(?![\w])')
RE_CMD = re.compile(r'`\*([a-z][a-z0-9-]+)')
RE_CMD_SETA = re.compile(r'(?:->|→)\s*\*([a-z][a-z0-9-]+)')


def vivos():
    fs = []
    for padrao in ('agents/*.md', 'tasks/*.md', 'workflows/*.y*ml', 'checklists/*.md', 'templates/*', 'config.yaml',
                   'README.md', 'data/licoes-nucleo.md'):
        fs += [f for f in glob.glob(os.path.join(SQ, padrao)) if os.path.isfile(f) and ':Zone.Identifier' not in f
               and '.bak' not in f]
    if os.path.exists(SKILL):
        fs.append(SKILL)
    return sorted(fs)


def rel(f):
    return os.path.relpath(f, RAIZ if f.startswith(os.path.join(RAIZ, '.claude')) else SQ)


def bloco_yaml(txt):
    m = re.search(r'```yaml\s*\n([\s\S]*?)\n```', txt)
    if not m:
        return None, txt
    try:
        return yaml.safe_load(m.group(1)), txt[m.end():]
    except yaml.YAMLError:
        return None, txt[m.end():]


def corpo_skill(txt):
    m = re.match(r'---\n[\s\S]*?\n---\n', txt)
    return txt[m.end():] if m else txt


def comandos_tabela(corpo):
    """Comandos da tabela da skill: primeira coluna com `*nome` (o argumento depois do nome não conta)."""
    return {m.group(1) for linha in corpo.splitlines() if linha.startswith('| `*')
            for m in [re.match(r'\| `\*([a-z][a-z0-9-]+)', linha)] if m}


def comandos_yaml(y):
    out = set()
    for c in (y or {}).get('commands', []) or []:
        if isinstance(c, dict) and c.get('name'):
            out.add(str(c['name']).lstrip('*').split()[0])
        elif isinstance(c, str):
            out.add(c.lstrip('*').split(':')[0].split()[0])
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--so', default='1,2,3,4,5,6')
    a = ap.parse_args()
    so = set(a.so.split(','))
    problemas = []
    textos = {f: open(f, encoding='utf-8', errors='replace').read() for f in vivos()}

    # comandos conhecidos: coordenador (skill + agente), aliases declarados, especialistas
    conhecidos = set()
    y_ag, corpo_ag = bloco_yaml(textos.get(AGENTE, ''))
    corpo_sk = corpo_skill(textos.get(SKILL, ''))
    cmd_sk, cmd_ag = comandos_tabela(corpo_sk), comandos_yaml(y_ag)
    conhecidos |= cmd_sk | cmd_ag | {'help', 'exit'}
    for m in re.finditer(r'[Nn]omes antigos[\s\S]*?(?:\n\n|$)', corpo_sk):  # o parágrafo inteiro de equivalências
        conhecidos |= set(re.findall(r'\*([a-z][a-z0-9-]+)', m.group(0)))
    for f in glob.glob(os.path.join(SQ, 'agents', '*.md')):
        y, _ = bloco_yaml(textos.get(f, ''))
        conhecidos |= comandos_yaml(y)

    for f, t in textos.items():
        r = rel(f)
        if '1' in so:
            for m in RE_ARQ.finditer(t):
                p = m.group(1).rstrip('.')
                if p.startswith('data/projects/') or any(ch in p for ch in '{}<>*'):
                    continue
                if not os.path.exists(os.path.join(SQ, p)):
                    linha = t.count('\n', 0, m.start()) + 1
                    problemas.append(f'arquivo   {r}:{linha} cita {p}, que não existe')
        if '3' in so:
            for rx in (RE_CMD, RE_CMD_SETA):
                for m in rx.finditer(t):
                    c = m.group(1)
                    if c not in conhecidos:
                        linha = t.count('\n', 0, m.start()) + 1
                        problemas.append(f'comando   {r}:{linha} cita *{c}, que nenhum agente declara')

    if '2' in so:
        for f in glob.glob(os.path.join(SQ, 'agents', '*.md')):
            y, _ = bloco_yaml(textos.get(f, ''))
            for tipo, itens in ((y or {}).get('dependencies') or {}).items():
                for it in itens or []:
                    nome = str(it).split('#')[0].strip()
                    if not nome or tipo not in PASTAS:
                        continue
                    caminho = nome if nome.startswith(tipo + '/') else f'{tipo}/{nome}'
                    if not os.path.exists(os.path.join(SQ, caminho)):
                        problemas.append(f'deps      {rel(f)}: dependencies.{tipo} cita {nome}, que não existe')

    if '4' in so:
        cfg = yaml.safe_load(open(os.path.join(SQ, 'config.yaml'), encoding='utf-8')) or {}
        comp = cfg.get('components') or {}
        listados = set()
        for tipo, itens in comp.items():
            for it in itens or []:
                arq = (it or {}).get('file') if isinstance(it, dict) else None
                if not arq:
                    continue
                listados.add(arq)
                if not os.path.exists(os.path.join(SQ, arq)):
                    problemas.append(f'config    components.{tipo} cita {arq}, que não existe')
        for t in sorted(glob.glob(os.path.join(SQ, 'tasks', '*.md'))):
            p = os.path.relpath(t, SQ)
            if p not in listados:
                problemas.append(f'config    {p} existe e não está em components.tasks do config.yaml')

    if '5' in so and os.path.exists(SKILL):
        if cmd_sk != cmd_ag - {'help', 'exit'}:
            problemas.append(f'deriva    comandos só na skill: {sorted(cmd_sk - cmd_ag)}; só no agente: {sorted(cmd_ag - cmd_sk - {'help', 'exit'})}')
        if corpo_sk.strip() != corpo_ag.strip():
            a_l, b_l = corpo_sk.strip().splitlines(), corpo_ag.strip().splitlines()
            dif = next((i for i, (x, y2) in enumerate(zip(a_l, b_l)) if x != y2), min(len(a_l), len(b_l)))
            problemas.append(f'deriva    o texto de trabalho da skill e o do agente diferem a partir da linha {dif + 1} do corpo: '
                             f'«{(a_l[dif] if dif < len(a_l) else "<fim>")[:80]}» × «{(b_l[dif] if dif < len(b_l) else "<fim>")[:80]}»')

    if '6' in so:
        nomes = re.compile(r'^(integrar|verificar|cartoes|recorte|crop|fotos?|consolidar?|consolida|alinhar|sobrepor|overlay|gerar_eap|'
                           r'montar_itens|gerar_itens|cabos_memorial|cabos_r\d+|precos_resumo|gerar_precificada\w*|preparar_bases|'
                           r'multiplicadores|familias\w*|build)(_\w+)?\.py$')
        lista = os.path.join(SQ, 'data', 'motor', 'duplicacao-aceita.txt')
        aceitos = {l.strip() for l in open(lista, encoding='utf-8') if l.strip() and not l.startswith('#')} if os.path.exists(lista) else set()
        pj = os.path.join(SQ, 'data', 'projects')
        for raiz, dirs, fs in os.walk(pj, followlinks=False):   # sem seguir atalho (há pasta de teste com atalho de volta)
            dirs[:] = [d for d in dirs if not d.startswith('.') and not os.path.islink(os.path.join(raiz, d))]
            for f in fs:
                r_ = os.path.relpath(os.path.join(raiz, f), pj)
                if nomes.match(f) and r_ not in aceitos:
                    problemas.append(f'motor     data/projects/{r_}: programa de obra que repete uma função do motor '
                                     '(vira módulo em scripts/motor/regras/)')

    for p in problemas:
        print(p)
    print(f'{len(textos)} arquivos vivos · {len(conhecidos)} comandos conhecidos · '
          + (f'{len(problemas)} problemas' if problemas else 'referências OK'))
    sys.exit(1 if problemas else 0)


if __name__ == '__main__':
    main()
