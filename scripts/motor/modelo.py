"""Modelo de dados da squad: esquemas e validador (fase A da data/ARQUITETURA-ALVO.md, 30/11/2026).

Por que existe: o contrato do item vivia num parágrafo do BRIEF-COMUM, e nada recusava um item sem prova na hora em que a
frente gravava. No Obra U R01, 75 itens chegaram à planilha com a evidência vazia; o operador corrigiu "sem prova" 4 vezes
(R10.1, repetido). Agora a frente valida o que grava, e o integrador recusa o que não passa.

Esquemas em data/modelo/: item.schema.json (o que a frente grava), decisao.schema.json (data/decisoes-operador.jsonl),
correcao.schema.json (o livro de correções), cartao.schema.json (cartão da análise crítica, quando existir).
As listas fechadas de cada obra (disciplinas, locais, zonas, métodos, regex da prancha) vêm do bloco `contrato` da
configuração da obra: `--contrato obra.yaml`.

Uso:
  python3 scripts/motor/modelo.py validar item  ITENS.json [...] [--contrato obra.yaml] [--max 10]
  python3 scripts/motor/modelo.py validar decisao data/decisoes-operador.jsonl
  python3 scripts/motor/modelo.py validar correcao LIVRO.yaml
Sai com 1 se houver erro. Na frente: rodar antes de gravar o PROGRESSO como concluído.
"""
import argparse
import collections
import copy
import json
import os
import re
import sys

import yaml

SQ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MODELO = os.path.join(SQ, 'data', 'modelo')


def esquema(tipo, contrato=None):
    s = json.load(open(os.path.join(MODELO, f'{tipo}.schema.json'), encoding='utf-8'))
    if tipo == 'item' and contrato:
        s = copy.deepcopy(s); P = s['properties']
        for campo, chave in (('disciplina', 'disciplinas'), ('local', 'locais'), ('zona', 'zonas'), ('metodo', 'metodos'),
                             ('confianca', 'confiancas')):
            if contrato.get(chave):
                P[campo] = {'enum': list(contrato[chave])}
        # a regex da prancha se confere fora do esquema: a frente pode escrever lista ou faixa («019-PCI-PL-033/035/037»,
        # «…-002…014 + 042»), que o integrador expande (Obra U); cada código da lista precisa casar com a regex

        tor = list(contrato.get('torres_torres') or []) + list(contrato.get('torres_fora') or [])
        if tor:
            P['torres'] = {'type': 'string', 'description': 'valores do contrato ou lista explícita de torres'}
    return s


def expandir_pranchas(campo):
    """Lista ou faixa de pranchas num campo só → códigos, na ordem: «019-PCI-PL-002…014 + 042» → 002…014, 042;
    «019-PCI-PL-033/035/037» → 033, 035, 037. Sem lista, devolve o próprio campo. (Mesma regra do integrador do Obra U.)"""
    out, pre, faixa = [], None, False
    toks = re.findall(r"\d{3}-[A-Z]{3}-P[A-Z]-\d{3}(?:-[A-Z0-9]+)?|\bP[A-Z]\b|\d{3}|…|\.\.\.", str(campo or ""))
    if not toks or not re.match(r"\d{3}-[A-Z]{3}-P[A-Z]-\d{3}", toks[0]):
        return [str(campo or "")]
    for t in toks:
        if len(t) > 3 and t[3] == "-":
            pre, faixa = t[:11], False; out.append(t)
        elif re.fullmatch(r"P[A-Z]", t):
            if pre:
                pre, faixa = pre[:8] + t + "-", False
        elif t in ("…", "..."):
            faixa = True
        elif pre:
            if faixa and out:
                a = int(re.search(r"-(\d{3})(?:-[A-Z0-9]+)?$", out[-1]).group(1)); out += [f"{pre}{n:03d}" for n in range(a + 1, int(t) + 1)]
            else:
                out.append(pre + t)
            faixa = False
    return out


