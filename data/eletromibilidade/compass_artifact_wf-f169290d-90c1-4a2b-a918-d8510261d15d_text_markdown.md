# Carregadores de veículos elétricos em condomínios brasileiros: guia normativo e técnico completo

A instalação de carregadores de veículos elétricos (EVSE/SAVE) em condomínios residenciais brasileiros atravessa um momento de inflexão regulatória sem precedentes. **Entre agosto de 2025 e março de 2026, foram publicadas a Diretriz Nacional SAVE da LIGABOM, a IT-41 atualizada do Corpo de Bombeiros de SP e a Lei Estadual paulista 18.403/2026** — três marcos que transformam o cenário de regras, direitos e exigências técnicas. Não existe, contudo, lei federal específica sobre o tema; o PL 158/2025 aguarda votação na CCJC da Câmara dos Deputados. Com **223.912 veículos eletrificados vendidos em 2025** (+26% sobre 2024) e uma frota acumulada que ultrapassa 600 mil unidades, a demanda por recarga condominial cresce em ritmo acelerado — estimativas apontam expansão de até 60% ao ano nas instalações em condomínios após a promulgação da lei paulista. O panorama exige que síndicos, engenheiros e condôminos dominem um arcabouço normativo complexo que combina normas ABNT, instruções dos bombeiros, requisitos de concessionárias, legislação condominial e soluções de engenharia para edificações antigas.

---

## 1. As normas ABNT que regem toda instalação de recarga

### NBR 17019:2022 — a norma central

Publicada em abril de 2022 pelo Comitê Brasileiro de Eletricidade (ABNT/CB-003), a **NBR 17019** especifica requisitos para instalação elétrica fixa destinada a fornecer (ou receber, no caso de V2G) energia elétrica a veículos elétricos. Baseada na IEC 60364-7-722:2018, é norma complementar à NBR 5410 — não pode ser aplicada sem ela. Suas exigências mais relevantes para condomínios são:

- **Fator de demanda unitário (100%)**: todos os pontos de conexão devem ser considerados em uso simultâneo à corrente nominal máxima. A única exceção admitida ocorre quando há sistema de gerenciamento dinâmico de carga (DLM — Dynamic Load Management) comprovado em projeto, o que permite reduzir o fator de demanda e, consequentemente, o dimensionamento da infraestrutura coletiva.
- **Proteção diferencial-residual (DR)**: cada ponto de conexão em corrente alternada exige proteção individual por **DR com sensibilidade ≤ 30 mA**, do **Tipo B** (que detecta correntes residuais CC lisas acima de 6 mA) ou, alternativamente, DR Tipo A associado a dispositivo RDC-DD. DRs convencionais Tipo AC são expressamente inadequados e proibidos para circuitos de recarga de VE.
- **Proteção contra surtos (DPS)**: obrigatória em todos os pontos de conexão em locais de aglomeração pública e fortemente recomendada em condomínios.
- **Esquema de aterramento TN-S**: obrigatório. O uso de condutor PEN (esquema TN-C) é proibido nos circuitos de recarga.
- **Circuito terminal dedicado e exclusivo** para cada ponto de recarga, com proteção contra sobrecorrente individual.

### NBR 5410:2004 — a base sob revisão

A NBR 5410 (instalações elétricas de baixa tensão) permanece como norma-mãe para todo dimensionamento de condutores, proteção contra choques, sobrecorrentes e aterramento. Sua versão vigente é de 2004, com Errata 1 de 2008. A revisão está em andamento desde 2014: a primeira consulta nacional ocorreu entre novembro de 2023 e fevereiro de 2024; em fevereiro de 2025 foram criados nove Grupos de Trabalho. **A publicação da nova edição é estimada para o final de 2026**, trazendo harmonização com a IEC 60364 mais recente e possível ampliação do uso obrigatório de DR para todos os circuitos residenciais.

### Série NBR IEC 61851 — modos de recarga e segurança

A série define os quatro modos de recarga condutiva, requisitos de segurança, valores padronizados de corrente/tensão e tipos de conexão. As partes mais relevantes são a **NBR IEC 61851-1** (requisitos gerais, versão 2021), a **NBR IEC 61851-22** (estação de recarga CA) e a **NBR IEC 61851-23** (estação CC). Os sites de normalização indicam cancelamento das versões de 2020-2021, sugerindo publicação de edições revisadas, embora regulamentações de 2025-2026 (Energisa, Celesc, bombeiros) continuem referenciando a série como obrigatória.

