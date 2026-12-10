"""Livro de correções: a revisão R+1 é a R mais o livro (fase C da data/ARQUITETURA-ALVO.md, 30/11/2026).

Por que existe: a correção do operador entrava editando código ou arquivo da frente à mão, com uma cópia de segurança por lote
(Obra U: 214 cópias; Obra P2: 45), e o placar, as decisões e as lições eram preenchidos depois, à mão. Aqui a revisão é dado:
cada operação diz o pedido que a causou, e o placar sai do livro.

O livro (YAML) tem:
  base         a pasta das frentes da revisão anterior (estado congelado)
  lotes        em ordem: {nome, arquivo (lista de operações), marca (texto que a operação deixa na explicação), sha256}
               Operação: {pedido, frente, arquivo?, acao: muda|novo|sai|renomear, onde: {indice+item | filtro+n | busca+prancha},
               campos | de/para/campo, motivo} — o mesmo contrato do lote do Obra P2 (revisao-operador-r00/lote_r01.py)
  edicoes      mudanças feitas fora dos lotes, uma por registro (frente, arquivo, antes, depois); `conferir` as acha e as lista
  marcas       os pedidos do operador: {id, area: planilha|analise|reeng, tipo: erro_nosso|criterio_novo|repetido|
               decisao_produto|preferencia_texto, texto}
  insumos      o que a revisão troca inteiro (configuração e preços), com o sha256 de cada versão

Comandos:
  aplicar  LIVRO.yaml [--saida PASTA]       aplica os lotes à base; com --saida grava as frentes da revisão nova
  conferir LIVRO.yaml --checkpoints PASTA --final PASTA_FRENTES
           confere o estado antes de cada lote contra a cópia daquele momento e o fim contra as frentes atuais; lista cada
           registro que só se explica por edição fora do livro
  placar   LIVRO.yaml [--csv]               o placar da entrega revisada, contado a partir das marcas; --csv confere com a linha
                                            da entrega em data/placar-qualidade.csv
  provar   LIVRO.yaml --motor CAMADA.yaml --entregue PASTA
           a revisão inteira refeita pelo livro: aplica o livro à base, roda o motor (com os insumos da revisão nova) e compara
           item a item com a planilha entregue
"""
import argparse
import collections
import copy
import glob
import hashlib
import json
import os
import re
import sys

import yaml


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def ler_livro(caminho):
    L = yaml.safe_load(open(caminho, encoding='utf-8'))
    L['_dir'] = os.path.dirname(os.path.abspath(caminho))
    return L


def cam(L, p):
    return p if os.path.isabs(p) else os.path.normpath(os.path.join(L['_dir'], p))


# ---------------------------------------------------------------- estado das frentes
def carregar_base(pasta):
    """{(frente, arquivo): dados} de todos os .json de cada frente (itens.json, cabos_*.json, ...)."""
    est = {}
    for fr in sorted(os.listdir(pasta)):
        d = os.path.join(pasta, fr)
        if not os.path.isdir(d):
            continue
        for f in sorted(glob.glob(os.path.join(d, '*.json'))):
            try:
                est[(fr, os.path.basename(f))] = json.load(open(f, encoding='utf-8'))
            except Exception:
                pass
    return est


def alvos(dados, op):
    o = op.get('onde') or {}
    if 'busca' in o:
        xs = [x for x in dados if (x.get('item') or x.get('descricao')) == o['busca'] and (not o.get('prancha') or x.get('prancha') == o['prancha'])]
        if not xs:
            raise SystemExit(f"{op['pedido']}: «{o['busca']}» ({o.get('prancha')}) não achado em {op['frente']}")
        if op['acao'] != 'novo' and len(xs) != 1:
            raise SystemExit(f"{op['pedido']}: «{o['busca']}» casa {len(xs)} registros em {op['frente']}")
        return xs[:1] if op['acao'] == 'novo' else xs
    if 'indice' in o:
        x = dados[o['indice']]
        chave = 'item' if 'item' in x else 'descricao'
        if o.get('item') is not None and x.get(chave) != o['item']:
            raise SystemExit(f"{op['pedido']}: índice {o['indice']} de {op['frente']} não confere: {x.get(chave)!r} × {o['item']!r}")
        return [x]
    f = o.get('filtro') or {}
    xs = [x for x in dados if all(re.search(rx, str(x.get(k, ''))) for k, rx in f.items())]
    if 'n' in o and len(xs) != o['n']:
        raise SystemExit(f"{op['pedido']}: filtro {f} em {op['frente']} achou {len(xs)} (esperado {o['n']})")
    return xs