def carregar_registros(caminho):
    if caminho.endswith('.jsonl'):
        return [json.loads(l) for l in open(caminho, encoding='utf-8') if l.strip()]
    if caminho.endswith(('.yaml', '.yml')):
        d = yaml.safe_load(open(caminho, encoding='utf-8'))
    else:
        d = json.load(open(caminho, encoding='utf-8'))
    if isinstance(d, dict):
        for k in ('itens', 'correcoes', 'decisoes', 'cartoes'):
            if isinstance(d.get(k), list):
                return d[k]
        return [d]
    return d


def validar(tipo, caminhos, contrato=None, maximo=10, catalogo=True):
    import jsonschema
    s = esquema(tipo, contrato)
    V = jsonschema.Draft202012Validator(s)
    cat = None
    if tipo == 'item' and catalogo:
        try:
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            import catalogo as C
            cat = C.ler()
        except Exception:
            cat = None
    por_tipo = collections.Counter(); exemplos = collections.defaultdict(list); n = 0
    for cam in caminhos:
        regs = carregar_registros(cam)
        for i, r in enumerate(regs):
            n += 1
            for e in V.iter_errors(r):
                campo = '.'.join(str(x) for x in e.absolute_path) or (e.validator == 'required' and re.findall(r"'(\w+)'", e.message)[0]) or '?'
                chave = f"{campo}: {e.validator}"
                por_tipo[chave] += 1
                if len(exemplos[chave]) < maximo:
                    exemplos[chave].append(f"{os.path.relpath(cam)}#{i}: {e.message[:140]}")
            rx = (contrato or {}).get('prancha_regex') if tipo == 'item' else None
            if rx and isinstance(r.get('prancha'), str):
                ruins = [c for c in expandir_pranchas(r['prancha']) if not re.match(rx, c)]
                if ruins:
                    por_tipo['prancha: fora do padrão da obra'] += 1
                    if len(exemplos['prancha: fora do padrão da obra']) < maximo:
                        exemplos['prancha: fora do padrão da obra'].append(f"{os.path.relpath(cam)}#{i}: {r['prancha']} → {ruins[:3]}")
            if tipo == 'item' and isinstance(r.get('evidencia'), str) and re.fullmatch(r'[\s—–\-.]*', r['evidencia']):
                por_tipo['evidencia: vazia ou só traço'] += 1
                if len(exemplos['evidencia: vazia ou só traço']) < maximo:
                    exemplos['evidencia: vazia ou só traço'].append(f"{os.path.relpath(cam)}#{i}: «{r['evidencia']}» · {r.get('item', '')[:70]}")
            if cat is not None and r.get('codigo') and r['codigo'] not in cat['familias']:
                por_tipo['codigo: fora do catálogo'] += 1
                if len(exemplos['codigo: fora do catálogo']) < maximo:
                    exemplos['codigo: fora do catálogo'].append(f"{os.path.relpath(cam)}#{i}: {r['codigo']}")
    return n, por_tipo, exemplos


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    v = sub.add_parser('validar'); v.add_argument('tipo', choices=['item', 'decisao', 'correcao', 'cartao'])
    v.add_argument('arquivos', nargs='+'); v.add_argument('--contrato'); v.add_argument('--max', type=int, default=5)
    a = ap.parse_args()
    contrato = None
    if a.contrato:
        cfg = yaml.safe_load(open(a.contrato, encoding='utf-8')) or {}
        contrato = cfg.get('contrato') or cfg
    n, por_tipo, ex = validar(a.tipo, a.arquivos, contrato, a.max)
    erros = sum(por_tipo.values())
    for chave, c in por_tipo.most_common():
        print(f"ERRO {c:5d} × {chave}")
        for e in ex[chave]:
            print(f"        {e}")
    print(f"{n} registros de {a.tipo} em {len(a.arquivos)} arquivos · " + (f"{erros} erros" if erros else "todos válidos"))
    sys.exit(1 if erros else 0)


if __name__ == '__main__':
    main()
