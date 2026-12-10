# Gerar Relatorio Final

**Task ID:** `generate-report`
**Pattern:** MVC-TP-001
**Version:** 1.0

## Task Anatomy

| Field | Value |
|-------|-------|
| **task_name** | Gerar Relatorio Final Consolidado |
| **status** | `pending` |
| **responsible_executor** | @council-chief |
| **execution_type** | `Agent` |
| **atom_id** | `ATM-MVC-006` |
| **molecule_ref** | `MOL-MVC-006` |
| **checkpoint** | `REPORT_GENERATED` |
| **input** | Todas reengenharias, auditoria normativa, state.json, design-system.yaml |
| **output** | **PDF final pela skill `relatorio-tecnico-pdf`** (HTML-contrato é fonte, não entregável) |
| **action_items** | 8 steps |
| **acceptance_criteria** | 8 criteria |

## Pré-condição

O relatório só sai com `validation_status = "validated"` no `state.json`, isto é, depois de `tasks/validar-reengenharias.md`
com as respostas do operador aplicadas. Sem isso, rode a validação primeiro. Origem: decisão do operador (18/06/2026) e
Categoria 10 (Obra M). Até 30/11/2026 este portão estava só no coordenador; passou para cá na reestruturação 4.2.

## ⚠️ CONTRATO DE OUTPUT (VINCULANTE — ler antes de executar)

O PDF é **SEMPRE** gerado pela skill `relatorio-tecnico-pdf` (pipeline ReportLab, design Tecnnika oficial).
**NUNCA** via chromium / puppeteer / weasyprint / HTML→PDF improvisado. O HTML existe apenas como
**fonte-contrato** (input da skill), jamais como entregável.

**Antes de executar esta task, ler o contrato completo:** `data/report-output-contract.md`.
Ele consolida o procedimento, o comando canônico, a validação obrigatória e as regras R13.1–R13.11.

## Action Items

### Step 1: Carregar Dados
- Ler state.json
- Ler briefing.md
- Ler todas reengenharias em data/projects/{slug}/reengineerings/
- Carregar data/design-system.yaml
- Carregar templates/final-report-tmpl.html

### Step 2: Consolidar Dados
- Agrupar reengenharias por disciplina
- Ordenar por prioridade dentro de cada disciplina
- Calcular totais financeiros
- Contar pontos de atencao e blindspots

### Step 3: Produzir o HTML-CONTRATO (fonte da skill, NÃO entregável)
Redigir o conteúdo usando as **classes semânticas da skill** (`section-header`, `metric-cards`, `calc-block`,
`info/success/attention-box`, `phase-timeline`, `protection-flow`, `table`, `index`, `page-break`, etc.) —
NÃO CSS livre. Ver `~/.claude/skills/relatorio-tecnico-pdf/REFERENCE/componentes.md`. Preencher com dados reais:
- {{project_name}}, {{client}}, {{location}}, {{date}}
- Dashboard (metric-cards), dados do projeto, lista mestra
- Cards de reengenharia (1 por item), consolidação financeira
- Resumo de auditoria normativa, insights, próximos passos
- Salvar em `data/projects/{slug}/reports/{nome}-contrato.html`

### Step 4: Adaptar a META do gerador
No topo de `~/.claude/skills/relatorio-tecnico-pdf/TEMPLATES/relatorio-html-antiorfao-reforcado.py`, ajustar
o dict `META`: código do documento, badges/título de capa, `emp_lines`, `kv` (emissão/revisão/elaborador),
`sobre`, `signatures`, `sig_footer`, `logo_tk_src`, `logo_rm_src` (`__none__` se sem parceria).

### Step 5: Gerar o PDF PELA SKILL (comando canônico — NUNCA chromium)
```bash
SKILL=~/.claude/skills/relatorio-tecnico-pdf
cd "$SKILL/TEMPLATES"
RTP_WORK=/tmp/rtp-work "$SKILL/.venv/bin/python" relatorio-html-antiorfao-reforcado.py \
  "data/projects/{slug}/reports/{nome}-contrato.html" \
  "data/projects/{slug}/reports/{nome}.pdf"
```

### Step 6: VALIDAR antes de entregar (obrigatório)
Via `$SKILL/.venv/bin/python` + pdfplumber:
- 0 títulos órfãos · 0 tokens proibidos (`<br`, `(cid:`, `trafo`, `787A`, números incoerentes) · 0 glifos quebrados
- Coerência numérica entre capa, corpo e conclusão
Depois, conferência visual no `pdf-vision` das páginas de tabelas/fluxogramas/disclaimers (sem sobreposição/órfão).

### Step 7: Salvar e sincronizar
- PDF no repo: `data/projects/{slug}/reports/{nome}.pdf`
- Sincronizar para o Drive do operador (raiz do projeto + `Entrega Cliente/LAUDO/`). Se travado (aberto no
  Windows), gravar cópia-ponte `*_ATUALIZADO.pdf`, avisar, e substituir o canônico ao liberar.