### Série NBR IEC 62196 — conectores padronizados

A **NBR IEC 62196-1:2021** e a **NBR IEC 62196-2:2021** tratam dos plugues, tomadas e conectores para VE. O **conector Tipo 2** (IEC 62196-2, "Mennekes") é o padrão de fato no Brasil para recarga em corrente alternada, e o **CCS Combo 2** (CCS2) para corrente contínua. Em abril de 2024, o INMETRO publicou a Nota Técnica nº 4/2024 concluindo pela não intervenção regulatória para padronizar conectores, dado que o mercado brasileiro já converge naturalmente para Tipo 2/CCS2, seguindo o modelo europeu.

### Outras normas e regulamentos complementares

A **NBR 5419** (proteção contra descargas atmosféricas) é exigida por concessionárias como Celesc para instalações com estação de recarga. A **NBR 14039** (instalações de média tensão) aplica-se quando há eletropostos de alta potência com subestação dedicada. A **NR-10** regulamenta segurança nos serviços de eletricidade. A **Resolução ANEEL 1.000/2021** consolida o marco regulatório de recarga, vedando injeção de energia de VE na rede de distribuição (V2G não regulamentado). A **Energisa NDU 042 v2.0** (fevereiro de 2026) é exemplo de norma técnica de concessionária que detalha os quatro modos de recarga e exige fator de demanda unitário.

---

## 2. Modos de carregamento, potências e conectores aplicáveis

### Os quatro modos conforme IEC 61851

| Modo | Descrição | Potência típica | Conector | Uso em garagem interna |
|------|-----------|-----------------|----------|----------------------|
| **1** | Tomada doméstica sem proteção dedicada | 1,3–3,7 kW | Tomada padrão ABNT | **Proibido** |
| **2** | Tomada com IC-CPD (proteção no cabo) | 2–7,4 kW | Tomada + IC-CPD | **Proibido** |
| **3** | Wallbox dedicada com comunicação bidirecional | 3,7–22 kW (CA) | Tipo 2 | **Permitido** |
| **4** | Carregamento rápido CC externo | 50–350 kW | CCS2 / CHAdeMO | **Permitido** |

A proibição dos modos 1 e 2 em garagens e estacionamentos fechados foi estabelecida tanto pela Diretriz Nacional SAVE (LIGABOM, agosto 2025) quanto pela IT-41 atualizada do CBPMESP (março 2026). **Em ambientes internos, apenas wallboxes (modo 3) e estações DC (modo 4) são aceitos**, com circuito exclusivo, DR, DPS e aterramento adequado. Os modos 1 e 2 podem ser admitidos em garagens externas/abertas mediante gerenciamento de risco por responsável técnico.

### Potências para instalação condominial

A configuração mais comum para condomínios residenciais é o **wallbox monofásico de 7,4 kW** (220V, 32A), que recupera aproximadamente 40 km de autonomia por hora e proporciona cerca de 320 km em uma recarga noturna de 8 horas — suficiente para a maioria dos usos urbanos. Para quem dispõe de rede trifásica 380V, é possível instalar wallboxes de **11 kW** (16A por fase) ou **22 kW** (32A por fase). O carregador de 3,7 kW (220V, 16A) é alternativa para situações com limitação de capacidade elétrica, especialmente quando combinado com sistemas de gerenciamento de carga.

Os principais fabricantes no mercado brasileiro incluem **WEG (WEMOB Wall G2)**, **Schneider Electric (EVlink)**, **Enel X (WayBox)**, **ABB (Terra AC)**, **NeoCharge**, **Wallbox (Pulsar Plus)**, **Komeco** e **Intelbras**. A WEG detém a primeira estação acreditada pelo INMETRO no Brasil, com conectividade Wi-Fi, protocolo OCPP 1.6 JSON e autenticação RFID. A **MAHLE lançou em abril de 2026 o sistema chargeBIG** no Brasil — solução modular com até 6 pontos por central e balanceamento automático, já com 3.000 pontos instalados na Europa.

---

## 3. Instruções Técnicas dos Bombeiros: o novo paradigma de segurança

### A Diretriz Nacional SAVE (LIGABOM) — marco fundador

Em 25 de agosto de 2025, a Portaria nº 029 da LIGABOM aprovou a Diretriz Nacional sobre garagens e locais com SAVE, com vigência a partir de fevereiro de 2026. A diretriz é orientadora — cada Corpo de Bombeiros estadual define a regulamentação definitiva — mas estabelece parâmetros mínimos nacionais exigentes:

