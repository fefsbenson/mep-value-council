"""Ordens numeradas com recibo entre o coordenador e as frentes (Onda 2.3 do PLANO-SQUAD-10X, 30/11/2026).

Por que existe: no Obra U as mensagens entre agentes chegaram atrasadas e fora de ordem, e as fronteiras oscilaram. A rede de gás
pci-sub × gas-int mudou três vezes; o integrador rodou o final5 com a instrução velha e precisou do final6; a consolidação das
reengenharias montou a página sem a conferência, que já existia. A saída improvisada foi "REENVIO, siga só esta" mais a
confirmação em 1 linha (R56.1–R56.11). Aqui isso vira arquivo:

  - toda instrução que muda fronteira, quantidade, preço ou entrega vira uma ORDEM numerada em data/projects/<obra>/ordens/,
    com destinatário, assunto e, se for o caso, a ordem que ela SUPERA, que é marcada como superada;
  - a frente só aplica a ordem VIGENTE do assunto e grava o RECIBO (o que fez, com o arquivo:linha ou o número que prova);
  - o integrador (ou o portão de entrega) roda `conferir` antes de integrar: ordem sem recibo há mais de N min, ou duas ordens
    vigentes no mesmo assunto para a mesma frente, é ERRO.

Comandos:
  nova     --obra O --para FRENTE --assunto A [--supera N] (--texto "..." | --arquivo X.md)   grava ordens/NNN.json + NNN.md
  recibo   --obra O --n N --frente FRENTE --nota "o que fez e a prova"                         a frente confirma
  vigente  --obra O --para FRENTE --assunto A                                                   imprime a ordem que vale
  pendentes --obra O [--min 15]                                                                 ordens sem recibo
  conferir --obra O [--min 30]                                                                  código 1 se houver ERRO

A mensagem ao agente leva só o número e o caminho: "Ordem nº 12 em data/projects/obra-u/ordens/012.md; aplique e grave o
recibo". O texto da ordem é o do arquivo, não o da mensagem: se a mensagem atrasar, o arquivo já está certo."""
import argparse
import datetime as dt
import glob
import json
import os
import sys

SQUAD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def pasta(obra):
    p = os.path.join(SQUAD, 'data', 'projects', obra, 'ordens')
    if not os.path.isdir(os.path.dirname(p)):
        sys.exit(f'obra {obra} não existe em data/projects/')
    os.makedirs(p, exist_ok=True)
    return p


def agora():
    return dt.datetime.now().astimezone().isoformat(timespec='seconds')


def carregar(obra):
    out = []
    for f in sorted(glob.glob(os.path.join(pasta(obra), '*.json'))):
        try:
            out.append(json.load(open(f, encoding='utf-8')))
        except (OSError, ValueError):
            pass
    return out


