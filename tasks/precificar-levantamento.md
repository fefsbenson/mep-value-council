# Precificar Levantamento + Dashboard de Orçamento (padrão TAG)

**Task ID:** `precificar-levantamento`
**Version:** 1.0 — 2026-10-18
**Comando:** `*precificar-levantamento`
**Origem:** operador (Obra M): "precifica a planilha e gere a dashboard padrão ouro".
**Implementação de referência:** `data/projects/obra-m/` — `PROCESSO-LEVANTAMENTO-ORCAMENTO.md` §5,
`levantamento/precos/`, `levantamento/quadros/`, `levantamento/integracao/` (`familias.py`, `custo_cabos.py`,
`memoria_precos.py`, `gerar_precificada.sh`) e `reports/dashboard/` (`dash_obram.py`, `banner_obram.py`). Dashboard original:
`obra-t/reports/revisao-2408/dashboard/dash.py` (R25.12). Regras: R26.*, **R31.21–R31.26, R31.31**.

## Perguntas ao operador ANTES de começar (uma rodada, com recomendação)
1. **Quadros:** pelo unifilar como fabricante (`tasks/precificar-quadro.md`, recomendado) · preço de referência por tipo ·
   sem preço. (No TAG os quadros foram 43 % do orçamento.)
2. **Fonte dos preços:** hierarquia (recomendado) · só SINAPI SP · só distribuidores SP.

## Fase 1 — Frentes em paralelo
- **Ponto de partida:** `data/precos-itens-referencia-sp-2026-10.json` (308 itens + 25 quadros do Obra M, com fonte e confiança;
  equivalência semântica, conferir praça e data; a fonte nunca vai ao arquivo do cliente).
- **`precos`** (todos os itens menos quadros): hierarquia de fontes — (1) preço que o operador já usou em obra da mesma praça
  (planilhas "Final Cliente"); (2) EAP/propostas anteriores ×INCC; (3) SINAPI da praça com código; (4) mediana VTEX de
  distribuidores (Dimensional, Andra, Copafer, Telhanorte, Obramax); (5) fabricante/homologado = confiança C "sob cotação".
  Saída `precos_itens.json` {desc, unid, preco_unit, fonte, data, confianca, obs} + RELATORIO; assert: toda descrição uma vez.
  **Somar sem duplicidade** (por descrição).
- **`quadros`**: `tasks/precificar-quadro.md`; quadro repetido em série → avulso E série (calibração do operador 0,40 —
  R26.8); `precos_planilha.json` com `composicao_cliente` sem custo/BDI/horas.
- Se a planilha tiver nome genérico que esconde tipos de preço diferente (ex.: "QLN dos apartamentos"), a frente dona
  separa antes (TIPA/TIPB por pavimento).

## Fase 2 — Conferência de escopo (coordenador) — antes de aceitar
- Cruzar preço × **exclusões e considerações**: equipamento excluído ("só o ponto") = 0; componente já incluído no preço de
  outro item (disjuntor de medição na caixa MEC) = 0; fornecimento de terceiros fora; obra civil sem preço com "orçar com a
  construtora" (R31.23).
- Itens de maior risco com faixa no obs (busway por extrapolação).

## Fase 3 — Planilha e dashboard
1. Integrador grava preço na coluna de preço unitário (`extra_num`) e **família de material** numa coluna auxiliar
   (`extra_txt`, regras em `familias.py`; ordem das regras importa — conferir Σ por família × agente, R31.24).
2. Consolidada com **uma linha por descrição** (R31.21) e verificador conferindo isso.
3. Memorial de cabos já precificado (`data/precos-cabos-referencia.yaml`); valor de compra calculado fora do Excel
   (`custo_cabos.py`: perdas + rolo) → cartão/linha estática na dashboard.
4. Dashboard montada fora (openpyxl, `dash_*.py`), adaptada à obra (R31.26): banner (arte + véu + logo), cartões, indicadores,
   premissas, composição por família, rosca, barras, curva ABC (nomes curtos), rodapé; importada pelo Excel
   (`scripts/revisao-apply-ops.ps1`: `import_sheet` faz ChangeLink + BreakLink do temporário — R31.25) junto com os
   comentários de composição dos quadros. Script de ponta a ponta: `gerar_precificada.sh REV DATA PASTA`.
5. **Memória interna** (raiz da obra, "(Interno) …"): fonte/data/confiança por item, quadros série × avulso, cabos, sem preço.

## Gates
- **Coerência de preço (R44.1–R44.2):** `python scripts/lista-precos-coerentes.py PLANILHA.xlsx` com 0 ERRO em cada planilha e
  na consolidação entre planilhas (o mesmo material em duas disciplinas tem a mesma unidade e o mesmo preço).
- **Sanidade do preço (R59.6, Obra P2):** os avisos G (preço que cai ou salta quando a bitola sobe) e H (peça de
  ligação mais cara que o registro da mesma rosca) do mesmo script se conferem um a um no mercado e ficam justificados na
  memória de preços. No Obra P2: a retenção 2.1/2" vinha mais barata que a de 2" (EAP anterior × fator), o adaptador 25 mais
  caro que o 32; o conector CPVC de 3" acima do registro era real (inserto de latão) e ficou com a faixa do varejo.
- **Confiança A** só com SINAPI pelo código ou cotação; obra ou EAP anterior e varejo = B; referência sem fonte = C, na lista
  "a cotar" da resposta ao operador. Nota "valor alto, cotar" escrita na memória e confiança A no mesmo item é contradição.
- Valores do Excel (data_only depois do CalculateFull) = Python; 0 erros; 0 `externalLink`.
- Nome de entrega gravado pelo gerador: `Levantamento - {Disciplina} - {Obra} - Rxx.xlsx` (R54.1), mesmo que a base do operador
  tenha outro nome.
- Planilha e dashboard **sem nome de outra obra/cliente nem fonte interna** (TAG, Obra S, VTEX, código SINAPI): só
  "obras recentes na praça, SINAPI, distribuidores" (R31.22).
- Exportar a dashboard pelo Excel e OLHAR as páginas (página em branco, rótulo invisível, logo sobre a revisão).
- Relatório interno da revisão com: total por família, cobertura por fonte, sob cotação, sem preço, decisões a confirmar.
- Conferência pelo Excel linha a linha (`scripts/excel-conferir.ps1`): preço da planilha = JSON da frente, total = Σ linhas,
  dashboard = consolidada (+ cabos); a quantidade que vale é a da planilha (R36.2). Pacote limpo antes de entregar
  (`scripts/xlsx_limpar_pacote.py`: painel oculto do suplemento, vínculos, nomes-lixo — R36.1). Escopo decide o preço também
  em linha «— ponto» (R36.3). Referência: `data/projects/obra-a/levantamento/integracao/gerar_precificada.py`.
