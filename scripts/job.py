"""Supervisor de jobs longos da obra (Onda 2.1 do PLANO-SQUAD-10X, 30/11/2026).

Por que existe: no Obra U R00 o Excel da precificada terminou às 22:37 e o integrador ficou parado até as 05:41 (7 h),
esperando uma notificação que não veio; a EAP estourou o timeout em 19/11 e ficou parada um dia sem ninguém ver; e a vigia
por `pgrep -f gerar.sh` casava o texto do próprio comando e nunca terminava. Um job registrado aqui deixa rastro em arquivo:
quem é o dono, quando começou, quando acabou, com que código, e se o dono já pegou o resultado.

Comandos (a obra é a pasta em data/projects/<obra>):
  rodar   --obra O --nome N --dono D [--timeout S] -- CMD ...   roda o comando, grava jobs/N.json e o log, devolve o código
  esperar --obra O --nome N [--ate S]                            espera o job terminar (sem pgrep: lê o arquivo do job)
  recebido --obra O --nome N                                     o dono marca que pegou o resultado
  estado  --obra O [--ocioso-min 10]                             lista os jobs; ERRO se algum terminou e ninguém pegou

Uso típico, numa frente:
  python scripts/job.py rodar --obra obra-u --nome excel-r02 --dono integrador --timeout 3600 -- powershell.exe ... &
  python scripts/job.py esperar --obra obra-u --nome excel-r02 --ate 3600 && python scripts/job.py recebido ...
O coordenador roda `estado` (ou `scripts/estado.py`) a cada retomada: job terminado e não recebido há mais de 10 min é alarme."""
import argparse
import datetime as dt
import json
import os
import subprocess
import sys
import time

SQUAD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def pasta(obra):
    p = os.path.join(SQUAD, 'data', 'projects', obra, 'jobs')
    os.makedirs(p, exist_ok=True)
    return p


def agora():
    return dt.datetime.now().astimezone().isoformat(timespec='seconds')


def gravar(arq, d):
    tmp = arq + '.tmp'
    json.dump(d, open(tmp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    os.replace(tmp, arq)   # escrita atômica: quem lê nunca vê o arquivo pela metade


def ler(obra, nome):
    arq = os.path.join(pasta(obra), f'{nome}.json')
    if not os.path.exists(arq):
        sys.exit(f'job {nome} não existe em {pasta(obra)}')
    return arq, json.load(open(arq, encoding='utf-8'))


def idade_min(iso):
    return (dt.datetime.now().astimezone() - dt.datetime.fromisoformat(iso)).total_seconds() / 60


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    r = sub.add_parser('rodar'); r.add_argument('--obra', required=True); r.add_argument('--nome', required=True)
    r.add_argument('--dono', required=True); r.add_argument('--timeout', type=int, default=0); r.add_argument('comando', nargs=argparse.REMAINDER)
    e = sub.add_parser('esperar'); e.add_argument('--obra', required=True); e.add_argument('--nome', required=True); e.add_argument('--ate', type=int, default=600)
    c = sub.add_parser('recebido'); c.add_argument('--obra', required=True); c.add_argument('--nome', required=True)
    s = sub.add_parser('estado'); s.add_argument('--obra', required=True); s.add_argument('--ocioso-min', type=int, default=10)
    a = ap.parse_args()

    if a.cmd == 'rodar':
        cmd = a.comando[1:] if a.comando[:1] == ['--'] else a.comando
        if not cmd:
            sys.exit('faltou o comando depois de --')
        arq = os.path.join(pasta(a.obra), f'{a.nome}.json'); log = os.path.join(pasta(a.obra), f'{a.nome}.log')
        d = {'nome': a.nome, 'dono': a.dono, 'comando': ' '.join(cmd), 'inicio': agora(), 'fim': None, 'codigo': None,
             'log': log, 'recebido': None, 'pid': None}
        with open(log, 'w', encoding='utf-8') as fl:
            p = subprocess.Popen(cmd, stdout=fl, stderr=subprocess.STDOUT)
            d['pid'] = p.pid; gravar(arq, d)
            try:
                cod = p.wait(timeout=a.timeout or None)
            except subprocess.TimeoutExpired:
                p.kill(); cod = 124; fl.write(f'\n[job.py] timeout de {a.timeout} s: processo encerrado\n')
        d.update(fim=agora(), codigo=cod); gravar(arq, d)
        print(f'job {a.nome}: código {cod} · log {log}')
        sys.exit(cod)
    if a.cmd == 'esperar':
        t0 = time.time()
        while True:
            _, d = ler(a.obra, a.nome)
            if d.get('fim'):
                print(f"job {a.nome}: terminou {d['fim']} com código {d['codigo']} · log {d['log']}")
                sys.exit(0 if d['codigo'] == 0 else 1)
            if time.time() - t0 > a.ate:
                print(f"job {a.nome}: ainda rodando depois de {a.ate} s (início {d['inicio']}, pid {d['pid']})")
                sys.exit(2)
            time.sleep(10)
    if a.cmd == 'recebido':
        arq, d = ler(a.obra, a.nome)
        d['recebido'] = agora(); gravar(arq, d); print(f'job {a.nome}: recebido')
    if a.cmd == 'estado':
        alarme = 0
        for f in sorted(os.listdir(pasta(a.obra))):
            if not f.endswith('.json'):
                continue
            d = json.load(open(os.path.join(pasta(a.obra), f), encoding='utf-8'))
            if not d.get('fim'):
                vivo = d.get('pid') and os.path.exists(f"/proc/{d['pid']}")
                st = f"rodando há {idade_min(d['inicio']):.0f} min" if vivo else 'SEM PROCESSO e sem fim gravado (caiu?)'
                alarme |= not vivo
            elif not d.get('recebido'):
                m = idade_min(d['fim'])
                st = f"terminou há {m:.0f} min (código {d['codigo']}) e o dono ({d['dono']}) não pegou"
                if m > a.ocioso_min: st = 'ALARME: ' + st; alarme = 1
            else:
                st = f"terminou {d['fim'][:16]} (código {d['codigo']}), recebido"
            print(f"- {d['nome']} [{d['dono']}]: {st}")
        sys.exit(1 if alarme else 0)


if __name__ == '__main__':
    main()
