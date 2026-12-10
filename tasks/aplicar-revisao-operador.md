# Aplicar a revisão do operador — da anotação à R+1 e ao placar

**Task ID:** `aplicar-revisao-operador`
**Versão:** 1.0 — 30/11/2026 (reestruturação 4.2; sai dos fluxos já rodados no Obra U R01 → R02 e no Obra P2 R00 → R01)
**Comando:** `*aplicar-revisao-operador`
**Coordena:** `@council-chief` · **Lê PDF anotado e prancha:** agente isolado (R8.1) · **Decide:** o operador (R16.4)
**Origem:** `data/AUDITORIA-AGENTES-TASKS.md`, "O que falta": a revisão do operador era aplicada só por brief de obra.

## Para que serve
O operador devolve uma entrega revisada: o PDF anotado (análise crítica, relatório de reengenharias), os comentários nas
planilhas e as edições que ele fez direto nelas. Esta task transforma cada pedido em uma linha rastreável, aplica tudo com a
régua única, gera a R+1 pela cadeia de geração, responde item a item e mede a entrega no placar. Não é reanálise: aplica-se
o que ele marcou (R16.1). O que a squad estender por analogia vira proposta para ele marcar, e nunca sai sozinho (R58.9).

## Entradas
- Os arquivos que o operador devolveu, copiados sem alteração para `data/projects/<obra>/revisao-operador-<rev>/entrada/`.
  São fonte congelada: lê-se o valor gravado pelo Excel (data_only) e nunca se regrava por cima (R50.3).
- A nossa emissão da mesma revisão (planilhas e PDF), para a comparação.
- A cadeia de geração da revisão: gerador das planilhas, `build.py`, `textos.py`, `meta.py`, `fontes/` (crivo, decisões).
- Lições: `python3 scripts/licoes.py pacote --fase revisao` e `python3 scripts/licoes.py regra R58.9 R61.2 R58.10 R50.1
  R50.3 R57.6`; decisões já tomadas em outras obras: `python3 scripts/licoes.py decisoes "<termos>"`.

## Passos
1. **Anotações do PDF.** É job do coordenador (R57.4), um PDF por chamada (análise e reengenharias em pastas separadas):
   `python3 scripts/job.py rodar --obra <obra> --nome anotacoes-<rev> --dono coordenador --timeout 600 --
   python scripts/pdf-anotacoes-extrair.py <PDF_ANOTADO> <PASTA>/analise`
   A saída é `anotacoes.json`, com página, tipo, comentário literal, texto marcado, cartão mais próximo e recorte em
   `recortes/`. O script precisa do PyMuPDF, que está no ambiente Python do pacote. Depois, `job.py recebido`.
2. **Comentários e edições das planilhas (R50.1).** Os comentários se leem com openpyxl (`cell.comment`), aba a aba. As
   edições se leem célula a célula com `python scripts/xlsx-diff-celulas.py NOSSA.xlsx
   OPERADOR.xlsx`, que mostra valores, abas a mais ou a menos e colunas ocultas. Para cada aba ou coluna apagada, conferir
   na lista mestra o que ela é e avisar no ato se o que saiu é escopo real.
3. **Índice de pedidos (R58.10):** `REVISAO-OPERADOR-<rev>.md`, com uma linha por pedido:
   - **A** (PDF): nº, página, trecho marcado e pedido literal;
   - **B** (comentários): planilha, aba, célula e texto literal;
   - **C** (edições): o que ele mudou e onde.
   No topo vão o recado geral do operador e os padrões que valem como critério. Marcação sem nota segue a nota do par. O
   total A + B + C fecha com o que foi extraído: nada se perde.
4. **Decisão de cada linha, pela régua única (R58.9 e R61.2).**
   - SAI, com a marca do operador: representação ou artefato de CAD, lista do projetista × desenho, consumível, revisão
     superada, escolha legítima do projetista e o nosso erro de leitura.
   - FICA, como confirmação: contradição entre documentos construtivos, dado que nenhum documento dá, remissão à folha
     errada e documento citado que não existe. A premissa resolve a quantidade, mas não apaga a divergência.
   - Cartão só sai com `decisao` = id da linha (A07, B12, r23). O que a squad estende por analogia aos cartões que ele não
     marcou vai à página como "tirar (recomendado) / manter".
   - Rodar o crivo: `python3 scripts/analise-critica-crivo.py crivo.json` (código 1 = há erro). A discordância vira
     pergunta, com o bloco alternativo pronto (R16.4).
   - Registrar em `DECISOES-R<n+1>.md`: código antigo, código novo, decisão (ajustado, excluído, cancelado após verificação,
     mantido após verificação, fundido ou novo), motivo, anotação e regra.
5. **Página com prova**, quando sobra decisão dele: o que saiu por analogia, as discordâncias e as perguntas. Cada cartão leva
   o recorte do projeto, o código completo da prancha e o antes × depois. Conferir o `index.html` BAIXADO com
   `python3 scripts/pagina-validacao-conferir.py index.html PASTA_IMAGENS [--processo s04,s22]`. As respostas dele voltam do
   banco da página como `DECISOES-OPERADOR-<rev>.json` e entram no índice.
6. **Lote único de correções (R57.6).** Quantidade, descrição e preço vão para um `lote_<rev>.py`/`.json` aplicado de uma vez:
   frente dona → preços → integrador → documento. Instrução que muda fronteira, quantidade ou preço de uma frente vira ordem:
   `python3 scripts/ordem.py nova --obra <obra> --para <frente> --assunto <assunto> --arquivo X.md`. A frente grava o
   `recibo`, e o integrador roda `ordem.py conferir --obra <obra>` antes de integrar.
