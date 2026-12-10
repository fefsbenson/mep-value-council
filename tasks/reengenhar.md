# Reengenhar — Reengenharia por Frentes sobre o Levantamento Precificado

**Task ID:** `reengenhar`
**Version:** 1.0 — 30/11/2026 (escrita a partir do que Obra U, Obra P2, Obra D e Obra V rodaram de fato)
**Comando:** `*reengenhar`
**Dono técnico:** `@value-engineer` (frentes e conferente) · **Coordena:** `@council-chief`
**Origem:** auditoria 4.3 (`data/AUDITORIA-AGENTES-TASKS.md`). O fluxo só existia em brief de obra. Esta task substitui
`analyze-discipline`, `value-analysis` e `save-reengineering`, que não têm uso em nenhuma das 28 obras.
**Depois desta:** `tasks/validar-reengenharias.md` → `tasks/generate-report.md`.

## Para que serve
Achar e provar reduções de custo de **material** sobre o levantamento já conferido e precificado, uma frente por disciplina,
com quantidade e preço tirados da base da obra, e não de estimativa. A reengenharia entra **depois** do levantamento e da análise
crítica (decisão do operador de 16/11: "Reengenharias apenas após os levantamentos junto com a análise crítica"). O método da casa
é a Categoria 22 (método Obra A), com as Categorias 10, 46, 49, 56 e 57.

## Entradas
- Levantamento R00 (ou R+1) **conferido e precificado**: `levantamento/<rev>/<frente>/itens.json` (e `cabos_*.json`), preços em
  `levantamento/<rev>/precos/**/precos_itens.json` (quadros em `precos_quadros.json`, cabos em `precos_cabos.json`).
- Análise crítica da mesma revisão (os cartões não se repetem como RE) e `building.yaml` da obra.
- Decisões e premissas que não se reabrem: `DECISOES-DUVIDAS.yaml`, `DECISOES-PENDENTES.md` e o CHECKPOINT do levantamento.
- `data/reengineering-catalog.md` (H-P por disciplina, HVAC e armadilhas) e o arsenal da cliente (validações anteriores).
- Decisões do operador entre obras: `python3 scripts/licoes.py decisoes "<tema>"`.

## Passos
1. **Pasta e estado.** Criar `reeng/` na obra com `CHECKPOINT-REENG.md`, com as etapas desta task e o bloco "RETOMAR AQUI". Na
   retomada depois do limite de uso: `python3 scripts/retomar.py OBRA` e `python3 scripts/estado.py OBRA`.
2. **Brief comum** `reeng/BRIEF-AGENTES.md`, de uma página por seção (molde: `obra-u/reeng/BRIEF-AGENTES.md`):
   - §0 O que é diferente aqui:
     - quantidade REAL (frente · item · qtd) e preço REAL da base;
     - Delta R$ = (qtd hoje × preço hoje) − (qtd proposta × preço proposto), positivo = economia, com o sinal lido pela
       legenda (R57.8). Faixa → o total usa o MÍNIMO;
     - item novo sem preço → "precisa de preço", com a especificação exata;
     - tipos: RE · AL-novo (conformidade nova, vai à análise crítica) · CI (erro do NOSSO levantamento, vai ao lote) ·
       NOVA (ideia não verificada) · CONF (pergunta que muda valor).
   - §1 Fatos do empreendimento: praça, concessionárias, porte e escopo de valores (só material, R5.2).
   - §2 Arquivos: pranchas somente leitura, imagem só em recorte (R8.1), decisões que não se reabrem, histórico da cliente (R22.1).
   - §3 Regras de evidência: a seção 3 de `obra-v/reeng/BRIEF-AGENTES.md`, mais R46.2, R46.3, R49.5, R49.6, R56.13,
     R56.14, R57.1, R57.5 e R57.7.
   - §4 Formato de retorno fixo (abaixo). §5 Frentes e fronteiras. §6 Ambiente (job longo em segundo plano, R57.4).
   - Nenhum texto de RE cita outra obra (R57.3): o que um dia vai ao cliente parte do pressuposto de que ele nunca viu nada.
