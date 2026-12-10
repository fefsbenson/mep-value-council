# Gaps para levantamento autônomo de qualquer projeto (cabos, eletrodutos, pontos)

**Origem:** operador, 2026-10-12, após o memorial de cabos do Obra T: "se hoje eu tivesse que levantar um
projeto do zero, acertando quase tudo com confiabilidade perto de 100 %, o que falta?"
**Evidência:** `data/projects/obra-t/findings/cabos/ESTIMATIVAS-E-CAUSAS.md`. No TAG, 88 % dos metros foram
medidos e 12 % estimados. A incerteza dominante não está marcada como "estimativa": é a leitura dos tracinhos.

## 1. Diagnóstico honesto: onde eu erro hoje

| Limite | Efeito no TAG | Por quê |
|---|---|---|
| **Visão em raster** | Os tracinhos (1–2 mm) só ficam legíveis em recortes de 300–700 dpi. Não vejo a planta inteira e o detalhe ao mesmo tempo, então perco a continuidade do circuito. | A imagem que recebo é reduzida. Uma prancha A0 precisa ser lida em dezenas de recortes. |
| **Contar e somar no olho** | Erro de nível (1:25 lido como 1:50 na R02) e símbolos contados à mão. | Contagem e aritmética visual não são confiáveis. Têm de ser computadas. |
| **Sem grafo de conectividade** | Subsolo/térreo por zona (6,7 %) e comprimentos por analogia (4 %). | Leio segmentos soltos, mas não "este circuito passa por estes trechos". |
| **Cada agente faz o próprio extrator** | Métodos diferentes por grupo, fronteiras sem dono (R27.3), verticais refeitas na auditoria (R27.7). | Não existe ferramenta padrão; cada agente improvisa com pdfplumber. |
| **Sem gabarito** | Não sei meu viés real: se meço a mais ou a menos, e quanto. | Nunca comparei com levantamento manual nem com consumo de obra. |
| **Sobras fora da medição** | Ficam dentro dos 10 % de perdas. | Falta regra do escritório: sobra por caixa e por quadro. |

## 2. Entrada: o que pedir em todo projeto (checklist ao receber)
1. **DWG/DXF de elétrica**: muda tudo. Polilinhas com comprimento exato, layers por sistema, blocos com
   atributos (circuito, tipo de ponto). O `ler-dwg` já existe. No TAG a elétrica veio só em PDF.
2. Quadro de cargas / unifilar **com bitola em todo circuito** (sem "DEF.").
3. **Tabela de alturas completa**: todos os tipos de ponto, mais topo e base dos quadros e altura do forro.
4. **Corte esquemático** com piso a piso e eletrocalhas/perfilados com rota em planta.
5. Trajeto desenhado até toda carga: motores, bombas, iluminação de escada, blocos autônomos.
6. Fiação (tracinhos) em todos os trechos, inclusive subsolo e térreo.
7. Se houver: modelo IFC/Revit (3D exato).

Com isso faltando, a regra é: **marcar, estimar com regra aprovada e listar** (como no TAG). Nunca inventar.

## 3. Capacidades computacionais a construir (por ordem de ganho)

| # | Ferramenta | O que faz | Elimina |
|---|---|---|---|
| C1 | **Extrator vetorial padrão** (PDF → segmentos), com PyMuPDF `get_drawings` (cor, espessura, tracejado) e escala conferida automaticamente por cotas e portas | Toda prancha vira geometria em metros, por cor e tipo de linha | Extração improvisada por agente; erro de escala (R02) |
| C2 | **Grafo de eletrodutos** (networkx + shapely): snap de extremidades com tolerância, nós = caixas, pontos e quadros | Caminho de cada circuito do QD até cada ponto, trecho a trecho | Estimativa por zona (6,7 %), por analogia (4 %), trechos não encadeados |
| C3 | **Leitor de tracinhos vetorial**: os tracinhos são segmentos curtos que cruzam o eletroduto; classificar pela geometria (gancho = neutro, traço = fase, apóstrofo = retorno, T = terra) usando a legenda | Condutores por trecho, computados | **A maior incerteza de hoje** (leitura visual) |
| C4 | **Detector de símbolos** por modelo vetorial extraído da legenda | Posição e tipo de cada ponto, então a altura vem da tabela e a vertical sai sozinha | Contagem visual; ponto sem vertical (R27.7) |
| C5 | **Modelo do edifício** (`building.yaml`), feito na Fase 0 e lido por todos: pavimentos, piso a piso, H_teto, shafts, prumadas, multiplicadores, dono de cada fronteira | Uma verdade só para verticais e repetições | Pé-direito "padrão do brief"; fronteiras sem dono |
| C6 | **Motor de cálculo determinístico**: grafo + condutores + alturas → metros por circuito, por trecho e por condutor, com a regra de descidas do operador e sobras explícitas | O agente lê; o Python calcula | Aritmética de LLM |
| C7 | **Dimensionamento de bitola faltante** (NBR 5410: capacidade de condução, queda de tensão, curto) com carga do unifilar e distância medida | Bitola fundamentada onde o projeto diz "DEF." | Bitola adotada por analogia (5 % dos metros) |
| C8 | **Conferências automáticas** | Todo circuito do unifilar tem linha; todo ponto tem vertical; ocupação do eletroduto ≤ 40 %; conciliação cabo × eletroduto (R27.8); soma por quadro × nº de circuitos | Omissões silenciosas |
| C9 | **Imagem de auditoria**: o caminho de cada circuito desenhado sobre a planta, colorido por condutor | O operador audita um apartamento em segundos | Confiança cega no número |
| C10 | **Leitor DWG integrado ao fluxo** (`ler-dwg` → mesma geometria do C1) | Quando houver DWG, pular a visão | — |