- Atualizar state.json: status = "completed"

### Step 7.5: Atualizar Pipeline Execution Log
- Atualizar data/projects/{slug}/pipeline-log.yaml
- Registrar PHASE-5: completed_at, verdict, agent=council-chief, tokens_produced=[TK-REPORT]
- Atualizar execution.completed_at e execution.status="completed"

### Step 8: Apresentar ao Usuario
- Informar caminho do PDF entregue (repo + Drive)
- Mostrar preview do dashboard / páginas-chave
- Oferecer ajustes antes de finalizar

## SINKRA Tokens

| Direction | Token | Description |
|-----------|-------|-------------|
| consumes | TK-REENGINEERING | Todas reengenharias |
| consumes | TK-AUDIT | Resultados da auditoria normativa |
| consumes | TK-VALUE-ANALYSIS | Consolidacao de valor |
| consumes | TK-DESIGN | Design system corporativo |
| consumes | TK-STATE | Estado do projeto |
| consumes | TK-BRIEFING | Briefing do projeto |
| produces | TK-REPORT | **PDF final gerado pela skill `relatorio-tecnico-pdf`** (HTML-contrato é fonte) |

## Acceptance Criteria

- [ ] **PDF gerado pela skill `relatorio-tecnico-pdf` (ReportLab)** — NÃO chromium/HTML→PDF
- [ ] HTML-contrato usa as classes semânticas da skill (não CSS livre)
- [ ] Design Tecnnika oficial aplicado (capa, tipografia, badges, calc-blocks, assinatura)
- [ ] Todas reengenharias incluidas com dados completos
- [ ] Dashboard financeiro com metricas corretas
- [ ] Validação pdfplumber OK: 0 títulos órfãos, 0 tokens proibidos, 0 glifos quebrados
- [ ] Coerência numérica entre capa, corpo e conclusão
- [ ] PDF entregue no repo e sincronizado no Drive do operador

## PADRÃO-OURO (2026-10-06) — relatório em dois volumes (referência Obra A)

Vol. 1 — Relatório de Reengenharias (diretoria/obra) com o componente `re-card` do motor oficial e campos enxutos
(situação no projeto, proposta, embasamento, quantidade, pontos de atenção, "Para avançar", estimativa com selo);
Vol. 2 — Análise Crítica de Projeto (projetista): pendências, alertas, padronização, informações a confirmar.
Inconsistências de lista de material ficam em documento **interno** quando a Tecnnika fará o levantamento.
Imagens: Higgsfield para capa e aberturas; recortes anotados de prancha nas REs-chave. Referência:
`data/projects/obra-a/reports/relatorio/` (`conteudo.py`, `build.py`, `build_interno.py`). Regras em
`data/lessons-learned.md`, Categoria 22.

## PADRÃO-OURO v2 (2026-10-27) — dois volumes + documento interno, com evidência em cada ponto (referência Obra V)

Substitui o padrão Obra A como referência. Implementação: `data/projects/obra-v/reports/relatorio/`
(`build.py`, `conteudo/*.py`, `enxugar_pdf.py`, `pacote/`). Lições: `data/lessons-learned.md`, Categoria 38.

**Entrada.** `pacote/itens-validados.json` (itens do artefato + decisão e notas do operador; as notas PREVALECEM) e
`pacote/GUIA-REDACAO.md` (linguagem, palavras proibidas, evidência obrigatória, esquema dos cartões).

**Fan-out de agentes (paralelo), cada um com saída em arquivo:**
1. Verificação dos itens em dúvida/AJUSTAR → `pacote/VERIFICACOES.md` (conclusão mantém/cai/reformula + texto pronto).
2. Detalhamento das REs que o operador pediu "no nível da RE-ELE-01" → `pacote/<item>.md` + croquis antes/depois.
   A RE que muda rota, posição ou montagem entra no relatório no nível da R64.1, ou acima (decisão do operador de
   04/12/2026, toda obra): estudo sobre a arquitetura, corte em 3D em escala, proposta sobre o corte e as plantas de
   arquitetura, vista de quem está no lugar, zoom da montagem com cotas, prova da condição no projeto e a tabela que liga o
   desenho ao cálculo. Figuras por `scripts/eng3d.py`; leitor que não viu o trabalho lê antes do operador (R64.6). Molde:
   `data/projects/obra-d/reports/esclarecimento-reengenharias/`.
3. Sobreposição de projetos (todas as disciplinas alinhadas, cota escrita × medida ±0,02 m, perfil quando há desnível)
   → `img/sobrep-*.jpg` + `pacote/SOBREPOSICOES.md`. Títulos de figura SEM código de item.
