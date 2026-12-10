#!/usr/bin/env bash
# Regressão obrigatória do motor de levantamento (Obra T, aptos A/B/C).
# Rode depois de QUALQUER mudança em script compartilhado do motor (levantamento-*.py).
# Esperado por unidade: A 263.17 · B 260.87 · C 335.74 m. Divergências com os tracinhos (linha de base 14/10/2026):
# A 0 · B 1 (R062+R063, tracinho vazio) · C 1 (R068, tracinho vazio) — conhecidas, não mudam o total.
set -u
PY=${MVC_PYTHON:-python3}
SQ="$(cd "$(dirname "$0")/.." && pwd)"
M="$SQ/data/projects/obra-t/findings/cabos/motor"
OUT="$(mktemp -d)"
declare -A ESP=([A]=263.17 [B]=260.87 [C]=335.74)
declare -A DIV=([A]=0 [B]=1 [C]=1)
falhou=0
for x in A B C; do
  log="$(cd "$M" && "$PY" "$SQ/scripts/levantamento-calcular.py" "leitura_$x.yaml" "$OUT/calc_$x.json" 2>&1)"
  tot="$(grep -oP 'por unidade: .*\| total \K[0-9.]+' <<<"$log")"
  div="$(grep -oP 'conferência com tracinhos: .*?, \K[0-9]+(?= divergência)' <<<"$log")"
  if [[ "$tot" == "${ESP[$x]}" && "${div:-x}" == "${DIV[$x]}" ]]; then
    echo "OK     apto $x: $tot m/unid · $div divergência"
  else
    echo "FALHA  apto $x: ${tot:-?} m/unid (esperado ${ESP[$x]}) · ${div:-?} divergência (esperado ${DIV[$x]})"
    falhou=1
  fi
done
exit $falhou
