"""Teste da esteira com memória sobre uma cópia temporária do Obra P2 R01 (nada na pasta da obra é tocado).

Quatro rodadas, com o que cada etapa tem de fazer:
  1 primeira vez .............................. validar, calcular e provar rodam
  2 nada mudou ................................ tudo em dia (nenhuma etapa roda)
  3 muda a explicação de um item de uma frente  validar, calcular e provar rodam (a prova continua OK: explicação não muda valor)
  4 muda um campo sem efeito da tabela de preços  validar fica em dia; calcular e provar rodam
Sai com 0 só se as quatro rodadas fizerem exatamente isso.
Uso: python3 scripts/motor/teste_esteira.py
"""
import glob
import json
import os
import shutil
import sys
import tempfile

import yaml

AQUI = os.path.dirname(os.path.abspath(__file__))
SQ = os.path.dirname(os.path.dirname(AQUI))
sys.path.insert(0, AQUI)
import esteira as ES  # noqa: E402

OBRA = os.path.join(SQ, 'data', 'projects', 'construtora-i-obra-p', 'levantamento-obra-p2', 'r00')


def main():
    if not os.path.isdir(os.path.join(OBRA, 'integracao', 'SAIDA-R01')):
        print('PULADO: Obra P2 R01 ausente'); return 0
    tmp = tempfile.mkdtemp(prefix='esteira-')
    try:
        fr_dir = os.path.join(tmp, 'frentes')
        for d in sorted(glob.glob(os.path.join(OBRA, '*'))):
            n = os.path.basename(d)
            if not os.path.isdir(d) or n in ('integracao', 'precos', 'conferente', 'duvidas'):
                continue
            os.makedirs(os.path.join(fr_dir, n), exist_ok=True)
            for f in glob.glob(os.path.join(d, '*.json')):
                shutil.copy2(f, os.path.join(fr_dir, n))
            if os.path.isdir(os.path.join(d, 'dados')):
                shutil.copytree(os.path.join(d, 'dados'), os.path.join(fr_dir, n, 'dados'))
        precos = os.path.join(tmp, 'precos_itens.json')
        shutil.copy2(os.path.join(OBRA, 'precos', 'precos_itens.json'), precos)
        camada = os.path.join(tmp, 'motor.yaml')
        yaml.safe_dump({'herda': os.path.join(SQ, 'data', 'motor', 'obras', 'obra-p2-r01.yaml'),
                        'caminhos': {'levantamento': fr_dir}, 'motor': {'precos': {'itens': precos}}},
                       open(camada, 'w', encoding='utf-8'), allow_unicode=True)
        est = os.path.join(tmp, 'esteira.yaml')
        yaml.safe_dump({'etapas': {
            'validar': {'tipo': 'validar', 'itens': [os.path.join(fr_dir, '*', 'itens.json')],
                        'contrato': os.path.join(OBRA, 'integracao', 'obra-integracao-r00.yaml')},
            'calcular': {'tipo': 'calcular', 'motor': camada},
            'provar': {'tipo': 'provar', 'entregue': os.path.join(OBRA, 'integracao', 'SAIDA-R01'), 'depende': ['calcular']}}},
            open(est, 'w', encoding='utf-8'), allow_unicode=True)
        estado = os.path.join(tmp, 'estado')

        def rodada():
            rel = ES.Esteira(est, estado).rodar()
            return {n: st for n, st, _ in rel}, rel

        esperado = [
            ('primeira vez', {'validar': 'rodou', 'calcular': 'rodou', 'provar': 'rodou'}, None),
            ('nada mudou', {'validar': 'em dia', 'calcular': 'em dia', 'provar': 'em dia'}, None),
            ('explicação de um item', {'validar': 'rodou', 'calcular': 'rodou', 'provar': 'rodou'}, 'frente'),
            ('campo sem efeito nos preços', {'validar': 'em dia', 'calcular': 'rodou', 'provar': 'rodou'}, 'precos'),
        ]
        ruim = 0
        for i, (nome, quer, mudar) in enumerate(esperado, 1):
            if mudar == 'frente':
                p = os.path.join(fr_dir, 'hid-impl', 'itens.json'); d = json.load(open(p, encoding='utf-8'))
                d[0]['explicacao'] = (d[0].get('explicacao') or '') + ' (teste da esteira)'
                json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            elif mudar == 'precos':
                d = json.load(open(precos, encoding='utf-8')); d[0]['fonte'] = (d[0].get('fonte') or '') + ' (teste da esteira)'
                json.dump(d, open(precos, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            st, rel = rodada()
            ok = st == quer
            ruim += 0 if ok else 1
            print(f"{'OK    ' if ok else 'ERRADO'} rodada {i} ({nome}): " + ', '.join(f'{n} {s}' for n, s in st.items())
                  + ('' if ok else f'  · esperado: {quer}'))
            for n, s, resumo in rel:
                if s == 'FALHOU':
                    print(f'        {n}: {resumo}')
        print('ESTEIRA OK: só refaz o que mudou' if not ruim else f'ESTEIRA ERRADA em {ruim} rodada(s)')
        return 1 if ruim else 0
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__':
    sys.exit(main())
