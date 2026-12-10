"""Retomada depois do limite de uso: lista as frentes vivas e gera o re-brief de cada uma (Onda 2.2 do PLANO-SQUAD-10X, 30/11/2026).

Por que existe: no Obra U o limite de 5 h derrubou todos os agentes juntos três vezes (20/11 20:44→23:44; 21/11 02:58→08:03;
21/11 11:16→14:43), e nada retomava até o operador dizer "continue". Na volta, o coordenador remontava de memória o que cada
frente fazia. Este script faz isso a partir do disco, sem depender da memória de ninguém:

  1. acha as frentes da obra (toda pasta com PROGRESSO.md) e separa as VIVAS: PROGRESSO mexido nas últimas --horas e sem marca
     de fim nas últimas 6 linhas ("pronto", "entregue", "concluíd", "FIM", "encerrad", "resposta final");
  2. junta, por frente: o brief que ela segue (BRIEF*.md citado no PROGRESSO, ou o mais próximo na árvore), as últimas linhas do
     PROGRESSO, os jobs do `scripts/job.py` com dono igual à frente e as ordens sem recibo de `scripts/ordem.py`;
  3. grava `data/projects/<obra>/retomada/<data-hora>/<frente>.md`, o re-brief pronto para mandar ao agente (ou a um agente
     novo, se o antigo não responder), e um RESUMO.md com a tabela das frentes.

O re-brief manda continuar do PROGRESSO, não refazer o que está pronto, conferir os jobs pelo arquivo (não esperar aviso) e
responder com o recibo da última ordem.

Uso: python scripts/retomar.py OBRA [--horas 24] [--imprimir]       (OBRA = pasta em data/projects/)
Sai com código 0; imprime a tabela das frentes vivas e o caminho dos re-briefs."""
import argparse
import datetime as dt
import glob
import json
import os
import re
import subprocess
import sys

SQUAD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIM = re.compile(r'(?i)\b(pronto|pronta|entregue|conclu[íi]d|encerrad|FIM\b|finalizad|resposta final|n[ãa]o copi\w+ para o windows)')
IGNORAR = re.compile(r'/(work|cache|\.work|__pycache__|retomada|jobs|ordens)(/|$)')


def linhas_uteis(arq, n):
    try:
        ls = [l.rstrip() for l in open(arq, encoding='utf-8', errors='replace') if l.strip()]
    except OSError:
        return []
    return ls[-n:]


def brief_da_frente(pasta_frente, progresso, raiz_obra):
    """Brief citado no PROGRESSO; senão, o BRIEF*.md mais próximo subindo até a raiz da obra."""
    texto = '\n'.join(progresso)
    m = re.findall(r'(BRIEF[\w\-]*\.md)', texto)
    p = pasta_frente
    while True:
        cands = sorted(glob.glob(os.path.join(p, 'BRIEF*.md')))
        for c in cands:
            if m and os.path.basename(c) in m:
                return c
        if cands:
            return cands[0]
        if os.path.abspath(p) == os.path.abspath(raiz_obra) or p == os.path.dirname(p):
            return None
        p = os.path.dirname(p)


def jobs_do_dono(raiz_obra, dono):
    out = []
    for f in sorted(glob.glob(os.path.join(raiz_obra, 'jobs', '*.json'))):
        try:
            j = json.load(open(f, encoding='utf-8'))
        except (OSError, ValueError):
            continue
        if str(j.get('dono', '')).lower() == dono.lower():
            out.append(j)
    return out