def gravar(obra, o):
    p = pasta(obra)
    arq = os.path.join(p, f"{o['n']:03d}.json")
    tmp = arq + '.tmp'
    json.dump(o, open(tmp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    os.replace(tmp, arq)
    md = [f"# Ordem nº {o['n']} · {o['assunto']}", '',
          f"- Para: `{o['para']}` · emitida em {o['emitida']}" + (f" · SUPERA a nº {o['supera']}" if o.get('supera') else ''),
          f"- Situação: {o['status']}" + (f" (superada pela nº {o['superada_por']})" if o.get('superada_por') else ''), '',
          o['texto'], '']
    if o.get('recibo'):
        md += ['## Recibo', '', f"{o['recibo']['em']} · {o['recibo']['frente']}: {o['recibo']['nota']}", '']
    open(os.path.join(p, f"{o['n']:03d}.md"), 'w', encoding='utf-8').write('\n'.join(md))


def minutos_desde(iso):
    try:
        t = dt.datetime.fromisoformat(iso)
    except (TypeError, ValueError):
        return 0
    return (dt.datetime.now().astimezone() - t).total_seconds() / 60


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest='cmd', required=True)
    n = sp.add_parser('nova'); n.add_argument('--obra', required=True); n.add_argument('--para', required=True)
    n.add_argument('--assunto', required=True); n.add_argument('--supera', type=int)
    g = n.add_mutually_exclusive_group(required=True); g.add_argument('--texto'); g.add_argument('--arquivo')
    r = sp.add_parser('recibo'); r.add_argument('--obra', required=True); r.add_argument('--n', type=int, required=True)
    r.add_argument('--frente', required=True); r.add_argument('--nota', required=True)
    v = sp.add_parser('vigente'); v.add_argument('--obra', required=True); v.add_argument('--para', required=True)
    v.add_argument('--assunto', required=True)
    pe = sp.add_parser('pendentes'); pe.add_argument('--obra', required=True); pe.add_argument('--min', type=float, default=15)
    c = sp.add_parser('conferir'); c.add_argument('--obra', required=True); c.add_argument('--min', type=float, default=30)
    a = ap.parse_args()
    ordens = carregar(a.obra)
    por_n = {o['n']: o for o in ordens}

    if a.cmd == 'nova':
        texto = a.texto if a.texto else open(a.arquivo, encoding='utf-8').read()
        num = max(por_n, default=0) + 1
        o = {'n': num, 'para': a.para, 'assunto': a.assunto, 'supera': a.supera, 'emitida': agora(), 'status': 'vigente',
             'texto': texto.strip(), 'recibo': None}
        if a.supera:
            velha = por_n.get(a.supera)
            if not velha:
                sys.exit(f'a ordem nº {a.supera} não existe')
            velha['status'] = 'superada'; velha['superada_por'] = num
            gravar(a.obra, velha)
        gravar(a.obra, o)
        print(f"ordem nº {num} → {a.para} · {a.assunto}" + (f" (supera a nº {a.supera})" if a.supera else ''))
        print(f"mensagem: Ordem nº {num} em data/projects/{a.obra}/ordens/{num:03d}.md; aplique e grave o recibo "
              f"(python scripts/ordem.py recibo --obra {a.obra} --n {num} --frente {a.para} --nota \"...\").")
    elif a.cmd == 'recibo':
        o = por_n.get(a.n)
        if not o:
            sys.exit(f'a ordem nº {a.n} não existe')
        if o['status'] == 'superada':
            sys.exit(f"ERRO: a ordem nº {a.n} foi SUPERADA pela nº {o.get('superada_por')}; aplique a vigente e dê recibo nela")
        if o['para'].lower() != a.frente.lower():
            sys.exit(f"ERRO: a ordem nº {a.n} é para {o['para']}, não para {a.frente}")
        o['recibo'] = {'em': agora(), 'frente': a.frente, 'nota': a.nota}
        gravar(a.obra, o)
        print(f'recibo da ordem nº {a.n} gravado')
    elif a.cmd == 'vigente':
        vs = [o for o in ordens if o['para'].lower() == a.para.lower() and o['assunto'].lower() == a.assunto.lower()
              and o['status'] == 'vigente']
        if not vs:
            sys.exit('nenhuma ordem vigente nesse assunto')
        o = vs[-1]
        print(f"nº {o['n']} ({o['emitida']}) · recibo: {'sim' if o.get('recibo') else 'NÃO'}\n\n{o['texto']}")
    else:
        erros, avisos = [], []
        for o in ordens:
            if o['status'] == 'vigente' and not o.get('recibo'):
                m = minutos_desde(o['emitida'])
                (erros if a.cmd == 'conferir' and m > a.min else avisos).append(
                    f"nº {o['n']} → {o['para']} · {o['assunto']}: sem recibo há {m:.0f} min")
        if a.cmd == 'conferir':
            chave = {}
            for o in ordens:
                if o['status'] == 'vigente':
                    chave.setdefault((o['para'].lower(), o['assunto'].lower()), []).append(o['n'])
            for (para, ass), ns in chave.items():
                if len(ns) > 1:
                    erros.append(f'{para} · {ass}: {len(ns)} ordens vigentes no mesmo assunto ({ns}); a nova tem de SUPERAR a velha')
        for x in avisos:
            print('aviso', x)
        for x in erros:
            print('ERRO', x)
        print(f'{len(ordens)} ordens · {sum(1 for o in ordens if o["status"] == "vigente")} vigentes · {len(erros)} ERRO · {len(avisos)} aviso')
        sys.exit(1 if erros else 0)


if __name__ == '__main__':
    main()
