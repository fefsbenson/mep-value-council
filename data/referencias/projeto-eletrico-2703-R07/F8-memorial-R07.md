# Memorial descritivo e de cálculo — instalações elétricas

**Reforma Apto 2703 · endereço omitido · endereço omitido, Cidade Exemplo/SP** · Cliente: Cliente A
Base: Arquitetura Arquiteta B, executivo R04 · Revisão R07 · 06/11/2026 · Responsável técnico: Responsável Técnico (exemplo) · CREA-UF 0000000000 · Engenharia Exemplo · ART a preencher

## 1. Objeto

Projeto das instalações elétricas de baixa tensão da reforma do apartamento: pontos de força e de iluminação com os
comandos, divisão de circuitos, dimensionamento de condutores e proteções, infraestrutura de eletrodutos e caixas, quadro
de distribuição (reaproveitando o QLG existente WEG QDW02-36-BE) e lista de material. Desenhos (R07): EL-01A (planta de pontos e
comandos: símbolos, circuitos, comandos e texto do original), EL-01B (planta de eletrodutos e enfiação: marcas de condutor
e trechos), EL-02 (diagrama unifilar), EL-03 (quadro de cargas,
demanda, trilhos e etiquetas), EL-04 (detalhes), EL-05 (anexo de conferência: eletrodutos e enfiação por trecho), EL-06 (planta de cotas
de locação), EL-07 (detalhes ampliados a 1:20 das áreas densas) e EL-08 (planta de identificação dos trechos).

## 2. Normas e documentos de referência

- ABNT NBR 5410:2004 — Instalações elétricas de baixa tensão (critério de todo o dimensionamento).
- ABNT NBR 14136 — plugues e tomadas; ABNT NBR NM 60898 — disjuntores; ABNT NBR NM 61008 — DR; ABNT NBR NM 247-3 —
  cabos isolados em PVC; ABNT NBR 15465 — eletrodutos de PVC.
- Enel Distribuição São Paulo, Especificação Técnica nº 1569 (CNC-OMBR-MAT-24-1569-EDBR), versão 01, 29/01/2024 —
  conexão individual em BT: "a determinação da demanda é de responsabilidade do Responsável Técnico".
- EDP São Paulo, PT.DT.PDN.03.14.020, versão 06 (vigência 23/03/2022), item 6.5.2 — método de demanda adotado como
  substituto documentado (o documento específico da Enel SP não está publicado).
- Projeto executivo de arquitetura R04 (folhas 9, 10, 12, 14 e 15); proposta de automação TNK-202609-065 (referência);
  pedido de venda LG ACKVKK (03/11/2026) e ficha da condensadora LG Z5UW36GFB1 (PDB MFL67502717).

## 3. Base do projeto e decisões (F1)

- Inventário de 68 pontos da folha 9 (manter, alterar, novo; os removidos não entram), com os comandos da folha 14
  (28 grupos de acionamento) e a parede de TV pela folha 10.
- Tensão: tomada sem indicação 127 V (F+N+PE); 220 V (F+F+PE) onde a planta marca e nas tomadas de equipamento.
- Todo interruptor com fase, neutro e terra na caixa (previsão de automação); comando three-way convencional, que funciona
  sem módulo. Com automação instalada, os viajantes ficam como reserva ou são reaproveitados conforme o fabricante.
- Quadro existente reaproveitado ao máximo; trocas justificadas na seção 7.
- Cabeceira da Suíte Master pelo detalhe "elétrica pretendida após a marcenaria" (5I+1S e 5P+1S a 0,85 m); a tomada com
  USB existente fica. BWC da Suíte 02 em paralelo (folha 14). Cooktop a gás.

## 4. Previsão de carga (NBR 5410 9.5.2)

### 4.1 Iluminação

Carga real das fitas e das luminárias, conferida com o mínimo por área (9.5.2.1.2: 100 VA até 6 m² + 60 VA a cada 4 m²
inteiros); adotada a maior por cômodo. **1.853 VA.** Exemplo, fita do bar (C5, 1,27 m):

$$ S = 15 W/m × L ÷ η ÷ FP = 15 × 1,27 ÷ 0,85 ÷ 0,90 = 24,9 VA

### 4.2 Tomadas e equipamentos

