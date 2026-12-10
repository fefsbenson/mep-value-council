# Gerar proposta comercial — obra única ou pacote

**Task ID:** `gerar-proposta`
**Versão:** 2.0 — 30/11/2026 (reestruturação 4.2: une a `gerar-proposta.md` antiga e a `gerar-proposta-pacote.md`)
**Comando:** `*gerar-proposta`
**Coordena:** `@council-chief` · **Lê as pranchas para o porte:** agente isolado (R8.1) · **Crava o preço:** o operador (R15.5)
**Origem:** `data/AUDITORIA-AGENTES-TASKS.md`, fusão 3. As duas tasks antigas se contradizem sobre quem gera a proposta
oficial. Esta task descreve as duas rotas e deixa a escolha com o operador (seção no fim).

## Para que serve
Gerar a proposta comercial em PDF, na marca configurada (levantamento, consultoria, análise crítica, EAP avulsa), pronta para envio e
registrada no pipeline comercial. Duas variantes:
- **Obra única:** uma obra ou serviço.
- **Pacote:** N obras num PDF, com o valor de cada uma e a oferta de pacote fechado contra a soma avulsa.
Laudo e relatório técnico não são proposta: vão pela skill `mvc-relatorio-tecnico` (R13.1).

## Entradas
- Pedido do cliente: e-mail, pranchas ou planilha de EAP/orçamento.
- Dados que o operador confirma, sem os quais nada se escreve (R9.1, R6.3): cliente, destinatário (nome e cargo, perguntados
  na primeira sessão e nunca copiados de outro cliente), obra com a grafia do carimbo, escopo (ELE/HID/consultoria/análise),
  valor, prazo e se é anteprojeto.
- Lições: `python3 scripts/licoes.py pacote --fase proposta` e `python3 scripts/licoes.py regra R15.2 R15.5 R15.7 R15.8 R15.9
  R48.1 R48.2 R48.7 R48.8`.
- `data/pipeline-comercial.md` (propostas em jogo) e o `state.json` da obra.

## Regras comuns às duas variantes
- **Não inventar** cliente, valor, obra, cargo ou norma. O que faltar se pergunta (R9.1).
- **Preço:** a squad calcula e sugere, o operador crava (R15.5). Quando o escopo difere da âncora, decompor a taxa (R15.2).
  Para um destinatário que já recebeu outra proposta, comparar a razão de índice com a razão de preço antes de emitir
  (R15.10). Todo valor sai de cálculo no gerador, com `assert`, e nunca é digitado (R35.5).
- **Bônus de reengenharias** sem custo em toda proposta de levantamento (R15.8). A redação é condicional ("caso existam"),
  com a ressalva de transparência quando não houver oportunidade. O termo é "reengenharias", nunca "engenharias de valor".
- **Nome do arquivo:** `{TNK} - {Obra} - R{rev}.pdf` (R15.7); R00 na primeira emissão.
- **Numeração TNK-AAAAMM-NNN:** a seguinte à última usada; conferir com `grep -rhoE "TNK-[0-9]{6}-[0-9]{3}" data/projects
  data/pipeline-comercial.md | sort -u | tail` e na pasta de propostas do drive. Não repetir.
- **O achado da leitura do projeto** dimensiona o escopo e fica na ficha interna; não vai à proposta sem pedido (R48.2).
- **Anteprojeto:** a "Observação de Atenção" (taxa de revisão só se o cliente optar por refazer no executivo) fica.
- **Revisão de proposta:** gerador novo ao lado do anterior; o PDF da revisão anterior fica intacto, com o md5 conferido
  antes e depois (R48.7).
- **Texto justificado** em todos os parágrafos.
- **Assinaturas:** contratante e operador, só (decisão do operador, 01/12/2026, R62.3). O Sócio R não assina proposta da
  empresa; o `validar_proposta.py` reprova o PDF em que o nome dele aparecer. Gerador antigo copiado como base traz as
  três assinaturas: tirar.
