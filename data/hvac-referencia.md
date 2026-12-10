# HVAC — Guia de referência do conselho (climatização, ventilação, exaustão e pressurização)

**Versão 1.1 — 21/10/2026.** Base montada por cinco frentes de pesquisa com brief e regra de evidência comuns, conferência
cruzada entre elas e conferente independente. **Primeira obra real:** Obra G 2703/2603 (reforma residencial, multi-split,
pacote de cotação — `tasks/cotar-climatizacao.md`, Categoria 35). O levantamento de prédio inteiro ainda não rodou em obra:
o primeiro é teste cego (R27.36).

| O que | Onde |
|---|---|
| Este guia (lido na ativação do `hvac-specialist`) | `data/hvac-referencia.md` |
| Normas vigentes e SP × SC, em YAML | `data/norms-reference.yaml` → `hvac` |
| Números de levantamento (Ø por fabricante, parede, isolamento, dreno, kits, VRF, dutos, listas-modelo) | `data/hvac-levantamento.yaml` |
| Preços out/2026 SP e SC | `data/precos-hvac-referencia.yaml` |
| Multi-split e mini-VRF por marca: limites, códigos, o que NÃO existe, conferência de compatibilidade, regras de troca | `data/hvac-multisplit-marcas.yaml` |
| Pacote de cotação de obra pequena (escopo de instalação, equipamentos por marca, estudo ao cliente) | `tasks/cotar-climatizacao.md` |
| Reengenharias H-AC1 a H-AC35 (resumo) | `data/reengineering-catalog.md` → PADRÕES DE HVAC |
| Dossiês completos, com fonte e confiança de cada número | `data/hvac-pesquisa/` (A normas · B projeto · C instalação e levantamento + notas por fabricante · D preços · E reengenharia e análise crítica · relatórios de ventilação, elétrica e dutos) |
| Fontes primárias (manuais com página, ITs/INs, cadernos SINAPI, tabelas INMETRO) | `$MVC_BIBLIOTECA/hvac/` (fora do git) |

**Confiança:** A = fonte primária lida · B = secundária confiável · C = regra de mercado, cálculo ou inferência. O conteúdo
das normas ABNT veio de cópias não oficiais ou de fonte secundária (as normas são pagas): **antes de citar item de norma em
documento assinado, conferir na norma comprada.** Ao cliente vai o critério de engenharia, nunca a fonte nem a ferramenta.

---

## 1. O que muda o jogo (ler antes de qualquer análise)

1. **NBR 16401: Partes 1 e 2 de 2024 valem; a Parte 3 de 2024 foi cancelada em 06/2025** "sem substituição". O CB-055
   recomenda a edição de 2008. Citar 16401-3:2024 é apoiar-se em norma cancelada. O SINAPI 06/2026 ainda a cita: não copiar.
2. **Ar exterior pelo maior valor** entre a NBR 16401-3:2008 e os **27 m³/h por pessoa da Portaria MS 3.523/1998**, que
   segue em vigor. Em sala de reunião, auditório e salão de festas a Portaria dobra a vazão do nível 1 da norma.
3. **RE ANVISA 09/2003 foi revogada** (RDC 886/2024); a **NBR 17037** é a referência do PMOC. A **Lei 13.589 (PMOC) não tem
   limiar de capacidade**; os 5 TR da Portaria são para exigir responsável técnico.
4. **NBR 16655 NÃO é norma de segurança de refrigerante** (é instalação de split residencial até 18 kW). Limite de carga
   por ambiente: **NBR 16069 / NBR ISO 5149** — a menor sala atendida manda. R-410A 0,44 kg/m³ (EN 378): VRF em dormitório
   pequeno estoura com facilidade. Hi-wall R-32 sem restrição até 1,842 kg (manual LG). **Em multi-split a carga é a do
   SISTEMA** (fábrica + g/m além da pré-carga) e vale para cada ambiente servido: LG Z5UW48GFB1 com 72,8 m ≈ 3,3 kg →
   6,8–10,2 m² de piso por ambiente pela tabela IEC 60335-2-40 do manual; suíte de 9 m² fica no limite e adega fechada
   (~3 m²) não atende sem medidas adicionais (Obra G, 2026-10).
5. **Não existe Ø de linha padrão por BTU/h.** O 24k sai com 1/4+1/2, 1/4+5/8 ou 3/8+5/8; o 12k da Springer usa 1/2"; o 18k
   da Elgin usa 3/8". Pré-carga vai de 5 m a 30 m; a Carrier 38CCVA vem com 500 g.
6. **Cobre 1/32" (0,79 mm) em 5/8" e 3/4" fica abaixo do mínimo** de Daikin, LG split, LG Multi V 5 (0,99 mm pelo manual em
   português — o dos EUA diz 0,76 e não vale aqui), Samsung e Midea V6R. E o isolamento da linha de gás de VRF tem de
   resistir a **≥ 120 °C** (VRV 5, Midea V6R, LG MV5): o elastomérico comum vai a 105 °C.
7. **SP não é SC** na pressurização (inversor × damper; GMG e reserva dispensados até 80 m em SP; em SC, antecâmara a 45 Pa,
   GMG, reserva, gradiente e detector por apartamento sempre) e na garagem (SP 5 renovações/h ininterruptas; SC 300 m³/h
   por vaga com sensor de CO a 40 ppm). Escada pressurizada em SP é **alternativa**, não obrigação geral.
8. **Carga do sistema é a máxima simultânea, não a soma dos picos** (NBR 16401-1, 6.3.1.1 e 6.4.1). Somar evaporadoras para
   dimensionar condensadora, entrada ou gerador é o erro mais caro.
9. **"HP" de VRF não é TR:** LG Multi V 5 de 10 HP = 28,0 kW ≈ 8 TR. Converter 1:1 superestima 20–25 %.
10. **A CELESC não tem parcela de AC para apartamento:** a demanda residencial sai só da área (N-321.0003, Tab. 02); ler
    isso como "AC embutido" é interpretação (C). Somar o AC por cima é critério mais conservador, que a norma permite
    (5.6.1.2) — não é não conformidade; descer ao mínimo num prédio todo climatizado pode subestimar. A Enel SP (GRI-0018 v2,
    2025) cancelou o conteúdo de entrada coletiva do LIG BT e não tem tabela de demanda de AC: o RT declara o método. Citar
    "fator de demanda da Enel" é erro.
11. **O gás não está no SINAPI** (a composição de carga paga só a mão de obra por metro), e a composição de split não
    inclui linha, isolamento, dreno nem ponto elétrico. A linha tem composição própria **por tubo** (97327–97330), com o
    isolamento embutido — 32 mm no 3/4", espessura de água gelada: conferir contra o projeto.
12. **Damper corta-fogo em travessia de compartimentação (IT-09 SP, EI ≥ 60, comandado pela detecção); no entrepiso, a
    alternativa é o duto protegido em toda a extensão com damper só nas derivações (5.3.5.2). Proibido na rede de
    pressurização (IT-13 SP).**

---

## 2. Normas vigentes — o que rege o quê

Vigência conferida em 20/10/2026 (detalhe e fontes em `hvac-pesquisa/A-normas-legislacao.md`).