- TUG (9.5.2.2.2): banheiros, cozinha, área de serviço e bar (local análogo à copa) com 600 VA até 3 pontos e 100 VA nos
  demais; outros cômodos 100 VA por ponto. Unidade = ponto de tomada (caixa). **9.800 VA** (R04: sem a tomada do lavabo,
  excluída na revisão — ver seção 13).
- TUE (9.5.2.3): potência do equipamento. **14.290 VA** (condensadora LG Z5UW36GFB1: MCA 20,4 A ÷ 1,25 × 220 V = 3.590 VA).
### 4.3 Carga instalada

- **Carga instalada: 25.943 VA** — 14.253 VA em 127 V e 11.690 VA em 220 V.

## 5. Divisão de circuitos (NBR 5410 4.2.5.5, 9.5.3.2 e 9.5.3.3)

Iluminação separada das tomadas e dividida em social (01) e íntima (13); TUE acima de 10 A em circuito exclusivo; tomadas
de cozinha, bar e área de serviço só em circuitos desses locais; bancada da cozinha em dois circuitos (06 e 14). Fases:
A 8.698 · B 8.595 · C 8.650 VA, desequilíbrio 1,2 %.

| Nº | Circuito | VA | V | Fase | Ib (A) | Disjuntor | Seção (mm²) | ΔV | DR |
|---|---|---|---|---|---|---|---|---|---|
| 01 | Iluminação social: corredores, lavabo, sala, bar, cozinha, gourmet e as 2 marcenarias | 1.186 | 127 | A | 9,3 | C10 1P | 1,5 | 3,24 % | IDR AC |
| 02 | TUG Suíte Master + BWC Suíte Master | 1.600 | 127 | B | 12,6 | B16 1P | 2,5 | 2,60 % | IDR AC |
| 03 | TUG Suíte 02 | 900 | 127 | C | 7,1 | C16 1P | 2,5 | 1,32 % | IDR AC |
| 04 | TUG BWC Suíte 02 | 1.200 | 127 | B | 9,4 | C16 1P | 2,5 | 1,19 % | IDR AC |
| 05 | TUG sala + corredor dos quartos | 800 | 127 | B | 6,3 | C16 1P | 2,5 | 0,96 % | IDR AC |
| 06 | TUG cozinha A: bancada leste 1º grupo, parede norte, 127 V da cuba e do cooktop, coifa | 1.200 | 127 | C | 9,4 | C16 1P | 2,5 | 1,55 % | IDR AC |
| 07 | TUE adega (bar) | 600 | 220 | AB | 2,7 | C10 2P | 2,5 | 0,18 % | DR tipo A |
| 08 | TUE micro-ondas (ilha) | 1.500 | 127 | C | 11,8 | C16 1P | 2,5 | 1,67 % | DR tipo A |
| 09 | TUE lava-louças | 2.000 | 220 | BC | 9,1 | C16 2P | 2,5 | 0,83 % | DR tipo A |
| 10 | TUE forno elétrico | 3.300 | 220 | CA | 15,0 | C20 2P | 4,0 | 1,00 % | DR tipo A |
| 11 | TUE lava e seca | 2.200 | 220 | AB | 10,0 | C16 2P | 2,5 | 1,06 % | DR tipo A |
| 12 | TUE condensadora multi-split 36k | 3.590 | 220 | AB | 16,3 | C20 2P | 4,0 | 0,95 % | DR tipo A |
| 13 | Iluminação íntima: Suíte Master, Suíte 02 e os dois BWC | 667 | 127 | A | 5,3 | C10 1P | 1,5 | 1,83 % | IDR AC |
| 14 | TUG cozinha B: bancada leste 2º grupo e tomada após a cuba | 700 | 127 | A | 5,5 | C16 1P | 2,5 | 0,94 % | IDR AC |
| 15 | TUG ilha (torre) + bar | 1.800 | 127 | C | 14,2 | C16 1P | 2,5 | 2,21 % | IDR AC |
| 16 | TUE geladeira + cervejeira | 800 | 127 | B | 6,3 | C16 1P | 2,5 | 1,06 % | IDR AC |
| 17 | TUG bancada gourmet | 1.300 | 127 | A | 10,2 | C16 1P | 2,5 | 2,16 % | IDR AC |
| 18 | TUG área de serviço | 600 | 127 | C | 4,7 | C16 1P | 2,5 | 0,98 % | IDR AC |

