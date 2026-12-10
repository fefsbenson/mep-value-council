# -*- coding: utf-8 -*-
"""Cartões da análise crítica como dados, e a prova visual (fase D da arquitetura-alvo, data/ARQUITETURA-ALVO.md, 30/11/2026).

Antes, cada obra tinha o seu cartoes.py (31 cópias, 31 versões), o seu fotos.py (22) e o seu recorte.py (17): uma lição
corrigida numa cópia, como o recorte de no mínimo 1.600 px, não chegava às outras. Agora a obra guarda só dados:
  cartões   JSON no esquema data/modelo/cartao.schema.json (exemplo: data/modelo/exemplos/obra-p2-r01-cartoes.json)
  obra      YAML com capa, seções, prosa, NL, PR e pacotes (exemplo: data/modelo/exemplos/obra-p2-r01-analise.yaml)

Módulos:
  recorte   recorte limpo de prancha PDF, com a régua de 1.600 px dentro (consolida as 17 versões das obras)
  fotos     fotos dos cartões em lote, a partir de uma lista de recortes; foto composta empilhada ou lado a lado (consolida 22)
  esquema   valida o JSON dos cartões contra o esquema e confere o que o esquema não alcança; monta a entrada do crivo
  checklist checklist de pendências em xlsx (uma linha por AC e por NL), do mesmo build do PDF
  gerar     CLI única: valida → crivo (scripts/analise-critica-crivo.py) → contrato HTML → motor da skill mvc-relatorio-tecnico
            (pelo scripts/quadro-fabricante-pdf.py) → enxugar → validar o PDF → checklist

Uso:  python scripts/motor/cartoes/gerar.py --cartoes X.json --config obra.yaml --saida DIR
"""