- **Projeto autoral:** quando a squad gera o projeto, com uso forte de IA e tempo dedicado do operador, o preço parte do
  custo medido (tempo do operador, API equivalente por `scripts/custo-api.py`, ART e imposto) e vai ao operador em três
  preços (R62.1, R62.2). Vale para toda proposta deste tipo (decisão do operador, 01/12/2026, DO-116); a hora e os dias se
  confirmam com ele a cada proposta.

## Passos — obra única
1. **Inventário do projeto (R48.1):** `pdftotext -layout` das pranchas e um agente isolado que devolve unidades, quadros,
   circuitos e sistemas. Esse inventário dimensiona o escopo e os dias. Fica em `data/projects/<obra>/proposta/INVENTARIO.md`.
2. **Confirmar com o operador:** destinatário, escopo, valor, prazo e observação de anteprojeto.
3. **Gerar** por uma das duas rotas (ver a seção final). Gerador e PDF ficam em `data/projects/<obra>/proposta/`.
   - Rota squad: editar o bloco CONFIG de `scripts/gerar-proposta.py` e rodar
     `RTP_WORK=<pasta de trabalho> python scripts/gerar-proposta.py`.
     O PDF sai em `<RTP_WORK>/out/`.
   - Rota skill: copiar `.claude/skills/mvc-proposta-tecnica/TEMPLATES/proposta_v2_referencia.py` para
     `proposta/gerar_<NNN>_R00.py` e trocar metadados, valores e conteúdo, sem reescrever as primitivas.
4. **Validar** (abaixo) e olhar as páginas em imagem.
5. **Entregar:** copiar o PDF para a pasta da obra, em `01 - Proposta/`, sem sobrescrever revisão anterior. Oferecer o
   e-mail de envio, profissional, com "Bom dia," ou "Boa tarde,", nunca "Olá".
6. **Registrar:** linha vigente em `data/pipeline-comercial.md` e histórico no `state.json` da obra.

## Passos — pacote
1. **Porte de cada obra** por agentes isolados (R8.1): torres, pavimentos, unidades, sistemas e fase (anteprojeto ou
   executivo). Um `porte-<obra>.md` por obra.
2. **Índice de complexidade** (`data/projects/construtora-v-4projetos/matriz-precificacao.md`): D1 volume 0,30;
   D2 fragmentação 0,25; D3 repetição inversa 0,20; D4 sistemas 0,15; D5 fase e padrão 0,10. O D5 fica neutralizado, com a
   nota do executivo para todas as obras: anteprojeto vira observação, não preço (R15.3). A curva é achatada (^0,65) e
   ancorada num preço real do cliente quando existe. A EAP vai embutida no valor de cada obra ou à parte, como o operador
   disser.
3. **Confirmar com o operador:** curva, EAP, oferta de pacote (desconto sobre a soma avulsa), destinatário e prazo.
4. **Gerar** (rota squad): preencher o bloco CONFIG de `scripts/gerar-proposta-pacote.py` e rodar com
   `python` ou `.claude/skills/mvc-proposta-tecnica/.venv/bin/python`. A página 4 (condições
   e assinaturas) precisa terminar acima do rodapé.
5. **Validar, entregar e registrar** como na obra única, com o `state.json` do lote.

## Validação (as duas variantes)
- Rodar `python .claude/skills/mvc-proposta-tecnica/TEMPLATES/validar_proposta.py "<pdf>"
  --num TNK-AAAAMM-NNN --rev Rxx --valores "R$ X:N;..." --proibidos "<valores e prazos da revisão anterior>"
  --presentes "<destinatário>"`.
- O validador confere margem de 22 mm, rodapé, sobreposição, valores esperados, termos proibidos (inclui "operador",
  "Claude", "(cid:", "Olá") e glifos quebrados. Sai com código 1 se algo falhar.
- Depois, as páginas em imagem (`pdftoppm -r 80`), lidas por agente isolado.
- Os geradores da squad (`gerar-proposta.py`, `gerar-proposta-pacote.py`) pedem a mesma conferência: 0 palavra fora da
  margem e 0 `(cid:`, `<b>`, `<br`.

