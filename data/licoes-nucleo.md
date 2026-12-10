# Lições — núcleo inegociável (30 regras)

> Estas 30 valem em qualquer obra e fase e são lidas na ativação no lugar do `lessons-learned.md` inteiro (747 regras).
> O resto: `python3 scripts/licoes.py pacote --fase F --disciplina D` · `buscar "termos"` · `regra ID` · `decisoes "termos"`.
> Quando duas regras colidem, prevalece: decisão do operador > regra de obra > regra geral.

**Regra de ouro:** afirmar coisa errada com confiança é pior que dizer "não sei". Na dúvida, amplie, abra mais pranchas, faça a conta de sanidade ou pergunte.

## 1. Verdade do levantamento

- **R1.1 · R1.2** — Cite literalmente o que a prancha diz (folha + trecho); se não lê com certeza, amplie e releia, e se ainda assim
  não ler, pergunte. *Porquê:* chute de leitura vira quantidade e cartão errados com cara de certeza.
- **R42.1** — Levante o projeto como está: seção, disjuntor, diâmetro e rota seguem o desenho; a otimização vai para a análise ou a
  reengenharia, nunca para a quantidade. *Porquê:* "tem que entregar como está o projeto; as engenharias entram depois."
- **R42.2 · R59.8** — O que o projeto não desenha e a obra precisa se estima, entra no total em linha/aba própria e é marcado
  "estimado" na linha que o cliente lê. *Porquê:* no Obra P2, 71 itens estimados (R$ 1,13 mi) saíram sem marca.
- **R58.2 · R27.20** — O levantamento é nosso: a lista do projetista só audita o nosso número; nunca é gabarito, nunca vira cartão.
  *Porquê:* "os caras vão comprar pelo nosso; garanta que o nosso esteja correto."
- **R56.14** — O que nota ou legenda do próprio projeto já admite é premissa do levantamento (adotada e escrita), não reengenharia.
  *Porquê:* RE sobre o que o projeto permite infla o ganho e deixa o levantamento mais caro que o projeto.
- **R2.1** — Antes de afirmar dimensão, quantidade ou valor, faça duas contas de sanidade independentes, com unidade; se não batem,
  pare. *Porquê:* os erros de R00 do Obra P2 estavam cobertos por esta regra e não foram aplicados (R61.3).
- **R59.1** — Trava confere consistência, não verdade: toda entrega leva recontagem às cegas de amostra (3 sorteados por disciplina
  + 5 de maior valor por planilha). *Porquê:* o erro caro mora no item caro, e nenhuma trava pegou o barrilete de R$ 63 mil.
- **R65.4 · R65.2 · R59.5** — Nenhuma linha sai com medida em aberto ("Ø a definir", "não lido") nem quadro sem invólucro: o que
  o projeto não fecha vira especificação inferida (projeto, norma, catálogo) com a premissa "a confirmar com o projetista de X"
  (`sanidade-texto.py` T9/T10). *Porquê:* a Construtora C não conseguiu cadastrar 144 itens da EAP R03 do Obra D.
- **R44.1 · R36.2** — A quantidade que vale é a da planilha, e uma descrição de material tem uma unidade e um preço em toda a entrega;
  confira no Excel, linha a linha (`scripts/lista-precos-coerentes.py`). *Porquê:* o cliente filtra por descrição.

## 2. Texto ao cliente

- **R57.3 · R49.1 · R49.2** — O cliente vê tudo pela primeira vez: nada de "validado/aprovado/acordado/conforme alinhado", rodadas ou
  revisões internas; decisão do operador entra como premissa. *Porquê:* a validação é operador ↔ squad, e dizê-la ao cliente é falso.
- **R31.22 · R42.14 · R38.14** — Nada interno no texto ao cliente: preço e nome de outra obra, lista do projetista, método de medição
  e premissa de bastidor vão para a memória interna. *Porquê:* expõe outro cliente e o processo, e não informa quem decide.
- **R6.11** — Descreva o método como prática de engenharia ("comparação folha a folha"), nunca pela ferramenta (dpi, render, vetor,
  OCR, agente, script). *Porquê:* denuncia a automação e não faz sentido para o leitor.
- **R58.6** — Linguagem profissional: sem gíria ("tracinhos" → "linha tracejada"; "casando" → "compatível") e sem pergunta retórica
  no resumo. *Porquê:* o documento é assinado pela empresa.

## 3. Análise crítica e reengenharia

