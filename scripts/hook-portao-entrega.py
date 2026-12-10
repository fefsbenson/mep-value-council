#!/usr/bin/env python3
"""Hook PreToolUse (Bash) do portão de entrega da squad de instalações (Onda 3.1 do PLANO-SQUAD-10X, 30/11/2026).

NÃO está registrado no .claude/settings.json: instalar só com o sim do operador (hook que bloqueia ação é decisão dele).

O que faz: quando um comando copia ou move para uma pasta de entrega ao cliente (trechos em data/portao-destinos.txt) uma
planilha "Levantamento - *.xlsx", "EAP - *.xlsx" ou um documento "TNK-*.pdf"/"*.xlsx", confere se o sha256 do arquivo de
origem está num selo APROVADO de data/projects/*/portao/*.json (gerado por scripts/portao.py). Sem selo, bloqueia (exit 2)
e diz o comando do portão. Arquivo mexido depois do portão muda o sha256 e perde o selo.

Não bloqueia: comandos que não tocam uma pasta de entrega; arquivos que não são entregáveis; cópia de dentro para fora da obra.
Escape consciente: MEP_PORTAO_LIBERAR=1 no ambiente do comando (fica registrado em data/portao-liberacoes.log)."""
import glob
import hashlib
import json
import os
import re
import shlex
import sys
import datetime as dt

SQUAD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DESTINOS = os.path.join(SQUAD, 'data', 'portao-destinos.txt')
ENTREGAVEL = re.compile(r'(?i)^(Levantamento - .+\.xlsx|EAP - .+\.xlsx|TNK-.+\.(pdf|xlsx))$')


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()


def selados():
    ok = set()
    for f in glob.glob(os.path.join(SQUAD, 'data', 'projects', '*', 'portao', '*.json')):
        try:
            s = json.load(open(f, encoding='utf-8'))
            if s.get('aprovado'): ok |= set(s.get('arquivos', {}).values())
        except Exception:
            continue
    return ok


def main():
    try:
        ev = json.load(sys.stdin)
    except Exception:
        return 0
    if ev.get('tool_name') != 'Bash':
        return 0
    cmd = (ev.get('tool_input') or {}).get('command', '')
    if not os.path.exists(DESTINOS):
        return 0
    destinos = [l.strip() for l in open(DESTINOS, encoding='utf-8') if l.strip() and not l.startswith('#')]
    if not any(d in cmd for d in destinos) or not re.search(r'\b(cp|rsync|mv|install|Copy-Item|robocopy)\b', cmd):
        return 0
    if 'MEP_PORTAO_LIBERAR=1' in cmd:
        open(os.path.join(SQUAD, 'data', 'portao-liberacoes.log'), 'a', encoding='utf-8').write(f"{dt.datetime.now().isoformat()}\t{cmd[:300]}\n")
        return 0
    try:
        toks = shlex.split(cmd)
    except ValueError:
        toks = cmd.split()
    fontes = []
    for t in toks:
        for p in (glob.glob(t) or [t]):
            if os.path.isfile(p) and ENTREGAVEL.match(os.path.basename(p)) and not any(d in p for d in destinos):
                fontes.append(p)
    if not fontes:
        return 0
    ok = selados()
    sem = [p for p in fontes if sha(p) not in ok]
    if not sem:
        return 0
    print("Portão de entrega: estes arquivos não têm selo aprovado (ou mudaram depois do portão):\n  - "
          + "\n  - ".join(os.path.basename(p) for p in sem)
          + "\nRode `python scripts/portao.py --obra ... --revisao ... --planilhas ...` e copie de novo."
          + "\n(Escape consciente, registrado: MEP_PORTAO_LIBERAR=1 no comando.)", file=sys.stderr)
    return 2


if __name__ == '__main__':
    sys.exit(main())