| Sistema / ambiente | Projeto e dimensionamento | Ar e QAI | Segurança | Execução / material | Operação | Bombeiro SP / SC |
|---|---|---|---|---|---|---|
| Split residencial (até 18 kW) | NBR 16655-3 (carga) e -1 (projeto, suporte); fora da 16401-1 se o sistema isolado tem < 10 kW | — | IEC 60335-2-40 via manual (R-32 > 1,84 kg) | NBR 16655-2 (estanqueidade 24 h, vácuo 3 h); NBR 7541; NBR 5410 9.5.3.1; manual | — | — |
| Condensadora em varanda/fachada | Manual (afastamentos, recirculação); COE-SP Anexo I 5.1 e 7.1 | — | NR-35 | NBR 16655-1 (suportes) | — | — |
| Área comum climatizada | NBR 16401-1/-2:2024 | **Portaria 3.523 (27 m³/h·p)**; 16401-3:2008; NBR 17037 | — | NBR 15848 | **Lei 13.589 (PMOC)**; NBR 13971 | Desligar HVAC na emergência (IT-13 4.2.4) |
| Comercial VRF, dutos, AHU | NBR 16401-1/-2:2024; 16401-3:2008 | idem; ISO 16890 | NBR 16069; ISO 5149; NBR 16666 | Dutos: 16401-1 + SMACNA; NBR 16235 (painel) | PMOC; NBR 13971; NBR 14679 | Interligação com SDAI |
| Chiller / água gelada | NBR 16401-1; INI-C (COP) | — | **NR-13** (condensador e evaporador); NBR 13598:2025 | — | PMOC | — |
| Saúde | **NBR 7256** + RDC 50 | NBR 7256 | — | — | PMOC | — |
| Cozinha profissional | **NBR 14518** | — | **IT-38/2026 SP** | — | limpeza de dutos | IT-38 |
| Data center | **NBR 17207:2025** | — | — | — | — | — |
| Garagem | sem NBR; código de obras | — | NR-15 (CO 39 ppm, ocupacional) | — | sensor de CO | SP IT-15 P9 18.2 · SC IN 10 art. 24 |
| Escada pressurizada | NBR 14880 | — | — | SMACNA | testes periódicos | SP IT-11 + IT-13 · SC IN 9 arts. 92–123 + NBR 14880 |
| Controle de fumaça | NBR 16983 | — | — | — | — | SP IT-15/2026 · SC IN 10 |
| Eficiência | INI-C/INI-R (Portaria 309/2022); CGIEE 4/2025 (prazos SP/SC não obtidos) | — | — | Equipamento: Portaria Inmetro 550/2026 (IDRS; revogou a 269/2021) | — | — |
| Acústica | NBR 10152 (interno); NBR 10151 (externo); COE-SP 7.1 | — | — | — | — | — |

**Refrigerantes:** Kigali (Decreto 11.666/2023) — HFC congelado 2024–2028, 90 % em 2029, 70 % em 2035, 50 % em 2040, 20 % em
2045, em CO2 equivalente (R-410A gasta ~3× a cota do R-32 por kg). R-22: importação termina em 2030 (Programa Brasileiro de
Eliminação dos HCFCs, via ABRAVA — B; não é do Decreto de Kigali). No PBE 2025, ~84 % dos
splits são R-32 e não há R-454B. **Etiqueta:** a **Portaria Inmetro 550/2026** (DOU 11/09/2026) revogou a 269/2021; cobre
split, janela e monobloco até 60.000 BTU/h (dutado, multi-split e VRF ficam fora da etiqueta compulsória); venda pelo
fabricante a partir de 31/12/2026 e pelo varejo a partir de 31/12/2027; segurança pela IEC 60335-2-40:2018 (área mínima
com R-32 pelas tabelas dessa edição nos manuais brasileiros, não as UL). **IDRS:** classe A de split sobe de 5,50 para
**7,00 em 01/01/2028** (INI-C) — escrever o número.

---

## 3. SP × SC — o que muda de praça

| Tema | São Paulo | Santa Catarina |
|---|---|---|
| Base | Decreto 69.118/2024; ITs 2026 (Portaria CCB-021/812/2026, desde 07/12/2026; fichas em data/normas-sp-cbpmesp/). ITs 2025, IT-13/2019 e Decreto 63.911 revogados | IN 9 e IN 10 do CBMSC (vigentes desde 24/04/2024); NBR 14880 obrigatória |
| Escada A-2 | > 30 m: PF (EP até 50 m com pavimento ≤ 750 m²); a pressurizada "pode sempre substituir" (IT-11 4.7.12) | 21–30 m EEE; 30–75 m EEV; > 75 m EPF ×2 (pressurizada ou ventilada para o exterior) |
| ΔP | 50 Pa (ou 15/50); máx. 60 Pa | escada 50 Pa + **antecâmara 45 Pa**; máx. 60; ≤ 100 N na porta |
| Portas abertas no cálculo | residencial ≤ 80 m e serviço profissional (D) ≤ 21 m: 1; demais: 2 (Anexo B) | 2 pavimentos (escada + antecâmara) + térreo + elevador de emergência + smoke vents |
| Antecâmara | só residencial ≥ 120 m / demais ≥ 90 m | **sempre, pressurizada** |
| GMG | dispensado no residencial ≤ 80 m, em D ≤ 21 m com pavimento < 750 m² e em E (educacional) ≤ 30 m, com alimentação independente; 4 h nos demais (convento > 12 m exige) | **sempre**, 3 h |
| Ventilador reserva | dispensado no residencial ≤ 80 m, escritório ≤ 60 m, escola ≤ 30 m | **sempre**, com sensor de fluxo e inversor "fire mode" |
| Sobrepressão | registro **ou** inversor com sensor (4.3.6) | damper de alívio (2 em faces distintas se exposto ao vento) **e** inversor |
| Gradiente / escape | escape em 2 faces ≥ 15 % de uma PCF aberta | **gradiente obrigatório**: smoke vents ≥ 0,33 m² ou dutos de 0,84 m² com extrator reserva |
| Detecção | hall e corredores | corredores **e dentro de cada unidade**; **central analógica** (o H-P36 cai) |
| Dutos | chapa ≤ 15 m/s; alvenaria ≤ 10; TRRF 2 h; **damper corta-fogo proibido** | ≤ 10 m/s em qualquer material; TRRF 90 min; caixa e casa de máquinas 180 min |
| Garagem | IT-15 P9 18.2: natural ≥ 0,006 m²/m³ em extremidades opostas, ou mecânica 5 ren./h **ininterruptas** sem detector; com controle de fumaça: 10 ren./h por detecção | IN 10 art. 24: natural em lados opostos; mecânica com **CO a 40 ppm** e ciclo de 15 min a cada 3 h (7h–20h); residencial **300 m³/h por vaga**; comercial **8.000 m³/h por veículo em operação** (5 % das vagas por pavimento) |
| Código de obras | COE 2017 sem número para garagem nem banheiro (vale a IT); Anexo I 7.1: nada de ruído, vibração e calor ao vizinho/passeio | Florianópolis LC 786/2026 (revogou a LC 60): sem tabelas, o RT dimensiona — vale a IN 10. Projeto protocolado antes pode seguir a LC 60. São José e Palhoça não verificados |
| Cozinha | IT-38/2026: prumada de coifa comum a mais de uma cozinha de apartamento entra na IT (aço ≥ 1,37 mm soldado, damper corta-fogo) | sem IN de cozinha |
| Tensão de 220 V | Enel 127/220 V: **fase-fase**, disjuntor e DR bipolares | CELESC 220/380 V: **fase-neutro** |

