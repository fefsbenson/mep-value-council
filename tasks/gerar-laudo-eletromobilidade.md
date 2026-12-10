# Gerar Laudo de Eletromobilidade (Pacote de Entrega Fase 1)

**Task ID:** `gerar-laudo-eletromobilidade`
**Version:** 1.0 — 2026-09-26
**Status:** PADRÃO-OURO (aprovado pelo operador: "esse é o padrão")

## Task Anatomy

| Field | Value |
|-------|-------|
| **task_name** | Gerar laudo de capacidade para recarga veicular (SAVE) + pacote de entrega |
| **responsible_executor** | @council-chief (+ ev-mobility-specialist) |
| **execution_type** | `Agent` com gates de decisão do operador |
| **input** | relatório de medição das áreas comuns, planilha de leituras dos medidores das unidades, faturas da concessionária (≥ 6 meses), dados da entrada de energia, proposta contratada |
| **output** | pasta de entrega: Índice + Laudo + Anexo Técnico + Relatório de Medição + Planilha (+ ART do operador) |
| **implementação de referência** | `data/projects/obra-n/reports/laudo-f1/` e `.../medicao-empresap/` |
| **modelo anterior** | `data/projects/obra-h/` (a empresa, trafo próprio 500 kVA, operação coletiva) |

## Regra-mãe

**Reusar a implementação de referência, nunca começar da folha em branco (R21.1).** Copiar
`laudo-f1/` e `medicao-empresap/` do projeto de referência para `data/projects/{slug}/reports/`, e
adaptar somente dados, decisões e textos específicos da obra. Todo número do laudo, do anexo e da
planilha sai de `calc.py` (R17.12) — nenhum valor digitado no HTML.

## Arquivos da implementação de referência

| Arquivo | Papel |
|---|---|
| `laudo-f1/calc.py` | fonte única: lê a planilha do operador, constantes da medição e faturas; calcula demanda, limite, reserva, teto, verificação por unidade; **asserts** e sanidade dupla potência × corrente |
| `laudo-f1/laudo-contrato.tmpl.html` | laudo (10 seções) com `{{placeholders}}` |
| `laudo-f1/anexo-contrato.tmpl.html` | anexo técnico (8 estudos) com `{{placeholders}}` e tabelas geradas |
| `laudo-f1/build.py` | formata pt-BR, preenche templates, gera o gerador com a META a partir do motor oficial, produz os PDFs |
| `laudo-f1/validar.py` | órfãos por posição, margem, tokens proibidos |
| `laudo-f1/gen_indice.py` | índice de documentos (1 página) |
| `laudo-f1/planilha.py` | preenche a planilha do operador em CÓPIA de entrega + recálculo independente |
| `medicao-empresap/` | relatório de medição de terceiro reproduzido na identidade do emissor (`build_medicao.py`, `medicao-contrato.html`, `fotos/`) |
| `engine-empresa-p/helpers.py` | motor oficial + delta de identidade Empresa P (paleta, rodapé, tagline) |

## Action Items

### Step 0 — Ler antes de tudo
- `data/lessons-learned.md` (obrigatório) — em especial Categorias 7, 12, 13, 18 e 20.
- `data/report-output-contract.md` — PDF SEMPRE pela skill `mvc-relatorio-tecnico` (nunca chromium).
- A proposta contratada: os entregáveis prometidos definem a pasta de entrega.

### Step 1 — Levantar os insumos (sem carregar prancha no contexto principal — R8.1)
- Relatório de medição (pdftotext): pico de potência ativa, potência aparente máx., energia, horas,
  qualidade de energia. Registrar a janela de integração (10 s ≠ 15 min).
- Planilha das unidades: leituras inicial/final, dias, DJ padrão/cobertura.
- Faturas: histórico de 12 meses da UC de carga efetiva; identificar UC de consumo mínimo (R12.1).
- Fotos de campo: se preciso, agente isolado para ler entrada/proteção geral (citação literal).

### Step 2 — GATES DE DECISÃO (perguntar ao operador; nunca assumir)
1. **Limite de capacidade.** Trafo com placa → trafo. Atendimento em BT sem placa → **entrada coletiva**
   (nº de circuitos × disjuntor, cabo e isolação). Antes, rodar a **sensibilidade**: se o teto varia com
   o kVA "estimado", NÃO estimar kVA (R12.13).
2. **Cabo × disjuntor da entrada**: Cu EPR/XLPE 90 °C (~299 A @120 mm²) → disjuntor limita; PVC 70 °C
   (~239 A) → cabo limita.
3. **FC das unidades** conforme a escala (160 un → 0,25; 20 un → 0,20) (R12.14).
4. **Identidade/emissor** (a empresa, Empresa P ou dupla) — seguir quem emitiu a proposta contratada.
5. **Autoria de relatório de terceiro** reproduzido: quem assina, se há crédito. Selo/certificação de
   terceiro (ex.: ISO 9001) SEMPRE sai — mantê-lo seria declaração falsa do emissor.
