> **Cópia na squad (20/10/2026).** Fontes primárias e caminhos relativos citados aqui (`C-manuais/`, `A-fontes/`, `B-work/`, `C-parts/`, `D-work/`, `E-work/`) estão em `$MVC_BIBLIOTECA/hvac/` (fora do git). Síntese operacional: `data/hvac-referencia.md`.

# Relatório da sub-frente de ventilação, pressurização e exaustão (SP e SC)

> Recebido pelo coordenador por mensagem direta em 20/10/2026 (a entrega ao chamador falhou) e gravado aqui sem
> alteração de conteúdo. Downloads em `B-work/dl-vent/`. Limite de 200 buscas atingido: itens 4 (NBR 14518) e 5
> (AMCA) parcialmente sem verificação. Confiança: A = fonte primária lida; B = secundária confiável; C = regra
> prática ou inferência.

## Fontes
- **SP13**: IT 13/2025 do CBPMESP, 26 p. Capa: "Atualizada pela Portaria CCB-003/800/25, DOE 20/03/2025". Cópia integral hospedada por terceiro: https://guiasegci.com.br/wp-content/uploads/2025/03/IT-13-25-Pressurizacao-de-escada-de-seguranca.pdf
- **RSPT**: Parecer CBMRS 001/2025 — edição 2025 das ITs de SP pela Portaria CCB-003/800/2025 (18/03/2025), vigente desde 20/03/2025, base Decreto 69.118/2024: https://bombeiros.rs.gov.br/upload/arquivos/202504/09144216-parecer-tecnico-n-001-cbmrs-dspci-2025-entrada-em-vigor-das-novas-it.pdf
- **SP11**: IT 11/2025 (saídas de emergência): https://guiasegci.com.br/wp-content/uploads/2025/03/IT-11-25-Saidas-de-emergencia.pdf
- **SP15**: IT 15/2025, Parte 9 (subsolos): https://bombeiros.rs.gov.br/upload/arquivos/202503/25171802-it-15-25-parte-9-situacoes-especificas-em-subsolos-e-edificacoes-sem-janelas.pdf
- **SP38**: IT 38/2025 (cozinha profissional): https://guiasegci.com.br/wp-content/uploads/2025/03/IT-38-25-Seguranca-contra-incendio-em-cozinha-profissional.pdf
- **SC9**: IN 9 do CBMSC (Saídas de Emergência), vigente desde 24/04/2024; escada pressurizada nos arts. 92 a 123: https://documentoscbmsc.cbm.sc.gov.br/uploads/95f9038e8f2451e50a6693d998ada729.pdf
- **SCNT**: NT 01/2025/DSCI — só escada ventilada por balcão, sem mudar a pressurização: https://documentoscbmsc.cbm.sc.gov.br/uploads/46b1541a874b3b9b5c993081d20c5364.pdf
- **SC10**: IN 10 do CBMSC (controle de fumaça), vigente desde 24/04/2024: https://documentoscbmsc.cbm.sc.gov.br/uploads/3f04fcaa9d5aa38bc61e19b167af26d6.pdf
- **SCL**: lista de INs do CBMSC: https://portal.cbm.sc.gov.br/index.php/sci/instrucoes-normativas
- **N148**: catálogo da NBR 14880: https://normas.com.br/visualizar/abnt-nbr-nm/22284/abnt-nbr14880-saidas-de-emergencia-em-edificios-escada-de-seguranca-controle-de-fumaca-por-pressurizacao
- **GO**: Orientação Técnica 01/2022 do CBMGO (transcreve itens 6.2.1 a 6.2.5 da NBR 14880:2014): https://www.bombeiros.go.gov.br/wp-content/uploads/2014/11/Orientacao_Tecnica_01-2022_-_Tomada_de_ar_em_escadas_pressurizadas.pdf
- **COE**: Lei 16.642/2017 (Código de Obras de SP) e Anexo I: https://legislacao.prefeitura.sp.gov.br/leis/lei-16642-de-09-de-maio-de-2017
- **DEC**: anexos do Decreto 57.776/2017: https://legislacao.prefeitura.sp.gov.br/leis/decreto-57776-de-07-de-julho-de-2017/anexo/648784ea14119248c7a5a42a/D57776_2017_anexos.pdf
- **C92**: Lei 11.228/1992, antigo Código de Obras de SP, revogado: https://www.saopaulo.sp.leg.br/iah/fulltext/leis/L11228.pdf
- **F786**: LC 786/2026 de Florianópolis, novo Código de Obras (24/03/2026, em vigor na publicação): https://www.legisweb.com.br/legislacao/?id=493065
- **F60**: LC 60/2000 de Florianópolis, revogada: https://www.legisweb.com.br/legislacao/?id=174540
- **A621**: ASHRAE 62.1-2022, Addendum x, Tabela 6-2 na p. 3: https://www.ashrae.org/file%20library/technical%20resources/standards%20and%20guidelines/standards%20addenda/62_1_2022_x_20221108.pdf
- **A622**: formulário da CEC (Califórnia) que reproduz as Tabelas 5.1 a 5.3 da ASHRAE 62.2: https://images1.energycodeace.com/download/39585/file_path/fieldList/2019-NRCV-MCH-32-LocalMechanicalExhaust.pdf
- **NR15**: NR-15, Anexo 11: https://www.gov.br/trabalho-e-emprego/pt-br/acesso-a-informacao/participacao-social/conselhos-e-orgaos-colegiados/comissao-tripartite-partitaria-permanente/arquivos/normas-regulamentadoras/nr-15-anexo-11.pdf
- **CPS**: TCC da Fatec Itaquera (2026), estudo de caso: https://ric.cps.sp.gov.br/bitstream/123456789/47334/1/revac_2026_1_Erick_Silva_Sistema_de_ventila%c3%a7%c3%a3o_pressuriza%c3%a7%c3%a3o.pdf