Circuito 12: condensadora multi-split LG Z5UW36GFB1 36k, 220 V (pedido de venda LG ACKVKK): MCA 20,4 A, disjuntor máximo
(MOP) 22 A → **C20 2P**, cabo de 4 mm² (Iz 32 A ≥ MCA). Corrente de projeto Ib = MCA ÷ 1,25 = 16,3 A. As quatro
evaporadoras (2 × hi wall 9k AMNW09GSAA1, cassete 12k AMNW12GTUC0 e cassete 24k AMNW24GTTC0) são alimentadas
**pela condensadora**, pelo cabo de interligação do fabricante: não têm circuito no quadro. A infraestrutura de interligação
(eletrodutos, cabo de comunicação e alimentação das evaporadoras) é do projeto de climatização.

## 6. Dimensionamento (NBR 5410)

### 6.1 Método de instalação e capacidade de condução

Método B1 (Tabela 33): condutores isolados em eletroduto embutido. Capacidade pela Tabela 36 (cobre, PVC 70 °C, 2
condutores carregados): 1,5 mm² = 17,5 A · 2,5 mm² = 24 A · 4 mm² = 32 A. Temperatura 30 °C, fator 1,00 (Tabela 40).

### 6.2 Agrupamento

No máximo 3 circuitos por eletroduto, fator 0,70 (Tabela 42); condensadora em eletroduto exclusivo (fator 1,00).

$$ Iz = Iz₀ × f_T × f_A = 24 × 1,00 × 0,70 = 16,8 A   (2,5 mm²)
$$ Iz = 17,5 × 1,00 × 0,70 = 12,2 A   (1,5 mm²)

### 6.3 Seções mínimas e condutores de proteção

1,5 mm² em iluminação e 2,5 mm² em força (Tabela 47). Neutro igual à fase (monofásico); PE igual à fase (Tabela 58).

### 6.4 Corrente de projeto e coordenação

Ib = S ÷ V nos circuitos de 127 V e nos de 220 V (fase-fase). Coordenação (5.3.4.1): Ib ≤ In ≤ Iz; com disjuntor NBR
NM 60898, I2 = 1,45 In, e basta In ≤ Iz. Por isso os C20 existentes dos circuitos em 2,5 mm² passam a C16 e os de
iluminação em 1,5 mm² a C10. O forno mantém o C20 2P com cabo de 4 mm². Exemplo, circuito 1:

$$ Ib = S ÷ V = 1.186 ÷ 127 = 9,34 A  ≤  In = 10 A  ≤  Iz = 12,2 A

### 6.5 Queda de tensão

No máximo 4 % no circuito terminal (6.2.7), com ρ = 0,0213 Ω·mm²/m (cobre a 70 °C) e o comprimento com 10 % de folga,
estimado pela folha 9 (escala calibrada por 5 cotas, erro ≤ 0,35 %). Maior valor, circuito 1:

$$ ΔV = 2 · ρ · L · Ib ÷ (S · V) = 2 × 0,0213 × 15,5 × 9,34 ÷ (1,5 × 127) = 3,24 %  ≤  4 %

## 7. Proteção e quadro

- Geral MDW C40 3P existente → IDR 4P 40 A 30 mA tipo AC existente (trilho 2: iluminação e TUG) e o **DR 4P 40 A 30 mA tipo A novo**
  (trilho 3: 220 V com inverter ou eletrônica e o micro-ondas). Neutro do grupo tipo A em borne próprio (N2),
  isolado do barramento N1; PE comum. Cobre o exigido pela 5.1.3.2.2 (banheiros, cozinha, serviço, área gourmet).
- Disjuntores: 2 mantidos (B16 nº 02, C20 2P nº 10), 10 trocados, 6 novos e o DR novo; ocupação de 34 dos 36 módulos.
- Sem reserva para cooktop por indução: **cooktop por indução exige adequar o quadro e, provavelmente, a entrada de energia.**

## 8. Demanda e entrada de energia

### 8.1 Método