Para **edificações novas**: sistema de detecção e alarme de incêndio, **chuveiros automáticos (sprinklers) de resposta rápida** dimensionados para risco ordinário 2, sistema de exaustão mecânica com pelo menos **10 trocas de ar por hora** (dispensada quando há ventilação natural em ≥ 50% de duas fachadas) e **TRRF de 120 minutos** na estrutura da garagem. Para **edificações existentes**: sprinklers interligados à rede de hidrantes, sistema de detecção, plano de gerenciamento de riscos e adequação elétrica imediata. O **ponto de desligamento manual** deve estar a no máximo 5 metros de cada carregador e da entrada da garagem, entre 0,90 m e 1,80 m do piso. A sinalização fotoluminescente é obrigatória, assim como a ART/RRT contemplando estudo de demanda e curva de carga.

A diretriz gerou polêmica: a ABVE e a Abravei criticaram a exigência de sprinklers em todas as vagas com carregador como "desproporcional e inviável", citando dados que mostram que VEs têm **61 vezes menos chances de incêndio** que veículos a combustão.

### IT-41 de São Paulo — em vigor desde março de 2026

A Portaria nº 003/970/2026 do CBPMESP atualizou definitivamente a Instrução Técnica nº 41 (inspeção visual em instalações elétricas de baixa tensão), incorporando os itens 5.2 a 5.12 específicos para SAVE. As principais determinações incluem: proibição de carregadores portáteis e tomadas convencionais em garagens fechadas, proibição de conexão em disjuntores do padrão de entrada, **interligação obrigatória com sistemas de detecção e alarme** (desligamento automático em sinistro), proteção física contra impacto de veículos (defensas) e circuito exclusivo por SAVE com disjuntor, DR e DPS. Para edificações existentes, as exigências são cobradas na renovação do AVCB.

As ITs mais impactantes — cobrindo sprinklers obrigatórios (IT-23), controle de fumaça (IT-15) e resistência ao fogo (IT-08) — ainda não foram publicadas em São Paulo, estando previstas para consultas públicas ao longo de 2026 com possível entrada em vigor apenas em 2027.

### Panorama por estado (abril de 2026)

| Estado | Instrumento | Status |
|--------|------------|--------|
| São Paulo | IT-41 (Portaria 003/970/2026) | Em vigor desde 17/03/2026 |
| Santa Catarina | IN 23 | Assinada em 25/03/2026 (inovação: Projeto Baseado em Desempenho) |
| Paraíba | NT 40/2025 | Em vigor desde 01/01/2026 |
| Goiás | NT 45/2024 (revisada out/2025) | Em vigor |
| Amazonas | NT 05 | Publicada |
| Espírito Santo | NT 23/2025 | Consulta pública encerrada; publicação pendente |
| Rio de Janeiro | Nota CHEMG 326/2025 | Transitória; norma definitiva em elaboração |
| Paraná | Orientação Técnica 004/2025 | Comissão de estudo constituída |
| RS | — | Consulta pública concluída; aguardando norma |
| Minas Gerais | — | Sem norma específica; orientações práticas |

---

## 4. Legislação condominial e o direito (ainda incerto) de instalar carregadores

### Não existe lei federal específica — a Lei 14.600/2023 não trata do tema

Contrariando expectativas frequentes, **não há lei federal específica sobre instalação de carregadores de VE em condomínios**. A base legal federal vigente é o Código Civil, cujos artigos 1.331 (partes comuns), 1.341-1.342 (obras em partes comuns) e 1.351 (alteração de convenção) regem a matéria. O **PL 158/2025**, dos deputados Adriana Ventura e Ricardo Salles (Novo-SP), propõe alterar a Lei 4.591/1964 para assegurar o direito do condômino, estando pronto para pauta na CCJC da Câmara, com o PL 5716/2025 apensado.

### A Lei Estadual paulista 18.403/2026 — referência nacional

Sancionada em 18 de fevereiro de 2026, a lei assegura ao condômino o direito de instalar estação de recarga individual em vaga privativa, desde que: (1) haja compatibilidade com a carga elétrica da unidade, (2) atenda normas ABNT e da concessionária, (3) execução por profissional com ART/RRT, e (4) comunicação formal prévia ao condomínio. O dispositivo mais relevante é o §2º do Art. 1º: **a convenção condominial pode dispor sobre padrões técnicos e responsabilização, mas não pode proibir a instalação sem justificativa técnica ou de segurança devidamente fundamentada e documentada**. Novos empreendimentos aprovados após a vigência devem prever capacidade elétrica mínima para futura instalação. Advogados especializados apontam possível vício de inconstitucionalidade por invasão de competência privativa da União para legislar sobre direito civil.