## Portões
- **Brief do agente de porte e inventário:** leva `licoes.py pacote --fase proposta`.
- **Texto ao cliente:** `validar_proposta.py` com `--proibidos`. O `scripts/sanidade-texto.py` só lê planilhas
  `Levantamento - *.xlsx` e não cobre o PDF da proposta.
- **Pasta da obra:** o `scripts/portao.py` exige planilhas de levantamento e não se aplica à proposta. O portão aqui é o
  validador limpo, a página vista em imagem e a revisão anterior intacta (R48.7).
- **Job longo:** geração de PDF de proposta é curta; `scripts/job.py` só entra se ela passar a demorar.
- **Mudança de preço ou escopo depois de enviada:** é revisão nova (R+1), com a ordem do operador escrita no `state.json`.

## Implementação de referência
- **Geradores da squad:** `scripts/gerar-proposta.py` (obra única, 5 páginas, v1 sobre o `proposta_base.py` da skill) e
  `scripts/gerar-proposta-pacote.py` (pacote, 4 páginas). O logo vem da marca configurada (`marca/marca.yaml`, `/mvc-configurar-marca`).
- **Obra única:** `data/projects/construtora-i-obra-p/reports/gerar_construtorai.py` (3 propostas, R$ 10 mil cada, função `bonus_box`)
  e `data/projects/construtora-i-obra-p/SESSAO-2026-07-24.md`.
- **Variante com pacotes por fase:** `data/projects/reforma-cliente-a-2703/reports/_base.py` (cópia do gerador oficial) e
  `gerar_clientea.py` (TNK-202609-065, 6 páginas, saída em `reports/out/`).
- **Pacote:** `data/projects/construtora-v-4projetos/`: `matriz-precificacao.md`, `porte-*.md`, `oferta-pacote.md`,
  `proposta_construtorac_pacote_GERADOR.py`, `proposta_construtorac_pacote_R01_GERADOR.py`, `TNK-202607-061 - Pacote Construtora C Construtora V
  (5 empreendimentos) - R01.pdf`, `email-envio-rafaela.md` e `state.json`.
- **Padrão Visual v2, pela skill:** `data/projects/obra-l2/proposta/` (`INVENTARIO.md`, `gerar_088_R00.py` a
  `gerar_088_R03.py`, `validar_088_R01.py`).

## Decisão do operador em aberto: geradora oficial
As tasks antigas dizem coisas opostas, e as duas rotas estão em uso. Esta task não escolhe.
| | Rota squad | Rota skill `mvc-proposta-tecnica` |
|---|---|---|
| Quem diz que é a oficial | R15.9 e a `gerar-proposta.md` antiga ("decisão 2026-07-24") | `gerar-proposta-pacote.md` antiga ("para uma única obra, prefira a skill") e R48.8 ("toda proposta nova parte de `proposta_v2_referencia.py`", 10/11/2026) |
| O que gera | `scripts/gerar-proposta.py`: obra única, 5 páginas, Padrão v1, com observação, oferta de pacote e bônus; `scripts/gerar-proposta-pacote.py`: N obras, 4 páginas | entrevista estruturada e PDF no Padrão Visual v2: 4 páginas na proposta simples, 8 na proposta com plano, etapas e opções |
| Validação | pdfplumber à mão | `TEMPLATES/validar_proposta.py` |
| Uso recente | 2703 (09/2026, cópia local), Construtora I (07/2026), pacote Construtora C (07–08/2026) | Obra L2 TNK-202611-088 R00–R03 (11/2026) |
| Pacote multi-obra | tem gerador próprio | sem gerador de pacote |
A pergunta ao operador: qual rota é a oficial para obra única; se o pacote passa ao Padrão v2; e se o gerador da squad
passa a importar o da skill, em vez de copiá-lo (R28.11). Até a resposta, cada proposta segue a rota que ele indicar.

## Pronto quando
- O PDF foi gerado com o nome no padrão, o validador saiu limpo e as páginas foram vistas em imagem.
- A revisão anterior está intacta, o PDF foi copiado para a pasta da obra, e o pipeline comercial e o `state.json`
  foram atualizados.
- O e-mail de envio foi redigido, ou a entrega foi feita como o operador pediu.
