#!/bin/bash
# Roda as pranchas do viário em paralelo (3 de cada vez) e marca cada uma. Log por prancha em log/.
# Uso: rodar-viario.sh RAIZ_DOS_DADOS   (a raiz tem cfg_uma/lista.txt, cfg_uma/<prancha>.yaml, os PDFs e areas_operador/)
COD="$(cd "$(dirname "$0")" && pwd)"
DADOS="${1:-${MEP_VIARIO_DADOS:?informe a raiz dos dados}}"
PY=${PY:-${MVC_PYTHON:-python3}}
cd "$DADOS" && mkdir -p saida log render
xargs -P 3 -I{} bash -c "$PY '$COD/levantar_viario.py' cfg_uma/{}.yaml --dados . > log/{}.txt 2>&1 && $PY '$COD/marcar.py' saida/{} --dados . >> log/{}.txt 2>&1; echo fim {} \$?" < cfg_uma/lista.txt