def aplicar_lote(est, ops, marca):
    """Aplica um lote ao estado (em memória). Todos os alvos são resolvidos antes de qualquer mudança, como no lote."""
    resolvidos = []
    for op in ops:
        k = (op['frente'], op.get('arquivo', 'itens.json'))
        if k not in est:
            raise SystemExit(f"{op['pedido']}: {k} não existe na base")
        resolvidos.append((op, est[k], alvos(est[k], op)))
    n = collections.Counter()
    for op, dados, xs in resolvidos:
        nota = f"{marca} · {op['pedido']}: {op['motivo']}"
        if op['acao'] == 'muda':
            for x in xs:
                x.update(op['campos'])
                if 'explicacao' in x:
                    x['explicacao'] = (x.get('explicacao') or '') + f' · {nota}'
                elif 'obs' in x:
                    x['obs'] = (x.get('obs') or '') + f' · {nota}'
        elif op['acao'] == 'novo':
            assert len(xs) == 1, (op['pedido'], 'modelo do item novo tem de ser 1 registro', len(xs))
            novo = copy.deepcopy(xs[0]); novo.update(op['campos'])
            if 'explicacao' in novo:
                novo['explicacao'] = op['campos'].get('explicacao', '') + f' · {nota}' if op['campos'].get('explicacao') else nota
                for kk in ('ref_qtd', 'ref_fonte', 'dif_pct', 'lista_qtd', 'lista_dif_pct'):
                    if kk not in op['campos']:
                        novo[kk] = None
            else:
                novo['obs'] = (op['campos'].get('obs') or '') + f' · {nota}'
            dados.append(novo)
        elif op['acao'] == 'sai':
            for x in xs:
                dados.remove(x)
        elif op['acao'] == 'renomear':
            k_ = op['campo']
            for x in xs:
                assert op['de'] in x[k_], (op['pedido'], x[k_], op['de'])
                x[k_] = x[k_].replace(op['de'], op['para'])
        else:
            raise SystemExit(f"ação desconhecida: {op['acao']}")
        n[op['acao']] += 1
    return n


def aplicar_edicoes(est, edicoes, momento=None):
    """Edições fora dos lotes, no momento em que aconteceram (`antes_do_lote`; sem ele, no fim). Tipo `campos`: troca campos de
    um registro conferindo o valor anterior de cada um ({campo: [antes, depois]})."""
    for e in edicoes or []:
        if e.get('antes_do_lote') != momento:
            continue
        k = (e['frente'], e.get('arquivo', 'itens.json'))
        dados = est[k]
        if e['tipo'] == 'campos':
            x = dados[e['indice']]
            for campo, (antes, depois) in e['campos'].items():
                if x.get(campo) != antes:
                    raise SystemExit(f"edição {e.get('id')}: {k}[{e['indice']}].{campo} não é o esperado: {x.get(campo)!r}")
                x[campo] = depois
        elif e['tipo'] == 'troca':
            i = e['indice']
            if dados[i] != e['antes']:
                raise SystemExit(f"edição {e.get('id')}: o registro {k}[{i}] não é o esperado")
            dados[i] = e['depois']
        elif e['tipo'] == 'inclui':
            dados.insert(e['indice'], e['depois'])
        elif e['tipo'] == 'tira':
            if dados[e['indice']] != e['antes']:
                raise SystemExit(f"edição {e.get('id')}: o registro {k}[{e['indice']}] não é o esperado")
            del dados[e['indice']]


def diferencas(a, b):
    """Registros de a e b que não batem, por posição (a lista de mudanças mínima para a virar b, quando o tamanho é igual)."""
    if len(a) == len(b):
        return [i for i, (x, y) in enumerate(zip(a, b)) if x != y]
    return None


