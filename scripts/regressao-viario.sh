#!/bin/bash
# Regressão do motor do viário: roda o Obra F às cegas e compara com o tracejado do operador.
# Uso: regressao-viario.sh [RAIZ_DOS_DADOS]  (ou MEP_VIARIO_DADOS; padrão: a pasta deste script)
# A raiz precisa ter modelo-vila-flora/ (PDF + tracejado_felipe.json), cfg_vila_flora.yaml e regua_vila_flora_esperado.json;
# grava em saida/ e log/. Na squad a raiz é data/projects/construtora-i-obra-p/viario/ (configs ali; PDFs por link, fora do git).
# Saída 0 = passou (cobertura e precisão dentro de 2 p.p. do esperado); 1 = regrediu.
COD="$(cd "$(dirname "$0")" && pwd)"
DADOS="${1:-${MEP_VIARIO_DADOS:-$COD}}"
PY=${PY:-${MVC_PYTHON:-python3}}   # precisa de pymupdf, opencv, shapely, networkx, pyyaml
mkdir -p "$DADOS/saida" "$DADOS/log"
$PY "$COD/levantar_viario.py" "$DADOS/cfg_vila_flora.yaml" --dados "$DADOS" > "$DADOS/log/vf_hid.txt" 2>&1 \
  || { echo "motor falhou: ver $DADOS/log/vf_hid.txt"; exit 1; }
$PY "$COD/regua_vila_flora.py" --dados "$DADOS"