Ambiente: venv com `pymupdf`, `shapely`, `networkx`, `opencv-python`, `ezdxf`. Não precisa de GPU. O caminho
vetorial é leve; raster a 600 dpi fica só como reserva para PDF escaneado (com OCR).

## 4. Onde o operador destrava (o que só você tem)
1. **Gabarito**: 2 ou 3 projetos já executados com o seu levantamento manual **e** o consumo real de obra. Com
   isso eu meço meu viés por categoria (horizontal, vertical, sobra) e calibro o fator de perdas.
2. **Prova no TAG**: se conseguir o DWG de elétrica do TAG, eu remeço com C1 a C6 e comparo com a R01. É a
   calibração mais barata que existe.
3. **Padrões do escritório** (`data/alturas-padrao.yaml` + regra de sobras): altura padrão de cada ponto quando o
   projeto omite, sobra por caixa (0,15–0,20 m?) e por quadro (0,5 m?), regra de chicote, embalagem.
4. **Revisar as imagens de auditoria** (C9) dos primeiros projetos até a divergência ficar abaixo de 2 %.
5. **Canal de preço**: lista de fornecedor ou cotação recente, no lugar de preço de varejo.

## 5. Meta realista de confiabilidade
| Entrada | Hoje | Com C1–C9 | Com C1–C9 + gabarito |
|---|---|---|---|
| DWG com layers e blocos | — | 97–99 % | ~99 % |
| PDF vetorial (caso TAG) | ~88 % medido, tracinhos visuais | 95–97 % | 97–98 % |
| PDF escaneado (raster) | baixa | 85–90 % | 90–93 % |

"Perto de 100 %" só existe com DWG, ou com PDF vetorial e gabarito. O que falta no projeto continua sendo
estimativa marcada.

## 5b. Estado em 2026-10-13 (v1.5.0)
| Ferramenta | Estado | Prova |
|---|---|---|
| C1 vetor | **v1 pronta** (`levantamento-vetor.py`) | aptos A e B do TAG; corrige o retângulo degenerado (R27.10) |
| C2 grafo | **v1 pronta** (`levantamento-grafo.py`) | A: 25 nós e 29 trechos, 1 ponta livre real; B sem ajuste |
| C3 tracinhos | **v2**: `--modo chamada|sobre|auto` + convenção por YAML (`levantamento-tracinhos.py`) | TAG A chamada 30/30 (inalterado); amostras "sobre" reais: PJC Physis 12/13 e chamada-sem-linha 10/10 conferidas; PJA Obra A 9/12; TAG térreo 13/17 (2 falsos em símbolo de luminária, 1 resto de chamada, 1 incerto). Falta: feixes densos (vários eletrodutos a poucos mm), detectar a caixa tracejada de variante, C1/C2 tratarem página girada (PJA = 270°) |
| C3 + texto (AltoQi) | **v1** (Obra A, 2026-10-13) | circuito/bitola/comando lidos do texto real por tique; motor × lista do projetista: 1,5+2,5 = 100 % (A) / 96 % (C), eletroduto 98 %; divisão por bitola ±10–25 % (tique sem número em grupo misto); `obra-a/findings/cabos-motor/ESTUDO-MOTOR-OBRA A.md`. **v1.1** (tarde): ordem AltoQi → 1,5 total 98–99 %; UNIDADE × HALL por topologia, determinístico (R27.21), hall do tipo só com circuitos do condomínio nas 3 torres; consolidado em `CONSOLIDADO-OBRA A.md`. Falta: 2,5 do tipo 87–92 % da lista (déficit na unidade, causa não isolada), retorno 1,5 +18 %, cobertura/reservatório 14–49 % do eletroduto, térreo B a conferir |
| C4 símbolos | **v1 pronta** (`levantamento-simbolos.py`) | aptos A/B/C: tipo certo em ~95 % dos pontos, achou 1 troca de rótulo do agente; altura por uso (cozinha/banho) continua com o agente (R27.16); falta: blocos fora da legenda (exaustor, AC) e QD esticado |
| C5 modelo do edifício | **v1** (`obra-t/building.yaml`); **v1.1 com `modelo_vertical`** (Obra A, 2026-10-13): níveis com fonte (PPCI), caixa de prumada, regra QD → pavimento, donos de fronteira | piso a piso não estava na elétrica: veio do esquema vertical do PPCI (R27.22) |
| Prumada (vertical entre pavimentos) | **v1** (`levantamento-prumada.py`, Obra A) | caixa achada sozinha nas 9 pranchas (Direta + bloco); EPR 10 da lista reconstruído a 99,8 / 99,9 / 100,1 % (A térreo, A tipo, B tipo), 99,0 % (C tipo), 96,7 % (C térreo) e 85,5 % (B térreo, com QD GOURMET não medido). Falta: quadros de área comum sem "QDxxx", rota da medição medida no traço (B), circuito 6 mm² F+F da lista não achado, luz do patamar da escada, composição dos circuitos do condomínio conferida no unifilar |
| C6 motor | **v1 pronta** (`levantamento-calcular.py`) | A: circuito 1 idêntico à R01; modo "circuitos por tracinho" |
| C7 bitola NBR 5410 | **v1 pronta** (`nbr5410-dimensionar.py` + `data/nbr5410-tabelas.yaml`) | auto-teste 6/6; TAG: 17 linhas adotadas → 15 confirmadas, 2 corrigidas (motor do filtro 1,5→2,5 pela Tab. 47; bomba de incêndio 16→10); `obra-t/findings/cabos/BITOLAS-NBR5410.md`. Tabelas 37 (≥150), 38/39 e regras de motor/DPS marcadas `conferir` |
| C8 conferências | parcial: motor × tracinhos por trecho (pegou 1 trecho sem anotação no B) | faltam ocupação de eletroduto e "todo circuito do unifilar tem linha" |
| C9 imagem de auditoria | **v1** (`levantamento-overlay.py`) | página girada (PJA a 270°) tratada no overlay, no mosaico de anotações e nos recortes da legenda; falta: conferência de escala quando a prancha não tem arco de porta (PJC/PJA) |
| C10 DWG | pendente (`ler-dwg` existe; falta adaptador para o formato do C1) | — |