def cmd_aplicar(L, saida=None, parar_antes=None, checkpoints=None, final=None, relatorio=None):
    base = cam(L, L['base'])
    est = carregar_base(base)
    log = []
    ck = sorted(glob.glob(os.path.join(checkpoints, '*'))) if checkpoints else []
    resid = []
    for i, lote in enumerate(L['lotes']):
        p = cam(L, lote['arquivo'])
        if lote.get('sha256') and sha(p) != lote['sha256']:
            raise SystemExit(f"lote {lote['nome']}: o arquivo mudou desde que entrou no livro (sha256)")
        if ck and i < len(ck):   # o estado antes deste lote (com as edições do momento) tem de ser a cópia feita antes dele
            aplicar_edicoes(est, L.get('edicoes'), momento=lote['nome']); ja_editado = True
        else:
            ja_editado = False
        if ck and i < len(ck):
            for f in sorted(glob.glob(os.path.join(ck[i], '*.json'))):
                fr, arq = os.path.basename(f).split('__', 1)
                esperado = json.load(open(f, encoding='utf-8'))
                atual = est.get((fr, arq))
                if atual != esperado:
                    d = diferencas(atual or [], esperado)
                    resid.append({'antes_do_lote': lote['nome'], 'frente': fr, 'arquivo': arq,
                                  'tamanho': [len(atual or []), len(esperado)], 'registros': d})
                    est[(fr, arq)] = esperado   # segue do estado verdadeiro, para o próximo passo medir só o seu lote
        if not ja_editado:
            aplicar_edicoes(est, L.get('edicoes'), momento=lote['nome'])
        n = aplicar_lote(est, json.load(open(p, encoding='utf-8')), lote['marca'])
        log.append(f"{lote['nome']}: " + ', '.join(f'{k} {v}' for k, v in sorted(n.items())))
    aplicar_edicoes(est, L.get('edicoes'), momento=None)
    if final:
        for (fr, arq), dados in sorted(est.items()):
            f = os.path.join(final, fr, arq)
            if not os.path.exists(f):
                continue
            esperado = json.load(open(f, encoding='utf-8'))
            if dados != esperado:
                resid.append({'antes_do_lote': 'FIM', 'frente': fr, 'arquivo': arq, 'tamanho': [len(dados), len(esperado)],
                              'registros': diferencas(dados, esperado)})
    if saida:
        for (fr, arq), dados in est.items():
            os.makedirs(os.path.join(saida, fr), exist_ok=True)
            json.dump(dados, open(os.path.join(saida, fr, arq), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return est, log, resid


def placar(L):
    M = L.get('marcas') or []
    por_tipo = collections.Counter(m['tipo'] for m in M)
    cob = collections.Counter(m['area'] for m in M if m['tipo'] in ('erro_nosso', 'repetido'))
    por_area = collections.Counter(m['area'] for m in M)
    return {'marcas': len(M), 'por_tipo': dict(por_tipo), 'por_area': dict(por_area), 'cobradas_por_area': dict(cob)}


def cmd_provar(L, motor_cfg, entregue):
    import shutil
    import tempfile
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import levantamento as LV
    import provar as PV
    tmp = tempfile.mkdtemp(prefix='livro-')
    try:
        cmd_aplicar(L, saida=tmp)
        cfg = LV.ler_config(motor_cfg)
        cfg['caminhos'] = dict(cfg['caminhos'], levantamento=tmp)   # as frentes saem do livro, não da pasta da obra
        for nome, c in (L.get('insumos') or {}).items():           # os insumos que o livro declara têm de ser os que o motor usa
            if c.get('sha256') and sha(cam(L, c['arquivo'])) != c['sha256']:
                raise SystemExit(f"insumo {nome}: {c['arquivo']} mudou desde que entrou no livro (sha256)")
        ctx, res = LV.rodar(cfg)
        ruim = 0
        for A, r in res.items():
            c = PV.comparar(r, os.path.join(entregue, r['arquivo']), ctx=ctx, A=A)
            ok = not c['difs'] and not c['so_entregue'] and not c['so_motor']
            if c['total_entregue'] is not None and abs(float(c['total_entregue']) - c['total_motor']) > 0.05:
                ok = False
            print(f"{'OK     ' if ok else 'DIFERE '} {A}: {c['iguais']} de {c['itens_entregue']} itens iguais · "
                  f"R$ {c['total_motor']:,.2f} (entregue R$ {(c['total_entregue'] or 0):,.2f})")
            for k, prob in c['difs'][:6]:
                print(f"         · {k[0][:90]} ({k[1]}): " + '; '.join(prob))
            ruim += 0 if ok else 1
        return ruim
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    a1 = sub.add_parser('aplicar'); a1.add_argument('livro'); a1.add_argument('--saida')
    a2 = sub.add_parser('conferir'); a2.add_argument('livro'); a2.add_argument('--checkpoints'); a2.add_argument('--final'); a2.add_argument('--max', type=int, default=8)
    a3 = sub.add_parser('placar'); a3.add_argument('livro'); a3.add_argument('--csv', action='store_true')
    a4 = sub.add_parser('provar'); a4.add_argument('livro'); a4.add_argument('--motor', required=True); a4.add_argument('--entregue', required=True)
    a = ap.parse_args()
    L = ler_livro(a.livro)
    if a.cmd == 'aplicar':
        _est, log, _ = cmd_aplicar(L, saida=a.saida)
        print('\n'.join(log)); print('aplicado' + (f' → {a.saida}' if a.saida else ' (em memória)'))
    elif a.cmd == 'conferir':
        _est, log, resid = cmd_aplicar(L, checkpoints=a.checkpoints, final=a.final)
        print('\n'.join(log))
        for r in resid:
            regs = r['registros']
            print(f"FORA DO LIVRO · antes de {r['antes_do_lote']}: {r['frente']}/{r['arquivo']} "
                  f"({r['tamanho'][0]} → {r['tamanho'][1]} registros; " + (f"{len(regs)} registros diferentes: {regs[:a.max]}" if regs is not None else 'tamanho diferente') + ')')
        print('LIVRO CONFERE: a base mais o livro dá exatamente as frentes da revisão' if not resid else f'{len(resid)} arquivo(s) com mudança fora do livro')
        sys.exit(1 if resid else 0)
    elif a.cmd == 'placar':
        P = placar(L)
        print(json.dumps(P, ensure_ascii=False, indent=1))
        if a.csv:
            import csv
            sq = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            linha = next((r for r in csv.DictReader(open(os.path.join(sq, 'data', 'placar-qualidade.csv'), encoding='utf-8'))
                          if r['obra'] == L['obra'] and r['entrega'] == L.get('entrega_avaliada')), None)
            if not linha:
                sys.exit(f"sem linha no placar para {L['obra']} {L.get('entrega_avaliada')}")
            esperado = {t: int(linha[t] or 0) for t in ('erro_nosso', 'criterio_novo', 'repetido', 'decisao_produto', 'preferencia_texto')}
            esperado_area = {'planilha': int(linha['cob_planilha'] or 0), 'analise': int(linha['cob_analise'] or 0)}
            obtido = {t: P['por_tipo'].get(t, 0) for t in esperado}
            obtido_area = {a_: P['cobradas_por_area'].get(a_, 0) for a_ in esperado_area}
            ok = obtido == esperado and obtido_area == esperado_area
            print(('PLACAR CONFERE' if ok else 'PLACAR DIFERE') + f': livro {obtido} {obtido_area} × placar-qualidade.csv {esperado} {esperado_area}')
            sys.exit(0 if ok else 1)
    elif a.cmd == 'provar':
        ruim = cmd_provar(L, a.motor, a.entregue)
        print('PROVA DO LIVRO OK: a R00 mais o livro, pelo motor, dá a revisão entregue item a item' if not ruim else f'PROVA DO LIVRO FALHOU em {ruim} arquivo(s)')
        sys.exit(1 if ruim else 0)


if __name__ == '__main__':
    main()