## 1. Pressurização de escada

### Situação das normas
- **NBR 14880** ("Saídas de emergência em edifícios – Escada de segurança – Controle de fumaça por pressurização"): edição 01/2014, 22 p., CB-024, confirmada em 11/2023. A página do catálogo também exibe aviso de "cancelada", que contradiz o resto; conferir no ABNT Catálogo [N148] (B).
- **SP**: a IT 13/2025 substitui a de 2019 [SP13, RSPT] (A).
- **SC**: não existe IN própria de pressurização; o assunto está na IN 9/2024, que exige atender à NBR 14880 (art. 93 §2º, p. 32) (A).
- Não encontradas mudanças de 2026 na IT 13 nem na IN 9 (não verificado).

### Quando a pressurização é exigida
- **SP**:
  - Escada pressurizada (PFP) sempre pode substituir a enclausurada protegida (EP) e a à prova de fumaça (PF) (SP11 4.7.12, p. 12).
  - Tabela 3 (p. 25), residencial multifamiliar (A-2): EP entre 12 e 30 m; PF acima de 30 m. Nota 1 aceita EP entre 30 e 50 m com pavimento até 750 m².
  - Obrigatória nas escadas de subsolo quando a altura ascendente e a ocupação exigem EP (SP11 Tabela 3 nota k, p. 26; SP13 4.2.2 m, p. 6).
  - Antecâmara de segurança: residencial acima de 120 m (4.1.6.8 diz "> 120"; nota 6 do Anexo B diz "≥ 120"); demais ocupações acima de 90 m.
  - Comissão Técnica: edifícios acima de 150 m (nota 11) e pressurização de pavimentos subterrâneos (Tabela 1, obs. 2). (A)
- **SC** (IN 9, Tabela 6, p. 61–63), residencial multifamiliar (A-2):

  | Altura | Escada exigida |
  |---|---|
  | até 12 m | comum (ECM) |
  | 12 a 21 m | protegida (EPT) |
  | 21 a 30 m | enclausurada com exaustão (EEE) |
  | 30 a 75 m | enclausurada com ventilação (EEV) |
  | acima de 75 m | à prova de fumaça (EPF), duas escadas |
  - EPF = escada pressurizada **ou** enclausurada com ventilação para o exterior.
  - Subsolo com mais de 12 m de profundidade e ocupação que não seja garagem: pressurização obrigatória (nota geral b). (A)