3. **Catálogo e arsenal.** Cada frente cruza um a um os padrões da sua disciplina no catálogo e no arsenal histórico, com
   veredito contra ESTE projeto: aplicável / incorporada (cite) / N/A / não verificável (falta o quê) / descartada. O que o
   operador descartou não volta sem fato novo (ex.: R56.17, prumada única cozinha + serviço).
4. **Frentes, uma por disciplina e cada uma com agente novo** (R61.3). Padrão: RE-ELE (elétrica, telecom, SPDA, cabos, quadros,
   entrada, FV), RE-HID (água fria e quente, esgoto, pluvial, piscinas), RE-PCI-GAS (hidrante, sprinkler, alarme, emergência,
   gás), RE-CLI (climatização e exaustão) e, **depois das outras**, RE-CROSS (entre disciplinas e implantação). Cada brief de
   frente leva o pacote colado: `python3 scripts/licoes.py pacote --fase reengenharia --disciplina D` (D = eletrica ·
   hidraulica e esgoto · incendio e gas · climatizacao · geral para a CROSS).
   - Saída da frente: `reeng/agentes/<FRENTE>.md`, mais `<FRENTE>.progresso.md` a cada etapa e os recortes em
     `reeng/recortes/<frente>-<id>-<descricao>.jpg` (limpos, ≤ 1.600 px).
   - Ao coordenador volta só o resumo: até 800 palavras, com as candidatas (id · tipo · título · status · confiança · R$) e as
     3 mais fortes.
5. **`_calc.py` com asserts = fonte única dos valores.** Cada frente grava `reeng/agentes/<FRENTE>_calc.py` → `<FRENTE>_calc.json`.
   O script lê a base de itens e de preços, confere por `assert` a quantidade e o preço de cada linha "hoje" e o código SINAPI de
   cada preço novo, calcula `hoje`, `proposta`, `delta_min` e `delta_max` e grava o JSON. Todo R$ do `.md` sai do JSON; nenhum
   número digitado. Quando o valor pesa, são dois caminhos independentes (R2.1). Molde: `obra-u/reeng/agentes/RE-HID_calc.py`.
6. **Croquis (R56.16).** A RE que muda rota, posição ou agrupamento leva croqui: recorte da prancha com a proposta desenhada
   por cima (linhas e cotas em cor, legenda curta) em `reeng/croquis/<id>.png`, gerado por `<FRENTE>_croquis.py`.
   O croqui é o mínimo para a validação do operador. No relatório e em nota ao cliente, a RE que muda rota, posição ou
   montagem sobe para o nível da R64.1: estudo de alternativas sobre a arquitetura (R64.2), corte em 3D em escala, a proposta
   sobre o corte e as plantas de arquitetura, o detalhe da montagem (R64.4) e a prova da condição no projeto (R64.5), com
   `scripts/eng3d.py` (R64.7). A frente já deixa anotado, no `.md` da RE, as pranchas de arquitetura e o corte que a rota
   atravessa.
7. **Preços dos itens novos** (só o que a base não tem) → `reeng/precos/precos_reeng_<disc>.json` (chave, `preco_unit`,
   `confianca`, `fonte`), pela hierarquia da casa (R31.31). O `_calc.py` relê o JSON. Onde o preço novo muda o delta, a
   frente de preços registra o antes → depois.
8. **Conferente independente** (agente novo, sem ler o raciocínio das frentes). Ele tenta derrubar as 8 maiores por outro caminho:
   recorte da prancha, lista do projetista, tabela de fabricante, SINAPI e conta própria pela norma. Veredito por RE: de pé /
   ajustada (valor ou status) / derrubada.
   - Confere também o sinal, a dupla contagem e as excludentes.
   - Saída: `reeng/CONFERENCIA.md` + `conf/conferencia_calc.py` → `.json`. Os entregáveis das frentes não se alteram.
9. **LOTE-CORRECOES (R57.6).** Todo CI e toda decisão "vira premissa" (R56.14) entram em `reeng/LOTE-CORRECOES.md`, numa tabela
   com # · origem · frente dona · o que muda · efeito R$ · estado.
   - O lote se aplica **uma vez**, no fim, nesta ordem: frente dona → preços → integrador → EAP → documento.
   - Cada mudança de quantidade ou de preço é uma ordem com recibo (`scripts/ordem.py`).
   - Regerar planilha e PDF é job do coordenador (`scripts/job.py`).