EDP SP PT.DT.PDN.03.14.020 v06, item 6.5.2 (a Enel SP ET 1569 v01 deixa o método ao responsável técnico): (a) iluminação
e tomadas, com as TUE comuns (Tabela 005); (d) forno, lava-louças, lava e seca e micro-ondas, 4 aparelhos (Tabela 009),
com a potência de placa convertida por FP 0,8; (f) ar-condicionado, fator 1.

### 8.2 Cálculo

$$ D = a + d + f = 13.353 × 0,24 + 10.425 × 0,70 + 3.590 × 1,00 = 3.204,7 + 7.297,5 + 3.590 = 14.092 VA
$$ Capacidade do geral = √3 × V × In = √3 × 220 × 40 = 15.242 VA
$$ I = D ÷ (√3 × V) = 14.092 ÷ (√3 × 220) = 37,0 A por fase (equilibrada)

### 8.3 Decisão registrada


| Condensadora | Demanda | % do geral C40 3P (15.242 VA) |
|---|---|---|
| LG Z5UW36GFB1 36k (definitiva) | 14.092 VA | 92,5 % |

**Padrão adotado: MANTER o geral C40 3P**, que já atende Ib ≤ In, com **duas verificações obrigatórias na obra:**
**(a) seção do alimentador existente ≥ 10 mm²; (b) disjuntor da medição do prédio ≥ 40 A.** O quadro original da
construtora já tinha os mesmos TUE de 220 V sob o mesmo C40; a reforma acrescenta a adega (600 W) e tomadas de uso geral.
Alternativa registrada e **não decidida**: geral 50 A 3P, condicionada a alimentador e medição compatíveis e à
concessionária. Decisão do proprietário.

## 9. Infraestrutura e enfiação

Pontos geolocalizados pelos vetores da folha 9 (R03): a caixa fica na face da parede, no símbolo da arquiteta, e o
símbolo gira com a parede; pontos da mesma caixa ficam lado a lado; cotas de locação na EL-06. Rede no teto (laje/forro)
com 14 caixas de passagem; tomadas com descida da laje até a caixa; pontos da ilha pelo piso
(corte de contrapiso de ≈ 3,7 m × 0,10 m). Eletroduto corrugado PVC; ocupação ≤ 40 %
(6.2.11.1.6); caixa a cada 15 m ou 3 curvas (6.2.11.1). Condutores marcados em cada trecho da planta EL-01B
(fase, neutro, retorno com a letra do comando, viajantes e terra; o neutro do circuito 8, no DR tipo A, rotulado N2);
enfiação por tipo de comando na EL-04; anexo de conferência por trecho na EL-05 (T01–T102 e interligações L01–L06) e
etiqueta de cada trecho, com os circuitos, na EL-08.
Cabeceira norte da Suíte Master em 4×4 profunda, sem emendas na caixa de comando; se o módulo de automação pedir mais
volume, a caixa do teto acima recebe o módulo ou uma 4×2 adjacente. Cores: fase preto (2ª fase de 220 V vermelho), neutro
azul-claro, terra verde-amarelo, retorno e viajante cinza.

## 10. Lista de material (resumo; detalhe em F8-material.xlsx)

| Item | Quantidade | Un. |
|---|---|---|
| Condutor 1,5 mm² (todas as cores) | 1.020,8 | m |
| Condutor 2,5 mm² | 1.045,5 | m |
| Condutor 4 mm² | 104,1 | m |
| Eletroduto DN20 — corrugado reforçado (laranja), piso | 19,0 | m |
| Eletroduto DN20 — corrugado flexível (amarelo), laje/forro/parede | 267,6 | m |
| Eletroduto DN25 — corrugado flexível (amarelo), laje/forro/parede | 67,9 | m |
| Eletroduto DN32 — corrugado flexível (amarelo), laje/forro/parede | 21,9 | m |
| Caixas novas (todas) | 91 | un |
| Disjuntores (novos e trocas) | 16 | un |
| DR 4P tipo A | 1 | un |
| Tomadas 10 A (compra) | 42 | un |
| Tomadas 20 A 127 V (compra) | 25 | un |
| Tomadas 20 A 220 V (compra) | 4 | un |
| Interruptores (módulos) S / P / I | 14 / 26 / 5 | un |
| Placas | 50 | un |
| Corte de contrapiso (ilha) | 0,4 | m² |

Condutores por seção e cor (com 10 % de sobra e as interligações entre luminárias do mesmo grupo):