Ordem de grandeza de garagem residencial com 100 vagas (2.500 m², pé-direito 2,7 m): SC 30.000 m³/h; SP 33.750 m³/h;
ASHRAE 62.1 33.300 m³/h — os três convergem. Garagem comercial em SC se calcula **por pavimento**.

---

## 4. Projeto — critérios que o conselho usa para conferir

### 4.1 Carga térmica
- **Método:** NBR 16401-1 manda RTS ou TFM em software, hora a hora, com inércia; CLTD/CLF só para zona única ou poucas
  zonas; proíbe fator de segurança arbitrário. Residencial até 18 kW: NBR 16655-3 (conteúdo não lido).
- **Escopo:** sistema unitário isolado de conforto com soma < 10 kW (~34.000 BTU/h) fica fora da 16401-1 — cada split 1×1 de
  apartamento cai na NBR 16655; multi-split ou mini-VRF de 10 kW ou mais entra na 16401-1.
- **Condições externas (0,4 %):** SP Congonhas TBS 32,0 / TBUc 20,3 °C (16401-1:2008) ≈ ASHRAE 2021 32,2/20,1; Florianópolis
  32,2/25,5 ≈ 32,2/25,3. A NBR 6401 (cancelada) dava SP 31/24 °C e infla o latente. Florianópolis tem ~50–55 % mais umidade
  que SP no pico: latente pesa, split superdimensionado on/off deixa umidade alta. Condensador a ar: TBS 0,4 %, mínimo 35 °C.
- **Pessoas (Tab. C.1):** sentado, trabalho leve 70 W S + 45 W L; restaurante 80 + 80; academia 210 + 315.
- **Regra de bolso:** 600 BTU/h·m² (189 W/m²) / 800 com sol (252 W/m²) é varejo, não norma. Exemplo calculado: dormitório
  de 12 m² a oeste em SP dá ~4.300–4.600 BTU/h; a regra de 800 dá 9.600 e leva a 12k — superdimensiona 1,6–2,5×. Em cobertura
  ou pano de vidro a oeste, pode subdimensionar.
- **Diversidade:** unidade e sistema pelo pico simultâneo; infra seca é por ambiente (sem diversidade); entrada e gerador pela
  diversidade da concessionária.

### 4.2 Seleção de sistemas
| Situação | Primeira opção | Alternativa | Evitar |
|---|---|---|---|
| Residencial médio, até 4 dormitórios | split hi-wall inverter por ambiente, condensadora em varanda técnica do pavimento | multi-split por unidade se a varanda for pequena | VRF por torre (custo, rateio, carga em dormitório) |
| Alto padrão com forro | mini-VRF ou dutado por unidade | multi-split com dutadas | dutado sem retorno dimensionado |
| Área comum (salão, academia, coworking) | cassete/piso-teto inverter **com ar exterior** filtrado | mini-VRF das áreas comuns | split sem renovação em ambiente com lotação |
| Escritório 2.000–20.000 m² | VRF + DOAS ou ERV | self por andar; água gelada acima de ~300–500 TR | VRF sem ar exterior tratado |
| Edifício grande, hospital, shopping | água gelada (chiller a água + torre, ou a ar) | VRF em blocos administrativos | — |
| Florianópolis | prever desumidificação (DOAS, ERV entálpico), inverter bem dimensionado | — | split on/off superdimensionado |

Faixas (Gree 2026, LG 2023): hi-wall 7–30k (alguns 36k); multi 18–48k; cassete 18–60k; piso-teto 18–80k; mini-VRF 4–12 HP
(Multi V S 4–6 HP é 220 V monofásico); VRF 8–96 HP por sistema (trifásico); chiller parafuso 80–500 TR, centrífugo 200–3.000 TR.

### 4.3 Distribuição de ar
- **Dutos:** fricção constante **1,0–1,3 Pa/m** (faixa 0,7–4/5); recuperação estática **não recomendada** (16401-1:2008,
  10.2.3.2); registros de lâminas opostas, nunca fechados > 50 %; sem splitters; sem boca direto no tronco.
- **Velocidades residenciais (NBR 6401, histórico):** principal 3,5–4,5 (máx. 6,0) m/s; ramal horizontal 3,0 (5,0); ramal
  vertical 2,5 (4,0); tomada de ar exterior 2,5 (4,0) na face; serpentina ≤ 2,7 m/s (16401-3:2008).
- **Classes de pressão:** 250 Pa padrão sem indicação; 500 Pa a montante de VAV; marcar a classe nos desenhos. Vazamento
  C_L 17 (ambiente/forro) ou 8 (externo), ensaio SMACNA em 20–30 % da área (a 2024 trocou o método — Anexo D).
- **Chapa:** a tabela "bitola × maior lado" é da NBR 6401 (cancelada); a 16401-1 usa SMACNA por classe e junta (TDC 250 Pa:
  0,55 mm até 900 mm). Galvanizada grau B **Z250** (NBR 7008). Comércio/SINAPI #26 = 0,50 mm × SMACNA 0,55: **especificar
  em mm**. Detalhe em `hvac-levantamento.yaml` §9.
- **Fibroso:** proibido > 500 Pa ou > 14 m/s, ao tempo, embutido, em coluna de mais de dois pavimentos e em trecho com
  registro corta-fogo. **Painel PIR/PU:** NBR 16235. **Reação ao fogo** de duto, isolamento e vedação: Ip < 25 (NBR 9442) e
  Dm ≤ 450 — Euroclasse não substitui o laudo.
- **Flexível:** menor comprimento possível, raio ≥ 1 diâmetro, sem compressão (15 % comprimido ≈ 2× a perda), suporte a cada
  1,5 m; conector UL limitado a 4,27 m (o "máximo de 1,5–3 m" é regra de projetista).
- **Isolamento de duto:** a NBR não fixa espessura; insuflação e retorno dentro do recinto condicionado dispensam; fibroso em
  ar frio exige barreira de vapor (dispensada com µ ≥ 2.500). Prática: lã de vidro aluminizada 25–38 mm.
- **Dampers corta-fogo:** em toda travessia de compartimentação (16401-1 7.6.6; UL 555/555S ou DIN 4102-6); em SP, IT-09/2026:
  EI ≥ 60 (NBR 17136), selagem, fechamento por fusível térmico ou pela detecção em qualquer ocupação (4.3.7.3; a 2025 exigia
  detecção fora de indústria e depósito), damper da prumada de banheiro EI-30 (5.4.2.6). No **entrepiso**, a IT-09 5.3.5.2
  admite duto sem damper na transposição se protegido em toda a extensão, com damper nas derivações de cada pavimento —
  alternativa de projeto a comparar (custo de proteção × dampers). SC não pesquisado.