7. **R+1 pela cadeia de geração**, nunca remendo no arquivo do operador. Antes de mexer, guardar `*.antes-r<n+1>` de cada
   gerador. Planilhas, documento único, checklist e EAP saem todos na nova revisão. As edições C entram nos geradores (aba
   vazia que não nasce, sufixo fora do cabeçalho, consideração apagada e renumerada). Excel e PDF rodam por `scripts/job.py`.
8. **Resposta item a item:** `RESPOSTA-R<n+1>.md`. Cada linha do índice com a escolha dele e o que foi feito, com o arquivo,
   a aba, a linha e a página; o total antes × depois por planilha e na EAP; as perguntas abertas com recomendação; o que vai
   ao cliente como provisório.
9. **Placar.** A entrega medida é a revisão que ele leu (ex.: "Obra U R01"), não a R+1.
   - Itens: `python3 scripts/placar.py itens <PASTA_PLANILHAS>`. Cartões: contar no documento revisado.
   - Registrar: `placar.py registrar --obra <obra> --entrega "<Obra> Rxx" --data AAAA-MM-DD --itens N --cartoes N
     --planilha N --analise N --fonte "<arquivo: contagem A/B/C>"`.
   - Classificar cada linha num `CLASSIFICACAO-PLACAR.md`, com a lista de ids por tipo, e gravar com `placar.py classificar
     --obra <obra> --entrega "<Obra> Rxx" --tipos erro_nosso=N,criterio_novo=N,repetido=N,decisao_produto=N,preferencia_texto=N`.
     | Tipo | Quando | Conta? |
     |---|---|---|
     | erro_nosso | leitura ou prova nossa errada | sim |
     | repetido | regra ou decisão anterior à entrega, violada de novo (citar o id) | sim |
     | criterio_novo | régua nova do operador | só se repetir |
     | decisao_produto | escolha de escopo, produto ou espera | não |
     | preferencia_texto | forma de escrever | não |
   - Conferir com `placar.py ver`.
10. **Memória.**
    - Cada `criterio_novo` e cada `repetido` relevante viram regra em `data/lessons-learned.md`, na categoria da obra, com
      a obra e a data, o porquê e o mecanismo. Depois, `python3 scripts/licoes.py indice`.
    - Cada decisão do operador que vale para outras obras vira uma linha em `data/decisoes-operador.jsonl` (`id` DO-NNN
      seguinte, `data`, `obra`, `tema`, `frase` literal, `escopo`, `decisao` e `fonte`). Conferir com
      `licoes.py decisoes "<termos>"`.
    - A trava criada na obra vira script em `scripts/` (R61.1).

## Portões
- **Crivo:** `analise-critica-crivo.py` sem erro antes do lote; nenhum cartão retirado sem `decisao`.
- **Página conferida:** `pagina-validacao-conferir.py` limpo antes de mandar o link.
- **Ordens:** `ordem.py conferir --obra <obra>` sem ERRO antes de integrar.
- **Job longo:** `job.py estado --obra <obra>` sem job terminado e não recebido.
- **Brief de frente:** leva `licoes.py pacote --fase revisao --disciplina <d>`.
- **Texto ao cliente:** `python3 scripts/sanidade-texto.py <PASTA_PLANILHAS> --termos "<outras obras>"` com 0 ERRO.
- **Antes de copiar para a pasta da obra:** `python3 scripts/portao.py --obra <obra> --revisao R<n+1> --planilhas <PASTA>
  --pdf <DOC.pdf> --crivo crivo.json [--pagina index.html --imagens <PASTA>] --recontagem <conferencia.md>`. Sai só o
  arquivo que tem selo.

## Implementação de referência
- **Obra U, análise R01 → R02 (26/11/2026):**
  - `data/projects/obra-u/revisao-operador-2611/`: `extrair_anotacoes.py` (origem do script da squad);
    `analise/anotacoes.json` (56) com `analise/recortes/`; `reeng/anotacoes.json` (5); `CLASSIFICACAO-PLACAR.md`.
  - `data/projects/obra-u/reports/analise-unica-r00/`: `DECISOES-R02.md` (gerado por `decisoes_md.py` a partir de
    `fontes/decisoes_r02.py`), `fontes/mapa_cartoes.json` e os geradores `*.antes-r02`.
- **Obra P2, R00 → R01 (23 a 28/11/2026):** `data/projects/construtora-i-obra-p/revisao-operador-r00/`.
  - `REVISAO-OPERADOR-R00.md`: índice A 63, B 27 e C 14, com o recado do operador; os arquivos dele estão em `entrada/`.
  - `BRIEFING-APLICAR.md`: aplicar a validação pela cadeia de geração.
  - `DECISOES-OPERADOR-R01.json`, `lote_r01.py`, `RESPOSTA-FINAL-R01.md`, `FECHADO-R01.md` e `CLASSIFICACAO-PLACAR.md`.
  - O crivo da obra está em `data/projects/construtora-i-obra-p/reports/analise-unica-r00/fontes/crivo.py`.
- **Placar:** `data/placar-qualidade.csv`, com as linhas Obra P2 R00 e Obra U R01.

## Erros que esta task existe para evitar
- **Obra U R02:** 103 cartões tirados por analogia, que o operador não tinha visto.
- **Obra P2 R01:** 51 cartões tirados sem a marca dele; 19 voltaram (43 %).
- **R50.1:** a coluna apagada era a planta do reservatório inferior, com os quadros das bombas (R$ 19.460).

## Pronto quando
- Toda linha do índice tem decisão e "feito em", e o total do índice fecha com o extraído.
- A R+1 saiu da cadeia de geração com selo do portão, e a resposta item a item está escrita.
- O placar está registrado e classificado, com as regras e as decisões gravadas e o índice das lições refeito.