| Seção | Cor | Compra | Rolos de 100 m |
|---|---|---|---|
| 1,5 mm² | azul-claro | 173,2 m | 2 |
| 1,5 mm² | cinza | 571,4 m | 6 |
| 1,5 mm² | preto | 103,0 m | 2 |
| 1,5 mm² | verde-amarelo | 173,2 m | 2 |
| 2,5 mm² | azul-claro | 314,0 m | 4 |
| 2,5 mm² | preto | 348,5 m | 4 |
| 2,5 mm² | verde-amarelo | 348,5 m | 4 |
| 2,5 mm² | vermelho | 34,5 m | 1 |
| 4,0 mm² | preto | 34,7 m | 1 |
| 4,0 mm² | verde-amarelo | 34,7 m | 1 |
| 4,0 mm² | vermelho | 34,7 m | 1 |

**Estimativas:** comprimentos (pela folha 9), sobras de 10 %, luvas, buchas e o corte de contrapiso. Luminárias, lâmpadas,
fitas e fontes são do projeto de iluminação (folha 12), fora desta lista, exceto a recomendação de subir 6 fontes.

## 11. Premissas: confirmadas e a confirmar

### 11.1 Confirmadas pelo operador (R05)
- Cooktop a gás (por indução exigiria adequar o quadro e a entrada).
- Forno 3.300 W, lava-louças 2.000 W, lava e seca 2.200 W e adega 600 W.
- Ar-condicionado: LG em definitivo, condensadora Z5UW36GFB1 36k com 4 evaporadoras (circuito 12 em C20 2P).
- Na obra: locação das caixas da parede do shaft e dos pontos marcados "conferir".

### 11.1b Ainda a confirmar (cliente)
- Potências adotadas sem placa: geladeira 500 VA, micro-ondas 1.500 W, cervejeira 300 VA, coifa 300 W, secador 600 VA
  nos banheiros.
- Demanda e entrada: padrão C40 com as verificações da seção 8; alternativa de 50 A não decidida.

### 11.2 Arquiteta
- Cabeceira da Suíte Master pelo detalhe "após a marcenaria"; caixa 4×4 profunda sem emendas.
- BWC da Suíte 02 com interruptores SIMPLES (folha 9; R04 revoga a leitura da folha 14); arandelas do lavabo e exaustor ligado à luz principal (C1).
- Duas paredes de TV na Suíte 02; "tomada externa" é acabamento (sobrepor ou embutir).
- Ponto de força 127 V dentro das marcenarias MC e MG; torre da ilha com 4 tomadas 10 A.
- Seis fontes de fita no tamanho seguinte (carga ≤ 80 %); PAR16 no pendente tube; sugestão: Halopin G9 → G9 LED 127 V
  (4 a 5 W), com menos calor e menos carga (a carga calculada considera os 40 W halógenos).

### 11.3 Obra
- Alimentador ≥ 10 mm² e disjuntor da medição ≥ 40 A (antes de energizar).
- Sequência de fases do pente (L1-L2-L3 a partir da posição 1); o que alimenta hoje o C20 sem etiqueta.
- Furação do QLG para 7 eletrodutos; no máximo 3 circuitos por eletroduto e a condensadora sozinha na rota real.
- Corte de contrapiso até a ilha; caixa existente de 22,5 × 23,5 cm (quadro de telecom, fora da carga).
- Diâmetros reais de cabos e eletrodutos comprados (ocupação); medidas no local.
- Disjuntor ou seccionador local junto à condensadora (boa prática de manutenção; conferir no manual de instalação LG).

## 12. Verificações antes de energizar (NBR 5410, seção 7)

1. Inspeção visual (7.2): identificação dos circuitos e das etiquetas do EL-03; tomadas de 220 V identificadas; cores
   dos condutores; neutros N1 e N2 separados depois dos DR; aperto dos bornes do quadro e das caixas.
2. Continuidade dos condutores de proteção e das ligações equipotenciais (7.3.2), em todas as tomadas, pontos de luz e
   caixas de comando.
3. Resistência de isolamento (7.3.3), com o quadro desligado e as cargas desconectadas: ensaio em 500 V cc, mínimo de
   0,5 MΩ por circuito (Tabela 60).