### 4.4 Ar exterior, filtragem e casa de máquinas
- **Método 16401-3:2008:** V_ef = Pz·Fp + Az·Fa; V_z = V_ef/E_z (1,0 frio pelo forro; 0,8 quente pelo forro; 1,2
  deslocamento; 0,5 reposição junto à exaustão); multi-zona com E_v da Tabela 3; corrigir densidade (~10 % em SP).
- **Tabela 1 (2008, cópia OCR):** escritório e reunião 2,5 + 0,3 (nível 1) / 3,1 + 0,4 / 3,8 + 0,5 L/s·p + L/s·m²; sala de aula
  5 + 0,6; restaurante 3,8 + 0,9; academia aparelhos 5 + 0,6 e aeróbica 10 + 0,3; **sanitário público 35 L/s por bacia**;
  vestiário 2,5 L/s·m²; copa 1,5 L/s·m².
- **Quem governa:** escritório 100 m²/14 p → NBR nível 1 234 m³/h × Portaria 378 (Portaria); reunião 50 m²/25 p → 279 × 675
  (Portaria); academia de aparelhos 100 m²/10 p → 396 × 270 (NBR). 27 m³/h·p ≈ CO2 700 ppm acima do externo.
- **Filtragem mínima (Tab. 5, B−):** residência G3; loja, shopping, hotel comum, academia G4; escritório, reunião, consultório,
  sala de aula, restaurante F5. Split/multi que não comporta o filtro pode usar G3 **se o ar exterior vier de sistema
  complementar** filtrado; pré-filtro ≥ G4 no ar exterior distribuído; **proibido captar ar exterior direto na unidade**.
  NBR 16101 descontinuada: especificar ISO 16890 com o relatório de ensaio.
- **Tomada de ar exterior (Tab. 6):** 5 m de entrada de garagem e de lixo; 7,5 m de docas e tráfego pesado; 1,5 m de laje e rua
  de pouco movimento; 4 m de fumódromo; **10 m de torre**; shaft de ar exterior exclusivo, topo ou 4 m acima do térreo.
- **Casa de máquinas:** 0,7 m livres, 500 lux, ralo sifonado, caimento 5 mm/m; bandeja com caimento 10 mm/m (não galvanizado
  sem proteção); **selo hídrico SH (mm c.a.) = 1,2 × 0,1 × P_est (Pa)** (500 Pa → 60 mm), dreno DN ≥ 19 sem ligação direta ao ralo.

### 4.5 Exaustão e ventiladores
- **Banheiro de apartamento:** não há valor normativo brasileiro. Referência defensável: ASHRAE 62.1 12,5 L/s contínuo ou
  25 L/s intermitente (45/90 m³/h); 62.2: 9,4 L/s contínuo ou 24 L/s intermitente. "25/50 L/s" é cozinha, não banheiro.
- **Coletivo × individual:** coletivo = ventilador contínuo no topo, bocas autorreguláveis com antirretorno (unidades não
  dividem duto de exaustores individuais); individual = liga no uso, mas fura fachada. SP IT-09: prumada incombustível
  (aplicação a A-2 a confirmar no Decreto 69.118).
- **Cozinha:** profissional pela NBR 14518 (conteúdo não lido) + IT-38 em SP; cozinha de unidade 25 L/s contínuo / 50
  intermitente (62.1); depurador não é exaustão; aparelho a gás exige ventilação permanente (Decreto 57.776 3.M).
- **Ventiladores:** operar no ponto de máxima eficiência, considerar efeito do sistema (AMCA 201, exigido pela IT-13), variar
  rotação em vez de by-pass. Pás para trás/airfoil 75–85 % ("limit load"); pás para frente 55–70 % (sobrecarrega com vazão
  alta). Pressões: pressurização 400–800 Pa; garagem com dutos 300–600 Pa. INI-C classe A: ≤ 0,0017·V_s kW (L/s) em volume
  constante.

### 4.6 Pressurização de escada
- Q = 0,827·A·ΔP^(1/N) (N = 2 em PCF); PCF simples 2,10 × 0,89: aberta 1,64 m², fechada 0,03 (acesso) / 0,04 m² (saída);
  Q_T = máx(frestas a 50 Pa; portas abertas a 1 m/s) × 1,4 (chapa) ou 1,5 (alvenaria).
- Ordem de grandeza: uma PCF fechada ≈ 885–950 m³/h por pavimento com o fator; uma PCF aberta 5.904 m³/h; caso real SP
  residencial 23 pavimentos 22.104 m³/h, 600 Pa, 12,5 cv. Pré-estudo: 900–1.100 m³/h por pavimento. **Em SC não há atalho.**
- **Folga de porta acima de 0,03 m² reprova o comissionamento:** a PCF (folga, soleira, mola) faz parte do sistema.
- Comissionamento com medição (AMCA 203, 12 pontos), laudo e ART; o mesmo comando desliga o HVAC (SP 4.2.4).

### 4.7 Água gelada
- Vazão: ΔT 5 K → 0,605 m³/h por TR; 5,56 K → 0,544 (2,4 gpm); condensação ≈ 0,70–0,76 m³/h por TR; reposição de torre
  ≈ 8–9 L/h por TR (4 ciclos). ΔT: o maior econômico de cada trocador, não uniforme arbitrário.
- Tubo (16401-1 Tab. 3/4): recalque 2,4–3,6 m/s, sucção 1,2–2,1; ≤ 1,2 m/s até DN 50 e ≤ 400 Pa/m acima. Um tanque de
  expansão por sistema fechado. Isolamento INI-C: 4–16 °C → 15 mm (DN < 40) e 25 mm (DN ≥ 40).
- Primário constante só em sistema pequeno (bombeamento ≤ 3,75 kW); INI-C pede vazão variável acima de 7,5 kW.
  **NR-13** para condensador e evaporador do chiller (P·V > 8 e Ø > 150 mm).

### 4.8 Controle e intertravamento
- Quadro dedicado por sistema com medição; splits e fan-coils pelo quadro de HVAC, nunca por circuito de iluminação
  (16401-1:2008, 14.3–14.6). BMS por protocolo aberto (BACnet, Modbus).
- **SDAI:** equipamentos que movem ar contra as rotas de fuga desligam; os da estratégia de proteção ficam com energia de
  segurança (16401-1 7.6.4); em SP, mesmo comando da pressurização (IT-13 4.2.4). Contar: contato de alarme por quadro/
  controle central, módulo de comando e supervisão por damper motorizado, detectores de duto quando especificados.

### 4.9 Eficiência (INI-C, classe A)
Split < 19 kW IDRS 5,50 → 7,00 em 2028 (mediana de mercado 5,7–6,0: um split mediano é "A" hoje e "B" pela fase 2; Procel
Ouro ≥ 8,2) · VRF a ar ICOP 4,28 (19–40 kW) / 4,07 (40–70) / 3,72 (≥ 70) · chiller a ar COP ≥ 2,985 (≈ 1,18 kW/TR) ·
centrífugo COP 5,771–6,286 (0,61–0,56 kW/TR). Etiqueta de produto pela Portaria Inmetro 550/2026 (§2); tabela de classes
por IDRS da nova portaria e índice mínimo de venda (CGIEE 1/2022) não lidos.