### Parâmetros: SP (IT 13/2025) × SC (IN 9/2024) — confiança A salvo indicação

| Parâmetro | SP | SC |
|---|---|---|
| ΔP de emergência, portas fechadas | 50 Pa (Tabela 1, p. 13) | 50 Pa na escada e 45 Pa na antecâmara (art. 94 II c/d, art. 101) |
| ΔP máximo | 60 Pa (4.1.5.1, 4.3.6) | 60 Pa (art. 94 II e, art. 99) |
| Dois estágios | 1º estágio 15 Pa contínuos; dois estágios recomendado (4.1.2.1.3) | 15 Pa / 50 Pa |
| Força de abertura da porta | sem valor numérico (4.1.5.2) | até 100 N na maçaneta da porta da antecâmara (art. 94 II f) |
| Velocidade na porta aberta | ≥ 1,0 m/s (4.1.6.4, p. 3); 4 m/s em abertura permanente | ≥ 1,0 m/s (art. 94 I e) |
| Portas abertas no cálculo | residencial até 80 m: 1; acima: 2. Serviço profissional (D) até 21 m: 1; acima: 2. Demais: 2. +1 em escritório até 21 m com reunião ≥ 50 pessoas. Hall pressurizado em existente: 4 até 60 m, 5 acima (Anexo B, p. 14) | 2 da escada e 2 da antecâmara (pavimento do incêndio e o de baixo) + portas do térreo e da rota ao exterior + porta do elevador de emergência do pavimento de baixo + smoke vents abertas (art. 94 I) |
| Equação | Q = 0,827·A·ΔP^(1/N), N = 2 em PCF e 1,6 em janelas; ρ = 1,204 kg/m³; série: 1/A² = Σ1/Ai² (p. 3) | segue NBR 14880; considerar efeito chaminé e vento (art. 93 §1º) |
| Áreas de fresta (Tabela 2, p. 13) | PCF simples 2,10 × 0,89: aberta 1,64 m²; fechada 0,03 m² (acesso) ou 0,04 m² (saída). PCF dupla: 3,28 / 0,045 / 0,06 m² | sem tabela própria |
| Vazão de projeto | QT = máx(QFT frestas; QAT portas abertas). QTS = QT × 1,4 (duto metálico) ou × 1,5 (alvenaria/misto) (4.1.6.6, p. 4) | sem fator próprio |
| Velocidade no duto | captação ≤ 8 m/s; distribuição ≤ 10 m/s em alvenaria/gesso e ≤ 15 m/s em chapa (4.1.5.3) | captação ≤ 8 m/s; distribuição ≤ 10 m/s qualquer material; proporção máx. 1:4 (arts. 97 e 98) |
| Grelhas de insuflamento | no máximo a cada 2 pavimentos; obrigatórias no térreo e no último (4.3.4) | igual (art. 98) |
| Ruído | recomendado ≤ 85 dB(A) | não especificado |
| Ventiladores | duplicata, exceto residencial até 80 m, escritório até 60 m e escola até 30 m; alternativa 2 × (50 % vazão, 100 % pressão) com comutação automática e registro de retenção (4.3.1, p. 7) | sempre principal + reserva, 100 % cada, alternados, sensor de fluxo e inversor "fire mode" (art. 101) |
| Controle de sobrepressão | registro de sobrepressão, damper motorizado por sensor de ΔP, ou inversor com controlador (4.3.6) | dampers de alívio; mín. 2, em faces distintas, quando expostos ao vento (art. 99) |
| Damper corta-fogo na rede de pressurização | proibido (4.3.3, p. 9) | sem regra específica |
| Tomada de ar | no pavimento de descarga ou adjacente, filtro metálico lavável: G-1 em dois estágios, tela ≤ 12,5 mm em estágio único (Anexo G). Distâncias: 2,5 m lateral e frente (5 m se abaixo do piso de descarga), 2 m de aberturas acima, nenhuma abertura abaixo, fora da projeção do pavimento superior (p. 7). Não conjugar com a saída da extração de fumaça do subsolo. Existente na cobertura: parede 1 m acima e a 5 m, ou parede 2 m acima | até 1 pavimento acima do térreo ou no solo. 5 m na horizontal (2,5 m de sanitários ou áreas de carga de incêndio desprezível), 2 m na vertical, nada abaixo. Opção com afastamento ortogonal: até 20 cm do solo, muros de 2 m, TRRF 120 min. Detector de fumaça no duto (arts. 96 e 100) |
| NBR 14880 item 6.2 (via GO, p. 3; B) | tomada no térreo ou próxima; filtro G-1 ou tela ≤ 12,5 mm; na cobertura, parede ≥ 1 m acima e a 5 m (6.2.5 permite 3 m com parede 2 m acima); tomada ≥ 1 m abaixo de duto de fumaça | — |
| Resistência ao fogo | componentes ≥ 2 h; casa de máquinas 2 h com porta P-90; revestimento de duto 2 h (ISO 6944). Casa de máquinas no subsolo exige antecâmara e porta estanque | caixa de escada, antecâmara e casa de máquinas 180 min; dutos, smoke vents e extratores 90 min; PCF P-90 (art. 94) |
| Energia | gerador 4 h onde exigido. Dispensado em residencial até 80 m e serviço profissional até 21 m com pavimento < 750 m²; nesses casos, alimentação independente antes da chave geral | gerador sempre (art. 102 §3º); autonomia 3 h (art. 94 IX) |
| Acionamento | detecção no hall e corredores; nunca dentro do espaço pressurizado; qualquer alarme ou defeito aciona; acionador remoto na portaria e na casa de máquinas; parada só manual; detector da casa de máquinas em laço exclusivo inibe a partida; PCF com destravador fecha em ≤ 30 s (4.3.7, p. 10) | detector no corredor e dentro de cada unidade, perto da porta; alarme manual aciona; desligamento só manual (art. 108). Central analógica (art. 103). Dois detectores na casa de máquinas que desligam o sistema (art. 100). Chave ON/AUTO/OFF com prioridade do bombeiro (art. 105). Registro de eventos 60 dias; sala de comando ≥ 10 m² TRRF 60 min |
| Escape de ar nos pavimentos | ≥ 15 % da vazão de uma PCF aberta a 1 m/s, de preferência em 2 faces (4.3.8) | "gradiente de pressão" obrigatório: 2 smoke vents (≥ 0,33 m², ≤ 5 m/s, motorizadas) ou dutos de exaustão mecânica (≥ 0,84 m², ≤ 6,5 m/s) + dutos de introdução de ar (≥ 0,84 m², ≤ 5 m/s). Velocidade no corredor 0,4/0,5/0,6 m/s conforme volume (≤ 15 m³, 15–30 m³, > 30 m³). Extrator para 2 pavimentos, com reserva e inversor; quadro elétrico em local TRRF 180 min (arts. 110–118) |
| Teste de aceitação | ΔP com PCF fechadas + média de 12 pontos na porta aberta (AMCA 203); resultado entre 90 % do projeto e 60 Pa; em dois estágios, só o 2º (4.5) | laudo pelo item 7 da NBR 14880 e item 8 da NBR 17240 (art. 122) |
| Rotina de testes | semanal; ΔP anual | dois estágios: semanal; estágio único: 3×/dia (art. 102) |