4. Polaridade: fase no borne de fase de cada tomada e interruptor interrompendo a fase (ou o retorno do three-way).
5. Tensões de serviço: 127 V F-N e 220 V F-F nas tomadas indicadas; sequência e equilíbrio das fases no quadro.
6. DR: botão de teste dos dois dispositivos e ensaio de disparo por circuito com instrumento.
7. Funcionamento: cada grupo de acionamento C1…C13 pelos seus interruptores (simples, paralelo e intermediário).
8. Entrada: confirmação das duas verificações da seção 8 antes de fechar o geral com toda a carga.

## 13. Revisão R04 — comentários do operador sobre a R03

Regra-mãe: onde o projeto elétrico tinha algo que o executivo R04 do Cliente A (folha 9) não tem, prevalece o do Cliente A.
Conferência 1 (folha 9 × R03, nos dois sentidos): nenhum ponto faltando, nenhum ponto removido presente; o que se havia
perdido era a representação, mais três erros de tipo no BWC da Suíte 02.

### 13.1 Mudanças de engenharia

- **Tomada do lavabo (LV-03) excluída.** Não existe no executivo. Registro técnico: a NBR 5410, 9.5.2.2.1 a), pede um
  ponto de tomada junto ao lavatório; a exclusão é decisão do projetista responsável. O circuito 4 passa a 1.200 VA.
- **BWC da Suíte 02: interruptores simples.** A folha 9 diz simples; a F1 tinha seguido a folha 14 (paralelo, decisão
  B2). Revogada: a folha de pontos prevalece sobre a de comandos no tipo de interruptor. O grupo perde os viajantes.
- **Varanda (P18 e D2).** Os 4 paralelos (C7, C9, C10, C11) vão para a parede ao lado da TV. Na parede do shaft, duas
  caixas 4×2: uma com 2 interruptores simples a 1,10 m (C12 e C13) e outra com as 2 tomadas de 10 A a 0,30 m, que
  continuam no circuito 5 (TUG sala e corredor, 800 VA). Locação a confirmar na obra.
- **Posições:** a CZ-07 vai para a parede da tomada de 2,08 m; as três tomadas da gourmet ficam num ponto só; a SA-02 e
  dois pontos da parede de TV encostam na parede. A linha vermelha grossa da revisão (D1) foi ignorada, por orientação
  do operador.

### 13.2 Representação

Todo ponto de parede traz o texto do original (situação, quantidade, tipo, caixa, altura) na cor da situação. As caixas
viram conjuntos (haste com os símbolos encadeados e "xN"). O eletroduto entre luminárias do mesmo grupo está desenhado.
A leitura do tipo no inventário estava errada para os IDs com algarismo (B2, S2): corrigida (20 A do BWC 02).

## 14. Revisão R05 — comentários do operador sobre a R04

### 14.1 Comandos da sala

| Conjunto | Onde | Teclas | Comanda |
|---|---|---|---|
| 1 (SA-02) | entrada, ao lado da porta, 4×4 a 1,12 m | 1 S + 5 P | C8 (simples); C7 e C9 em par com o 2; C10 e C11 em par com o 3 |
| 2 (SA-06) | parede ao lado da TV, 4×4 a 1,10 m | 2 P | C7 e C9 |
| 3 (SA-08) | parede do shaft (varanda), **4×4** a 1,10 m | 2 S + 2 P | C12 e C13 (simples); C10 e C11 (paralelos) |

A caixa 4×2 comporta até 3 módulos; com 4 teclas o conjunto 3 passa a 4×4. A caixa das 2 tomadas de 10 A (4×2 a 0,30 m,
circuito 5) continua separada, logo abaixo. Comandos, retornos e viajantes refeitos na F5; marcas, cotas e detalhes
refeitos. Material: 2 paralelos a menos no conjunto 2, 2 a mais no conjunto 3, uma caixa 4×4 no lugar de uma 4×2.

### 14.2 Ar-condicionado e premissas

Condensadora LG Z5UW36GFB1 em definitivo: circuito 12 em C20 2P com 4 mm², carga de 3.590 VA (pela MCA) e demanda de
14.092 VA (92,5 % do geral). A outra marca estudada saiu de todos os documentos. As potências do forno,
da lava-louças, da lava e seca e da adega e o cooktop a gás foram confirmados.

### 14.3 Representação e conferência