### 4.10 Interfaces — o que o HVAC tem de passar e o que costuma faltar
- **Elétrica:** tensão e fases; **corrente máxima (MCA) e disjuntor ≤ MOP por modelo** (a corrente máxima passa 30 % ou mais
  da nominal; AirVolution 12k Q/F 8,59 A); circuito exclusivo (5410 9.5.3.1 acima de 10 A; o fabricante pede sempre); lado do
  ponto (Elgin pela evaporadora); 220 V fase-fase em SP e fase-neutro em SC; cargas de emergência separadas; harmônicos de
  VSD em VRF e chiller grandes. Potência para estimativa (CELESC Tab. 03): 9k 850 W · 12k 1.200 · 18k 1.700 · 24k 2.500 ·
  30k 3.200 · 36k 4.100 W; mediana real inverter (INMETRO 2025): 800 / 1.128 / 1.626 / 2.214 / 2.590 W. Potência de janela
  (Cemig) superdimensiona o inverter 40–60 %.
- **Demanda de entrada:** CELESC residencial D_P = 1,2·(F·Da + D2) + De + Ds, com Da só pela área (Tab. 02) e nenhuma parcela
  de AC para apartamento (a leitura "AC embutido" é interpretação); Tabela 07 (100/90/82/80/77/75/72/70 %) só comercial; o
  projetista pode adotar critério mais conservador, nunca menor (5.6.1.2). Enel SP: RT
  declara o método (CELESC N-321.0003 ou Cemig ND-5.5 Tab. 6: 1 / 0,86 / 0,80 / 0,78 / 0,75 / 0,70 / 0,65 / 0,60). Exemplo:
  40 aptos de 90 m² ≈ 69 kVA pela área × ~90 kVA só de AC com 70 % — em prédio todo climatizado a demanda real pode passar
  da tabelada.
- **Estrutura:** pesos operacionais (VRF 115–220 kg por módulo; chiller e torre com água); furos e shafts nas pré-formas;
  inserts em laje protendida; amortecedores e juntas flexíveis.
- **Hidráulica:** um dreno por evaporadora/UTA, selo pela pressão, destino (pluvial × esgoto com sifão, nunca os dois
  interligados — NBR 8160 4.1.3.1), prumada de dreno nos aptos com infra seca, água de reposição de torre.
- **Arquitetura:** varanda técnica com afastamentos e **área livre de veneziana** (recirculação derruba capacidade ou desarma
  por alta pressão), forro com altura útil (cassete 250–300 mm), alçapões, shafts com isolamento e folga, tomada de ar com
  as distâncias da Tab. 6.
- **PPCI:** dampers e supervisão, lógica de desligamento, dados de pressurização e extração de fumaça, reação ao fogo dos
  materiais, plenum em rota de fuga.

### 4.11 Multi-split residencial e adega (Obra G, 2026-10)
- **Multi-split por marca:** o que decide é o TIPO de evaporadora existir na linha multi da marca, não a capacidade total.
  Em out/2026 só a LG tinha HW 7k + cassete 1 via 12k + cassete 1 via 24k na mesma multi; Midea, Daikin e Gree não têm 7k;
  Midea e Samsung não têm 1 via 24k; Carrier não tem multi com a marca no Brasil (é Springer Midea); Elgin vai só a 27k com 3
  saídas; Hitachi só em mini-VRF. Conferência completa e códigos: `data/hvac-multisplit-marcas.yaml`.
- **Multi × mini-VRF em 4–5 ambientes:** manter multi. Mini-VRF (Daikin VRV FIT, Hitachi air365, LG Multi V S) atende a
  linha toda, mas custa mais, não tem preço público e exige derivadores e instalador credenciado — outro escopo.
- **Adega com split de conforto:** serve para adega aberta de serviço/bar (17–18 °C). Limites: setpoint mínimo 16–18 °C (a
  guarda pede 10–14 °C), resseca o ar, o fabricante declara que não é sistema de precisão, liga-desliga porque a mínima da
  condensadora (LG 48k: 2,05 kW) é 3–14× a carga do nicho. Adega **fechada** para guarda: climatizador dedicado (split de
  adega), dimensionado pelo **volume** e isolamento (2–8 m³ → ≈ 190–880 W úteis), condensadora própria (Tectermica: até 8 m,
  sem desnível), dois pontos de força, vidro insulado. Nicho aberto para a sala não se climatiza com nenhum dos dois: o
  caminho é adega de embutir (eletrodoméstico). R-22 novo em 2026: não instalar (IN Ibama 20/2022).
- **Item tirado da multi** (split à parte): menor split avulso de Samsung e Daikin é 9k, com linha máxima de 15 m — conferir
  a distância real até a 2ª condensadora.

---

## 5. Análise crítica — pontos cegos recorrentes (como achar na prancha)

Itens de segurança (marcados ⚠) vão ao Volume 2 como "a confirmar com o projetista" (R22.15), nunca como card de economia.
Fonte e confiança de cada linha: `hvac-pesquisa/E-reengenharia-analise-critica.md` §3.