### Ordem de grandeza de vazão
- Uma PCF fechada (0,03 m² a 50 Pa): 0,175 m³/s = 632 m³/h; com fatores ≈ 885 m³/h por pavimento (duto metálico, × 1,4) e 950 (alvenaria, × 1,5). (C, cálculo)
- Uma PCF aberta a 1 m/s: 5.904 m³/h. (A)
- Exemplo do Anexo F da IT 13 (escritório 18 pavimentos, 2 PCF abertas): 5,26 m³/s = 18.936 m³/h ≈ 1.050 m³/h por pavimento. (A)
- Caso real (residencial 23 pavimentos, SP): 22.104 m³/h ≈ 960 m³/h por pavimento; 600 Pa estática; centrífugo dupla aspiração "limit load", motor 12,5 cv. (CPS, B)
- Quem governa (C): residencial com 1 porta aberta → a partir de ~11 pavimentos manda QFT (frestas); com 2 portas abertas, a partir de ~22.
- SC sem estimativa rápida (antecâmara, portas de 2 pavimentos, elevador e smoke vents mudam muito).

## 2. Garagens
- **SP, IT 15 Parte 9:** subsolo só de estacionamento → ventilação e exaustão permanentes "conforme o Código de Obras" (18.2.1). Sem regra municipal: ventilação natural de 0,006 m² de abertura por m³ de volume, em duas extremidades opostas (18.2.2); portões vazados contam. Mecânica pode substituir: 5 renovações/h contínuas, sem exigência de detector (18.2.4, p. 2). Subsolo que exige controle de fumaça: extração mecânica de 10 trocas/h acionada por detecção, ou natural com 1/40 da área de piso (18.3). (A)
- **Código de Obras de SP 2017** (Lei 16.642 + Decreto 57.776): sem número para garagem; só ventilação permanente onde há equipamento a gás (Decreto, item 3.M, p. 4). (A) → a IT 15 (18.2.2/18.2.4) é a regra efetiva (C). O código revogado de 1992 (13.3.7, p. 93) já trazia 60 cm²/m³ e 5 renovações/h. (A)
- **SC, IN 10, art. 24 (p. 5–6)** (A): vale o Código de Obras municipal se tratar do tema; senão, natural com abertura ≥ 7 % da área do piso em dois lados opostos. Mecânica: sensor de CO aciona a partir de 40 ppm; abaixo disso liga a cada 3 h por ≥ 15 min entre 07h e 20h; residencial 300 m³/h por vaga (todas as vagas); comercial 8.000 m³/h por veículo em operação (5 % das vagas de cada pavimento). Valor adotado no memorial e no PPCI. Subsolo só de estacionamento dispensa extração de fumaça (art. 21).
- **Florianópolis, LC 786/2026:** sem regra numérica; RT dimensiona pelas normas (art. 115 §3º). Revogou a LC 60/2000 (seção de ventilação já caíra em 2021, LC 707/2021). Projetos protocolados antes podem seguir a LC 60 (art. 129). (A) → em Florianópolis, a IN 10 art. 24 é a regra efetiva (C). São José e Palhoça: não verificados.
- **ASHRAE 62.1-2022:** 0,75 cfm/ft² = 3,7 L/s·m² (13,3 m³/h·m²); dispensa se ≥ 2 lados 50 % abertos; contínua durante o uso, intermitente só pelo caminho de desempenho (6.5.2) (A621, A). Com pé-direito 2,7 m ≈ 4,9 renovações/h (C).
- **NR-15 Anexo 11:** CO 39 ppm / 43 mg/m³ (até 48 h/semana), teto instantâneo 58,5 ppm (fator 1,5); NO2 teto 4 ppm. Exposição ocupacional, não critério de projeto. (A)
- **Prática (C):** estágios de CO 25/35/50 ppm e alarme ~100 ppm; "6 a 10 renovações/h" sem base normativa (normas pedem 5 ou 10); jet fans sem norma brasileira, por CFD, empuxo 50–100 N.