Identidade do responsável técnico nos carimbos, na capa e na assinatura. A tomada de 220 V das bancadas (BA-02, CZ-05 e
CZ-07) ganhou símbolo próprio no conjunto (dois de 20 A, um 127 V e um 220 V). A conferência de tipo passou a comparar,
conjunto por conjunto, o texto do original, o desenho e os módulos do material: 46 conjuntos, 0 divergência.

## 15. Revisão R06 — revisão final e auditoria elétrica

### 15.1 Planta e entrega
- Toda marca de condutor na EL-01: 102 trechos e 6 interligações, 0 trecho sem bloco de marcas. A EL-07 repete as das
  áreas densas em 1:20, iguais às da EL-01 (conferido).
- Junto ao símbolo, só o circuito (e a letra no interruptor); quantidade e altura ficam no texto do original, agora com
  2,0 mm.
- Interligação de luminárias em segmentos retos, luminária a luminária (árvore mínima). Os dois pendentes da Suíte
  Master (C6 e C7) têm uma luminária só e não têm interligação; por isso são L01 a L06.
- Nova EL-08: planta de identificação dos trechos (etiqueta T/L e circuitos), conferida com a EL-05 (108 = 108).
- Logotipo dentro do carimbo nas 8 folhas, conferido pela posição da imagem.

### 15.2 Auditoria elétrica (recalculada pela árvore de derivações, independente do roteador)
- Rede em árvore (15 nós, 14 trechos entre nós): todo ponto de todo circuito ligado ao QLG; condutores de cada um dos
  102 trechos recalculados por destino e comparados com a F5 e com as marcas: 0 divergência.
- Iluminação só com pontos de luz; cozinha, bar e serviço só em circuitos próprios; 220 V com F+F+T e disjuntor 2P;
  127 V com F+N+T; retorno de cada letra no circuito de iluminação do grupo; F, N e PE em toda caixa de comando; 2
  viajantes por par de paralelos (conjuntos 1, 2 e 3 da sala inclusive); até 3 circuitos por eletroduto; seções = F4.
- Circuito 16 com dois TUE (geladeira e cervejeira, 6,3 A): permitido, porque a NBR 5410 (9.5.3.1) só exige circuito
  próprio acima de 10 A.
- Corrigido: o neutro do circuito 8 (micro-ondas, no DR tipo A) não era distinguido nas marcas nem no anexo; agora é N2.
- Conferência da conferência: com 5 defeitos plantados numa cópia da rede, a auditoria acusou os 5.

## 16. Revisão R07 — planta elétrica em duas folhas (opção A do operador)

A EL-01 virou duas plantas A1 1:25. A EL-01A traz os pontos e comandos: símbolos e conjuntos, circuito e letra junto ao
símbolo, texto do original, pontos de luz e tabela de comandos, com o eletroduto em traço leve, sem marcas. A EL-01B traz
os eletrodutos e a enfiação: marcas de condutor em todo trecho e interligação, etiqueta do trecho e o DN quando não é
Ø20, sem o texto do original. As duas têm os balões para a EL-07.

| Medida de legibilidade | R06 (planta única) | R07 |
|---|---|---|
| Texto do original dentro das 3 regras (2 mm, ≤ 3 linhas, chamada ≤ 10 mm sem cruzar eletroduto) | 18 de 46 | 30 de 46 (EL-01A) |
| Texto do original cruzando eletroduto | 5 | 0 |
| Texto do original com chamada > 10 mm, sem cruzar | 23 | 12 |
| Texto do original no detalhe (EL-07) ou na lista da folha | — | 1 no detalhe C · 3 na lista "G1" |
| Chamadas de marcas > 12 mm | 16 | 16 (EL-01B) |

As chamadas longas de marcas ficam nos troncos das áreas densas (Suíte Master, BWC Master e cozinha): a leitura delas é a
EL-07, em 1:20.

## 17. Documentos

EL-01A, EL-01B e EL-02 a EL-08 R07 (DXF, PDF e PNG, CADCraft 0.17, em F7-desenho/R07); F1 a F7 (inventário, carga, circuitos,
dimensionamento, infraestrutura, quadro, desenho); F8-material-R05.xlsx; este memorial. Cálculos reproduzíveis por f2_carga.py → f8_material.py.