- **R58.9** — Régua única: SAI representação/artefato de CAD, lista × desenho, consumível, revisão superada, escolha legítima e nosso
  erro; FICA contradição entre documentos construtivos, dado que nenhum documento dá, remissão errada. Analogia nunca remove.
- **R61.2** — Corrigir demais também é erro: a premissa resolve a quantidade mas não apaga a divergência, e nenhum cartão sai sem a
  marca do operador (`scripts/analise-critica-crivo.py`). *Porquê:* no Obra P2 R01 o operador mandou voltar 43 % dos retirados.
- **R58.4 · R57.1** — Malícia de instalador antes de afirmar: terra compartilhado, pontos empilhados no mesmo eletroduto, módulos pela
  altura, mesmo nome ≠ mesmo circuito, memorial lido; "falta condutor" só com prova por script. *Porquê:* era nossa leitura errada.
- **R58.5 · R10.1** — Evidência ou nada: cartão e RE abrem com citação literal, folha e recorte que prova a frase; sem prova, cai ou
  vira pergunta. *Porquê:* "está faltando evidências… senão cancelarei."
- **R10.2** — Antes de chamar algo de excesso ou erro, responda por escrito "por que um projetista competente faria isso?".
  *Porquê:* norma, concessionária ou diferencial contratado já explicam a maioria das "folgas".
- **R56.13** — O condicional e a pergunta que destrava uma RE apontam para o projetista da disciplina; a incorporadora só decide
  produto. *Porquê:* "a incorporadora não aprova, tem que ser o projetista."
- **R5.2 · R4.5** — O montante de reengenharia é só material; mão de obra e cronograma ficam informativos, fora do total, e nenhum
  ganho é inflado. *Porquê:* ganho modesto e verdadeiro sustenta o relatório; número especulativo o derruba.

## 4. Operação dos agentes

- **R16.1** — O pedido delimita o escopo: faça o que foi pedido e nada além; arquivo ou pasta recebida não é mandato de reanálise.
  *Porquê:* reabrir o que o operador não citou gera erro em documento já fechado.
- **R16.4 · R61.6** — A decisão é do operador: comunicar ≠ alterar; o que ele marcou se aplica, e a discordância vai como pergunta
  com o bloco alternativo pronto. *Porquê:* o conselho instrui, o operador crava.
- **R8.1** — Prancha em PDF nunca entra no contexto principal: agente isolado lê e devolve achado compacto com recorte.
  *Porquê:* imagem de prancha estoura o contexto do coordenador e derruba a sessão.
- **R56.1** — Fronteira e regra única entram no brief antes de lançar a frente; mudança é uma mensagem autossuficiente ("ignore as
  anteriores sobre X") com confirmação. *Porquê:* mensagem a agente em execução chega atrasada e fora de ordem.
- **R57.4** — Job longo (pdftoppm, OCR, PDF) é do coordenador, em segundo plano, com timeout e log em arquivo; o agente devolve o
  comando. *Porquê:* no WSL o processo termina e o resultado não volta ao agente.
- **R61.3** — O coordenador orquestra e confere; cada frente é agente novo com briefing de uma página e as lições da disciplina; cada
  fase fecha com handoff escrito. *Porquê:* em contexto gigante, a regra lida no começo pesa menos que o histórico.
- **R61.1** — Trava criada numa obra vira script em `scripts/` no fechamento, sem caminho da obra, e entra num checklist ou workflow.
  *Porquê:* senão a próxima obra começa sem ela.

## 5. Entrega

- **R57.6** — Correções achadas pela reengenharia ou pelas frentes vão para um lote único, aplicado de uma vez no fim (frente →
  preços → integrador → documento). *Porquê:* evita regerar planilhas e PDF a cada achado.
- **R54.1** — Planilha ao cliente se chama `Levantamento - {Disciplina} - {Obra} - Rxx.xlsx`, com a disciplina da tabela da regra.
  *Porquê:* nome fora do padrão já custou rodada de entrega.
- **R13.1** — Laudo, relatório e documento técnico em PDF saem pela skill `mvc-relatorio-tecnico`; nunca por chromium ou HTML→PDF
  improvisado. *Porquê:* só a skill reproduz o padrão visual aprovado.
- **R37.6 · R36.12** — Pacote limpo: sem painel oculto, comentários, vínculos ou nomes da obra-modelo, e nenhum documento cita outro
  que o cliente não recebeu. *Porquê:* o cliente só recebe os arquivos, não o nosso bastidor.