## 3. Banheiros sem janela
- Código de Obras de SP 2017 e LC 786/2026 de Florianópolis não tratam (A). Código paulista de 1992 (10.8, p. 61): duto vertical Ad = 0,06·Hd, mín. 1 m², círculo de 0,60 m, tomada na base e saída 1 m acima da cobertura; duto horizontal ≥ 0,25 m², até 5 m (15 m com ventilação cruzada). (A)
- ASHRAE 62.1 Tabela 6-2 (A): sanitário privativo 12,5 L/s contínuo ou 25 L/s intermitente (45/90 m³/h); público por bacia/mictório 25/35 L/s; chuveiro 10/25 L/s.
- ASHRAE 62.2 banheiro residencial: 50 cfm (≈ 24 L/s, 85 m³/h) intermitente ou 20 cfm (≈ 9,4 L/s, 34 m³/h) contínuo (A622, B). "25/50 L/s por banheiro" é cozinha de unidade residencial da 62.1, não banheiro. Duto prescritivo 50 cfm a 62 Pa: Ø 4" liso até 105 ft, flexível até 70 ft, −15 ft por curva.
- Prumada coletiva (62.2, formulário CEC item 06; B): unidades diferentes não dividem duto de exaustores individuais; vale um ventilador único a jusante de todas as bocas, se contínuo ou com damper antirretorno em cada boca.
- NBR 16401-3: tabela de exaustão de sanitários não encontrada (não confirmado).
- Coletivo × individual (C): coletivo (topo da prumada, contínuo, bocas autorreguláveis com antirretorno) concentra manutenção e reduz ruído, mas consome contínuo, devolve cheiro se parar e exige shaft e acesso à cobertura; individual liga só no uso, exige furo na fachada (veto do condomínio, distância de janelas), ruído e manutenção dispersa. Prática: 5 a 10 renovações/h.