| # | Ponto cego | Como identificar | Base |
|---|---|---|---|
| 1 | Dreno sem caimento ou suporte | corte/isométrico sem cota; dreno longo em forro | LG 1–2 %; Midea ~2°, suporte 1–1,5 m |
| 2 | Dreno no esgoto sem fecho hídrico | prumada de dreno no tubo de queda sem sifão | Midea; NBR 8160 (desconector) |
| 3 | Pluvial e esgoto interligados pelo dreno | mesma prumada recebe calha e dreno e cai no esgoto | NBR 8160 4.1.3.1 |
| 4 | Cassete/dutado sem dreno ou com elevação além da bomba | evaporadora de forro sem dreno; ponto > 700/750 mm acima | LG 700 mm; Midea < 750 mm a ≤ 300 mm da unidade |
| 5 | Hi-wall com dreno em contrapendente | ponto acima da saída | manuais |
| 6 | Degelo da condensadora quente/frio sem destino | varanda técnica sem ralo | Daikin RXF 4.2.3 |
| 7 | Dreno descarregando em fachada ou na varanda de baixo | saída livre na fachada | Daikin |
| 8 | Dreno sem isolamento em forro | condensação no forro | Daikin, Elgin |
| 9 | Comprimento equivalente ou desnível acima do manual | medir + 0,3 m por curva (Midea) contra 15/20/25/30 m | Midea 6.1; Daikin; Britânia |
| 10 | Ø da infra incompatível com o aparelho provável | infra 1/4–3/8 onde cabe 12k de marca que pede 1/2 | Midea × Britânia |
| 11 | Emenda mecânica embutida em R-32 | "união" no meio do trajeto em ambiente ocupado | Daikin 2MXM |
| 12 | Sucção ascendente sem sifão de óleo | condensadora acima, subida > 3 m sem sifão | Midea |
| 13 | Isolamento fino em forro/varanda úmidos | 9–10 mm em trecho não climatizado | Daikin ≥ 20 mm a > 30 °C e UR > 80 % |
| 14 | Isolante da linha de gás sem resistência a 120 °C (PE comum ou elastomérico comum de 105 °C em VRF) | memorial sem temperatura de serviço do isolante | Daikin VRV 5, Midea V6R, LG MV5 |
| 15 | Parede do cobre abaixo do manual | 1/32" em 5/8"–3/4"; "comercial" sem espessura | Daikin, LG, Samsung, Midea |
| 16 | Tubulação de alumínio | memorial ou lista com alumínio | garantia (Daikin) |
| 17 | Carga de refrigerante do VRF × menor ambiente | VRF em lavabo, closet, dormitório pequeno; carga ÷ volume | NBR 16069 / ISO 5149; R-410A 0,44 kg/m³ |
| 18 | VRF R-32 sem válvulas de corte, alarme ou controle por ambiente | lista sem BS com válvula | Daikin VRV 5 §13 |
| 19 | Dutado R-32 com retorno pelo plenum do forro | grelha de retorno no forro sem duto | Daikin VRV 5 |
| 20 | Taxa de combinação fora de 50–130 % | Σ evaporadoras ÷ condensadora | LG, Midea, Samsung |
| 21 | Tronco VRF sem size-up em L_eq ≥ 90 m | distâncias longas com bitola de catálogo | Daikin, LG |
| 22 | Cobre ≥ 3/4" especificado recozido em VRF | "em bobina" no tronco | Daikin, Samsung: 1/2H |
| 23 | Furo em viga sem compatibilização | trajeto cruzando viga sem passante | NBR 6118 (item não confirmado) |
| 24 | Afastamentos da condensadora não atendidos | nicho menor que o manual (frente: Daikin > 350 mm; LG ≥ 700; Samsung 1.500; Gree, Elgin e Midea 2.000) | Daikin, Midea, LG, Gree, Samsung, Elgin |
| 24b | Evaporadora hi-wall abaixo da altura mínima do manual | pé-direito 2,50–2,60 m com base exigida a 2,30–2,50 m e folga de teto de 150 mm | Midea, Elgin, Gree (cota até a base) |
| 25 | Recirculação de ar quente | descarga contra veneziana ou parede; veneziana sem % de área livre | Midea (defletor) |
| 26 | Condensadoras empilhadas em poço fechado | shaft/poço com várias condensadoras | prática |
| 27 | Suporte de fachada sem projeto | condensadora em fachada sem detalhe de ancoragem | NBR 16655-1 |
| 28 | Sem acesso para manutenção | só por balancim | PMOC, NR-35 |
| 29 | Ruído junto a dormitório ou divisa | condensadora a < 2–3 m de janela de dormitório | NBR 10152; NBR 10151; COE-SP 7.1 |
| 30 | Split sem circuito independente | 2+ splits num circuito | manual; NBR 5410 9.5.3.1 |
| 31 | Ponto de força do lado errado do modelo | ponto na evaporadora num modelo pela condensadora | Midea 42AFV; Elgin inverso |
| 32 | Infra elétrica pequena para o aparelho provável | disjuntor/cabo de 9k onde cabe 18–24k | CELESC Tab. 03; Midea 23k 11,8 A |
| 33 | AC fora do quadro de cargas ou da demanda | pontos sem circuito; AC central fora de "cargas especiais" | CELESC N-321.0003 |
| 34 | AC somado a 100 % por cima da demanda por área (critério conservador permitido, não NC: vira H-AC31 a discutir) — ou, no inverso, só o mínimo da Tab. 02 num prédio todo climatizado | memorial de demanda | CELESC 5.6.1.2 e 5.6.2 |
| 35 ⚠ | Pressurização sem alimentação de segurança | pressurização no quadro geral, sem GMG nem derivação independente | IT-13 4.3.5; IN 9 art. 102 |
| 36 | Área comum com split sem ar exterior | salão/academia sem tomada de ar exterior | Portaria 3.523; 16401-3:2008 |
| 37 | Tomada de ar exterior perto de descarga | a poucos metros de garagem, lixo, churrasqueira | 16401-3:2008 Tab. 6 |
| 38 ⚠ | Tomada de ar da pressurização mal posicionada | abertura abaixo, sob projeção ou a < 2 m de abertura acima | IT-13 4.3.2; IN 9 art. 96 |
| 39 | Garagem "ventilada naturalmente" sem cálculo | nota sem quadro de áreas | IT-15 18.2.2; IN 10 art. 24 |
| 40 | Garagem mecânica em SC sem CO, rotina e vazão por vaga | comando manual; vazão em "trocas/h" | IN 10 art. 24 |
| 41 | Garagem mecânica em SP com CO que desliga | lógica on/off sem base municipal | IT-15 18.2.4 |
| 42 | Descarga da exaustão de garagem junto a janelas ou tomada de ar | saída de duto no térreo junto a acesso | prática; Tab. 6 |
| 43 ⚠ | Prumada de ventilação de banheiro/churrasqueira combustível | PVC na prumada coletiva | IT-09 5.3.9 |
| 44 ⚠ | Duto em travessia de compartimentação sem damper | duto cruzando parede corta-fogo ou laje sem registro | IT-09 4.3.7 e 5.3.5; 16401-1 7.6.6 |
| 45 ⚠ | Pressurização sem controle de sobrepressão | sem damper de alívio e sem inversor com sensor | IT-13 4.3.6; IN 9 arts. 99 e 101 |
| 46 ⚠ | Projeto de SC "copiado de SP" | um ventilador e sem GMG em SC | IN 9 arts. 101–102 |
| 47 ⚠ | Casa de máquinas da pressurização em subsolo sem antecâmara | acesso direto pela garagem | IT-13 4.2.5; IN 9 art. 94 |
| 48 ⚠ | Cabos ou tubos dentro do duto de pressurização; duto sem TRRF | eletrocalha no shaft de pressurização | IN 9 arts. 94, 97–98; IT-13 |
| 49 | Carga térmica por regra de bolso | equipamento "por área", sem memorial | 16401-1 6.1.3; 16655-3 |
| 50 | Memorial de vendas vago ("infraestrutura para AC") | memorial sem lista do que é entregue | caso público de reclamação |
| 51 | Folga de porta da escada pressurizada não especificada | PCF sem folga/soleira no memorial | IT-13 4.5.3 |
| 52 | HVAC sem desligamento pelo SDAI | sem contato de alarme nem módulo por equipamento | 16401-1 7.6.4; IT-13 4.2.4 |
| 53 | Captação de ar exterior direto na unidade | veneziana colada na evaporadora/self | 16401-3:2008 6.3.4 |
| 54 | Corrente de projeto pela potência em BTU | quadro de cargas sem MCA/MOP por modelo | data book do fabricante |

---

## 6. Reengenharias de HVAC (H-AC) — o que precisa estar na prancha

Ordem de ataque (R10.8): trajeto/geometria → material → coordenação → capacidade e segurança contra incêndio (exigem
reaprovação). Opex não entra no montante (R10.6). Nenhum padrão tem R$ de referência: valor = quantidade contada × preço
(R10.3, R10.4). Cards completos: `hvac-pesquisa/E-reengenharia-analise-critica.md` §2.

