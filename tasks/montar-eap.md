# Montar EAP de Instalações no Padrão Obra S (Lista Global → Mapa de Rateio → EAP → Perdas → Dashboard)

**Task ID:** `montar-eap`
**Version:** 1.2 — 2026-12-09 (padrão de entrega: EAP R04 do Obra U, DO-140, R65.13)

> **PADRÃO DE ENTREGA (DO-140, R65.13 — vale para toda EAP, nova ou revisão, de qualquer obra).** A EAP sai no formato da EAP R04
> do Obra U acabada pelo operador (`99 - Finalizadas/01 - Construtora C - Obra U/04 - Entregas/4-EAP/EAP - Obra U - R04.xlsx`),
> já pronta, sem edição manual depois. Implementação de referência: `data/projects/obra-a/reports/eap-r02/` (`dados.py` →
> `montar_eap.ps1` → `ux_eap.ps1` → `acabamento_r04.ps1` → `gerar_eap.py`, que roda as travas, a trava de cadastro e as fotos).
> Copie essa pasta para a obra nova e troque só os dados. O Obra S R05 continua sendo a base das abas e tabelas (`montar_eap.ps1`
> abre uma cópia dele); o visual e o acabamento são os do Obra U R04. Gate: foto de cada aba contra o Obra U R04 e contra a revisão
> anterior da obra, olhada antes de entregar (R65.10).
**Comando:** `*montar-eap`
**Origem:** operador (Obra M): "montar a EAP do Obra M conforme a EAP que foi montada para o Obra S, no mesmo
padrão e qualidade" + "tudo que a obra tem que preencher tem que ficar muito claro e destacado".
**Modelo:** `99 - Finalizadas/02 - Construtora C - Obra S/Entrega - Cliente/EAP - Obra S - R05.xlsx` (abas EAP-PADRÃO-Construtora C,
EAP · {obra}, MAPA EAP · RATEIO, LISTA GLOBAL, PERDAS, DASHBOARD GLOBAL, CONSIDERAÇÕES · EXCLUSÕES; tabelas `tbListaGlobal`,
`tbRateio`, `tbPerdas`, `tbPremMO`; painel "EAP confere com a Lista Global").
**Implementação de referência:** `data/projects/obra-a/reports/eap-r02/` (padrão de entrega, R65.13); anteriores, só para consulta: `data/projects/obra-v/reports/eap/` (`dados.py`, `montar_eap.ps1`, `estilo_construtorac.py`, `gerar_eap.py` — 7 locais, design system da Construtora C, R42.15–R42.16); anteriores: `obra-a/reports/eap/`, `obra-m/reports/eap/`.
Regras: Categoria 29, 30 e **R31.27–R31.30, R31.32, R31.33**.

## Perguntas ao operador (uma rodada, com recomendação)
1. **Códigos:** padrão do cliente do modelo adaptado (recomendado) · padrão do cliente desta obra (pedir o modelo) · neutro.
2. **Locais (colunas de rateio):** por grupo de pavimentos (recomendado) · um por pavimento · simplificado.
3. **Mão de obra:** taxa como no modelo · linhas criadas com taxa em branco para a obra.
4. **Perdas e verbas:** perdas por família + verbas gerais · só perdas · material puro.

## Fase 1 — Dados (`dados.py` → `dados_eap.json` → `spec.py`)
- **Lista Global:** cada levantamento precificado (consolidada, uma linha por descrição); cabos pela **lista de compra** do
  memorial (perda embutida = compra ÷ levantado − 1); tubos em barra/rolo com perda embutida da conversão (×1,05/×1,07 +
  arredondamento); verbas. Campos: disciplina, categoria/sistema, especificação, descrição, unid, qtd, preço, ref. origem
  (nome curto `Levantamento {Disciplina} Rxx` + aba + linha, R54.2), família de perda F01–F23, perda embutida.
- **Código EAP por regra** (família de material + descrição + sistema); nunca apontar para linha MANUAL. Linha nova quando o
  padrão não tem (ex.: 10.004.001.007 Barramento Blindado, origem NOVO).
- **Rateio por local** pela quantidade bruta das colunas de prancha (prancha → local); colunas de unidade-tipo pelas unidades
  por pavimento; prumadas, alimentadores, sobras e verbas → itens globais; rateio fecha 100 % (resíduo no maior).
- **Considerações consolidadas** (disciplina, tipo, seção, nº, texto, Prever Verba = "Sim"/"Não" exatos) + notas da EAP
  (disciplinas sem levantamento ficam zeradas e escritas; MO a preencher; perdas; verbas; rateio).
- Asserts: total por origem = planilhas de origem; rateio = 100 %; considerações de cada disciplina lidas.