Ganho medido no TAG: o motor achou 1 trecho desenhado tratado como estimativa (QD→(3)/MLS no A) e uniformizou duas
convenções que os agentes da R01 aplicaram de formas diferentes no A e no B.

## 6. Ordem de construção proposta
1. C5 modelo do edifício + C1 extrator (base de tudo).
2. C2 grafo + C6 motor de cálculo. Validar no apartamento A do TAG contra a R01.
3. C3 tracinhos vetoriais. Validar contra a leitura visual da R01.
4. C4 símbolos + C8 conferências + C9 imagem de auditoria.
5. C7 bitola e C10 DWG.
6. Calibração com o gabarito do operador. Só então ajustar o fator de perdas.

## 7. Dores para buscar open source (2026-10-13, depois do TAG e do Obra A)

Pauta para avaliar ferramentas externas. Cada candidato é medido antes × depois nos casos TAG e Obra A.

| # | Dor | O que procurar |
|---|---|---|
| 1 | ~~DWG/DXF nativo~~ **integrado (v2, 14/10): `levantamento-dwg-c1.py` → C2 `--blocos-como-simbolo --min-m 0` → `levantamento-dwg-nos.py` → `levantamento-dwg-leitura.py` → C6** (lê `metodo` e `avisos_leitura`). Fatos: o tique da fiação está na chamada MULTILEADER (`EIL-FIA-…-LCH`, a SETA encosta no eletroduto), não no bloco `EIL_*_LINK_*` (só atributos: quadro e seção); bloco espelhado (extrusão 0,0,−1) tinha o ponto em OCS lido como WCS — faltavam 470 blocos (11 %), entre eles o QD de 6 aptos. Obra M 016: pontas livres 605 → 1; trechos sem fiação 221 → 49 de 1.085 (56,2 m); pedaços sem QD 471/522 → 25/293 (21 QLNE = fronteira de prumada); 36 QDs = 36 rótulos; 12.695,65 m/pav.; bitola × tabela do quadro 244/245. TAG: C2 com os mesmos nós e arestas. Estimado: topo do QLN 1,60 m (∓58,5 m/pav. por 0,10 m) | circuito ausente no desenho (Obra M: 7 TIPA sem o 7) |
| 2 | ~~Texto SHX~~ **resolvido (v1, 13/10):** casamento com as fontes SHX reais (`levantamento-shx.py`); TAG 77/77 circuitos | — (limite: fonte proprietária do projetista precisa do .shx dela) |
| 3 | ~~Feixes de eletrodutos paralelos / retorno do Obra A~~ **resolvido no Obra A (v2, 14/10, frente obraa-regenera):** QD "só centro", dor 4 por padrão, 3 regras do C3 na convenção PJA (`data/tracinhos-convencao-projetista-a.yaml`) e, no C2, ramal CURTO entre símbolos vira trecho marcado (sensor do hall, ventokit, cigarra, pulsador; desligado por padrão, ligado pelo `rodar_prancha.py`). R 1,5: A 97 · B 101 · C 94 % da lista (era 124–134 %); 1,5 total 92–95 %; 2,5 total 89–91 %; R 2,5 101–118 % (depende de D9/D10). Gabarito QD208 contado à mão: **31/31, 0 erro, 0 dúvida**. TAG e Obra M byte a byte iguais. Prumada EPR 10 +3 a 8 m/torre (grafo perto do QD) | — |
| 4 | Atribuir fio ao circuito em grupo misto de tracinhos — divisão 1,5 × 2,5. **Em DWG com blocos de fiação (Obra M: `EIL_CIRC_*_LINK_*` com CIRCUITO, COMANDO, FNT, SECCAO, QUADRO) já vem pronto: 1.198/1.320 anotações ligadas a trecho.** Em PDF: **v1 (13/10, R27.27).** Texto SHX com chamada (TAG): cada tique fica com o nome escrito sob ele (`pos_pt` do C3 × `x_car` do SHX) — divisões automáticas 0/3 → 3/3, iguais às manuais. AltoQi (Obra A): "R 4 k" = retorno do circuito 4; `estudo_obraa.py --fase-do-retorno --retorno-do-circuito` leva o erro por bitola × função de 448/319/354 para 383/276/289 m (003/008/013). Aberto: retorno 2,5 ainda 139–158 % da lista (circuito 2, "2 i"/"2 l", sem gabarito); retorno 1,5 +9/+28/+12 % é forma de tique (dor 3), não atribuição; o C3 atual não reproduz a anotação R056 do apto C do TAG (t013.json de 07:17 tem; regressão anterior a esta mudança) | conferência no recorte do QD208 do Obra A (gabarito por circuito) |
| 5 | ~~Símbolos fora da legenda / desenhados diferente~~ **resolvido (v1, 13/10, ferramenta própria):** QD esticado pelo modelo retangular com escala nos 2 eixos; AC (bloco explodido) e exaustor (caixa 4x4 + código "EX") por assinatura no nó → mosaico `levantamento-sem-legenda.py` → `X01/X02` no `legenda-hpf.yaml`; conjunto de tomadas pela extra de 0 m (mesma caixa). TAG A/B/C: avisos "nenhum símbolo" 7 → 0, família 63/70 → 70/70 (R27.26) | limite: X rotulado com os próprios exemplos (A/B/C); falta prancha nova do mesmo projetista para medir fora da amostra; hachura não testada; o código ao lado (EX) só é comparado como desenho, não lido como texto |
| 6 | ~~Ambientes~~ **integrado (v2, 14/10): `levantamento-comodos.py`** (nome pelo leitor SHX da squad ou texto real; polígono pelo revestimento + portas; `--simbolos`, `--alturas --projetista X`). TAG A/B/C 29/31 nós no cômodo certo; os 2 que sobram (B S11, C S12) parecem erro do RÓTULO da leitura, não da ferramenta (tomada dentro do terraço) — pergunta ao operador. Conferência `conferir_leitura` (leitura diz X × desenho diz Y; face alheia a ≤ 0,25 m + uso que não combina): 3 avisos em 78 nós, 0 falsos (BANHO fora do uso próprio: TUG de banheiro em circuito geral é normal, NBR 5410). Altura × uso: `data/alturas-por-uso.yaml` (bloco hpf pela legenda; AC/MLS/cabeceira = operador). Generalidade sem ajuste: Obra A 280/299 nós em polígono (IFC), sem nome de ambiente na prancha; Obra M 590/944 com `ARQ-CXO`, nomes em SHX `ARQ-TXT` ainda não lidos | nome do cômodo quando a prancha elétrica não traz |
| 7 | ~~Tabelas do projeto~~ **integrado (v2, 14/10): `levantamento-quadros.py`** (`unifilar` SHX ou texto real · `tabela` · `comparar`), saída única `quadros-motor/1` com fonte por campo; região do quadro pelo título + moldura tracejada (sem o BOM); disjuntor-motor pela tabela de faixa de ajuste; DR por circuito. TAG 023 148/152 (disjuntor 146/148, DR 86/86) e 024 19/20 (era 11/20); Obra M 41/41 seção/curva/descrição, disjuntor 39/41 (as 2 são do PROJETO: 10 A × 16 A), polos 40/41; bug do leitor de tabela (DR/contator/borne lidos como nº) corrigido: 140/140 com disjuntor. `quadro-precificar.py` aceita o formato (regressão byte a byte com o BOM) — CONFERE, não orça: comando e DPS não são lidos (DIN 0,87–1,12 do BOM; comando 0,19–0,73). Falta: 4º leiaute (Obra C, AltoQi), corrente de motor sem potência na prancha | comando/DPS do quadro |
| 8 | Hidráulica — **v1 construída (14/10, task `levantar-hidraulica`):** `hidraulica-lista.py` (gabarito AltoQi; 335/335 itens iguais ao extrator independente do conferente; bainha marcada `conta_em_dobro`; última `_Rnn`), `hidraulica-tubos.py` (H1 por camada + Ø pelo rótulo paralelo + herança; sem rótulo: regra tronco/ramal, 99,1 % na A; H2 por peças × alturas com fonte por detalhe e por isométrico × ocorrências; exceções da descida do forro pelo desenho), `hidraulica-pecas.py` (H4 peça pela camada + código, aparelho da arquitetura como desempate; registros/hidrômetros pela legenda com biblioteca por projetista; H3a kit de ponta, H3b tês pela topologia + símbolo), `hidraulica-prumada.py` (H5 modo planta/esquema; `quadro_colunas`; inferido ≥ 50 % fora do total). Obra A tipo A/B/C: água fria 92,5–93,3 % da lista nas três sem ajuste entre elas (térreos cegos 92–93 %, coberturas 101–102 %, reservatórios 66–71 % — ø110 e verticais nos cortes não medidos) (PEX ø20 90–96 %, ø25 99–105 %, PVC ø25 81–94 %; ponta de peça sempre ramal ø20), subida = cota − nível do tubo (0,10 lido no H1/H4), descida do forro MEDIDA no isométrico × ocorrências; o desvio que sobra no ø20 (−10/−17/−12 m) fica declarado, sem fechar pela lista; peças 10/10 e registros/hidrômetros 100 % nos 3 térreos CEGOS; prumada AF ø50 A 34,4 · B 17,2 · C 34,4 m. Obra P2 (sem lista): AF 34,6 m/apto horizontal; 11 pontos/apto; prumada 1.132,7 m/torre medidos + 418,8 inferidos à parte. Abertos: PVC do shaft (conexões emendadas no isométrico sombreado), ABNT × industrial no reservatório, esgoto: `hidraulica-esgoto.py` (contorno duplo → linha de centro, Ø pela distância; Obra P2 ES 52/53 no ajuste 0202 e 51/52 nos cegos 0203/0204 de rótulos coerentes; EE/VE não validados; conexões pela topologia em `hidraulica-esgoto-conexoes.py`, INFERIDAS, CS/RS 8/8 pela forma; falta gabarito: contagem manual de 1 banheiro), H1/H2 em térreo/cobertura/reservatório; o raio de rótulo 20 → 35 pt foi mudado olhando B/C (validar em cego) | esgoto desenhado com contorno duplo (linha de centro) |

