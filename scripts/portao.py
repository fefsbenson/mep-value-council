"""Portão de verdade em um comando, com selo (Onda 3.1 do PLANO-SQUAD-10X, 30/11/2026).

Roda o `checklists/entrega-levantamento-checklist.md` inteiro sobre a revisão que vai sair e grava o selo
data/projects/<obra>/portao/<revisao>.json com o sha256 de cada arquivo aprovado. O hook de entrega (quando o operador
autorizar) só deixa copiar para a pasta da obra arquivo cujo sha256 está num selo aprovado: arquivo mexido depois do portão
perde o selo.

Etapas (todas precisam passar; cada uma diz o que falhou):
  1 texto        scripts/sanidade-texto.py PLANILHAS (0 ERRO; T7 incluído)
  2 preço        scripts/lista-precos-coerentes.py em cada planilha (0 ERRO; avisos G e H listados para justificar)
  3 crivo        scripts/analise-critica-crivo.py CRIVO.json (quando houver análise; cartão retirado sem decisão barra)
  4 página       scripts/pagina-validacao-conferir.py (quando houver página de validação)
  5 recontagem   arquivo da recontagem às cegas da revisão (amostra de scripts/recontagem-amostra.py contada e conferida)
  6 skill        a regressão da squad passou hoje (scripts/regressao.sh), se --regressao

Uso: python scripts/portao.py --obra O --revisao R01 --planilhas PASTA [--pdf DOC.pdf ...] [--crivo crivo.json]
                              [--pagina index.html --imagens PASTA --processo s04,s22] [--recontagem conferencia.md]
                              [--aceitos aceitos.txt] [--termos "Obra X|Cliente Y"] [--regressao]
Sai com 0 e grava o selo só se tudo passar. Etapa sem insumo (ex.: sem --crivo) aparece como PULADA no selo, e o selo diz
quais etapas rodaram: quem lê o selo vê o que não foi conferido."""
import argparse
import datetime as dt
import glob
import hashlib
import json
import os
import subprocess
import sys

SQUAD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = os.environ.get('MVC_PYTHON', __import__('sys').executable)
if not os.path.exists(PY):
    PY = sys.executable


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()


def rodar(nome, cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    saida = (r.stdout + r.stderr).strip().splitlines()
    return {'etapa': nome, 'ok': r.returncode == 0, 'codigo': r.returncode, 'resumo': saida[:1] + [l for l in saida if l.startswith(('ERRO', 'FALHA'))][:15]}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--obra', required=True); ap.add_argument('--revisao', required=True); ap.add_argument('--planilhas', required=True)
    ap.add_argument('--pdf', nargs='*', default=[]); ap.add_argument('--crivo'); ap.add_argument('--pagina'); ap.add_argument('--imagens')
    ap.add_argument('--processo', default=''); ap.add_argument('--recontagem'); ap.add_argument('--aceitos'); ap.add_argument('--termos', default='')
    ap.add_argument('--regressao', action='store_true')
    a = ap.parse_args()
    S = lambda n: os.path.join(SQUAD, 'scripts', n)
    planilhas = sorted(glob.glob(os.path.join(a.planilhas, 'Levantamento - *.xlsx')) + glob.glob(os.path.join(a.planilhas, 'EAP - *.xlsx')))
    if not planilhas:
        sys.exit(f'nenhuma planilha "Levantamento - *.xlsx" ou "EAP - *.xlsx" em {a.planilhas}')
    etapas = []
    cmd = [PY, S('sanidade-texto.py'), a.planilhas] + (['--aceitos', a.aceitos] if a.aceitos else []) + (['--termos', a.termos] if a.termos else [])
    etapas.append(rodar('texto', cmd))
    erros_preco, avisos_gh = [], []
    for p in planilhas:
        r = subprocess.run([PY, S('lista-precos-coerentes.py'), p], capture_output=True, text=True)
        if r.returncode != 0: erros_preco += [f'{os.path.basename(p)}: {l}' for l in r.stdout.splitlines() if l.startswith('ERRO')][:5]
        avisos_gh += [f'{os.path.basename(p)}: {l[6:]}' for l in r.stdout.splitlines() if l.startswith(('aviso G', 'aviso H'))]
    etapas.append({'etapa': 'preço', 'ok': not erros_preco, 'resumo': erros_preco[:15], 'avisos_G_H_para_justificar': avisos_gh[:40]})
    if a.crivo:
        etapas.append(rodar('crivo', [sys.executable, S('analise-critica-crivo.py'), a.crivo]))
    else:
        etapas.append({'etapa': 'crivo', 'ok': None, 'resumo': ['PULADA: sem --crivo']})
    if a.pagina:
        etapas.append(rodar('página', [PY, S('pagina-validacao-conferir.py'), a.pagina, a.imagens or os.path.dirname(a.pagina)]
                            + (['--processo', a.processo] if a.processo else [])))
    else:
        etapas.append({'etapa': 'página', 'ok': None, 'resumo': ['PULADA: sem --pagina']})
    if a.recontagem:
        ok = os.path.exists(a.recontagem) and os.path.getsize(a.recontagem) > 200
        etapas.append({'etapa': 'recontagem', 'ok': ok, 'resumo': [f'{a.recontagem}' + ('' if ok else ': ausente ou vazio')]})
    else:
        etapas.append({'etapa': 'recontagem', 'ok': False, 'resumo': ['FALTOU: a recontagem às cegas (scripts/recontagem-amostra.py) é obrigatória']})
    if a.regressao:
        etapas.append(rodar('regressão da squad', ['bash', S('regressao.sh')]))
    aprovado = all(e['ok'] is not False for e in etapas)
    selo = {'obra': a.obra, 'revisao': a.revisao, 'data': dt.datetime.now().astimezone().isoformat(timespec='seconds'), 'aprovado': aprovado,
            'etapas': etapas, 'arquivos': {os.path.basename(p): sha(p) for p in planilhas + list(a.pdf)}}
    for e in etapas:
        st = 'PULADA' if e['ok'] is None else ('OK' if e['ok'] else 'FALHOU')
        print(f"{st:7} {e['etapa']}: {' | '.join(e['resumo'][:3])[:200]}")
    if avisos_gh:
        print(f"aviso   preço: {len(avisos_gh)} avisos G/H para justificar na memória de preços")
    if aprovado:
        d = os.path.join(SQUAD, 'data', 'projects', a.obra, 'portao'); os.makedirs(d, exist_ok=True)
        arq = os.path.join(d, f'{a.revisao}.json')
        json.dump(selo, open(arq, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(f"APROVADO · selo {arq} com {len(selo['arquivos'])} arquivos")
    else:
        print('REPROVADO · nenhum selo gravado: corrija e rode de novo')
    sys.exit(0 if aprovado else 1)


if __name__ == '__main__':
    main()