## Fase 2 — Transformação pelo Excel (`montar_eap.ps1`, `powershell -STA`, BOM UTF-8)
Copiar o modelo e, pelo Excel (R31.27): renomear aba e textos; inserir linhas NOVO copiando a vizinha; **mover cartões
mesclados do topo (Cut) antes de apagar colunas de local** e remesclar; renomear colunas das tabelas (referências
estruturadas acompanham); limpar e destacar manuais; taxas de MO em branco e destacadas; reescrever Lista Global e Mapa
(**N + linha de TOTAL** — R31.28; matriz pela propriedade Formula, números em double — R31.29); dashboard (disciplinas,
categorias, cores por disciplina, Top 15 com formatação condicional, rosca); considerações com quebra de texto e altura
automática; trocar textos que citam a obra-modelo, o cliente-modelo ("se a Construtora C…"), torres, outra obra (TAG); logo do
cliente desta obra (versão para o fundo, sem cobrir a marca de revisão — R31.33).

## Fase 3 — O que a obra preenche (operador, NON-NEGOTIABLE — R31.30)
- Toda célula de preenchimento: âmbar cheio, texto escuro em negrito, borda e **mensagem de entrada** (validação "só
  mensagem") dizendo o que pôr.
- Aba **PREENCHER · OBRA** primeira: o que preencher · onde (link) · como · pendentes (fórmula) · situação.
- Itens: taxas de MO, **preços zero OU vazios** (todos, R31.35), linhas manuais, perda adotada (ajustável), verbas (ajustáveis).
- Destaque dos preços por formatação condicional `=$H5=0` (some quando preenche); estilo combinado com o operador (Obra M: o
  estilo de lançamento manual do modelo, fundo 2A2410 e texto FFBC33 em negrito).

## Fase 4 — Rodada do operador (R+1 sobre o arquivo DELE) — referência `reports/eap/montar_eap_r01.ps1`
1. Diferenciar o arquivo do operador × o gerado (valores e formatação): marcações dele são decisão (R31.37).
2. Considerações com "Prever Verba = Sim" → item de verba na Lista Global + linha no Mapa (R31.36); preço a preencher.
3. Contadores e destaques de pendência atualizados; títulos R+1; anterior em `Revisões anteriores/`; status "EAP confere".

## Fase 5 — Cliente pede outra estrutura de locais depois da entrega (R+1) — referência `obra-u/reports/eap-r03/` (R63.1–R63.4)
1. Régua num módulo só (`locais_r03.py`, `classificar()`): local = pavimento da PRANCHA; a VISTA decide antes do título; planta de
   vários pavimentos se parte pelo multiplicador; opção duvidosa vira chave (env) e vai dita ao cliente.
2. Listar cada título de prancha → local novo e LER a lista inteira antes do Excel; gravar `memoria-rateio-por-prancha.md`.
3. `dados.py`: a quantidade de cada local antigo continua a da planilha e só se reparte pelos pesos das linhas (cabos pela chave do
   Consolidado de compra); travas: total = revisão anterior, nenhum local antigo sem linha.
4. Mais locais que o modelo (8 no Mapa): `ListColumns.Add` depois da 8ª e, na EAP, colunas inseridas antes da última torre (o
   `SUM` do TOTAL cresce); posições por número de locais; revisão da EAP ≠ revisão do levantamento nos textos (`§REVLEV§`).
5. Junto, as perguntas do orçamento: "base de insumos" (R63.5) e "verba" de equipamento (R63.6) respondidas com a prova.

## Conferência de cadastro e mercado — antes de fechar a EAP (obrigatória, R65.6)
Origem: a Construtora C não conseguiu cadastrar 144 itens da EAP R03 do Obra D e achou peças que não existem (bucha CPVC 73×35
descontinuada, tubo de esgoto 25 e 32 mm). Nenhuma EAP sai, nem revisão de EAP, sem esta conferência rodada inteira.

1. **Existe no mercado.** Cada item está hoje no catálogo de pelo menos um fabricante, com o diâmetro, a série, a bitola, a rosca e
   a combinação de redução certos. Não existe ou foi descontinuado → substituto equivalente que exista (ex.: bucha 73×35 → 73×54
   + 54×35), com o código do fabricante e o endereço da página consultada. Sem confirmação → "não confirmado", confiança baixa.
   Base: `data/catalogo-series-comerciais.yaml` (séries, descontinuadas e combinações inexistentes, cada uma com fonte e data);
   família ou peça nova entra ali com a fonte.
2. **Especificação completa.** Material, diâmetro, série ou classe, tipo de ligação (soldável, rosca, prensar, junta elástica) e,
   em quadro e caixa, material e medidas do invólucro (A×L×P ou módulos). Nenhum item genérico: nada de "Ø a definir", "não
   lido", "conforme derivação", "símbolo da prancha", família do modelo como descrição, dois materiais numa linha.
3. **Origem no projeto.** Cada item aponta para a prancha, a lista do projetista ou o modelo de onde veio (coluna Ref. Origem e a
   frente que levantou). Item sem origem é decisão de confiança baixa.
4. **Quantidade.** Comparar EAP × lista de material do projetista × modelo (IFC/DWG), por item, e registrar cada diferença com
   número (as três quantidades e a diferença). A EAP segue o levantamento; a diferença vai para o anexo ou sobe (item 6).
5. **Peças que o desenho não mostra** (reduções, transições, buchas, derivações): conferir no traçado que a peça existe de fato
   (tubo ligado dos dois lados, mudança real de diâmetro); símbolo solto ou cruzamento em planta não é peça.
6. **Saída: a conferência roda inteira sem o operador.** Só sobe para ele o item que se encaixa em pelo menos um caso:
   (a) muda custo ou compra; (b) foi decidido sem base clara no projeto (confiança baixa); (c) não existe no mercado e precisa
   de substituto; (d) diverge entre projeto e EAP e não foi corrigido. O resto a squad resolve e registra no anexo da conferência
   (item, o que estava, o que ficou, fonte).
7. **Cliente com base de insumos (Construtora C):** colunas de correlação na Lista Global, sem mudar a nossa descrição (R65.1).

Como rodar: `python scripts/conferir-cadastro.py "EAP - <obra> - Rxx.xlsx" --json conferencia.json --estrito` faz os itens 1, 2,
3 e 7 de forma mecânica (K1 genérico, K2 fora da série, K3 descontinuada, K4 combinação inexistente, K5 sem origem, K6 sem
código do cliente) e `python scripts/sanidade-texto.py PASTA --cadastro-cliente` barra medida em aberto e quadro sem invólucro.
Os itens 4 e 5 e a confirmação no fabricante são das frentes por disciplina (uma frente por disciplina, lendo lista do
projetista, modelo e pranchas). O operador recebe o anexo e a página com só os itens (a)–(d), cada um com: o que é, onde está
(arquivo, aba, linha, prancha), por que importa (número), uma recomendação, o que conferir para decidir e a confiança.
A página (`scripts/pagina-conferencia-cadastro.py`) traz em cada ficha e em cada premissa o lugar da resposta do operador
(DO-133). Publicar com `capabilities {"db": {}, "downloads": true}`; as respostas ficam na coleção «respostas» da página e se
leem com ArtifactData `list respostas`. Antes da revisão seguinte, ler as respostas e aplicar cada uma no plano da obra.

## Gates
- **Conferência de cadastro e mercado** (seção acima): `conferir-cadastro.py --estrito` com 0 marcas K2/K3/K4 e K1 duro, e o anexo
  gravado. Item que sobe ao operador vai com a recomendação; o resto está resolvido no anexo.
  A trava acusa também medida que não existe no catálogo de qualquer família (`medidas_inexistentes` do catálogo, R65.12);
  «não confirmado» porque a busca acabou se busca de novo antes de entregar (DO-139).
- **Visual da revisão (R65.10):** revisão e data das abas vêm de parâmetro (nenhum literal da revisão anterior; data como
  texto); coluna nova dentro da faixa do título e do estilo da tabela; `powershell -File scripts/excel-fotos-abas.ps1 -Arq EAP.xlsx
  -Dir PASTA` fotografa o topo de cada aba, e as fotos se olham contra as da revisão anterior antes de entregar.
- **Coerência de preço (R44.1–R44.4):** `python scripts/lista-precos-coerentes.py EAP.xlsx --aba "LISTA GLOBAL"` com 0 ERRO
  (mesma descrição = mesma unidade e mesmo preço; barra × metro coerente; nenhum preço vazio sem motivo escrito na linha;
  nenhuma linha de quantidade 0). Item de complemento herda unidade e preço do material que já está na lista.
- Revisão R+1 de EAP já entregue: editar pelo Excel sem desalinhar o rateio (R44.5) e limpar o pacote (R44.6).
- Painel: "✔ EAP confere com a Lista Global"; material da EAP = Python (sem perda + perdas incluídas); 0 erros; 0 vínculos.
- Varredura de termos da obra-modelo e de outras obras nas abas entregues (a aba de padrão do cliente pode manter o nome).
- Olhar as abas exportadas pelo Excel (área de impressão por trecho, uma página — R31.32).
- Pacote limpo (`scripts/xlsx_limpar_pacote.py`) e varredura SEM diferenciar maiúsculas, inclusive nomes de estilo de tabela
  (R36.1). Total das categorias da dashboard = 100 % (separador " · " reservado às verbas — R36.8).
- Tabela com linha de total: `ListRows.Count = N` depois do Resize e nenhuma linha solta abaixo (R36.5). Antes de apagar coluna
  de local, conferir que ela não atravessa tbPremMO nem o painel (R36.4). Referência: `data/projects/obra-a/reports/eap/`
  (`gerar_eap.py` com as travas; torres com rateio próprio; considerações em 4 classes — R36.6, R36.7).
- Indicadores por local (pedido do operador, 24/10): faixa logo abaixo do cabeçalho dos locais, FORA da área congelada (rola com a
  tabela; o congelamento do modelo fica intocado — R36.15) — total do local
  (material + mão de obra + manual), participação, mão de obra, unidades atendidas e R$ por apartamento, tudo por fórmula.
  Inserida no fim da montagem (antes da aba PREENCHER): desloca os intervalos da EAP; a conferência lê as linhas com o
  deslocamento e exige Σ dos locais = painel e participação = 100 %. Percentual com `NumberFormatLocal` (R30.5).
  Conferência das janelas: nenhuma aba dividida; `<pane>` da EAP = modelo (xSplit 3, ySplit 9, D10, frozen).
