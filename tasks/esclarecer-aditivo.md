# Esclarecer Aditivo — resposta a questionamento do cliente sobre aditivo de obra

**Task ID:** `esclarecer-aditivo`
**Version:** 1.0 — 2026-10-21
**Comando:** `*esclarecer-aditivo`
**Status:** PADRÃO DE ENTREGA (operador, 21/10/2026: *"transforme no nosso padrão de entrega"*). Referência: Obra G
2703/2603, `AD01-ESCL_…_R01.pdf` (7 p.). **Lições:** Categoria 35 (R35.3, R35.5, R35.8, R35.10, R35.11) e R16.7.

## Task Anatomy

| Field | Value |
|-------|-------|
| **task_name** | Documento que responde, item por item, ao questionamento do contratante sobre um aditivo, e, se o operador pedir, propõe o fechamento |
| **responsible_executor** | @council-chief |
| **execution_type** | `Agent` + gerador Python (ReportLab, design do emissor) |
| **input** | mensagem do cliente (literal) · aditivo enviado (PDF) · orçamentos com a aba do contrato (R00) e a do aditivo (R01) · projetos contratado × revisado · contrato, se houver |
| **output** | PDF de esclarecimento na identidade da contratada · lista interna de pendências (só para o operador) · `state.json` |
| **implementação de referência** | `data/projects/reforma-cliente-a-2703/reports/aditivo01/` (`figs.py`, `esclarecimento.py` com `trava()`); insumos em `$MVC_BIBLIOTECA/projetos/gran-alpha-2703-2603-aditivo01/` |

## Regra-mãe

1. **Responder ao que o cliente perguntou, no nível de abertura que ele já recebeu.** O documento não abre composição
   (material × mão de obra, custo de mercado, "ordem de grandeza") que o contrato e o aditivo não abriram (R35.10).
2. **Reconhecer a nossa falha quando houver** (no Obra G, o aditivo mostrou "vb → vb" sem dizer que o ponto novo era
   só mão de obra). Credibilidade vem de admitir o que é nosso e sustentar o que não é.
3. **O documento não opina sobre o valor de fechamento** a menos que o operador peça a proposta.

## Fluxo

### F0 — Abertura
Ler a mensagem do cliente literalmente e listar cada item contestado: valor por unidade, argumento do cliente, cláusula ou
verba citada. Confirmar com o operador o objetivo (só esclarecer × esclarecer e propor) e o emissor.

### F1 — Fontes
1. Conferir que **cada arquivo é desta obra**: na pasta do Obra G havia a planilha de outra obra (RO20260002, apto
   2003) — R35.11, R15.1.
2. Orçamento: mapear colunas antes de ler (R17.8); aba do contrato (R00) × aba do aditivo (R01).
3. Projeto contratado × revisado, recortado por item (pymupdf com `annots=False`). Carimbo ou anotação interna do operador
   (Obra G: "NÃO APROVADO") fica fora das figuras e vira pergunta ao operador.
4. Contrato: se não for encontrado, declarar a premissa no texto interno ("Grupo 4" tratado como a etapa de Instalações
   Hidráulicas do R00) e confirmar com o operador.

### F2 — Análise por item
Para cada item: **o que o contrato remunerou** (verba, quantidade, se é só mão de obra) · **o que mudou no projeto**
(figura lado a lado R00 × R02, tabela ponto a ponto quando há vários) · **conclusão** (procede / falha nossa de
apresentação / não procede). A composição interna serve à análise; ao cliente vai só a conclusão e a evidência do projeto.

### F3 — Conferência do cálculo do cliente
Reproduzir a conta dele com o critério do contrato (no Obra G: BDI sobre o custo direto, NF sobre o subtotal com BDI,
arredondamento a cada etapa) e dizer se confere. **Todo valor sai de cálculo no gerador, com `assert`** — nada digitado
(R35.5, R17.12, R17.13).

### F4 — Proposta (só a pedido do operador)
1. **Fazer a conta antes de escrever.** Se o alvo não é alcançável com a alavanca pedida, mostrar ao operador a tabela de
   cenários e o limite (Obra G: R$ 11.500 só com BDI de −1,0 %; BDI zero dá R$ 11.619,04) — R16.7.
2. Mostrar a proposta contra o aditivo enviado, contra o cálculo do cliente e contra o valor sugerido por ele.
3. Decisões de arredondamento ou de margem residual voltam ao operador, com os valores (BDI 1 / 3 / 5 %).

### F5 — Documento
Esqueleto de `esclarecimento.py`: capa (com faixa da proposta, se houver) · **1** Como analisamos · **2…n** uma seção por
item contestado · Conferência do cálculo apresentado · Nossa proposta (se houver) · Em resumo, com assinatura (responsável
técnico e responsável pela disciplina). Ralo, ponto ou verba: dizer o que o aditivo considera e por quê, em uma frase
(Obra G: *"R$ 50 por ralo para cobrir a troca dos acabamentos, que não estavam previstos no contrato"*).

**Não vai ao cliente:** ordem de grandeza de custo, R$ por ponto, abertura material × mão de obra que o aditivo não abriu,
pendências internas (descrição divergente no orçamento, título errado de planilha), carimbos do operador.

### F6 — Validar e entregar
1. `trava()` passa; pdfplumber sem token proibido (os removidos a pedido do operador entram na lista de proibidos da obra).
2. Conferência por imagem: linha de total com texto legível (no Obra G saiu texto escuro sobre fundo escuro), frase da
   capa sem encostar no valor (R35.8).
3. Salvar em `04 - Aditivos/` de cada unidade. Arquivo aberto no leitor do Windows ou conteúdo novo → revisão nova (R35.3).
4. Resposta ao operador: o que o documento conclui por item, a falha nossa reconhecida, as decisões que são dele e a lista
   interna de pendências.

## Acceptance Criteria
- [ ] Cada item contestado tem seção própria com evidência do projeto e conclusão
- [ ] Nenhuma composição ou custo de mercado aberto além do que o contrato/aditivo já abriu
- [ ] Cálculo do cliente reproduzido; todos os valores do documento derivados e travados por `assert`
- [ ] Proposta só a pedido; alvo inalcançável comunicado ao operador antes de escrever
- [ ] Pendências internas e carimbos fora do documento, listados para o operador
- [ ] Conferência por texto e por imagem limpa; revisão nova para conteúdo novo