## 4. Cozinhas
- NBR 14518 citada pela IT 38/2025 como "Sistemas de ventilação para cozinha profissional"; edição vigente não confirmada.
- **IT 38/2025 de SP** (A): cozinhas profissionais com equipamentos moderados, severos ou a combustível sólido, em edificações > 750 m² ou > 12 m (2.1). **Ponto crítico (2.2):** cozinha de apartamento só fica fora da IT se não houver exaustão comum a mais de uma cozinha → **prumada coletiva de coifa em residencial cai na IT 38**: duto de aço carbono ≥ 1,37 mm ou inox ≥ 1,09 mm, soldado ou flangeado; filtros pela NBR 14518; selagem das travessias; damper corta-fogo entre coifa e duto. Sistema fixo de extinção só quando a edificação exige sprinklers (substituível por sprinkler de coifa). Extintor classe K recomendado.
- ASHRAE 62.1 (A): cozinha comercial 3,5 L/s·m² de exaustão geral; kitchenette 1,5 L/s·m²; cozinha de unidade residencial 25 L/s contínuo ou 50 L/s intermitente; coifa profissional pela ASHRAE 154.
- ASHRAE 62.2: coifa com saída ao exterior 100 cfm (≈ 170 m³/h) intermitente; outros exaustores 300 cfm ou 5 renovações/h; contínuo 5 renovações/h (B). Depurador (recirculação) não atende (C).
- Gás: ambiente com equipamento a gás exige ventilação permanente (Decreto 57.776, item 3.M) (A). SC: sem IN de cozinha.
- Não confirmado na NBR 14518 (referências de memória da NFPA 96/IMC, C): velocidade no duto ≥ 2,5 m/s; afastamento 457 mm de combustível e 76 mm de combustibilidade limitada; inclinação ≥ 2 % (8 % acima de ~23 m); filtro de chicana; coifa de parede 310–850 L/s por metro; ar de reposição 80–90 %.