| ID | Proposta | Procede quando | NÃO procede quando | Âncora na prancha |
|---|---|---|---|---|
| H-AC1 | Split ↔ VRF/mini-VRF | 5+ evaporadoras de uso não simultâneo (áreas comuns, alto padrão); ganho de VRF é opex (simulações BR −10 a −40 % de energia; capex ~+37 %) | residencial com split por dormitório comprado pelo morador; VRF em ambiente pequeno com carga alta | tabela de equipamentos, posição das condensadoras, quadro de cargas |
| H-AC2 | N splits → multi-split | varanda técnica sem espaço | memorial promete split individual; ramal > 25 m (Daikin) | comprimento de cada ramal |
| H-AC3 | Dutado ↔ hi-wall/cassete | ambiente sem exigência estética | memorial de vendas especifica dutado | forro com cotas, rede, memorial |
| H-AC4 | Chiller a água ↔ a ar | porte médio (a ar dispensa torre) | sem chiller (residencial típico) | fluxograma, balanço |
| H-AC5/6 | Termoacumulação; free-cooling | estudo de opex | — fora do montante | — |
| H-AC7 | R-32 no lugar de R-410A | split (neutro em custo; proteção pós-2029) | fabricante só tem R-410A na capacidade | tabela com refrigerante |
| H-AC8 | Capacidade pela carga calculada | onde a construtora compra o equipamento | infra de apartamento (morador compra maior); memorial já existe | memorial ou planta com áreas e orientação |
| H-AC9 | Condensadora VRF pela combinação (≤ 130 %) | uso não simultâneo | auditório, sala única | tabela por sistema |
| H-AC10 | 1 evaporadora maior × 2 menores | ambiente integrado, alcance do jato atende | planta em L; 18k passa de 10 A | alcance de catálogo × profundidade |
| **H-AC11** | **Condensadora perto dos ambientes (linha curta)** | **sempre que o trajeto e a fachada permitirem — contar as linhas** | viola afastamento ou gera recirculação/ruído | planta com trajeto e posição de cada condensadora |
| **H-AC12** | **Recozido em bobina até 5/8"** | **barra rígida com curvas brasadas** | ≥ 3/4" em VRF (1/2H exigido) | isométrico com bitolas |
| **H-AC13** | **Parede pelo manual** | memorial pede 1/16" em tudo (≈ +81 % de massa em 3/8") | o fabricante do modelo pede mais; conferir PS da placa | especificação do tubo |
| H-AC14 | PE ≥ 120 °C no lugar de elastomérico | trecho interno | trecho ao sol, shaft/rota com exigência | memorial com trajeto |
| H-AC15 | Isolamento pela condição do trecho | 19–25 mm em ambiente climatizado | forro ou varanda úmidos (aí sobe) | trajeto com ambiente atravessado |
| H-AC16 | Alumínio | **não procede** (garantia) | — | — |
| H-AC17 | Par pré-isolado de fábrica | mão de obra de montagem alta | espessura de fábrica menor que a exigida | — |
| H-AC18 | Prumada coletiva de dreno | varandas técnicas empilhadas com shaft visitável | sem acesso; fabricante pede descarga visível | posição das varandas e shaft |
| H-AC19 | Destino do dreno | ligação dupla pluvial/esgoto | — é correção | esquema vertical |
| H-AC20 | Tirar bomba de dreno pela posição | hi-wall/dutado com bomba por ponto alto | cassete (bomba integrada) | cota do ponto × cota da evaporadora |
| H-AC21 | Duto PIR no lugar de chapa + lã | baixa pressão, área interna | cozinha, fumaça, pressurização, duto exposto; aceitação do bombeiro | rede com classe e locais |
| H-AC22 | Difusores de catálogo | sob medida sem exigência | exigência de arquitetura/acústica | — |
| H-AC23 | ERV: incluir/retirar | vazão grande e horas longas / vazão pequena | residencial com split | — |
| H-AC24 | Garagem natural | geometria permite as aberturas | subsolo profundo sem perímetro | cortes com aberturas |
| H-AC25 | Garagem pelo critério da praça | vazão por "6–10 trocas/h" sem base | outras ocupações no subsolo sem checar a IT-15 18.2.5 | vagas, volume, memorial de vazão |
| H-AC26 | Exaustão coletiva × individual | pela compartimentação e ruído | PPCI não pede compartimentação vertical (confirmar) | shafts, material, PPCI |
| H-AC27 | Pressurizada → ventilada | o bombeiro admite e a arquitetura comporta | altura/ocupação exige pressurizada; arquitetura fechada | PPCI, altura, plantas de escada |
| H-AC28 | Só inversor **ou** damper | **SP** | **SC** (exige os dois) | diagrama de controle |
| H-AC29 | Sem GMG e sem reserva (residencial ≤ 80 m) | **SP**, se o GMG não serve outros sistemas | **SC**; > 80 m; GMG atende elevador/bombas | PPCI, unifilar do GMG |
| H-AC30 | Agrupar circuitos de split (H-P6) | multi-split/VRF pela arquitetura do fabricante | **split: não procede** (garantia) | quadro com corrente de placa |
| H-AC31 | Demanda de AC na entrada (H-P7) | memorial soma splits a 100 % por cima da demanda por área CELESC (critério conservador permitido; descer exige mostrar o pico real provável) | memorial de vendas promete "ar em todos os ambientes"; prédio todo climatizado | memorial de demanda |
| H-AC32 | Um ponto de força | modelo definido | infra seca sem marca | tabela com modelo |
| H-AC33 | Nível da infra seca no memorial | memorial vago | já definido no memorial de vendas | memorial de vendas e detalhe da espera |
| H-AC34 | Compra em escala | — trilha de compra | — | — |
| H-AC35 | Base em laje técnica × fachada | condensadora em altura sem acesso | área técnica sai da privativa | fachada e detalhe |

Ganchos do levantamento (dossiê C §11): **pré-carga longa como critério de escolha de fabricante** (Fujitsu e Daikin SkyAir
15–30 m × Midea/Gree 5 m) e condensadora no mesmo pavimento dispensando sifões de óleo e carga adicional.

---

## 7. Orçamento — onde estoura, quem é dono, o que vai no memorial

**Itens que viram aditivo:** carga adicional de gás; teste N2, vácuo (NBR 16655-2: 24 h e 3 h de bomba — retorno da equipe);
start-up do fabricante em VRF; garantia condicionada a instalador credenciado; TAB; frete, içamento e guindaste; bases,
coxins e suportes; furos e passantes; dampers e interface com a detecção; GMG, reserva, inversor e testes da pressurização
(SC exige mais); sensores de CO e quadro da garagem (SC); disjuntor que some entre elétrica e HVAC; proteção UV e
mecânica da linha externa; controle central; ART; PMOC (custo recorrente do condomínio); ferramental A2L para R-32;
documentação de entrega (O&M, placa de operação, comissionamento — 16401-1:2024); laudo NR-13 de chiller.