10. **Consolidação (R5.2, R4.5).** O montante é **só material**: mão de obra e prazo são informativos e ficam fora do total.
    Separe em blocos que não se misturam (R58.8a):
    - sobre a R00: aplicável × condicional;
    - fora da R00, com o ganho estimado (R56.15);
    - sugestões adicionais (R46.1);
    - fora do total.

    Excludentes entram uma vez. O card que mexe em outra disciplina soma a economia dela (R46.8). AL-novo vai à análise crítica
    R+1. O resultado segue para `validar-reengenharias`.

**Formato de retorno da frente** (fixo): `# <FRENTE> — <obra>` · `## Pranchas lidas (folha · revisão · como leu)` ·
`## Candidatas`, cada uma com `### <FRENTE>-NN · <o que muda, de → para, quanto>` e os campos Tipo · Estado atual ("citação
literal" + folha) · Proposta · Embasamento (norma + item) · Cálculo de sanidade (unidades) · Quantidade REAL e delta físico
(| item | hoje | proposta | qtd | un |) · Delta R$ (material) · Status (aplicável | condicional a quê: projetista da disciplina,
concessionária ou produto) · Confiança A/B/C · Por que o projetista fez assim (R10.2) · Pontos de atenção · Pergunta que
destrava · Cross-impact · Evidência · `## Arsenal histórico` · `## Novas ideias` · `## AL-novo` · `## CI`.

## Portões
- **Pacote de lições** colado no brief de cada frente (`licoes.py pacote`); sem ele, a frente não sai.
- **Ordem com recibo** (`scripts/ordem.py nova|recibo|conferir`) para toda instrução que muda fronteira, quantidade ou preço
  depois de a frente sair (R56.1). O integrador roda `conferir` antes de aplicar o lote.
- **Job longo** (pdftoppm, OCR, regerar planilhas, EAP): `scripts/job.py rodar|esperar|recebido`, nunca dentro do agente (R57.4).
- **Crivo** sobre os AL-novo antes de virarem cartão da análise crítica: `python3 scripts/analise-critica-crivo.py crivo.json`.
- **Planilhas R+1 com o lote aplicado:** `python3 scripts/sanidade-texto.py PASTA --termos "<outras obras>"` (0 ERRO) e
  `python3 scripts/portao.py --obra O --revisao R01 --planilhas PASTA ...` **antes** de copiar para a pasta da obra.
- **Asserts** dos `_calc.py` passando (o script sai com erro se a base mudou) e a conferência feita antes da página.

## Implementação de referência
- Obra U (padrão atual), em `data/projects/obra-u/reeng/`:
  - `BRIEF-AGENTES.md`, `BRIEF-RODADA2.md` e `CHECKPOINT-REENG.md`;
  - `agentes/RE-*.md` e `agentes/RE-*_calc.py`, com `R2-*_croquis.py` para os croquis;
  - `croquis/`, `precos/precos_reeng_*.json`, `CONFERENCIA.md` e `LOTE-CORRECOES.md`.
- Obra P2, em `data/projects/construtora-i-obra-p/reeng-obrap2/`: `BRIEF-AGENTES.md`, `CHECKPOINT-REENG.md`, `CONFERENCIA.md`,
  `conf/conferencia_calc.py` e `LOTE-CORRECOES.md` (CI + AL-novo).
- Regras de evidência e arsenal: `data/projects/obra-v/reeng/BRIEF-AGENTES.md` (seções 3–5) e
  `data/projects/obra-d/reeng/ARSENAL-HISTORICO.md`.
- Catálogo: `data/reengineering-catalog.md`.

## Não fazer
- Repetir cartão da análise crítica como RE, ou chamar de RE o que o projeto já admite (R56.14, R22.15).
- Somar mão de obra, opex ou faixa máxima ao montante; inflar ganho (R4.5).
- Pôr a incorporadora como quem destrava a RE técnica: quem decide é o projetista da disciplina (R56.13).
- Corrigir a planilha na hora em que o CI aparece (vai ao lote) ou lançar frente sem fronteira escrita no brief (R42.13).
