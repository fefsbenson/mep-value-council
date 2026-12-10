# BRIEF — Lista de componentes (BOM) de quadros elétricos a partir do diagrama unifilar · {EMPREENDIMENTO} · uso interno

> Template da task `precificar-quadro` (Fase 1). Referência preenchida: `obra-t/findings/quadros/BRIEF-QUADROS.md`.

## Objetivo
Ler o diagrama unifilar de cada quadro e listar TODOS os componentes que um fabricante de quadros compraria para
montá-lo. Não precificar — só levantar, com evidência literal. O preço é calculado depois por um motor único.

## Pranchas
- {UNIFILARES: caminhos dos PDFs/DWG com os diagramas unifilares e de comando; entrada de energia/centro de medição}
- Recorte para ler (pontos PDF, origem no topo; k = dpi/72):
  `pdftoppm -r DPI -png -singlefile -x X*k -y Y*k -W W*k -H H*k ARQ.pdf saida` — 150–250 dpi para ler correntes;
  visão geral a ~40 dpi para localizar os quadros. DWG: skill/CLI `ler-dwg`.
- Divida a prancha em faixas por agente (um quadro que cruza a divisa é levantado inteiro por quem o começa).

## Quadros da planilha (nomes canônicos — mapear cada quadro lido para um destes)
{LISTA DE QUADROS DA PLANILHA, com quantidades}
Se um quadro do diagrama não estiver na lista (ou vice-versa), registre em `duvidas`.

## O que levantar (por quadro) — CONTAR DE VERDADE, um a um
1. Identificação: nome literal, prancha, região (x0,y0,x1,y1 pt), tensão/sistema (ex.: 220/127 V 3F+N+T), alimentador
   (cabo e disjuntor a montante, se indicados), nota de instalação (embutir/sobrepor, dimensões, IP, "quadro de
   comando", "conforme fabricante"…), carga/demanda indicada.
2. Proteção geral: disjuntor geral (polos, corrente, curva, Icc se escrito; DIN × caixa moldada — acima de 125 A é
   caixa moldada), chave seccionadora, fusíveis.
3. DR/IDR (polos, corrente, sensibilidade), DPS (classe, Uc, kA, quantidade — normalmente 1 por fase + neutro).
4. Cada circuito: nº, polos, corrente (A), se tem DR próprio, descrição/carga. Agrupar no final por (tipo, polos,
   corrente) com quantidade. Reservas: disjuntores reserva desenhados E espaços reserva escritos ("RESERVA", "ESP.").
5. Comando e força (quadros de bomba/QTA): contatores (corrente/AC-3, bobina), relés térmicos (faixa), relé de nível,
   relé falta de fase, temporizador, alternador, botoeiras, chave seletora (manual-0-automático), sinaleiros (cores),
   transformador de comando, fusíveis de comando, soft-starter/inversor, intertravamento, chave de transferência
   automática (QTA: tipo, corrente, polos), medidores/multimedidor, TCs, horímetro, voltímetro/amperímetro.
6. Barramento: corrente/seção se indicada (ex.: "4x80x10 mm 1500 A"); senão, deduzir só o tipo (pente × cobre) e
   marcar INFERÊNCIA.
7. Notas da prancha que valem para os quadros (ex.: "todos os quadros com barramento de terra e neutro", "IP54",
   "porta com fechadura", "espaço reserva de 20%").

## Regras de evidência
- Citação literal entre aspas; FATO separado de INFERÊNCIA; número ilegível = "não lido" (nunca chute — R1.2).
- Quadro repetido (ex.: QD-TIPO-1 desenhado uma vez para 202 unidades): levantar UMA vez.
- Se o diagrama traz quadro de cargas/tabela, use-a e confira contra o desenho.

## Retorno
Grave `data/projects/{slug}/findings/quadros/bom_{GRUPO}.json` com uma lista de quadros:
```json
[{"quadro": "QD-TIPO-1", "nome_literal": "QD-TIPO 1", "prancha": "023", "regiao_pt": [x0,y0,x1,y1],
  "sistema": "220/127 V 3F+N+T", "alimentador": "…", "instalacao": "embutir (INFERÊNCIA)", "dimensoes": null,
  "componentes": [
    {"tipo": "disjuntor_din", "polos": 3, "corrente_A": 63, "curva": "C", "qtd": 1, "funcao": "geral",
     "literal": "DISJ. 3x63A"},
    {"tipo": "idr", "polos": 4, "corrente_A": 63, "sensibilidade_mA": 30, "qtd": 1, "funcao": "DR geral"},
    {"tipo": "dps", "classe": "II", "uc_V": 275, "ka": 20, "qtd": 4},
    {"tipo": "disjuntor_din", "polos": 1, "corrente_A": 16, "qtd": 7, "funcao": "circuitos 1-7"},
    {"tipo": "disjuntor_din", "polos": 1, "corrente_A": 16, "qtd": 2, "funcao": "reserva"}],
  "espacos_reserva": 0, "barramento": {"corrente_A": null, "tipo": "pente (INFERÊNCIA)"},
  "circuitos": [{"n": "1", "polos": 1, "A": 10, "descricao": "ILUM."}],
  "observacoes": ["…"], "duvidas": ["…"]}]
```
`tipo` ∈ disjuntor_din · disjuntor_caixa_moldada · idr · dr · dps · seccionadora · fusivel · contator · rele_termico ·
disjuntor_motor · rele_nivel · rele_falta_fase · temporizador · alternador · botoeira · chave_seletora · sinaleiro ·
transformador_comando · soft_starter · inversor · chave_transferencia · multimedidor · tc · medidor · horimetro ·
voltimetro · amperimetro · borne · seccionadora_fusivel_nh · seccionadora_unipolar_nh · fusivel_nh · sirene ·
chave_2_posicoes · outro (descrever).
Responda com um resumo curto (< 350 palavras): quadros encontrados, contagem de componentes, dúvidas.