def ordens_sem_recibo(raiz_obra, frente):
    out = []
    for f in sorted(glob.glob(os.path.join(raiz_obra, 'ordens', '*.json'))):
        try:
            o = json.load(open(f, encoding='utf-8'))
        except (OSError, ValueError):
            continue
        if o.get('para', '').lower() == frente.lower() and not o.get('recibo') and o.get('status') != 'superada':
            out.append(o)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('obra')
    ap.add_argument('--horas', type=float, default=24.0, help='PROGRESSO mexido há menos de H horas conta como frente viva')
    ap.add_argument('--imprimir', action='store_true', help='imprime os re-briefs na tela também')
    a = ap.parse_args()
    raiz = os.path.join(SQUAD, 'data', 'projects', a.obra)
    if not os.path.isdir(raiz):
        sys.exit(f'obra {a.obra} não existe em data/projects/')
    agora = dt.datetime.now()
    vivas = []
    for prog in glob.glob(os.path.join(raiz, '**', 'PROGRESSO*.md'), recursive=True):
        if IGNORAR.search(prog.replace(os.sep, '/')):
            continue
        idade = (agora.timestamp() - os.path.getmtime(prog)) / 3600
        ult = linhas_uteis(prog, 12)
        terminou = any(FIM.search(l) for l in ult[-6:])
        if idade <= a.horas and not terminou:
            pasta_f = os.path.dirname(prog)
            vivas.append({'frente': os.path.basename(pasta_f), 'pasta': pasta_f, 'progresso': prog, 'idade_h': idade, 'ultimas': ult})
    vivas.sort(key=lambda v: v['idade_h'])
    saida = os.path.join(raiz, 'retomada', agora.strftime('%Y%m%d-%H%M'))
    os.makedirs(saida, exist_ok=True)
    resumo = [f'# Retomada · {a.obra} · {agora:%d/%m/%Y %H:%M}', '',
              f'Frentes vivas (PROGRESSO mexido há menos de {a.horas:g} h e sem marca de fim): {len(vivas)}', '',
              '| Frente | Parada há | Último registro | Jobs | Ordens sem recibo | Re-brief |', '|---|---|---|---|---|---|']
    for v in vivas:
        rel = os.path.relpath(v['pasta'], raiz)
        brief = brief_da_frente(v['pasta'], v['ultimas'], raiz)
        jobs = jobs_do_dono(raiz, v['frente'])
        ords = ordens_sem_recibo(raiz, v['frente'])
        jobs_txt = '; '.join(f"{j.get('nome')}: {j.get('situacao') or ('código ' + str(j.get('codigo')) if j.get('fim') else 'rodando')}"
                             f"{'' if j.get('recebido') else (' (NÃO recebido)' if j.get('fim') else '')}" for j in jobs) or 'nenhum'
        ords_txt = ', '.join(f"nº {o.get('n')}" for o in ords) or 'nenhuma'
        txt = [f'Retomada da frente `{v["frente"]}` ({a.obra}) depois de uma interrupção. Não refaça o que está pronto.', '',
               f'- Pasta: `{os.path.relpath(v["pasta"], SQUAD)}`',
               f'- Brief: `{os.path.relpath(brief, SQUAD)}` (leia de novo antes de continuar)' if brief else '- Brief: não achado; peça ao coordenador',
               f'- PROGRESSO: `{os.path.relpath(v["progresso"], SQUAD)}`, parado há {v["idade_h"]:.1f} h. Últimos registros:', '']
        txt += ['  > ' + l[:200] for l in v['ultimas'][-8:]] + ['']
        txt += [f'- Jobs seus (pelo arquivo, sem esperar aviso: `python scripts/job.py estado --obra {a.obra}`): {jobs_txt}',
                f'- Ordens do coordenador sem o seu recibo: {ords_txt}. Responda o recibo de cada uma '
                f'(`python scripts/ordem.py recibo --obra {a.obra} --n N --frente {v["frente"]} --nota "..."`) antes de seguir.', '',
                'Continue do último passo do PROGRESSO. Se um job seu terminou e não foi recebido, leia o log dele agora e marque '
                '`job.py recebido`. Ao terminar, registre "pronto" no PROGRESSO e responda ao coordenador no formato do brief.']
        arq = os.path.join(saida, f'{v["frente"]}.md')
        open(arq, 'w', encoding='utf-8').write('\n'.join(txt) + '\n')
        resumo.append(f'| {rel} | {v["idade_h"]:.1f} h | {v["ultimas"][-1][:70].replace("|", "/") if v["ultimas"] else "—"} | '
                      f'{jobs_txt[:60]} | {ords_txt} | `{os.path.relpath(arq, raiz)}` |')
        if a.imprimir:
            print('\n'.join(txt), '\n' + '-' * 80)
    try:
        r = subprocess.run([sys.executable, os.path.join(SQUAD, 'scripts', 'job.py'), 'estado', '--obra', a.obra],
                           capture_output=True, text=True, timeout=60)
        resumo += ['', '## Jobs da obra (`job.py estado`)', '', '```', (r.stdout or r.stderr).strip()[:3000], '```']
    except (OSError, subprocess.SubprocessError):
        pass
    open(os.path.join(saida, 'RESUMO.md'), 'w', encoding='utf-8').write('\n'.join(resumo) + '\n')
    print('\n'.join(resumo[:6 + len(vivas)]))
    print(f'\nre-briefs em {os.path.relpath(saida, SQUAD)}/')


if __name__ == '__main__':
    main()