Outras legislações relevantes incluem a **Lei Municipal de SP 17.336/2020** (obriga novos empreendimentos a prever infraestrutura de recarga), a **Lei Estadual de Alagoas 9.733/2025** (proíbe condomínios de vetarem instalação), a **Lei Municipal do Rio 8.265/2024** (pontos de recarga em estacionamentos com mais de 20 vagas) e a **Lei Municipal de Fortaleza 11.575/2025** (regulamenta instalação com regime de penalidades).

### Quórum, assembleia e jurisprudência predominante

Na ausência de lei estadual assegurando o direito (como ocorre fora de São Paulo e Alagoas), a jurisprudência consolidada entende que a instalação de carregador constitui **obra em parte comum** — por impactar a rede elétrica geral — exigindo aprovação por **2/3 dos condôminos** (art. 1.342 do Código Civil). A tendência majoritária dos tribunais até 2026 é **desfavorável ao condômino individual**:

O TJ-PE autorizou remoção de carregador instalado sem aprovação assemblear (AI 0010102-28.2025), entendendo que autorização informal por WhatsApp da síndica era insuficiente. O TJ-SP (28ª e 29ª Câmaras) reiteradamente decidiu que a deliberação assemblear é soberana e que o interesse coletivo prevalece, especialmente quando a capacidade elétrica é limitada. O TJ-CE reformou decisão de primeira instância após laudo classificar risco como "crítico". O TJ-MT determinou remoção imediata de carregador sem laudo técnico. A única decisão favorável identificada foi do **TJ-RS** (20ª Câmara Cível, 2021), que manteve autorização argumentando que "o condomínio precisa se adaptar à nova realidade dos veículos elétricos."

### Rateio de custos e modelos de cobrança

Os custos de instalação individual (equipamento, cabos, mão de obra, projeto, ART) são responsabilidade integral do condômino interessado. Já os custos de infraestrutura coletiva — reforço de prumadas, quadro geral, transformador, adequações contra incêndio — devem ser aprovados em assembleia e rateados. A **medição individualizada** é a solução recomendada e exigida pela legislação de São Paulo; pode ser feita por medidor da concessionária (mais complexo em prédios antigos), submedição interna via carregadores inteligentes com protocolo OCPP e autenticação RFID/app, ou inclusão proporcional no boleto condominial com base em relatórios de consumo do sistema de gestão.

---

## 5. Concessionárias de energia: procedimentos e tarifação

### Requisitos da Enel e CPFL para aumento de carga

A **Enel** publicou a Especificação Técnica nº 0280 com critérios específicos para EVSE: DPS obrigatório na origem da instalação, estação conectada à UC da área comum ou à unidade do responsável, formulário de cadastro obrigatório junto ao pedido de ligação e comunicação prévia quando houver alteração de carga. O cálculo de demanda é responsabilidade integral do engenheiro com ART. A **CPFL** libera aumentos até 100 kW sem estudo de viabilidade; acima disso, exige estudo técnico com prazo de até 30 dias. A demanda mínima contratável é de 30 kW. A **CEMIG** veda expressamente V2G e exige projeto com ART para demandas acima de 304 kVA.

O procedimento geral, conforme Resolução ANEEL 1.000/2021, envolve: estudo de carga por engenheiro → projeto elétrico com ART → solicitação formal à concessionária → análise técnica (até 30 dias) → eventual participação financeira em obras da rede → execução das adaptações → vistoria e aprovação → instalação de medição adequada.

### Modalidades tarifárias estratégicas

A **tarifa convencional** (grupo B, valor único por kWh) é a mais comum em condomínios residenciais, com custo médio de R$ 0,70 a R$ 0,90/kWh. A **tarifa branca**, com três postos tarifários (ponta das 18h às 21h, intermediário e fora-ponta), permite economizar significativamente ao programar a recarga para a madrugada — custo estimado de carga completa (bateria 40 kWh): R$ 28 a R$ 40, ou **R$ 0,09 a R$ 0,13 por km rodado**. A ANEEL propôs, via Consulta Pública nº 46/2025, a aplicação compulsória da tarifa branca a partir de 2026 para consumidores com média superior a 1.000 kWh/mês.