Prioridade: 1 e 2 (com DWG, as dores 2, 5 e 6 quase desaparecem). Já resolvido com ferramenta própria: escala,
tracejado, grafo, derivação em T, descidas, prumada, página girada, legenda de símbolos, tracinhos com chamada e sobre o
eletroduto.

### 7.0 Estado em 14/10/2026 (v1.7.0) — retomar daqui
Integrado na squad: SHX (dor 2), cômodos (dor 6, `levantamento-comodos.py`), tabelas de quadro (dor 7,
`levantamento-quadros.py` + `quadro-precificar.py`), C3 PJA (dor 3, Obra A) e hidráulica H1–H6 (dor 8, task
`levantar-hidraulica`). DWG (dores 1/4): integrado, ver a linha 1 da tabela acima. A sessão Mega Brain (JARVIS) atuou como CONFERENTE
independente (refez o extrator da lista e a tabela de alturas; achou circularidades e o recorte em referencial errado);
o vigia dele está desligado a pedido do operador — chamar só por mensagem com arquivo + o que conferir.
**Regras do instalador (operador, 14/10/2026) — fonte "instalador", acima da lista do projetista:**
- Hidráulica: registro de pressão com PEX 16 → base 1/2"; PEX 20 → base 3/4"; 2 conectores macho PEX × rosca por
  registro (um em cada ponta). A lista AltoQi traz 1 conector 20 × 1/2" por registro: o desvio aparece no placar, e o
  operador confirma qual vale na obra.