4. Redatores por volume/disciplina → `conteudo/v1_*.py` (RE, RA, NP), `conteudo/v2_*.py` (AC), `conteudo/interno_*.py`.
5. Preços faltantes → SINAPI SC do mês (dump `isd_sc.tsv`/`csd_sc.tsv`) e mercado, memória em `pacote/PRECOS-*.md`,
   patch em `conteudo/precos_*.py`. **Nunca** "sem preço na base": pesquisar.

**Montagem (`build.py`).** Ordem de prevalência: redator → `ajustes.PATCH_RE/PATCH_AC` (verificações, sobreposições,
valores) → `precos_*.PATCH_RE` → `ajustes.PATCH_FINAL` (respostas diretas ao operador) → `TRECHOS_VETADOS`. Depois:
`REMOVER` (itens que caíram), numeração sequencial por disciplina para o cliente (mapa original → novo vai ao interno),
troca de códigos citados nos textos (falha se citar código inexistente), substituições de nomes de outras obras,
trava de frases vetadas ("sem preço", "base de preço"...). Totais: alternativas excludentes entram uma vez (maior);
ordem de grandeza (`og=True`) entra pelo mínimo; obra civil declarada como material + execução.

**Volumes.** Vol. 1: resumo com métricas e top 10, escopo, um grupo por disciplina (imagem de abertura, tabela, cartão
`re-card`, memória de cálculo em `calc-block`, recortes em pares), fundamentação detalhada das REs de maior valor
(etapas, norma literal em `info-box`, balanço sai/entra/diferença, disjuntores um a um, cenários, Torre A),
recomendações adicionais (RA), novas possibilidades (NP), consolidação. Vol. 2: apresentação com prioridades
(alta/média/baixa — selos do re-card), quadro-resumo, cartões AC com constatação citada, local, impacto,
recomendação e "Informação necessária". Interno: regra geral das listas, divergências lista × desenho, mapa de códigos.

**Saída e validação.** Imagens copiadas a 1.700 px/q80 para o PDF e `enxugar_pdf.py` (sem ASCII85): ~11 MB por volume.
pdfplumber nos três PDFs (zero termos proibidos, zero códigos internos, zero "(cid:"), conferência visual das páginas
alteradas, recortes de carimbo/memorial olhados um a um (tarja em nomes de outras obras). Entrega em
`04 - Entregas/1-Reengenharias/` (interno em subpasta "Uso interno - não enviar ao cliente"; versão anterior em
"Revisões anteriores"). Capa e aberturas: perspectivas oficiais do empreendimento (site da incorporadora).

## Estrutura do relatório de reengenharias (desde 2026-11-10, Obra D TNK-202611-087)
Volume único quando a análise crítica já é um documento próprio (TNK do levantamento R+1). Partes de conteúdo:
1. **Reengenharias consolidadas** (destino "consolidada" na validação): somam o total; acréscimo de padronização aparece como cartão
   "sem efeito no total"; alternativa excludente é descrita dentro da que entra no total, não como item próprio.
2. **Sugestões adicionais com potencial de redução de custos** (destino "sugestao"): seção própria, com valor e a condição de cada uma
   (decisão de produto da Construtora C, responsabilidade assumida, mudança do que já está aprovado), FORA do total (R46.1).
Fonte: `pacote/itens-validados.json` + `pacote/meta.json` (totais de controle); redação por disciplina em `conteudo/v1_*.py` (listas
RE e SA, GUIA-REDACAO); `build.py` confere cada valor contra o pacote e os totais contra o meta (assert); `validar.py` (pdfplumber).
Imagens da página de validação passam por cópia limpa (R46.17). Implementação de referência:
`data/projects/obra-d/reports/relatorio/`.


## TRAVAS DE LINGUAGEM AO CLIENTE (lições 49 e 50, 11/11/2026) — antes de entregar qualquer relatório

1. O documento fala com a empresa: sem data de entrega, rodada de validação, "validado com o cliente", revisão de planilha,
   histórico de revisões ou remissão a outro documento da Tecnnika. Pranchas e memoriais do projeto são citados (são a evidência).
2. Sem "sob cotação", "preço de varejo", "menor preço encontrado" ou pergunta de preço. Sem pergunta de norma ao projetista.
3. Sem frase sobre o que existe na obra que não tenha prancha citável. Recorte tem de provar a frase do item.
4. Figuras: `python scripts/figuras-termos-ocr.py <pasta das figuras>` com saída 0.
5. Cartão que não cabe na página: encurtar o texto; o validador acusa palavra na faixa do rodapé.
6. Resumo executivo: uma frase com o número; nada de códigos de itens.
7. Revisão: camada de ajustes sobre a emissão anterior, pasta nova, PDF anterior com md5 intacto.
8. Comentários do operador em PDF: `python scripts/pdf-comentarios.py <pdf>`; dizer até que página ele comentou.