6. Dados de caracterização: coberturas (DJ maior), vagas, pavimento dos pontos. Sem resposta → usar o
   critério conservador e **omitir** o que não se sabe (R1.2), registrando como pendência.

### Step 3 — Calcular (`calc.py`)
- Unidades: ΔkWh total ÷ (dias × 24) = demanda média; ÷ FC = demanda máxima (R12.2).
- Áreas comuns: pico medido (adotar o maior registro; declarar a janela).
- Limite: √3 × 220 × I_entrada; capacidade útil = kVA × 0,92 × 0,80.
- Reserva = útil − (unidades + áreas comuns); teto = ⌊reserva ÷ 7,4 kW⌋ com **FS = 1,0** (R13.9).
- Pontos existentes contam DENTRO do teto (dupla consideração deliberada, a favor da segurança).
- Sanidade dupla: mesmo teto pelo caminho da corrente (assert).
- Verificação por unidade: corrente da unidade (FC adotado) + corrente do carregador ≤ DJ da unidade;
  stress test com FC 0,10.
- Aderência medição × faturamento (mês recente, média 12 m, mês de pico).

### Step 4 — Textos (templates)
- Sumário executivo com mensagens-chave; o item de viabilidade por unidade deve dizer explicitamente
  **"alimentado diretamente pela entrada de energia individual, a partir do medidor da própria
  unidade"** e que o conjunto **permanece limitado ao teto global** (ajuste pedido pelo operador).
- Tom de laudo: "consideração técnica", nunca "incerteza" (R12.4); termo "transformador", nunca "trafo".
- IT-41: 5.5 exige **interligação** do alarme existente; detecção automática = recomendação técnica
  fundamentada. Só marcar "Não atende" com enquadramento literal (5.3 modo de recarga; tomada
  industrial ≠ "tomada comum de uso geral" do 5.6.5 → "Pendente").
- Documento agnóstico quanto a custos/responsabilidade enquanto o rateio estiver em aberto (R20.1).
- Termos definidos na primeira ocorrência (glossário) (R6.8). Sem linguagem de revisão (R6.1).

### Step 5 — Gerar (`build.py`) e validar (`validar.py`)
- Motor: cópia do emissor = **motor oficial + delta de identidade**. Antes de gerar, conferir que o
  diff contra o oficial é só identidade (R18.19).
- Contar filhos diretos do `<body>` (dezenas, não ~7 — tag mal fechada colapsa o PDF).
- Critérios de aceite: 0 órfãos, 0 estouros de borda, 0 tokens proibidos, 0 `(cid:)`; conferência
  visual por mosaico das páginas (R18.22). Defeito visto se corrige na causa do motor, com regressão
  (R18.1 / R18.5).

### Step 6 — Relatório de medição na identidade do emissor (`medicao-empresap/`)
- Extrair figuras (`pdfimages -j -p`); descartar o logo repetido de página.
- Figuras com marca de terceiro embutida (cabeçalhos do software): detectar faixas de texto por pixel
  e remontar a imagem só com as linhas técnicas.
- Texto literal, mesmas tabelas, mesma ordem; corrigir apenas erro editorial evidente e registrar.
- Conferir completude por script (frases do original localizadas no novo) e zero menções ao terceiro
  em TODOS os entregáveis (inclusive notas de planilha).

### Step 7 — Planilha (`planilha.py`)
- Preencher em cópia de entrega; entrada do operador intacta. Não alterar layout/larguras/estilo
  (R17.9). Fórmula viva no limite; notas de origem na coluna G. Recalcular de forma independente e
  avisar que o Excel precisa abrir/salvar uma vez (R21.4).

### Step 8 — Entregar
Estrutura da pasta (Drive do operador, `{obra}/Fase 1/`):
```
00_Indice_Documentos_Eletromobilidade_{OBRA}.pdf
LAUDO/{COD} - {Obra} - Laudo de Eletromobilidade - R00.pdf
ANEXOS/{COD+1} - {Obra} - Anexo Técnico - R00.pdf
ANEXOS/{COD+2} - {Obra} - Relatório de Medição - R00.pdf
ANEXOS/Planilha-Demanda-Unidades-{OBRA}.xlsx
ART/ (operador)
```
Conferir hash repo = Drive. Atualizar `state.json` e `lessons-learned.md`.

## Acceptance Criteria
1. Teto, reserva e ocupação coerentes entre sumário, corpo, anexo e planilha (mesma fonte `calc.py`).
2. Sanidade dupla convergente (potência × corrente) com assert.
3. Todas as decisões do Step 2 registradas no `state.json` com data.
4. Validação 0/0/0/0 e conferência visual feitas.
5. Nenhum dado presumido apresentado como fato; pendências listadas ao operador.