- Elétrica: eletroduto que corre no teto e chega ao quadro leva curva 90° ou condulete (sempre: é geometria) e, **só em
  quadro METÁLICO** (QGBT, QDC, CM…), o conjunto bucha + arruela + unidut cônico, que entra junto, para eletroduto
  metálico ou PVC rígido. **QD-Tipo (quadro do apto) não leva o conjunto** (operador, 14/10, manhã, resposta 1.2).
  `levantamento-acessorios.py` lê o tipo do quadro: rótulo "QD-TIPO" → tipo; `--quadro 'REGEX=metalico|tipo'` com
  `--fonte-quadro`; o resto vai para `--quadro-padrao` (padrão `a_confirmar`: o conjunto sai em `kit_a_confirmar`, fora
  da lista). Chegada pelo PISO (resposta 1.3, 14/10: "sim, mesma coisa"): mesmo conjunto, com o mesmo filtro
  de quadro metálico. Rodado de novo: TAG A/B/C 9/9/6 curvas por apto (teto 3/3/2 + piso 6/6/4), sem o conjunto (QD-TIPO);
  Obra M 016 148 curvas Ø3/4" (teto 113 + piso 35), sem o conjunto (36 QDs de apto, `--quadro-padrao tipo`). O metro da
  subida do piso fica com o cálculo do cabo/eletroduto, não com este script.
- Respostas de 14/10 (manhã) já em `data/regras-montagem.yaml`: RP com `varia_por_projeto` (a regra do instalador é o
  padrão, não é universal; ler o detalhe ou a lista antes; o placar RP regra × lista continua aviso); PEX muda de
  direção curvando o tubo (fonte passa a "felipe"; conexão 90° só quando o projeto desenhar); eletrocalha descendo a
  quadro ou rack no piso: curva vertical externa 45/90 + trecho vertical (cota da eletrocalha − topo do quadro), com
  `varia_por_projeto`; sem altura do quadro, marcar e perguntar. **Regra geral:** toda ponta da planta liga duas alturas;
  se diferem, metro vertical + peça de mudança de direção; sem fonte, INFERIDO + pergunta, nunca linha reta calada.
- Construtora I (Obra P1 4006 e Obra P2 4007), bloco 0 respondido: só a implantação, por trechos; Obra A sobre o anteprojeto;
  profundidade e subida pelo projeto; só material; elétrica do Obra P2 é a que veio. Shaft hidráulico (1.6): sessão
  própria. **A separação do viário e o levantamento das duas obras ficam com a sessão Mega Brain (JARVIS), por decisão
  do operador (14/10); a squad não abre frente de medição duplicada e recebe o documento quando ficar pronto.**
  Atualização 14/10: a marcação das 7 pranchas está com o operador para validar (guia
  `mega-brain-pro/.../implantacao-construtorai/VALIDAR-MARCACAO.md`; PDFs em `implantacao-construtorai/saida/*_MARCADO.pdf`). Decisão do
  operador: o motor do viário VAI VIVER NA SQUAD, mas só depois de validado lá. Fluxo: o operador aprova a marcação →
  JARVIS faz o handoff (scripts, configs, regras aprendidas, lições) → a squad incorpora (com regressão) e faz o
  levantamento, a planilha e o documento. Até o handoff, nenhuma frente própria. Lição que vem no pacote: sem guia entre o
  estacionamento e as torres, o crescimento da área atravessava os prédios; a pegada dos prédios virou barreira e o
  crescimento ficou limitado a 5 m.
  Pacote pronto PARA LEITURA (não incorporar antes do aval do operador): `mega-brain-pro/.../implantacao-construtorai/pacote-squad/`
  (README, `regras-viario.yaml` com fonte e origem, lições R27.37–R27.41). Régua do Obra F às cegas: cobertura 56,8 %,
  precisão 90,8 % (`regressao-viario.sh`, tolerância de 2 p.p.); dos 841 m que faltam, 690 m são coletores entre as
  fileiras de casas e 151 m ramais de grelha. Na incorporação: PDFs e saídas ficam FORA do repositório (dados de projeto),
  e a regressão aponta para eles por caminho (`regressao-viario.sh RAIZ` ou `MEP_VIARIO_DADOS`; testado pelo JARVIS com código e dados em pastas separadas: PASSOU). As configs `cfg_*.yaml` citam códigos de prancha do cliente: vão para `data/projects/<obra>/`, não para `scripts/`. Perguntas do operador: coletor na faixa de talude entre casas entra?
  Iluminação do estacionamento entra (Obra P2 3.836 m, Obra A 2.821 m, após a correção da soma em dobro)? Irrigação: só o cruzamento ou toda fora?
  **Atualização 14/10 (fim da tarde) — INCORPORADO e LEVANTADO.** O operador aprovou a rodada 2 (portaria e rotatória em
  roxo; elétrica fora da etapa; torneiras só no cruzamento; gás do Obra A junto à Torre 3 entra; coletor do Obra F fica
  como está). Motor em `scripts/` (levantar_viario, viario, mascara, dados, marcar, areas_operador, regua_vila_flora,
  `regressao-viario.sh`, `rodar-viario.sh`), configs e áreas do operador em `data/projects/construtora-i-obra-p/viario/` (PDFs
  por link, fora do git), `data/regras-viario.yaml` (+ blocos `medicao` e `planilha`), lições R27.37–R27.50. Regressão do
  Obra F na squad: PASSOU (56,8 % · 90,8 %); as 5 pranchas rodadas na squad batem com o CSV do JARVIS ao metro.
  **A validação achou erros grandes no CSV da rodada 2** (R27.47–R27.50): esgoto/gordura/pluvial desenhados pelas bordas
  contavam 2–3 vezes (Obra P2 viário: esgoto 2.059 → 853 m, pluvial 3.642 → 1.258 m; Obra A: 797 → 274 m e 3.113 → 1.122 m);
  direção do texto sem girar (Ø quase não lido); "3x" do incêndio do Obra P2 em linhas já desenhadas (+52,6 m); OCRE do
  pluvial e PEAD da torneira fora dos rótulos aceitos. Medição nova pelo eixo: `scripts/viario-medir-eixo.py` (saída
  `.../viario/medicao/*.json`); planilha: `scripts/viario-planilha.py` + `data/viario-descricoes.yaml` (todo PVC
  enterrado série R; ocre, concreto e PEAD como no projeto; barra ROUNDUP(m/6×1,05); luva a cada 6 m).
  Planilhas R00 (para o operador validar): `Obras Ganhas - Em andamento/07 - Construtora I - Obra P2/04 - Levantamento/`
  e `06 - Construtora I - Obra P1/04 - Levantamento/` ("Levantamento - Hidráulica e Gás - Implantação (Viário) - … - R00.xlsx").
  Em aberto para o operador: perda de 5 % (dos modelos dele) × "metros ÷ 6" da resposta 6.3; PVCR Ø200/Ø300 rotulados
  (série R comercial vai a Ø150); conexões do PEAD (compressão) não quantificadas; trechos verticais fora; ~95 m (Obra P2) e
  ~20 m (Obra A) de traços < Ø75 junto às fachadas a conferir; DWG das duas obras disponível para conferir o eixo.

