# Estudo de caso — Laudo de Continuidade Elétrica do SPDA · Instituição C

**Tipo:** Laudo Técnico de Continuidade Elétrica do SPDA · **Origem:** HTML semântico
(Fluxo A) · **Saída:** 21 páginas · **Código:** ABC-AAAAMM-001.

## Contexto
Ensaio de continuidade elétrica do SPDA de 4 edificações de um campus (Salas de Aula,
Quadra, Guarita, Reservatório), 17 pontos medidos com miliohmímetro digital. Herdou
metadados de um laudo anterior do mesmo campus (obra, CNO, contratante, executante, RT).
Primeiro laudo a exercitar os renderers de foto.

## Estrutura (12 seções + registro fotográfico)
Objetivo (key-question + info-box) · Dados (tabela + metric-cards) · Descrição do SPDA
(tabela com citações literais do projeto) · Normas e critério ancorado (tabela + calc-block
de conversão mΩ↔Ω) · Metodologia (lista numerada + info-box do método Kelvin) · Instrumento
(tabela + success-box de calibração) · Registro das medições (4 tabelas por edificação, coluna
"Situação" colorida + 2 calc-blocks de sanidade) · Análise de conformidade (tabela status +
success-box + attention-box do ponto de oxidação) · Registro fotográfico (photo + photo-grid) ·
Conclusão · Limitações.

## Componentes de foto
- `photo` — foto única centralizada em card, legenda abaixo. Usada para o equipamento.
- `photo-grid` `data-cols="2"` — display do instrumento + ponto físico lado a lado, por medição.
- 47 fotos, pré-reduzidas a ≤900px/JPG q82 com `ImageOps.exif_transpose` (displays vinham
  girados 90°). `data-src` relativo à pasta de `RTP_PHOTOS`.

## Decisões de design
- Só as cores da marca; sem logo de parceria (`logo_parceiro_src` vazio).
- Símbolos `Ω`/`mΩ` são WinAnsi e renderizam no Helvetica (não viram `(cid:)`); `↔`/`≤`/setas
  não — escrever "e"/"<=" no HTML-fonte ou deixar `sanitize_glyphs` tratar.
- Critério de aceitação ANCORADO em boa prática (≤1 Ω/descida; ≤0,2 Ω/conjunto), porque nem a
  NBR 5419-3 nem o projeto fixam valor numérico. Folga demonstrada por calc-block (pior ponto
  12,7 mΩ vs limite 1.000 mΩ = ~79×).

## Conteúdo que exigiu confirmação do operador (NUNCA assumir)
Critério de aceitação (ancorado vs descritivo), tratamento de divergência entre projeto e
campo, inclusão de edificação fora da prancha fornecida, datas de ensaio/emissão, vigência da
calibração (citada sem cravar datas), presença de ART.

## Validação
0 `(cid:)`, 0 glifos proibidos, 0 títulos órfãos (pdfplumber). Regenerado pelo gerador do
fluxo A (idêntico, 21 páginas).