Para condomínios atendidos em média tensão (grupo A), a tarifa horossazonal binômia inclui componente de demanda contratada cobrada integralmente independente do consumo real, com multa por ultrapassagem — o que reforça a importância do gerenciamento inteligente de carga.

---

## 6. O desafio dos condomínios antigos: retrofit, custos e soluções inteligentes

### Diagnóstico dos gargalos típicos

Condomínios anteriores à década de 2010 enfrentam um conjunto recorrente de limitações: **transformadores subdimensionados** (tipicamente 150 kVA, já operando próximo ao limite), prumadas elétricas com cabos de bitola insuficiente para cargas adicionais de 7-22 kW por ponto, quadros gerais de baixa tensão (QGBT) obsoletos e sem espaço para novos disjuntores, ausência de aterramento TN-S conforme normas atuais, eletrodutos lotados ou deteriorados e distância excessiva entre o quadro elétrico e as vagas (gerando queda de tensão significativa). Sem gerenciamento de carga, a adição de apenas 10 wallboxes de 7,4 kW exigiria infraestrutura capaz de suportar **74 kW contínuos** — frequentemente incompatível com a capacidade existente.

### Dimensionamento conforme NBR 5410 e NBR 17019

A NBR 17019 exige que o circuito de recarga seja dimensionado para pelo menos **20% acima da corrente máxima prevista**, em razão do regime contínuo de operação. Para um wallbox de 7,4 kW (32A em 220V monofásico), o dimensionamento típico é: disjuntor de **40A** curva C, cabo de **10 mm²** em cobre para distâncias curtas (até ~20 m), com aumento de bitola conforme comprimento do percurso e fator de agrupamento. Para 22 kW trifásico (32A por fase em 380V), aplica-se disjuntor trifásico de 40A e cabo de 10 mm². A queda de tensão máxima admissível é de 4% entre o quadro e o ponto de utilização.

### Gerenciamento dinâmico de carga: a solução-chave

O **DLM (Dynamic Load Management)** é a tecnologia que viabiliza a recarga em condomínios sem necessidade de ampliação proporcional da infraestrutura. O sistema monitora em tempo real a energia total disponível no barramento do edifício, distribui equitativamente entre os carregadores conectados via protocolo OCPP, modula a corrente individual de cada wallbox e evita ultrapassagem da demanda contratada. A NBR 17019 reconhece explicitamente essa tecnologia ao permitir redução do fator de demanda quando há DLM comprovado em projeto.

Soluções disponíveis no mercado brasileiro incluem: **WEG WEMOB Smart Charging System** (gestão completa com cadastro, rateio e cobrança), **Power2Go Sistema Maestro** (até 32 carregadores sem obras estruturais), **MAHLE chargeBIG** (sistema modular com até 6 pontos por central e balanceamento automático), **Schneider Electric EVlink Smart Wallbox** (com alocação de custos e manutenção remota), **NeoCharge** (plataforma de gestão com app e individualização de consumo) e **EZVolt** (modelo CaaS — Charging as a Service, sem custo de implantação).

### Custos de referência para adequação

| Item | Faixa estimada (R$) |
|------|-------------------|
| Wallbox 7,4 kW monofásico | 3.000–6.000 |
| Wallbox 22 kW trifásico | 5.000–12.000 |
| Instalação básica (infraestrutura boa, até 10 m) | 2.500–4.000 |
| Instalação com adaptações (prédio antigo) | 5.000–10.000+ |
| Quadro de proteção dedicado (disjuntor + DR + DPS) | 800–2.500 |
| Projeto elétrico + ART | 1.500–5.000 |
| Adequação do QGBT | 3.000–15.000 |
| Substituição de transformador (150→225 kVA) | 15.000–50.000+ |
| Infraestrutura completa por vaga (eletrodutos + cabos + quadro) | 2.000–10.000 |

O custo total por ponto de recarga, incluindo carregador e instalação completa, varia tipicamente entre **R$ 5.000 e R$ 15.000** em condomínios com infraestrutura razoável, podendo superar R$ 20.000 em prédios que exigem grandes adaptações. Reformas do sistema elétrico completo podem chegar a R$ 200.000–300.000 em edificações muito antigas.

---

## 7. Regulamentações municipais e estaduais em evolução acelerada

### São Paulo como laboratório regulatório