Regressão única: `scripts/regressao-tag.sh` (A 263,17 · B 260,87 · C 335,74 m/unid; divergências 0/1/1 conhecidas).

**Fechamento da noite 13→14/10 (sessão a2bdee95):** 7 frentes concluídas e encerradas (integra-dwg, integra-comodos,
integra-quadros, obraa-regenera, hid-tubos, hid-pecas, hid-prumada); regressão final OK; NADA commitado.
Donos atuais dos scripts compartilhados: C2 `levantamento-grafo.py` e C3 `levantamento-tracinhos.py` = frente obraa-regenera
(encerrada → volta ao coordenador). A sessão Mega Brain (JARVIS) segue, na pasta dela, com: (1) esgoto em contorno duplo
(linha de centro + Ø pela distância), (2) acessórios de eletroduto pela regra do instalador, (3) isométrico por ambiente do
Obra A 004 como auditoria — o coordenador integra com regressão. **Madrugada:** (1) e (2) INTEGRADOS (`hidraulica-esgoto.py`, `levantamento-acessorios.py`, `data/regras-montagem.yaml`); (3) pronto como imagem de auditoria em `mega-brain-pro/.../mep-open-source/cad-ia/montagem/atlas_004.png` (+ um PNG/DXF por ambiente; soma 42/18/11 = lista). (a) conexões do esgoto INTEGRADO (`hidraulica-esgoto-conexoes.py`). Em curso: JARVIS (b) C8 INTEGRADO (`levantamento-conferir-circuitos.py`, `levantamento-ocupacao.py`): TAG 8/8 circuitos; Obra M: projeto sem o circuito 7 em 7 TIPA e sem o 8 nos 5 TIPB; LEITURA DWG trocou TIPA:5 (×2) e TIPA:6 (×1) — descrição planta ≠ unifilar, origem da bitola 2,5 × 6,0 (corrigir no `levantamento-dwg-nos.py`); nota "DN 20 - Ø3/4"" é inconsistente (DN 20 = 1/2"): como 3/4" (DN 25), 16 trechos EXCEDEM (saídas de QD com 9–11 condutores), 96 em atenção; squad (hid-tubos) H1/H2 em térreo/cobertura/reservatório do Obra A como teste cego: FEITO — raio de 35 pt passou; o cego achou 4 falhas (amostra da legenda medida como tubo em TODAS as pranchas, regra tronco/ramal fora da água fria, cortes do reservatório lidos como planta, rótulo de outro sistema), corrigidas com o tipo rodado de novo; declarado: tronco do térreo B/C em PVC não sai da planta sem rótulo.

**Em curso (madrugada 14/10):** teste de "qualquer levantamento" no **Obra V (Construtora C)** — projetista novo (EPB), só DWG, sem PDF e sem lista. Frente `teste-obrav` roda o pipeline inteiro sem tocar nos scripts (configs e adaptadores só em `obra-v/findings/teste-motor/`, `RELATORIO-TESTE.md`); JARVIS confere por amostra. Saída: o que quebra, por dor, com a causa. Referência às cegas do conferente (NÃO repassada à frente; comparar só no fim): `mega-brain-pro/.../mep-open-source/obrav/RELATORIO-CONFERENTE-OBRA V.md` — eletroduto laranja 451,5 m/pav. (squad 444,6 m, +1,5 %, mesma divisão por Ø gráfico; o 923 somava as 2 metades da faixa e o 473 incluía lascas), hidráulica CNTR 156,9 m/pav., contagens por família Revit; sanitário PR-012 pela meia-faixa 61,8 m/pav. (ø40 25,9 · ø50 31,5 · ø75 1,9 · ø100 1,8 · ø150 0,5; o contorno por pares, 43,75 m, perde trecho); prumada AF ø60 27,03 m (squad 27,21, −0,7 %, conferido). Fatos de formato repassados: unidade por `$INSUNITS` (cm × mm), sistema pela COR da entidade, faixa do Revit de largura gráfica constante, `P-PIPE-CNTR`, peças pelos nomes de família.

