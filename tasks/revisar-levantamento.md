# Revisar Levantamento por Revisão de Projeto (Motor de Revisão)

**Task ID:** `revisar-levantamento`
**Version:** 2.0 — 2026-11-14 (variante Obra A: levantamento gerado pela squad)
**Status:** PADRÃO-OURO — v1 Obra T, planilha na base do operador ("uma das coisas mais absurdas que eu já vi… esse é o
padrão… isso tem que virar um motor da squad"); v2 Construtora V Obra A, R+1 de levantamento gerado pela squad ("o trabalho ficou
excelente, esse é o padrão"). Lições: Categorias 16, 17, 21, 25 (TAG) e 53, 54, 55 (Obra A).
**Comando:** `*revisar-levantamento`

## Task Anatomy

| Field | Value |
|-------|-------|
| **task_name** | Comparar revisões de projeto, diagnosticar o impacto e reemitir a planilha de levantamento (R+1) com rastreabilidade célula a célula, mais o relatório técnico de análise comparativa |
| **responsible_executor** | @council-chief (orquestra) + agentes isolados por grupo de pranchas (R8.1) |
| **execution_type** | `Agent` com 2 gates de decisão do operador (após o diagnóstico e antes de escrever) |
| **input** | planilha de levantamento entregue (Rn) · pasta dos projetos antigos (base da Rn) · pasta dos projetos novos · comparativo de revisões do operador (opcional) · proposta comercial (delimita o escopo) |
| **output** | planilha Rn+1 (comentário em cada célula alterada + aba «Registro de Revisão · Rn+1») · PDF «Análise Comparativa das Revisões de Projeto» (skill mvc-relatorio-tecnico) · diagnóstico arquivado em `findings/revisao-{data}/` · na variante Obra A também: planilha do comparativo, memorial de cabos Rn+1, EAP Rn+1, análise consolidada Rn+1 e e-mail |
| **implementação de referência** | base do operador: `data/projects/obra-t/` — `findings/revisao-2408/` (diff + medições), `reports/revisao-2408/r03/` (build_ops + apply), `reports/revisao-2408/build_diag.py` (PDF TNK-202610-071) · levantamento da squad: `data/projects/obra-a/` — ver «Variante Obra A» abaixo |

## Ferramentas (scripts/ da squad)

| Script | Papel |
|---|---|
| `scripts/revisao-vdiff.py OLD NEW OUT [dpi] [--hd]` | sobreposição de revisões: verde = entrou, vermelho = saiu, regiões numeradas + JSON em pontos PDF. Padrão 60 dpi com alinhamento automático; `--hd` 200 dpi, tolerância 1 px |
| `scripts/revisao-pair.py OLD NEW x0 y0 x1 y1 dpi out.png` | recorte lado a lado ANTIGA \| NOVA \| DIFERENÇA de uma região — é o que os agentes leem |
| `scripts/revisao-auditar-planilha.py PLANILHA.xlsx` | integridade: vínculos externos usados por fórmula, referências da consolidada apontando para o item errado, erros de fórmula. Exit 1 se houver problema |
| `scripts/revisao-apply-ops.ps1 -Src -Out -Ops` | aplica as operações (JSON) na planilha PELO EXCEL (COM via PowerShell): inserir linha copiando formato, gravar valor/fórmula com comentário, copiar formato de coluna, redirecionar vínculo, criar aba de registro |
| `templates/brief-revisao-agentes.md` | brief comum dos agentes de diff (classificação, evidência, formato de retorno) |
| `data/projects/obra-t/reports/revisao-2408/r03/build_ops.py` | gerador de operações de referência: simula inserções, remapeia fórmulas, monta comentários e o registro |

## Fluxo (Action Items)

### Fase 0 — Ler o contexto ANTES dos desenhos
1. `lessons-learned.md` (Categorias 16, 17, 21, 25) e o `state.json` do projeto.
2. Proposta da revisão: o que foi prometido (itens 01/02…) delimita o escopo (R16.1).
3. Planilha Rn: **a revisão-base de cada coluna está no cabeçalho (linha 2)** — é contra ELA que se compara, não contra a última da pasta antiga (no TAG havia 003-R01 e R02 na pasta; a base era R02).
4. Considerações e exclusões da Rn: o que foi excluído "por falta de informação" é candidato a entrar agora.

### Fase 1 — Inventário
5. Pares antigo × novo por número de folha; hash para achar folhas idênticas; folhas inéditas.
6. Testar camada de texto (`pdftotext`). Projeto com texto em traço (SHX) → comparação visual obrigatória; texto disponível → diff de texto também.

### Fase 2 — Sobreposição
7. `revisao-vdiff.py` em todas as folhas (60 dpi): deslocamento esperado 0,0; ranking de folhas por volume de alteração.
8. `--hd` (200 dpi) OBRIGATÓRIO em: folhas de unidade (multiplicador alto), unifilares, tabelas e legendas (R25.3). A 60 dpi troca de algarismo passa despercebida.

### Fase 3 — Leitura por agentes isolados (R8.1)
9. Grupos de 2–5 folhas por agente, em paralelo, com `templates/brief-revisao-agentes.md` + valores atuais da planilha por coluna (JSON) + regras específicas do grupo.
10. Cada região classificada: `QUANT` | `CABO` | `ANOTACAO` | `CARIMBO` | `INFRA_EXCLUIDA`, com citação literal, antes→depois e linha/coluna da planilha.
11. Folha inédita (projeto novo) → agente próprio: conteúdo, materiais levantáveis, sobreposição com as folhas antigas.

### Fase 4 — Consolidação e diagnóstico (GATE 1 do operador)
12. Consolidar os impactos numa tabela única; conferir somas; **cruzar hipóteses entre agentes** (R24.2).
13. Armadilha nº 1: plantas de pavimento passam a desenhar o interior das unidades — é cópia das folhas de unidade, NÃO entra na coluna do pavimento (R25.4).
14. Apresentar ao operador: por coluna o que muda, o que mudou de patamar (projeto novo, bitolas definidas) e as decisões (escopo, linhas novas, ajustes, verificações). Não escrever nada antes da resposta.

### Fase 5 — Medições complementares
15. Para cada decisão que exige número (projeto novo, alimentadores, verificações pedidas): agentes de medição com escala conferida em cota, separando horizontal × vertical, e marcando ESTIMATIVA.

### Fase 6 — Auditoria da planilha ANTES de escrever
16. `revisao-auditar-planilha.py` na Rn. Vínculo externo ou referência deslocada = defeito herdado → corrigir na Rn+1 e COMUNICAR (R25.6). Conferir se o valor entregue estava certo apesar do defeito.
17. Mapear fórmulas: colunas que a fórmula de quantidade já soma (no TAG, U–AA vazias e ocultas viraram colunas novas sem mexer em fórmula), fórmulas de caixa que somam linhas de dispositivo.

### Fase 7 — Escrever pelo Excel (GATE 2: decisões aplicadas)
18. Gerador de operações (modelo `build_ops.py`): simular as inserções para obter endereços finais; remapear fórmulas existentes; fórmula de quantidade nas linhas novas no mesmo padrão; comentário em CADA célula alterada ("Rn+1 — tipo / Antes / Depois / motivo / Fonte"); aba «Registro de Revisão» com a lista completa.
19. Aplicar com `revisao-apply-ops.ps1` sobre CÓPIA. Nunca openpyxl para gravar planilha do operador com formatação condicional estendida (o openpyxl remove as extensões).
20. Linhas novas: descrição no padrão da planilha, categoria certa, e a mesma linha na consolidada (dentro do intervalo do SUBTOTAL da categoria). Item novo sem preço → comentário pedindo preço.

### Fase 8 — Validação
21. `revisao-auditar-planilha.py` na Rn+1: 0 vínculos usados, 0 referências divergentes, 0 erros.
22. Comparativo item a item Rn × Rn+1 por descrição: TODA diferença tem de estar na lista planejada e cada soma tem de fechar (no TAG, conferido família por família).
23. Exportar abas pelo próprio Excel (`ExportAsFixedFormat`) e conferir por imagem cabeçalhos, colunas novas, considerações e registro.

### Fase 9 — Relatório técnico (skill mvc-relatorio-tecnico, R13.1)
24. Modelo `build_diag.py`: resumo executivo com cards, escopo e método, tabela de revisões (declaração do projetista × impacto), alterações por pavimento com tabela antes/depois e recortes, bitolas que passaram a existir, projeto novo, ajustes adicionais, pontos a confirmar com a projetista. Sem seção de
    «Próximos Passos»: o documento vai aos projetistas e o plano é interno (R55.3).
25. Capa com imagem gerada (Higgsfield, paleta navy/sky, sem texto) e recortes ANTIGA | NOVA | DIFERENÇA nas mudanças-chave.
26. Tom (R6.11): método descrito como prática de engenharia — "comparação folha a folha por sobreposição", "conferência ponto a ponto". NUNCA dpi, renderização, vetor, OCR, agente, script.
27. Validar: 0 órfãos, 0 tokens/glifos, 0 fora da margem + folha de contato visual.

### Fase 9b — Precificação e dashboard (quando o operador pedir)
28a. Itens novos sem preço: agente de precificação com âncora nos preços da própria planilha (mesmo produto, outro
     diâmetro) e referência de mercado para o resto; confiança por item; comentário neutro na célula (R6.11). Quadros
     seguem a exclusão da planilha, se houver.
28b. Dashboard: modelo `obra-t/reports/revisao-2408/dashboard/` (banner Higgsfield + `dash.py` + op `import_sheet`)
     — cartões, tabela por categoria Rn × Rn+1, gráficos, curva ABC/Pareto, premissas; tudo fórmula viva (R25.12).

### Fase 10 — Fechamento
28. Copiar Rn+1 e PDF para `04 - Entregas/`, nunca sobrescrevendo a Rn. A Rn+1 sai com o nome de entrega padronizado
    (`Levantamento - {Disciplina} - {Obra} - Rxx.xlsx`, R54.1); se a Rn tinha outro nome, o e-mail avisa a mudança. Arquivar scripts e JSONs em `findings/revisao-{data}/` e `reports/revisao-{data}/`. Atualizar `state.json`, lições e pipeline.
29. Substituir arquivo já entregue só a pedido, com cópia da versão anterior, md5 depois e as cópias iguais em outras pastas
    atualizadas juntas; arquivo aberto não se força (R55.4).
30. E-mail: ler o rascunho real (destinatários, anexos atuais, pasta do link) e colar o corpo com
    `scripts/email-para-outlook.py EMAIL.md` (R55.5–R55.7).

## Variante Obra A — levantamento gerado pela squad (PADRÃO, nov/2026)
Quando a Rn saiu dos geradores da squad (frentes `itens.json` → integração → precificada), a R+1 não se escreve por
operações na planilha: refaz-se pelos mesmos geradores sobre uma cópia de trabalho, com registro de cada mudança.
Implementação: `data/projects/obra-a/` — `reports/revisao-2026-11/`, `findings/revisao-2026-11/` (aplicacao/, diagnostico/,
CHECKPOINT-REVISAO.md), `levantamento-r1/`, `reports/eap-r01/`, `reports/analise-tecnica-r01/`.

1. **Comparativo prancha a prancha** (Fases 1–3 acima) → «Análise Comparativa das Revisões de Projeto» (PDF + planilha
   Resumo · Pranchas · Alterações). Classes: Quantidade · Especificação · Passa a ter informação · Divergência de projeto.
   Seções por disciplina, uma seção «Divergências a Encaminhar ao Projetista» só com o que pede definição, e a relação das
   pranchas (Revisada · Nova · Revisão só no nome · Sem alteração · Não reemitida). Sem «Próximos Passos» (R55.3).
   Geradores: `alteracoes.py`, `textos.py`, `gerar_comparativo_xlsx.py`, `documento/build.py`.
2. **Diagnóstico em página** (GATE 1): uma decisão por cartão (Dxx) com recorte, opções e recomendação; respostas gravadas
   na página e respondidas numa passada (`diagnostico/decisoes.py` + `montar.py`). Nota do operador vira registro
   (consideração, registro de revisão ou achado da análise) — nunca se perde.
3. **Regressão** (R53.1): os geradores refazem a Rn entregue célula a célula antes de qualquer mudança.
4. **R+1 por cópia de trabalho** (R53.3–R53.6): `aplicacao/aplicar_r1.py` → `complementos_r1.py` (nessa ordem) gravam
   `levantamento-r1/` e `registro_r1.json`; conferência Σ itens Rn+1 − Σ itens Rn por descrição = Σ registro (0 sem
   explicação).
5. **Planilhas**: `gerar_precificada.py` → `finalizar_r1.py` (comentário em cada célula alterada, aba «Registro de Revisão»
   em paisagem, ops `delete_sheet`/`rename_sheet` para repetir ajustes manuais da Rn). Nome de entrega R54.
6. **Cabos**: gerador do memorial com trava da convenção do trecho (R53.2) → `finalizar_cabos_r03.py` (Registro + aba
   «Comparativo Rn × Rn+1» por seção). Defeito herdado medido à parte (memorial «Rn corrigido») e comunicado separado.
7. **EAP Rn+1**: mesmo gerador, «EAP confere», 0 erros, 0 vínculos; comparar com a Rn por
   `scripts/xlsx-diff-celulas.py A B --formulas` (R55.8).
8. **Análise consolidada Rn+1** (`relatar-analise-levantamento`, variante R+1): situação de cada item da Rn (atendido ·
   parcial · pendente), achados da revisão com recorte e a tabela de correspondência com o comparativo (R55.1).
9. **Coerência e entrega**: decisão do operador propagada a todos os documentos (R55.2); cópia para a obra com md5
   (R55.4); e-mail com totais Rn → Rn+1, correção separada, o que mudou, pontos que dependem do projetista, link da
   pasta e o pedido de retorno das reengenharias (R55.7), colado no Outlook pela área de transferência (R55.5).

Gates da variante: GATE 1 = diagnóstico respondido; GATE 2 = regressão OK, 0 variação sem registro, Excel com 0 erros e
0 vínculos, «EAP confere», correspondência comparativo → análise completa e varredura dos termos que a decisão aposentou.

## Armadilhas do Excel COM (todas custaram uma rodada no TAG)
- `$Ops` e `$ops` são a MESMA variável no PowerShell; parâmetro tipado `[string]` converte a lista em texto.
- `ConvertFrom-Json` (PS 5) entrega o array como um item só → `@($raw | ForEach-Object { $_ })`.
- `Calculation` só pode ser alterado com uma pasta aberta.
- Sem área de transferência em Excel oculto: usar `Range.Copy(destino)` + `ClearContents`, nunca `Copy()`/`PasteSpecial`/`CutCopyMode`.
- Número decimal do JSON chega como `Decimal` → converter para `[double]`.
- Atribuição de matriz `object[,]` a um Range falha → escrever célula a célula.
- `ExportAsFixedFormat` não aceita seleção com blocos separados.

## Gates
- **GATE 1:** nenhuma escrita antes de o operador decidir escopo, linhas novas e ajustes.
- **GATE 2:** a Rn+1 só é entregue com auditoria limpa e comparativo item a item 100% explicado.
- **GATE 3 (portão de verdade, desde 30/11/2026):** `checklists/entrega-levantamento-checklist.md` inteiro, com a saída de
  cada comando no relatório da revisão: recontagem às cegas (`scripts/recontagem-amostra.py`), preço
  (`scripts/lista-precos-coerentes.py`, avisos G e H justificados), texto (`scripts/sanidade-texto.py`, 0 ERRO), crivo da
  análise (`scripts/analise-critica-crivo.py`) e página de validação (`scripts/pagina-validacao-conferir.py`). "CICLO OK"
  confere consistência; este portão confere verdade (R59.1, Obra P2).