| Escopo | Construtora | Instaladora | Morador | Condomínio |
|---|---|---|---|---|
| Projeto de HVAC e PPCI | dono | — | — | — |
| Infra seca (nível 1 ou 2) | dono pelo memorial | executa | — | — |
| Equipamento do apartamento | — | — | dono | — |
| Ligação do equipamento à infra | — | instalador do morador | contrata | regras de fachada |
| Áreas comuns (equipamento e start-up) | dono até o habite-se | executa | — | dono após a entrega (PMOC) |
| Pressurização, dampers, garagem | dono | executa | — | operação e testes (SC: semanais ou 3×/dia) |

**Níveis da infra seca (H-AC33):** (1) espera — dreno, ponto elétrico, passagem e base; (2) frigorígena embutida — cobre
isolado, cabo, dreno, elétrica, sem equipamento; (3) entregue com equipamento. **O memorial de vendas resolve a disputa
se disser:** nível por ambiente, Ø e capacidade máxima prevista por ambiente (com a premissa de marca quando o Ø depende
dela), ponto elétrico (tensão, disjuntor, circuito independente), destino do dreno, posição da condensadora e restrição de
fachada. **Infra seca dimensionada para a maior capacidade plausível do ambiente**, com comprimento e desnível que caibam no
pior equipamento da faixa — isso vai ao manual do proprietário.

**Índices de ordem de grandeza (nunca orçamento):** split hi-wall equipamento R$ 2.230–2.890/TR; com instalação até 5 m
~R$ 2.600–3.800/TR; ponto de espera 12k com 5 m ≈ R$ 568 de material; par de linhas 1/4+3/8 instalado (SINAPI) R$ 94,05/m,
≈ R$ 134/m com cabo e dreno; VRF fornecido e instalado R$ 3.900–5.100/HP (um
pregão); chiller central R$ 4.900–5.900/TR (n = 2). Detalhe em `precos-hvac-referencia.yaml`.

---

## 8. Lacunas abertas (perguntar, pedir documento ou cotar — nunca fechar por inferência)

1. **NBR 16401-1:2024 não lida** (base climática de 52 localidades, vazamento de duto no Anexo D, comissionamento, tabelas
   de chapa por classe); todo item da Parte 1 aqui é da edição 2008.
2. NBR 16655-1/-3 (conteúdo), NBR 14518 (velocidades e vazões de coifa), NBR 10152 (valores por ambiente), NBR 7541
   (tabela de espessuras), NBR 16069/ISO 5149 (texto dos limites).
3. Enel SP: o "documento específico" de metodologia de demanda não foi localizado.
4. CGIEE 4/2025 (PBE Edifica compulsório): prazos para SP e SC. Portaria Inmetro 550/2026: tabela de classes por IDRS
   (imagem no DOU) e índice mínimo de venda (CGIEE 1/2022).
5. Códigos de obras de São José e Palhoça; Tabela 7 do Decreto 69.118 (controle de fumaça em subsolo); damper corta-fogo
   no CBMSC; aplicação da IT-09 5.3.9 a A-2.
6. Fabricantes: LG Dual Inverter residencial BR sem manual público; dutado da maioria; VRF sem manual brasileiro; Gree VRF
   sem tabela de Ø e derivadores; Hitachi e Fujitsu VRF ausentes.
7. Preços sem amostra: PIR, duto flexível isolado, damper corta-fogo, TAB, nitrogênio, VRF por HP só de equipamento,
   ventilador de garagem por vazão, frete para SC. Duto de chapa só com custo parcial SINAPI (R$ 199–228/m² sem
   isolamento: piso, não teto).
8. Critérios da squad a calibrar na primeira obra: sobra S por linha, fita, suportes de leito, convenção de pior caso de Ø.

---

## 9. Armadilhas — o que o levantador e o analista erram

1. Medir só a horizontal; contar a linha desenhada como um tubo.
2. Tirar Ø de "tabela de mercado"; usar pré-carga de 7,5 m para todos (5 m é comum); esquecer o comprimento equivalente da
   Midea/Carrier (+0,3 m por curva).
3. Aceitar 1/32" em 5/8" e 3/4"; levantar isolamento de 9 mm em tudo; isolar líquido e sucção juntos.
4. Esquecer o gás, as parcelas fixas do VRF e o caso Carrier 38CCVA; tratar teste, vácuo e start-up como inclusos.
5. Dreno: sem cota de caimento, com barriga, no esgoto sem fecho hídrico, sifão na mangueira Daikin, degelo esquecido.
6. Ponto de força sempre na condensadora (Elgin é na evaporadora); circuito de split agrupado.
7. Somar evaporadoras para condensadora, entrada ou gerador; tratar como não conformidade o AC somado por cima da demanda
   por área da CELESC (é critério conservador permitido); ou, no erro inverso, descer ao mínimo da norma num prédio todo
   climatizado.
8. VRF: principal pela soma das internas (é pela externa); esquecer size-up (> 40 m após o 1º derivador, ≥ 90 m eq.) e a
   contagem em dobro; esquecer redutores, comunicação blindada separada da força e itens de segurança do R-32.
9. Dutos: metro linear em vez de m²; bitola única; tabela antiga sem classe de pressão; bitola sem espessura em mm;
   esquecer junta flexível, portas de inspeção, veias, colarinhos e suportes.
10. Citar NBR 16401-3:2024, RE 09/2003, IT-13/2019, Decreto 63.911 ou "NBR 16655" para segurança de refrigerante.
11. Copiar pressurização ou garagem de uma praça para a outra; pôr damper corta-fogo na rede de pressurização; esquecer o
    fator 1,4/1,5 e o escape em 2 faces; ignorar a folga da porta.
12. Ar exterior só pela NBR, sem os 27 m³/h·p da Portaria; captar ar exterior direto na unidade.
13. Orçar "classe A" sem IDRS; orçar recarga de R-22; tratar R-410A como sem risco em obra de longa vida.
14. Esquecer NR-13 em chiller, PMOC, TAB, comissionamento e documentação de entrega.
15. SINAPI cego: piso-teto inverter de ciclo frio (42416–42421) 30–80 % acima do varejo, o quente/frio 24k (39826) 15 %
    abaixo, e hi-wall abaixo; composição de split sem linha, dreno e elétrica;
    código de isolamento de 32 mm (água gelada) numa linha de split.
16. Transformar opex em capex; somar a mesma economia em duas reengenharias.
17. Multi-split: tomar a soma de capacidades como compatibilidade (a combinação tem de constar da tabela oficial); usar o
    nome comercial como nominal (cassete "LG 24k" = 22.500; "Gree 22" = 20.000); supor que a marca tem o tipo pedido na
    linha multi porque tem no split avulso.
18. R-32 em multi conferido pela carga da evaporadora ou do ambiente maior: vale a carga do sistema inteiro contra o menor
    ambiente servido (adega, lavabo, suíte pequena).
19. Precificar item adicional a uma multi (evaporadora a mais) como split completo isolado: a interna sozinha custa
    R$ 1–1,5 mil e a instalação junto com a obra R$ 1,5–3 mil (operador, SP, 2026-10).
20. Dar como equivalente um mini-VRF, ou um split à parte, sem dizer que muda o escopo de instalação (derivadores,
    credenciamento, 2ª condensadora, circuito, linha máxima de 15 m).