**Resultado do teste Obra V (14/10, `obra-v/findings/teste-motor/RELATORIO-TESTE.md`):** Revit → DWG, pré-executivo,
sem PDF e sem fiação. Cadeia de cabos NÃO roda (desenho sem fiação/circuito/unifilar; e o C1 fixa unidade = metro → ×100;
dwg-nos com nomes do Obra M fixos; defaults do Obra M entram calados). Hidráulica roda por adaptador e BATE às cegas com o
conferente: AF tipo CNTR 144,6 × 146,6 m; estilo (b) 109,7 m (feixe: conferente perdia par); cobertura 191,4 × 192,3 m;
peças por INSERT 18/18 tipos; prumada 27,21 × 27,03 m; eletroduto 450,5 × 451,5 m (com a curva medida à parte, adaptador `faixa_hatch.py`); sanitário SAN-012 51,9 m/pav. pela meia-faixa nominal (conferente 61,8: arredondamento, cores não lidas, ø75 e fórmula — critério da squad aceito; ≈ 4 m de pedaços fora do nominal para conferir no recorte). INFERIDOS a confirmar: cinza 0x505050 = eletroduto dos alimentadores dos QD-FINAL (102,6 m/pav.); 6 chuveiros sem subida = alimentados pelo forro; 11 bacias × 10 lavatórios. Quebras: H2 sem altura
no desenho (Z = 0); Ø gráfico do Revit; peças pelo símbolo erradas em 7/12 (por INSERT fecham); prumada: regex de nível
e coluna por distância; esgoto SAN-012 com sistemas misturados e tês implausíveis. Custo do projetista novo ≈ 2 h 10 min
+ 35 decisões (+ 40 min de inventário). **Os 3 consertos de maior ganho (próxima frente):** (1) DWG → PDF com OCG por
camada/família, escala e texto reais como entrada padrão (adaptador `plotar_com_camadas.py`); (2) fato do modelo antes de
inferir: peça/conexão por INSERT + família, posição pelo bbox, material pelo nome (no SAN-012 a lista por família tem 0 tê e
0 junção — os ~128 "tês em cacho" da topologia eram pedaços de faixa: em Revit, conexão SÓ pelo INSERT; topologia só em PDF sem família); (3) tirar o fixo do Obra M/AltoQi (unidade
do C1 por `$INSUNITS`, nomes de bloco, regex de nível, `--config`, defaults com erro explícito).

**Próximo passo ao retomar:** (a) integrar as entregas do JARVIS acima; (b) decisões do operador abaixo; (c) H1/H2 no
térreo/cobertura/reservatório do Obra A (validar o raio de rótulo 35 pt em prancha cega); (d) memorial de cabos do Obra A (WF-002); (e) os 3 consertos do teste Obra V. Relatório da noite do conferente: `mega-brain-pro/.../mep-open-source/RELATORIO-NOITE.md`.