O município de São Paulo foi pioneiro com a **Lei 17.336/2020**, que obriga novos empreendimentos residenciais e comerciais (projetos protocolados a partir de 31/03/2020) a preverem solução para recarga de VE com medição individualizada. A lei não se aplica a edifícios existentes nem define quantidade mínima de pontos. O estado complementou com a **Lei 18.403/2026**, que garante o direito individual em vagas privativas e proíbe veto condominial sem justificativa técnica — embora o governador tenha vetado os incentivos fiscais originalmente previstos.

### Movimentação legislativa nacional

A onda regulatória alcança múltiplos estados e municípios. Alagoas (Lei 9.733/2025) proíbe veto condominial e permite soluções de balanceamento dinâmico. Salvador (Lei 9.911/2025) obriga infraestrutura em condomínios novos. Fortaleza (Lei 11.575/2025) regulamenta com regime de penalidades incluindo multas de 500 a 5.000 Ufirces. Em tramitação estão projetos em Curitiba (PL 005.00101.2026), no Paraná estadual (PLs 155 e 161/2026) e em Fortaleza (PL 0017/2026). No âmbito federal, o PL 158/2025 aguarda pauta na CCJC com o PL 5716/2025 apensado, ambos buscando garantir direito nacional de instalação em vagas privativas.

---

## 8. O mercado em 2025-2026: números, tendências e tecnologias emergentes

### Vendas e infraestrutura em forte crescimento

O Brasil vendeu **223.912 veículos eletrificados em 2025**, com market share de 9% anual que atingiu 13% em dezembro. A BYD lidera com **112.915 unidades (52,3%)**, seguida por GWM (18,2%) e Toyota (11,2%). A rede de eletropostos públicos e semipúblicos saltou de 14.827 pontos em fevereiro de 2025 para **21.061 em fevereiro de 2026** (+42%), com crescimento expressivo de 167% nos pontos de carga rápida DC. O Brasil conta com **2.294 municípios atendidos**, embora São Paulo concentre 28,3% da rede nacional.

### Produção nacional e incentivos governamentais

O Programa MOVER (2024-2028) mobiliza **R$ 19 bilhões em incentivos** para redução de emissões, com meta de 10% dos veículos leves vendidos serem elétricos/híbridos até 2030. A produção nacional já é realidade com fábricas da **BYD em Camaçari (BA)**, **GWM em Iracemápolis (SP)** e polo multimarcas em Horizonte (CE). O imposto de importação para VEs puros atingirá **35% em julho de 2026**, estimulando a cadeia local. No campo tributário, 14 estados oferecem algum benefício de IPVA, variando de isenção total (DF, RS, RN, PE, MA) a descontos parciais.

### Tecnologias emergentes

O **V2G (Vehicle-to-Grid)** permanece em fase experimental no Brasil, sem regulamentação. A WEG apresentou na Intersolar 2025 a estação **Wemob V2X** com transferência bidirecional entre VE, residência e sistema fotovoltaico. A integração solar-VE é tendência crescente, com sistemas inteligentes priorizando energia fotovoltaica excedente e complementando com a rede. O modelo **Charging as a Service** (CaaS), em que empresas como EZVolt implantam infraestrutura sem custo inicial e cobram por utilização, ganha tração no segmento condominial.

---

## Conclusão: um ecossistema regulatório em formação rápida

O cenário brasileiro de recarga de VE em condomínios transita de um vazio normativo para um arcabouço cada vez mais estruturado — mas ainda fragmentado e em consolidação. Três aprendizados centrais emergem desta análise. Primeiro, **o investimento em gerenciamento dinâmico de carga (DLM) é mais estratégico que o aumento bruto de capacidade elétrica** para a maioria dos condomínios existentes, permitindo postergar ou eliminar custos de troca de transformadores. Segundo, **a proibição dos modos 1 e 2 em garagens internas representa mudança paradigmática** — wallboxes modo 3 são agora o piso mínimo aceitável, não mais um luxo. Terceiro, apesar da Lei 18.403/2026 de São Paulo, **a jurisprudência nacional ainda pende para o interesse coletivo sobre o individual**, de modo que condomínios devem buscar soluções consensuais com estudos técnicos prévios robustos, aprovação assemblear documentada e profissional habilitado com ART — não apenas para cumprimento normativo, mas como proteção jurídica essencial.

A convergência esperada — lei federal (PL 158/2025), revisão da NBR 5410, regulamentação estadual completa dos bombeiros e amadurecimento do V2G — deve transformar radicalmente este cenário entre 2026 e 2028, tornando a infraestrutura de recarga condominial não mais uma exceção, mas um requisito padrão das edificações brasileiras.