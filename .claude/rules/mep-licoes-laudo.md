---
paths:
  - "tasks/gerar-laudo-eletromobilidade.md"
---
# Squad de instalações · lições da fase «laudo» (gerado por scripts/licoes.py regras — não editar à mão)

Carrega quando se mexe nos arquivos desta fase. São as 30 regras mais relevantes da fase (a própria letra fala da fase; depois, as mais recentes), de 53; o texto inteiro de cada uma: `python scripts/licoes.py regra ID`. Outras: `licoes.py buscar "termos"`. Decisão do operador: `licoes.py decisoes "termos"`. Prevalência quando duas colidem: decisão do operador > regra de obra > regra geral.

- R13.1 — LAUDO/RELATÓRIO TÉCNICO EM PDF = SKILL `mvc-relatorio-tecnico`
- R12.4 — TOM DE LAUDO: "CONSIDERAÇÃO TÉCNICA", NÃO "INCERTEZA"
- R12.11 — ENTREGÁVEIS: LAUDO (síndico) + ANEXO TÉCNICO (memória empírica) + BRUTOS
- R14.3 — CRITÉRIO ANCORADO QUANDO NORMA E PROJETO NÃO FIXAM VALOR
- R14.4 — UNIDADE mΩ vs Ω É PONTE DE ERRO
- R14.5 — REGISTRO FOTOGRÁFICO POR ITEM, NÃO EM BLOCO
- R14.8 — SKILL mvc-relatorio-tecnico ESTENDIDA (não reinventada)
- R13.9 — FATOR DE SIMULTANEIDADE = 1,0 É O DEFAULT NORMATIVO (ABNT NBR 17019), NÃO UMA ESCOLHA OPCIONAL
- R13.11 — NEUTRALIZAR ATRIBUIÇÃO DE RESPONSABILIDADE QUANDO O CLIENTE ASSIM DECIDE, SEM PERDER O LASTRO JURÍDICO
- R12.7 — FATOR DE SIMULTANEIDADE É CONCEITO DE PROJETO, NÃO EXCLUSIVO DE DLM
- R12.12 — VALIDAR XLSX GERADO POR RECÁLCULO INDEPENDENTE
- R12.13 — EM BT, SEM PLACA DE TRAFO, A ÂNCORA É A ENTRADA COLETIVA — NUNCA UM kVA ESTIMADO
- R12.14 — FC DAS UNIDADES CAI COM O NÚMERO DE UNIDADES
- R9.2 — Sanidade dimensional dupla da pressão de ensaio
- R9.3 — Data do ensaio = carimbo das fotos do ensaio
- R9.5 — Fotos: pré-reduzir a ≤900px / JPG q80 antes de embutir no PDF
- R14.1 — RENDERERS DE FOTO AGORA NA SKILL OFICIAL (portados 2026-07-05)
- R14.2 — FOTO DE DISPLAY VEM COM EXIF GIRADO
- R14.6 — A FOTO DE PROJETO (RECORTE COM P1/P2) É ÂNCORA VISUAL — SEMPRE INCLUIR
- R14.7 — NOMES DE ARQUIVO DE FONTE VARIAM; MAPEAR EXPLÍCITO
- R13.2 — RECONHECER FERRAMENTA JÁ ENTREGUE PELO OPERADOR
- R13.3 — FLUXO A.2 (rebrand de HTML estilizado)
- R13.4 — DEPENDÊNCIAS DA SKILL EM VENV
- R13.5 — TÍTULO ÓRFÃO É ERRO REINCIDENTE (operador reiterou várias vezes)
- R13.6 — AUDITAR ÓRFÃOS AUTOMATICAMENTE ANTES DE ENTREGAR
- R13.7 — FLUXOGRAMA = VETORIAL, NUNCA ASCII
- R13.8 — TEXTO DE CÉLULA ANCORADO PELO TOPO (bug de sobreposição em tabela)
- R13.10 — STATUS "PENDENTE" DEVE RENDERIZAR EM AMARELO (WARN), NÃO NEUTRO
- R12.1 — VARIANTES DE ARQUIVO NÃO SÃO DUPLICATAS POR PADRÃO
- R12.2 — ENERGIA (kWh) ≠ DEMANDA (kW). A PONTE É O FATOR DE CARGA