**Decisões do operador pendentes:** Obra A D1–D10 (`obra-a/RETOMADA-LEVANTAMENTO.md`; D9 ventokit 2,5 × 1,5; D10 campainha) ·
TAG D1–D11 (`obra-t/RETOMADA-CABOS.md`) · cômodos: B S11/C S12 são do terraço? `alturas-por-uso.yaml` (AC 0,30, MLS 1,15,
cabeceira 0,85), A.P.A = cozinha?, 68 m do hall do térreo = ALIM? · Obra M: topo do QLN (1,60 adotado), TIPA sem circuito 7,
circuito 8 do TIPB, dono da fronteira QLNE, nota do eletroduto "DN 20 - Ø3/4"" (vale 3/4"?) e os 16 trechos que excedem (eletroduto maior não cotado ou falha do projeto?) · quadros: QF-B.INC 10 cv?, Obra M circ. 1 10 × 16 A · hidráulica: engate
flexível (LV ou VS), tê 25×20 como 20×20×20?, kit do AltoQi como padrão?, RP: regra do instalador (22 × 3/4") × lista
(11 × 1/2") — respondido 14/10: "depende do projeto", ler o detalhe/lista; Obra P2: cota 2,70, CPVC × PVC marrom (5,4 m/torre), 8 torres térreo + 14, contagem manual de 1 apto, PCD com
2 CH · projetista Obra A: D3–D6, D10, AL ø85 2,87–3,83 m/pav. · projetista Obra P2: ES.08/ES.09, ES.03, VP.08. · Obra V: Ø do eletroduto (largura gráfica 25 mm do Revit × nota "não cotados Ø1/2""); regra tronco/ramal do EPB; ok para o JARVIS retomar a lista por família nas 26 pranchas restantes (parou por memória; ordem: elétrica 9 → PPCI 11 → hidráulica 6, uma por vez). Saída parcial (45 pranchas): `mep-open-source/obrav/lista_obrav.md` — NÃO somar entre pranchas.

### 7.1 Estado das ferramentas externas (sessão Mega Brain, 13/10/2026) — retomar daqui
Código e resultados em `~/mega-brain-pro/workspace/businesses/tecnnika/mep-open-source/`
(`README-RETOMADA.md` lá dentro). Integrado na squad: leitor SHX (dor 2). Pendente de integração:
- **DWG (dores 1 e 4):** `dwg/dwg_para_c1.py`, `dwg/dwg_nos.py`, `dwg/dwg_leitura.py`. Obra M 016 rodou o motor
  inteiro sem agente: 7.488 m por pavimento (F 3.018 · N 1.883 · T 1.787 · R 801). Vale por bitola × função e por
  tipo de quadro; por QD de cada apto ainda não (221/926 trechos sem fiação, grafo sem config do Obra M, 158 anotações
  ambíguas de feixe). Dos 221 trechos sem fiação, 220 têm anotação a ≤ 0,6 m: é associação, não eletroduto vazio.
  Falta: geometria do bloco de anotação (destrava o "por QD") e config de símbolo do Obra M (squad).
- **Cômodos (dor 6):** `shx/comodos.py` — TAG A/B/C 29/31 nós no cômodo certo (com desempate por circuito); regras por uso e por circuito no
  espaço integrado; nó sobre parede = aviso.
- **Retorno 1,5 do Obra A (dor 3):** reenquadrado como divisão fase × retorno (total do 1,5 bate em 103 %); próximos
  passos no `obra-a/RETOMADA-LEVANTAMENTO.md`.


## 5d. Falhas de ferramenta achadas no Obra M (18/10/2026) — a corrigir nos scripts da squad
As frentes corrigiram em CÓPIAS na própria pasta (`obra-m/levantamento/<frente>/scripts/`); os scripts da squad
estão intactos. Critério de fechamento de cada uma: rodar o Obra M com o script da squad e reproduzir o número da frente;
regressão TAG (263,17 / 260,87 / 335,74) e Obra A intactas.

| # | Script | Falha | Correção já provada (cópia) |
|---|---|---|---|
| G1 | `levantamento-dwg-c1.py` | não filtra camada congelada NA VIEWPORT: 009–011 traziam alimentadores e telecom | cabos-subsolo-terreo/c1_multi.py |
| G2 | `levantamento-grafo.py` | limite de 60 pt descarta luminária 2x32 em prancha a 1:54 (tolerância em papel, R27.17) | cabos-subsolo-terreo |
| G3 | `levantamento-quadros.py` | lista do QLNE-GUA truncada no circuito 27 (a 025 vai a 39) | cabos-subsolo-terreo/work/quadros/q025_regerado.json (ainda trunca: causa aberta) |
| G4 | `dividir_atravessadas` (frente) / grafo | corta eletroduto em ponto de OUTRO plano (piso sob luminária de teto) e cria vertical falsa | regra "corte só no mesmo plano" |
| G5 | `levantamento-calcular.py` / leitura | nó com caixas empilhadas: todos os circuitos descem à caixa mais alta; caixa de telecom fundida ao nó elétrico | R27.7 por ponta: até a caixa onde o eletroduto do trecho termina; ponto próprio pelo LINK de tipo compatível; SPHE-ELO fora pelo nome |
| G6 | `levantamento-dwg-leitura.py` | "ponta morta" sem chamada (tê → caixa do chuveiro) fica sem circuito | dono = LINK do ponto de chegada |
| G7 | `levantamento-dwg-nos.py` | símbolo "sobe/desce" (ELE-ELO-EQP) entra no grafo como trecho e leva vertical | símbolo fora do grafo |
| G8 | exportação de cabos | terra de grupo copiado aos circuitos; regra correta = nº de tiques T desenhados no trecho | assert "terra ≤ tiques; F/N/R escritos = somados" |
| G9 | ezdxf `virtual_entities()` | devolve estados OCULTOS de bloco dinâmico (invisible=1): EFO-CAL da 007 147,74 × 100,27 m | filtro invisible |
| G10 | `ler-dwg comprimentos --layout` | conta inteiro o segmento que cruza viewport poligonal (006: 14,08 × 12,76) | recorte pelo polígono (conferencia/infra_tel/scripts/vp_medir.py) |
| G11 | atribuição de Ø | rótulo mais próximo erra em feixe com rótulos empilhados (021, 3 tubos por elevador) | Ø pela sigla do próprio tubo |

## 5e. Ferramentas que ainda são do projeto (Obra M, 18/10/2026) — a generalizar quando a 2ª obra pedir
Critério de promoção (KISS): só quando outra obra repetir o uso. Até lá, a referência é a pasta do Obra M.

| # | Peça (Obra M) | O que falta para ser da squad | Fechamento |
|---|---|---|---|
| G12 | ~~`levantamento/integracao/integrar.py`~~ **FECHADO 19–20/10 (Obra V)** | `scripts/levantamento-integrar-bases.py --config` + `levantamento-verificar-bases.py`; config da obra em YAML; regressão Obra A: 4 spec idênticos | 2ª obra na mesma base gerou sem editar código ✔ |
| G13 | `reports/dashboard/dash_obram.py` (do TAG `dash.py`) | dashboard paramétrica (famílias ou categorias, cartões, cabos opcionais) | TAG e Obra M regeneram idênticos pelo mesmo script |
| G14 | `reports/eap/dados.py` + `montar_eap.ps1` | regras prancha→local e item→código EAP em YAML; script do Excel sem nomes de aba fixos | EAP de outra obra sem editar o PowerShell |
| G15 | `integracao/familias.py` | regras de família em YAML com teste (MEC × busway × QDC já pegaram) | teste de 20 descrições-armadilha |
| G16 | conferência visual | exportar por área de impressão (R31.32) virar script da squad (`excel-exportar-trechos.ps1`) | usado em 2 entregas |

## 5f. Obra V (20/10/2026) — o que ficou para a próxima obra Revit
| # | O quê | Situação | Fechamento |
|---|---|---|---|
| G17 | Adaptadores Revit do teste-motor (`obra-v/findings/teste-motor/adaptadores/`: faixa_hatch, pecas_por_insert, pontos_eletricos_insert, plotar_com_camadas) e os scripts das frentes (`obra-v/levantamento/<frente>/scripts`) | usados por 6+ frentes, ainda cópias por frente | promover para `scripts/revit-*.py` quando a 2ª obra Revit chegar (KISS), com regressão nas 3 plantas-tipo do Obra V |
| G18 | Filtro do símbolo de tubo vertical (cruz de 0,115–0,20 m) e deduplicação de geometria repetida do Revit | resolvido na frente san-torre (cópia) | entrar no extrator de tubos da squad (R33.2/R33.3) |
| G19 | Ponto "só no símbolo" (sem bloco no modelo) | resolvido na frente ele-tipo por casamento símbolo × bloco | detector geral símbolo × bloco por prancha (R33.1) |