## 5. Seleção de ventiladores
- Normas (A): IT 13 obriga considerar efeito do sistema pela AMCA 201-90 (4.1.6.9, p. 5); ventilador ensaiado pela ASHRAE 51/AMCA 210; medição em campo pela AMCA 203; lâminas do damper de descarga perpendiculares ao eixo (4.3.6); em SC, inversor com "fire mode".
- Eficiências típicas (C): centrífugo pás para trás/airfoil 75–85 % ("limit load"); pás para frente 55–70 % (sobrecarrega motor com vazão alta); radial 55–65 %; tubo-axial 60–70 %; vane-axial 70–85 %; mixed-flow/inline 65–80 %; jet fan avaliado por empuxo.
- Leis dos ventiladores (B): Q ∝ n; p ∝ n²·ρ; P ∝ n³·ρ; por diâmetro D³, D², D⁵. Ponto de operação = curva do ventilador × curva do sistema (ΔP ∝ Q²).
- Efeito do sistema (C): ~2,5 diâmetros de duto reto na descarga até ~12,7 m/s; curva ou damper colados na boca custam 10–30 %.
- Pressões típicas: pressurização ~600 Pa no caso real (B), usual 400–800 Pa; exaustão de garagem com dutos 300–600 Pa; principais de sistemas com jet fans 100–300 Pa (C).

## Sem confirmação
1. Força máxima de abertura de porta na NBR 14880 ("110 N" não confirmado; só SC fixa 100 N, provavelmente da EN 12101-6).
2. "10 Pa com portas abertas" não existe na IT 13 nem na IN 9 (existe 15 Pa no 1º estágio).
3. Demais itens numéricos da NBR 14880 além do 6.2.
4. Edição e valores da NBR 14518.
5. Exaustão de sanitários na NBR 16401-3.
6. Se a ASHRAE 62.1-2025 alterou a Tabela 6-2.
7. Portarias de 2026 sobre IT 13 ou IN 9.
8. Códigos de obras de São José e Palhoça.
9. Valores da AMCA 201 e eficiências típicas.
10. Setpoints de CO do ASHRAE Handbook.

## Armadilhas de projeto e levantamento
1. SC sai bem mais caro que SP: antecâmara pressurizada a 45 Pa em todos os pavimentos, gradiente de pressão (smoke vents ou dutos de 0,84 m² com extrator reserva), ventilador reserva e gerador sempre, central analógica e detector dentro de cada unidade.
2. A IT 13 se contradiz na distância da tomada de ar (texto 2,5 m / 5 m abaixo do piso de descarga; checklist do Anexo G cobra 5 m em geral e 2,5 m só para sanitários e rotas). Projetar com 5 m.
3. Prumada coletiva de coifa em residencial de SP cai na IT 38 (duto 1,37 mm soldado + damper corta-fogo) — item forte de reengenharia.
4. Florianópolis trocou o Código de Obras em março de 2026; para garagem vale a IN 10 (300 m³/h por vaga, CO 40 ppm). Conferir a data de protocolo (art. 129).
5. Folga das portas reprova o teste: residencial de SP com mais de ~11 pavimentos é governado pelas frestas; folga real acima de 0,03 m² reprova o comissionamento (4.5.3).
6. Fatores e velocidades mudam a seção do duto: × 1,4 metálico / × 1,5 alvenaria; em chapa SP aceita 15 m/s e SC só 10 m/s (dutos maiores em SC).
7. Damper corta-fogo é proibido na rede de pressurização; duto aparente precisa de revestimento corta-fogo (2 h SP, 90 min SC).
8. Casa de máquinas no subsolo ou garagem: antecâmara, porta P-90 e porta estanque.
9. Unidades: garagem 3,7 L/s·m² (não 0,75); banheiro 62.2 = 24 L/s intermitente ou 9,4 L/s contínuo (não 25/50 L/s).
10. Garagem: SP 5 renovações/h contínuas sem sensor; SC sensor a 40 ppm e ciclos a cada 3 h. Não misturar no memorial.
11. Itens para quantificar: 2 ventiladores com registro de retenção e inversores; registro de sobrepressão ou alívio (2 dampers em SC quando expostos ao vento); sensor de ΔP; grelhas a cada 2 pavimentos + térreo e topo; filtro G-1 ou tela na tomada; revestimento corta-fogo nos dutos; detectores (casa de máquinas em laço exclusivo); acionadores remotos; gerador (4 h SP, 3 h SC); em SC, smoke vents motorizadas e central com registro de 60 dias.
