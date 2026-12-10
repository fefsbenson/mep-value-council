"""ESTADO.md da obra em 10 linhas: a porta de entrada no lugar do CHECKPOINT (Onda 2.4 do PLANO-SQUAD-10X, 30/11/2026).

Por que existe: no Obra U o estado morava em CHECKPOINT.md (1.326 linhas, com "RETOMAR AQUI" que nem o coordenador relia
inteiro), DECISOES-DUVIDAS.yaml, BRIEFs, PROGRESSO.md por frente, state.json e a lista de tarefas do harness. Nenhum dizia o
estado em 10 linhas. Este script junta o que dá para juntar sem interpretar e grava data/projects/<obra>/ESTADO.md:

  1 obra e status (state.json)                     6 decisões do operador pendentes (DECISOES*.yaml, se houver)
  2 próxima ação (state.json)                      7 último registro do PROGRESSO.md da obra
  3 frentes vivas (PROGRESSO.md sem «pronto»)      8 arquivos de entrega mais recentes (SAIDA-*, reports/*)
  4 jobs (scripts/job.py estado)                   9 pendências do state.json
  5 alarmes (job sem dono, frente parada > 2 h)   10 como retomar

Uso: python scripts/estado.py OBRA [--imprimir]      (OBRA = pasta em data/projects/)"""
import datetime as dt
import glob
import json
import os
import re
import subprocess
import sys

SQUAD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def ultima_linha(arq):
    if not os.path.exists(arq):
        return ''
    ls = [l.strip() for l in open(arq, encoding='utf-8', errors='replace') if l.strip() and not l.startswith('#')]
    return ls[-1][:220] if ls else ''


def idade_h(arq):
    return (dt.datetime.now().timestamp() - os.path.getmtime(arq)) / 3600


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    obra = sys.argv[1]; P = os.path.join(SQUAD, 'data', 'projects', obra)
    if not os.path.isdir(P):
        sys.exit(f'obra {obra} não existe em data/projects/')
    st = {}
    if os.path.exists(os.path.join(P, 'state.json')):
        st = json.load(open(os.path.join(P, 'state.json'), encoding='utf-8'))
    nome = st.get('name') or obra
    status = st.get('status', '?')
    prox = st.get('proxima_acao') or st.get('next_action') or '(state.json sem próxima ação)'
    if isinstance(prox, (list, dict)): prox = json.dumps(prox, ensure_ascii=False)[:200]
    # frentes: PROGRESSO.md em subpastas; viva = sem «pronto/concluíd/entregue» na última linha
    vivas, paradas = [], []
    for f in glob.glob(os.path.join(P, '**', 'PROGRESSO.md'), recursive=True):
        if os.path.dirname(f) == P: continue
        u = ultima_linha(f)
        if re.search(r'(?i)\b(pronto|conclu[íi]d|entregue|fechad|encerrad)', u): continue
        rel = os.path.relpath(os.path.dirname(f), P)
        (paradas if idade_h(f) > 2 else vivas).append(rel)
    # jobs
    jobs_txt, alarme_job = '', False
    if os.path.isdir(os.path.join(P, 'jobs')):
        r = subprocess.run([sys.executable, os.path.join(SQUAD, 'scripts', 'job.py'), 'estado', '--obra', obra], capture_output=True, text=True)
        jobs_txt = '; '.join(l[2:] for l in r.stdout.splitlines()[:4]); alarme_job = r.returncode != 0
    # decisões pendentes
    pend_dec = 0
    for f in glob.glob(os.path.join(P, '**', 'DECISOES*.yaml'), recursive=True):
        pend_dec += len(re.findall(r'(?im)^\s*(status|situacao):\s*(pendente|aberta|aguardando)', open(f, encoding='utf-8', errors='replace').read()))
    # entregas recentes
    ents = sorted(glob.glob(os.path.join(P, '**', 'SAIDA-*', '*.xlsx'), recursive=True) + glob.glob(os.path.join(P, 'reports', '**', '*.pdf'), recursive=True),
                  key=os.path.getmtime, reverse=True)[:2]
    ent_txt = '; '.join(f"{os.path.relpath(e, P)} ({dt.datetime.fromtimestamp(os.path.getmtime(e)):%d/%m %H:%M})" for e in ents) or '—'
    pend = st.get('pendencias') or []
    pend_txt = '; '.join(str(x)[:80] for x in (pend if isinstance(pend, list) else [pend])[:3]) or '—'
    fechada = bool(re.search(r'(?i)closed|encerrad|fechad|entregue|conclu', str(status))) or bool(st.get('encerrada_em'))
    if fechada:
        paradas = []   # obra encerrada: PROGRESSO antigo não é frente parada
    alarmes = (['job terminado sem dono ou caído'] if alarme_job else []) + [f'frente parada > 2 h: {x}' for x in paradas[:3]]
    linhas = [
        f"# ESTADO · {nome} ({obra}) · gerado {dt.datetime.now():%d/%m/%Y %H:%M} por scripts/estado.py",
        f"1. **Status:** {status}",
        f"2. **Próxima ação:** {str(prox)[:220]}",
        f"3. **Frentes vivas:** {', '.join(vivas) or 'nenhuma'}",
        f"4. **Jobs:** {jobs_txt or 'nenhum registrado (scripts/job.py)'}",
        f"5. **Alarmes:** {'; '.join(alarmes) or 'nenhum'}",
        f"6. **Decisões do operador pendentes:** {pend_dec}",
        f"7. **Último registro:** {ultima_linha(os.path.join(P, 'PROGRESSO.md')) or '—'}",
        f"8. **Entregas mais recentes:** {ent_txt}",
        f"9. **Pendências (state.json):** {pend_txt}",
        f"10. **Retomar:** ler este arquivo; `python scripts/job.py estado --obra {obra}`; o PROGRESSO.md de cada frente viva; "
        f"lições da fase: `python scripts/licoes.py pacote --fase <fase>`.",
    ]
    txt = '\n'.join(linhas) + '\n'
    open(os.path.join(P, 'ESTADO.md'), 'w', encoding='utf-8').write(txt)
    print(txt if '--imprimir' in sys.argv else f"{os.path.join(P, 'ESTADO.md')} ({len(alarmes)} alarme(s))")
    sys.exit(1 if alarmes else 0)


if __name__ == '__main__':
    main()
