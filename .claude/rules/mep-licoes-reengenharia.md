---
paths:
  - "tasks/reengenhar.md"
  - "tasks/validar-reengenharias.md"
  - "tasks/generate-report.md"
  - "agents/value-engineer.md"
  - "data/projects/*/**/reeng*/**"
---
# Squad de instalações · lições da fase «reengenharia» (gerado por scripts/licoes.py regras — não editar à mão)

Carrega quando se mexe nos arquivos desta fase. São as 30 regras mais relevantes da fase (a própria letra fala da fase; depois, as mais recentes), de 160; o texto inteiro de cada uma: `python scripts/licoes.py regra ID`. Outras: `licoes.py buscar "termos"`. Decisão do operador: `licoes.py decisoes "termos"`. Prevalência quando duas colidem: decisão do operador > regra de obra > regra geral.

- R64.1 — REENGENHARIA QUE MUDA ROTA, POSIÇÃO OU MONTAGEM: CORTE 3D, ESTUDO E ARQUITETURA, DESTE NÍVEL PARA CIMA · Residencial Obra D, nota TNK-202612-105 R00, 04/12/2026
- R58.8 — RELATÓRIO DE REENGENHARIAS: CLAREZA ANTES DE TUDO · Obra U Construtora C, 26/11/2026
- R57.6 — REENGENHARIA ACHA ERRO DO LEVANTAMENTO: LOTE ÚNICO NO FIM DAS FRENTES · Obra P2, Construtora I/Construtora Z2, 17/11/2026
- R56.13 — QUEM DECIDE A REENGENHARIA É O PROJETISTA, NÃO A INCORPORADORA · Obra U Construtora C, 16–18/11/2026
- R56.14 — O QUE O PROJETO JÁ ADMITE É PREMISSA DO LEVANTAMENTO, NÃO REENGENHARIA · Obra U Construtora C, 16–18/11/2026
- R56.15 — RE DE ECONOMIA FORA DA R00 SÓ SE APRESENTA COM O GANHO ESTIMADO · Obra U Construtora C, 16–18/11/2026
- R46.1 — "SUGESTÃO ADICIONAL" É UMA SEÇÃO PRÓPRIA, FORA DAS REENGENHARIAS CONSOLIDADAS · 10/11/2026
- R46.7 — DÚVIDA TÉCNICA NÃO É REENGENHARIA · 10/11/2026
- R46.8 — TODO CARD QUE MEXE EM OUTRA DISCIPLINA SOMA A ECONOMIA DELA · 10/11/2026
- R46.18 — FLUXO QUE FUNCIONOU (reengenharia sobre o levantamento pronto) · 10/11/2026
- R22.15 — ANÁLISE CRÍTICA NÃO É REENGENHARIA
- R22.18 — COMPONENTE `re-card` NO MOTOR OFICIAL
- R5.3 — Mapear sinergias e dependências entre reengenharias
- R5.4 — Toda reengenharia deve ter
- R64.2 — ROTA NOVA NASCE DE ESTUDO SOBRE A ARQUITETURA DOS PAVIMENTOS ATRAVESSADOS, NÃO DA PLANTA DA DISCIPLINA · Residencial Obra D, nota TNK-202612-105 R00, 04/12/2026
- R57.3 — VALIDAÇÃO É INTERNA; O CLIENTE RECEBE TUDO PELA PRIMEIRA VEZ (reforça R49.1, R49.2, R49.11c) · Obra P2, Construtora I/Construtora Z2, 17/11/2026
- R57.5 — POLEGADA DO ELETRODUTO PELA TABELA DO PRÓPRIO PROJETO · Obra P2, Construtora I/Construtora Z2, 17/11/2026
- R57.8 — LER O SINAL DA COLUNA DE DELTA PELA LEGENDA · Obra P2, Construtora I/Construtora Z2, 17/11/2026
- R56.16 — RE DE ARRANJO FÍSICO SÓ VAI AO CLIENTE COM CROQUI · Obra U Construtora C, 16–18/11/2026
- R56.17 — ARSENAL: PRUMADA ÚNICA COZINHA + SERVIÇO É DESCARTADA · Obra U Construtora C, 16–18/11/2026
- R49.5 — PERGUNTA BURRA NÃO VAI AO CLIENTE · Obra D, TNK-202611-087 R00 → R01, 11/11/2026
- R49.8 — CARTÃO QUE NÃO CABE NA PÁGINA · Obra D, TNK-202611-087 R00 → R01, 11/11/2026
- R46.2 — NÃO PROPOR SEM EVIDÊNCIA DE PRODUTO · 10/11/2026
- R46.3 — QUEM PROPÕE A SOLUÇÃO SOMOS NÓS · 10/11/2026
- R38.6 — SOBREPOSIÇÃO MEDIDA ANTES DE AFIRMAR ROTA OU CHOQUE
- R38.7 — FIGURAS E ARQUIVOS SEM CÓDIGO DE ITEM
- R38.18 — NÃO PROPOR SUPRESSÃO DE SISTEMA QUE DEPENDE DE INFRAESTRUTURA PÚBLICA SEM A VIABILIDADE
- R22.7 — ARTEFATO DE VALIDAÇÃO EM TRÊS CAMADAS (claude.ai, capacidade `db`)
- R22.16 — DOIS VOLUMES
- R10.3 — SEM CÁLCULO DENTRO DA RE, SEM VALOR
