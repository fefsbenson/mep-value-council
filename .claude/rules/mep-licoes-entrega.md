---
paths:
  - "checklists/entrega-levantamento-checklist.md"
  - "scripts/pagina-validacao-conferir.py"
  - "scripts/sanidade-texto.py"
---
# Squad de instalações · lições da fase «entrega» (gerado por scripts/licoes.py regras — não editar à mão)

Carrega quando se mexe nos arquivos desta fase. São as 30 regras mais relevantes da fase (a própria letra fala da fase; depois, as mais recentes), de 397; o texto inteiro de cada uma: `python scripts/licoes.py regra ID`. Outras: `licoes.py buscar "termos"`. Decisão do operador: `licoes.py decisoes "termos"`. Prevalência quando duas colidem: decisão do operador > regra de obra > regra geral.

- R65.1 — BASE DE INSUMOS DO CLIENTE É BASE DO LEVANTAMENTO; A CORRELAÇÃO VAI EM COLUNA, SEM MUDAR A NOSSA DESCRIÇÃO · Residencial Obra D, EAP R03 → R04, Construtora C, 07/12/2026
- R65.3 — RESPOSTA ITEM A ITEM NA PLANILHA DO CLIENTE (DO-131) · Residencial Obra D, EAP R03 → R04, Construtora C, 07/12/2026
- R65.12 — «NÃO CONFIRMADO» PORQUE A BUSCA ACABOU NÃO SE ENTREGA: REFAZ ANTES, E O FATO DE CATÁLOGO ACHADO VAI PARA A TRAVA · Residencial Obra D, EAP R03 → R04, Construtora C, 07/12/2026
- R65.13 — PADRÃO DE ENTREGA DA EAP: O OBRA U R04 EDITADO PELO OPERADOR, JÁ ACABADO (Obra A R02, 09/12/2026, DO-140; substitui a R50.7) · Residencial Obra D, EAP R03 → R04, Construtora C, 07/12/2026
- R64.8 — NOTA DE ESCLARECIMENTO COMPLEMENTA O RELATÓRIO SEM MEXER NO VALOR, E DIZ O QUE MUDOU NO DESENHO · Residencial Obra D, nota TNK-202612-105 R00, 04/12/2026
- R63.1 — LOCAIS NOVOS PEDIDOS DEPOIS DA ENTREGA: REPARTIR CADA LOCAL ANTIGO PELA PRANCHA DE CADA LINHA, SEM RELEVANTAR · Obra U Construtora C, 02/12/2026
- R63.5 — "QUAL BASE DE INSUMOS VOCÊS USARAM?": RESPONDER COM A PROVA E PEDIR A BASE DO CLIENTE · Obra U Construtora C, 02/12/2026
- R60.1 — REVISÃO AO CLIENTE COMEÇA EM R00; A CONTAGEM INTERNA É NOSSA · Obra U Construtora C, 28–30/11/2026 · [mecanismo]
- R60.10 — FOLHA DO CLIENTE SEM JARGÃO INTERNO E SEM REVISÃO NO TÍTULO · Obra U Construtora C, 28–30/11/2026 · [mecanismo]
- R60.14 — A LISTA DE MATERIAL COMPLETA É A ÚLTIMA FOLHA DO PDF ÚNICO (PROV-08), POR ETAPA DE COMPRA. É PADRÃO DA ENTREGA · Obra U Construtora C, 28–30/11/2026 · [mecanismo]
- R60.18 — ENTREGA SALVA NA PASTA DA OBRA, NUMA SUBPASTA PRÓPRIA AO LADO DA `BASE/` · Obra U Construtora C, 28–30/11/2026
- R59.1 — TRAVA CONFERE CONSISTÊNCIA, NÃO VERDADE: TODA ENTREGA LEVA RECONTAGEM ÀS CEGAS DE AMOSTRA · Construtora I/Construtora Z2, 26–27/11/2026 · [mecanismo]
- R59.8 — QUANTIDADE ESTIMADA SE DIZ ESTIMADA NA LINHA QUE O CLIENTE LÊ · Construtora I/Construtora Z2, 26–27/11/2026 · [mecanismo]
- R57.3 — VALIDAÇÃO É INTERNA; O CLIENTE RECEBE TUDO PELA PRIMEIRA VEZ (reforça R49.1, R49.2, R49.11c) · Obra P2, Construtora I/Construtora Z2, 17/11/2026
- R57.9 — SKILL DO PDF: CABEÇALHO DE TABELA ÓRFÃO COM 1ª LINHA ALTA (corrigido na skill) · Obra P2, Construtora I/Construtora Z2, 17/11/2026
- R55.4 — SUBSTITUIR ARQUIVO NA PASTA DA OBRA · Construtora V Obra A, 14/11/2026
- R55.5 — E-MAIL NO OUTLOOK NOVO PELA ÁREA DE TRANSFERÊNCIA · Construtora V Obra A, 14/11/2026
- R55.7 — E-MAIL DE ENTREGA DA REVISÃO · Construtora V Obra A, 14/11/2026
- R54.1 — NOME DE ENTREGA: `Levantamento - {Disciplina} - {Obra} - Rxx.xlsx` · Construtora V Obra A R+1, 14/11/2026
- R54.3 — O GERADOR GRAVA O NOME DE ENTREGA · Construtora V Obra A R+1, 14/11/2026
- R51.4 — ENTREGA DESCREVE O QUE FOI INSTALADO, NÃO O QUE FOI ESPECIFICADO · Obra N, out–nov/2026
- R51.5 — ESTRUTURA DO RELATÓRIO DE ENTREGA (UX), A REPETIR · Obra N, out–nov/2026
- R51.6 — PADRÃO PREMIUM = CHASSI DA TNK-202609-068 IMPORTADO + `empresap-pdf/paginate.mjs` · Obra N, out–nov/2026
- R51.8 — E-MAIL DE ENCERRAMENTO AO CLIENTE · Obra N, out–nov/2026
- R50.7 — VISUAL DA EAP (padrão a partir da R03; SUBSTITUÍDA pela R65.13 em 09/12/2026 — o padrão de entrega é o Obra U R04) · 11/11/2026
- R50.8 — E-MAIL DE ENTREGA DE LEVANTAMENTO · 11/11/2026
- R49.1 — O RELATÓRIO FALA COM UMA EMPRESA, NÃO COM O OPERADOR · Obra D, TNK-202611-087 R00 → R01, 11/11/2026
- R49.2 — NUNCA ESCREVER QUE ALGO FOI VALIDADO COM O CLIENTE · Obra D, TNK-202611-087 R00 → R01, 11/11/2026
- R49.5 — PERGUNTA BURRA NÃO VAI AO CLIENTE · Obra D, TNK-202611-087 R00 → R01, 11/11/2026
- R49.9 — FIGURA DESENHADA TAMBÉM É TEXTO AO CLIENTE · Obra D, TNK-202611-087 R00 → R01, 11/11/2026
