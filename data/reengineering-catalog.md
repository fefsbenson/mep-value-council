# Catálogo de Reengenharias — Histórico da Squad

> Mineração de todos os projetos anteriores do MEP Value Engineering Council.
> Catálogo vivo: consultar no início de cada nova análise; atualizar ao final de cada projeto.
> Gerado em 2026-06-27 a partir de: obra-g2, obra-l, obra-m, obra-t, obra-h, condominio-sp-save.

## Como usar
Cada padrão (H-Pn) é uma oportunidade GENÉRICA já aplicada em obra real. Ao iniciar um projeto novo,
cruzar cada padrão contra as pranchas e classificar: aplicável / condicional / incorporada / N/A / não-validável.

---

## PADRÕES PREDIAIS — ELÉTRICA

| ID | Padrão | Origem | Tipo de variável | Status histórico |
|----|--------|--------|------------------|------------------|
| H-P1 | Quadro VDI telecom dedicado → 2 caixas 4x4" | Gran RE-001, Obra L RE-005, Obra M RE-047, TAG | material | Aplicado (vários) |
| H-P2 | Caixa metálica de shaft → prancha/back-board madeira antichama | Gran RE-002, Obra L RE-004 | material | Aplicado (ressalva stop-fire) |
| H-P3 | Consolidar proteção QDC: 1 IDR geral substituindo 2 IDRs + geral; ajustar In ao cabo real | Gran RE-004, Obra L RE-001, Obra M RE-001, TAG RE-01 | capacidade + quantidade | Aplicado (núcleo do catálogo) |
| H-P4 | Reduzir bitola superdimensionada circuito 20A: 4mm²→2,5mm² | Gran RE-006/011, Obra L RE-002, Obra M RE-012 | material/capacidade | Aplicado (margem IZ 21A apertada) |
| H-P5 | Eliminar DPS redundante a jusante (DPS na entrada/QGP, distância <10m) | Gran RE-007/012, Obra M RE-011 | quantidade/coordenação | Aplicado (condicional distância) |
| H-P6 | Unificar/agrupar circuitos subutilizados (tomadas, iluminação, climatização) | Gran RE-005/008/013/014, Obra M RE-001/002 | quantidade/material | Aplicado (vários) · **climatização: NÃO procede para split** — o manual exige circuito exclusivo e a garantia depende disso (H-AC30) |
| H-P7 | Efeito cascata: reduzir quadro/trafo/entrada como consequência de outras REs | Gran RE-009/010, Obra M RE-013/014 | capacidade | Aplicado/condicional |
| H-P8 | Disjuntor iluminação 16A→10A coordenando com cabo 1,5mm² | TAG RE-02, Obra M RE-050 | coordenação | Aplicado (gabarito Obra M) |
| H-P9 | QD de loja/casco só com mínimo p/ AVCB, resto por locatário | Obra L RE-006, TAG RE-03 | quantidade/escopo | Aplicado (condicional jurídico) |
| H-P10 | Substituir carga elétrica por gás quando infra gás já existe (fogão área comum) | Obra M RE-016 | capacidade | Aplicado |
| H-P11 | Confirmar dado "a confirmar" no memorial (potência elevadores) antes de comprar | Obra M RE-018 | capacidade (processo) | Aplicado |
| H-P12 | Trajeto/geometria: desvios 45° em vez de 2×90° em busway/eletroduto | Obra M RE-048 | trajeto-geometria | Aplicado (gabarito — baixo risco) |
| H-P13 | Prumada eletroduto+caixas → eletrocalha contínua | Obra L RE-003 | trajeto-geometria/material | Aplicado (direção depende do caso) |
| H-P14 | Trocar isolação PVC 70°C → EPR/HEPR 90°C p/ reduzir seção mantendo ampacidade | Obra M RE-051 | material/capacidade | Aplicado-a-estudar |

## PADRÕES PREDIAIS — SPDA / SISTEMAS ESPECIAIS

| ID | Padrão | Origem | Tipo | Status |
|----|--------|--------|------|--------|
| H-P15 | Cobre nu → aço galvanizado/cobreado em aterramento/SPDA | Gran RE-015, Obra M RE-049 | material | Aplicado (gabarito; cuidar corrosão galvânica + exigência concessionária no BEP) |

## PADRÕES PREDIAIS — HIDRÁULICA / HIDROSSANITÁRIA / INCÊNDIO

| ID | Padrão | Origem | Tipo | Status |
|----|--------|--------|------|--------|
| H-P16 | Trocar marca premium por equivalente normativa (registros, bombas) [NÃO bomba PCI] | Gran RE-016/017 | material/compra | Aplicado |
| H-P17 | Reduzir sub-ramal DN25→DN20 onde vazão permite, manter chuveiro | Gran RE-018 | material/capacidade | Aplicado (orientação de obra) |
| H-P18 | Tubo PCI aço galv. roscado → aço carbono grooved (mais barato/rápido) | Gran RE-019 | material/coordenação | Aplicado (condicional CBMSC) |
| H-P19 | Água quente CPVC→PPR com gate de temperatura/recirculação | TAG RE-06 | material | Aplicado (gate técnico) |
| H-P20 | Válvula AAV/Studor vs ventilação secundária até telhado | Obra M RE-039 | material/trajeto | Aplicado parcial |

## PADRÕES DE ELETROMOBILIDADE (só projetos com escopo EV)

| ID | Padrão | Origem | Tipo |
|----|--------|--------|------|
| H-EV1 | SDAI simplificado (detector+relé) proporcional à escala vs SDAI predial completo | Obra H, Cond-SP | dimensionamento-EV |
| H-EV2 | Faseamento de adequações IT-41 em camadas proporcionais | Obra H | dimensionamento-EV |
| H-EV3 | Instalação direta no medidor do morador (folga DJ existente) | Obra H, Cond-SP | capacidade |
| H-EV4 | DLM/gestão dinâmica → FS agressivo multiplica pontos sem ampliar entrada | Obra H, Cond-SP | capacidade |
| H-EV5 | Usar disjuntores de reserva existentes antes de ampliar barramento | Obra H | capacidade |
| H-EV6 | Ampliar trafo quando infra interna já preparada (solução sem obra interna) | Cond-SP | capacidade |
| H-EV7 | Priorizar vagas ventiladas (térreo) que dispensam exaustão mecânica IT-41 | Cond-SP | trajeto-geometria |
| H-EV8 | Medir demanda real (energia≠demanda, FC/FD reais) antes de liberar SAVE | Obra H, Cond-SP | método |
| H-EV9 | QD-SAVE dedicado + DLM para escala | Cond-SP | capacidade |

## PADRÕES NOVOS — Residencial Construtora V Obra A / Construtora C (validados pelo operador em 2026-10-06)

| ID | Padrão | Tipo | Status no Obra A |
|----|--------|------|----------------|
| H-P21 | Medição centralizada longe da torre (abrigo do QGP) → centro de medição na base da torre; prolonga só o alimentador | trajeto | Procede (condicional CELESC/espaço) |
| H-P22 | Unidades 3F+N → 2F+N quando a carga instalada cabe na categoria bifásica da concessionária (mostrar corrente por fase) | capacidade | Ajustar (depende do quadro de cargas) |
| H-P23 | Telecom: alimentação da unidade 1.1/2" → 1" e ramais internos 1" → 3/4" (ocupação ≤ 40%) | material | Procede |
| H-P24 | Reservatório inferior e bombas junto à entrada da concessionária (evita ida e volta de alimentação e recalque) | trajeto | Procede (condicional arquitetura) |
| H-P25 | Bomba de recalque especificada por desempenho (Q × AMT) e compatibilizada entre hidráulica e elétrica | capacidade/compra | Procede |
| H-P26 | Recalque: tronco mantido, derivações das torres em diâmetro menor desde o tê da implantação | material | Procede |
| H-P27 | PEX: bainha só em trecho embutido; trecho de corredor/forro em PVC sem bainha | material | Procede |
| H-P28 | Limpeza de reservatório superior com registro individual por caixa (corrige saída sem fechamento) | correção | Procede |
| H-P29 | Coluna de ventilação 100 → 75 pela Tabela 2 da NBR 8160 | material | Procede |
| H-P30 | Coluna de ventilação ligada ao tubo de queda acima do último aparelho; agrupar terminais (menos travessias de cobertura) | trajeto | Procede |
| H-P31 | Elevatória de esgoto privada em padrão predial (poço menor, retenção portinhola, tampão por classe de tráfego) | material/capacidade | Procede |
| H-P32 | Ralo linear no box → caixa sifonada com grelha no box | produto | Procede (condicional memorial de vendas) |
| H-P33 | Tronco de drenagem redimensionado pela curva de chuvas local (memorial com IDF de outra cidade) | capacidade | Procede (condicional Prefeitura) |
| H-P34 | Ramais internos de drenagem 400 → 300 onde a vazão permite (mínimo de 400 é de galeria pública) | material | Procede |
| H-P35 | Extintores CO2 → PQS ABC (atende classe A e a exigência da central de GLP) | material/conformidade | Procede |
| H-P36 | Central de alarme endereçável → convencional quando a IN admite (residencial < 40 m) | material | Procede · **NÃO procede em SC com escada pressurizada** (IN 9/2024 art. 103 exige central analógica) |
| H-P37 | Sinalização de saída luminosa → fotoluminescente, eliminando circuitos de espera | material | Procede |
| H-P38 | Rede de GLP enterrada em aço → PE SDR11 fora da projeção das torres | material | Procede |
| H-P39 | Prumada de gás coerente com o detalhe (planta × detalhe divergentes) | correção | Procede |
| H-P40 | Plano de Emergência dispensado para A-2 (IN 1 CBMSC) | documental | Procede |
| H-P41 | Kit do hidrante simplificado (adaptador único rosca × storz) | compra técnica | Procede |
| H-P42 | Aterramento pela armadura da fundação × anel em aço cobreado sem hastes (cenários alternativos) | material | Procede |
| H-P43 | Pontos de recarga VE 22 kW → 7,4 kW (redução de demanda no QGP e de cabo) | capacidade | Ajustar (sem DLM) |

Descartados no Obra A (não repetir sem fato novo): unificar C2 (tomadas) + C4 (banheiro); eliminar QD-barrilete;
reduzir capacidade de interrupção sem o Icc da concessionária; interligação única de aterramento entre torres;
alimentadores em alumínio; dispensar CV dos banheiros; TQS/TQG em DN75; eliminar elevatória.

**Sinal de padrão recorrente Construtora C (Obra A + Obra S):** prumada única de cozinha e serviço (H-P60 do arsenal) e PV raso →
caixa de inspeção já aparecem em duas obras — candidatos a recomendação de padronização ao projetista.


---

## PADRÕES NOVOS — Residencial Construtora V Obra V / Construtora C (validados pelo operador em 2026-10-27)

| ID | Padrão | Tipo | Status no Obra V |
|----|--------|------|-------------------|
| H-P44 | **Alimentadores dos quadros de medição pela DEMANDA do quadro (N-321.0003 5.6.1.4, 5.8.7 c/g, Tab. 01/02/11), não pela carga instalada.** Provas: corrente da prancha = carga instalada ÷ (√3·380); demanda total do próprio projeto menor que a de um quadro; memorial com disjuntor por bloco menor que o da prancha; disjuntor > Iz do cabo agrupado (NBR 5410 5.3.4.1). Verificar o agrupamento do banco (Tab. 45) antes de escolher a seção | capacidade | Procede · R$ 1,63 mi (maior item da squad até hoje) |
| H-P45 | Concentrar a medição da torre em menos quadros (diversidade maior: F(34)×2 < F(30)+F(20)+F(18)), cada quadro com alimentador próprio. **Limite físico: QMC CELESC vai até 33 medidores (E-321.0037); 36 existe no mercado, sem homologação CELESC confirmada; 72 não existe** | capacidade/topologia | Procede condicional (aceite CELESC do QMC 36) |
| H-P46 | Quadros de medição junto ao núcleo/prumada quando o alimentador já foi reduzido: encurta os ramais das unidades (muitos condutores) e alonga só o alimentador. Conferir pilares/paredes do passeio, 5.8.9.2 (f, d, o, n, m, k) e se cada quadro mantém alimentador próprio (sem interligação de barramentos) | trajeto | Procede condicional (arquitetura/CELESC) |
| H-P47 | Cabos 0,6/1 kV direto na eletrocalha (NBR 5410 Tab. 33), sem eletroduto por unidade dentro da eletrocalha (contenção dupla). Descontar a tampa da eletrocalha se o projeto não a prevê | material | Procede condicional (CELESC 5.8.6.1 f) |
| H-P48 | Malha de aterramento da subestação na seção mínima da concessionária (50 mm² em vez de 95 mm²) | material | Procede condicional |
| H-P49 | Iluminação em 1,5 mm² / 10 A quando a nota genérica manda 2,5 mm² em tudo | material | Procede condicional (quadro de cargas) |
| H-P50 | Exaustão de churrasqueira com ventilador comandado por sensor de pressão diferencial: suprimir interruptores e prumada de comando | material | Procede |
| H-P51 | Churrasqueiras: prumada em duto pré-moldado de concreto refratário / alvenaria com plaqueta no lugar do inox, quando a nota do próprio projeto admite; coifa pré-moldada idem; fundir colunas no topo (menos ventiladores) e prumada única por par (com damper por ramal e duto em pressão negativa — explicar a simultaneidade) | material | Procede condicional (Construtora C/arquitetura) · R$ 268 mil + R$ 135 mil |
| H-P52 | Tronco enterrado de água fria em PPR PN 20 (classe de água quente) → PEAD PN 10 ou PPR PN 12 | material | Procede |
| H-P53 | Ramal hidrômetro → apartamento no corredor em PVC soldável no lugar de PEX (recorrente: Obra A + Obra V) | material | Procede condicional |
| H-P54 | Reservatório inferior recalculado com a população REAL das plantas (dormitórios × 2) e consumo de 150 L/pessoa·dia, com a reserva de incêndio dentro (memorial com contagem de outra versão do projeto) | capacidade | Ajustar → procede (civil em quantidades) |
| H-P55 | Retenção no kit de cada hidrômetro individual só se a concessionária exigir | material | Procede condicional |
| H-P56 | Cozinha + lavanderia em prumada única DN100 (recorrente Construtora C: Obra A, Obra S, Obra V) | material | Procede |
| H-P57 | Duas redes pluviais paralelas com o mesmo destino → rede única; efluente da ETE ligado à caixa de drenagem mais próxima COM GERATRIZ COMPATÍVEL (medir cota de saída × geratriz; rota "direta" pode chegar acima do terreno) | trajeto | Procede condicional |
| H-P58 | ETE suprimida se houver coletor público na via (consulta à concessionária) | capacidade | **Descartada no Obra V (28/10): não há rede coletora na via.** Só propor com a viabilidade da concessionária em mãos; ETE com projeto aprovado na Prefeitura já indica que não há rede |
| H-P59 | Bomba de incêndio especificada pelo ponto de trabalho (Q × AMT → potência hidráulica), não por potência de catálogo; reserva elétrica igual à principal no gerador em vez de combustão | capacidade | Procede |
| H-P60 | Um hidrante de recalque no muro frontal (como o memorial descreve) em vez de um por torre — atenção: muda o acesso de viaturas | trajeto | Procede condicional |
| H-P61 | Prumada de gás única de 25 mm quando a vazão permite; ventilação permanente das cozinhas na área mínima do próprio detalhe | material | Procede |
| H-P62 | Telecom: 2 pontos de lógica por unidade; rack central reduzido com switch por torre em fibra; caixas subterrâneas R2 → R1 onde não há derivação; vala única energia + telecom quando os desenhos já se sobrepõem | material | Procede condicional |
| H-P63 | Água fria fora do recinto da subestação (NBR 14039 seção 9) — tubo dentro da cabine é conformidade, não só custo | correção | Procede |

Descartados no Obra V (não repetir sem fato novo): Sigás/PE na rede de gás de 1.1/2" (operador prefere o Sigás 1.1/2" —
RE-GAS-01); alertas que caíram por leitura errada: redução de diâmetro no coletor (fluxo lido ao contrário, CF/P de caixa
com referência própria) e exigência de aquecimento solar em multifamiliar MCMV (Portaria MCID 725/2023: só recomendável).

**Sinal de padrão recorrente Construtora C (Obra A + Obra S + Obra V):** alimentadores de medição superdimensionados pela carga
instalada (H-P44), prumada única cozinha/serviço (H-P56), PEX → PVC no corredor (H-P53) e documentos do projetista
copiados de outras obras (carimbos/memoriais) — levar à Construtora C como padronização de premissas do projetista.

## PADRÕES NOVOS — Residencial Obra D / Construtora C (validados pelo operador em 2026-11-10, 2 rodadas)

Base diferente das obras anteriores: reengenharia feita DEPOIS do levantamento R01 — quantidade e preço reais da planilha.
Resultado: 34 consolidadas (R$ 442 mil = 8,2 % da R01) + 16 sugestões adicionais fora do total (R$ 240 mil) · relatório TNK-202611-087.

| ID | Padrão | Tipo | Status no Obra D |
|----|--------|------|-------------------------|
| H-P64 | **Rota dos alimentadores pela geometria em 3D:** sobrepor subsolo/térreo/intermediário — a rota desenhada pode descer ao subsolo, contornar e voltar para terminar a poucos metros, um pavimento acima, de onde saiu. Subir direto (furo na laje + shaft leve) tira ~1/3 do cabo e derruba a queda de tensão. Pedir estrutural e arquitetura | trajeto | **Procede (maior RE: R$ 184 mil)** |
| H-P65 | Medição por pavimento com barramento blindado em Florianópolis a partir de 10 pavimentos (Comunicado CELESC nº 49, 30/03/2026); tronco em cabo até o barramento só em eletroduto (E-321.0003 5.8.13) | trajeto | **Sugestão** (operador: 15–20 % sobre os alimentadores; mudar projeto aprovado = decisão da Construtora C) |
| H-P66 | Feixe de eletrodutos PEAD dentro da eletrocalha (contenção dupla) → cabo 0,6/1 kV direto na calha | material | Procede (= H-P47) |
| H-P67 | Barramento de 400 A em quadro de geral 32–125 A → barramento pela corrente do geral | material | Procede |
| H-P68 | Um IDR tetrapolar no lugar de três bipolares por fase, nos MESMOS circuitos (não IDR geral em tudo: fuga dos inverters) | material | Procede (opção 2 do operador) |
| H-P69 | Evaporadoras VRF do apartamento num circuito único (Midea e Toshiba EXIGEM fonte/disjuntor/DR comuns às internas da mesma condensadora) | material | Procede |
| H-P70 | Tomadas baixas alimentadas pelo piso em vez de descer do forro (o próprio projeto já fazia num pavimento) | trajeto | Procede |
| H-P71 | Iluminação das vias da garagem: fita contínua em perfil → luminária linear pontual por vão (provar por iluminância na via, nunca por lúmen nominal) | material | Procede |
| H-P72 | Cavalete do hidrômetro: CPVC só até o registro; dali em PVC marrom soldável; registro e hidrômetro na bitola do hidrômetro (1" aptos, 3/4" lojas), luvas LR azuis | material | Procede (composição do operador, R46.6) |
| H-P73 | Kit do chuveiro/ducha todo em PEX, sem transição PPR (economia no chuveiro, acréscimo na ducha; empate no material, ganho em mão de obra) | material | Procede (padronização) |
| H-P74 | Zona de pressão baixa (depois da redutora) e sucção em PVC no lugar de CPVC; irrigação em PVC | material | Procede |
| H-P75 | VRP pilotada → ação direta (redundância mantida); ventosa tríplice → duplo efeito predial | material | Procede |
| H-P76 | Ventiladores de churrasqueira por par de prumadas gêmeas (8 → 4), com a elétrica somada | material | Procede |
| H-P77 | Desumidificação de piscina coberta pela evaporação real (ASHRAE, ar a 26 °C/60 % com lona), somando circuito e dreno | capacidade | Procede |
| H-P78 | Condensadora das áreas comuns pela simultaneidade real do lazer | capacidade | Procede |
| H-P79 | Alarme endereçável → convencional por zona (o cabo de 2 vias é alternativa dentro dele, não item próprio) | material | Procede |
| H-P80 | Rede primária de GLP pela vazão simultânea da NBR 15526 (exigir confiança A: dois caminhos) | material | Procede |
| H-P81 | SHP em NBR 5580 classe leve quando o projeto não fixa a classe e a pressão cabe | material | Procede condicional |
| H-P82 | Calha de telecom com septo SÓ onde a ocupação cabe (prumadas); compensado naval no shaft fechado no lugar de caixas 30×30 | material | Procede |
| H-P83 | Válvulas de bloqueio + alçapão por evaporadora VRF → esperas seladas (memorial já admite) | material | **Sugestão** (política de entrega da Construtora C) |
| H-P84 | Lojas entregues em casco (elétrica + climatização juntas) | escopo | **Sugestão** |
| H-P85 | Condensadora na sacada só para VRF ≤ 8 HP de descarga horizontal | trajeto | Descartada (operador) |
| H-P86 | Prumada de churrasqueira em duto natural no shaft (pré-moldado de varejo NÃO vale: R$ 281/m × 276/m do galvanizado) | material | **Sugestão, risco alto** |
| H-P87 | Grelha no box ligada à caixa sifonada: conferir no detalhe se a CSF fica DENTRO do box (senão entram ralo seco e tubo) | material | **Sugestão** |
| H-P88 | Coberta: ralos pela NBR 10844 (29 → 16) | material | **Sugestão** |

Descartados no Obra D (não repetir sem fato novo): C1 do VRF sem neutro (VRF ≥ 8 HP é trifásico com comando 220 V);
DPS do QMC "duplicado"; 4 → 2,5 mm² em tomadas de uso específico; irrigação pelas colunas de consumo; aço cobreado e fita de
alumínio no SPDA (maresia, Tab. 6 da NBR 5419-3); curvar o PEX de gás; CO₂ → PQS no gerador; porta do abrigo sem visor; detecção
das lojas; portaria por aplicativo (mensalidade consome a economia; interfone é entregue); "equivalente nacional" quando o
especificado já é nacional (conferir a marca antes); comando por pressão constante na exaustão (não compensa); desvio de shaft já
revisado; ducha sem base monocomando em alto padrão.

---

## PADRÕES DE HVAC — climatização, ventilação, exaustão e pressurização (pesquisa de 20/10/2026, ainda sem obra validada)

> Arsenal montado por pesquisa em manuais de fabricante, ITs/INs e cadernos SINAPI, não por obra executada: o veredito abaixo
> é o **padrão**, e cada item só vira RE com a âncora da prancha (R10.1) e a quantidade contada (R10.4). Nenhum tem R$ de
> referência: o valor sai do levantamento × `data/precos-hvac-referencia.yaml`. Resumo com "procede / não procede / âncora"
> em `data/hvac-referencia.md` §6; cards completos (situação, proposta, embasamento, sanidade, quando NÃO procede,
> cross-impact) em `data/hvac-pesquisa/E-reengenharia-analise-critica.md` §2. **SP e SC divergem** na
> pressurização e na garagem: conferir a praça antes de aplicar.

| ID | Padrão | Variável | Veredito padrão |
|----|--------|----------|-----------------|
| H-AC1 | Split individual × VRF/mini-VRF (áreas comuns, alto padrão) | escopo | Condicional — ganho de VRF é opex, capex sobe |
| H-AC2 | N splits × multi-split (uma condensadora para 2–5 evaporadoras) | quantidade | Condicional (memorial; limite por ramal) |
| H-AC3 | Dutado × hi-wall/cassete | escopo | Condicional (memorial de vendas) |
| H-AC4 | Chiller condensação a ar × a água | escopo | Estudo |
| H-AC5 | Termoacumulação | tarifa | Opex — fora do montante |
| H-AC6 | Free-cooling / economizador | opex | Fora do montante |
| H-AC7 | R-32 × R-410A | regulatório | Neutro (proteção pós-2029, Kigali) |
| H-AC8 | Capacidade pela carga térmica calculada × regra de bolso | capacidade | Condicional (só onde a construtora compra o equipamento) |
| H-AC9 | Taxa de combinação VRF dentro de 50–130 % | capacidade | Condicional (uso não simultâneo) |
| H-AC10 | Ambientes integrados: 1 evaporadora maior × 2 menores | quantidade | Condicional (alcance do jato) |
| H-AC11 | Posição das condensadoras para encurtar linhas | trajeto | **Procede** (contar as linhas) |
| H-AC12 | Cobre recozido em bobina até 5/8" × barra rígida | material | **Procede** |
| H-AC13 | Parede do cobre pelo manual (1/16" do memorial → 0,8 mm onde o fabricante aceita) | material | **Procede** (checar PS da placa) |
| H-AC14 | Polietileno ≥ 120 °C × elastomérico em trecho interno | material | Procede em trecho interno |
| H-AC15 | Espessura do isolamento pelo trecho (9 mm só ventilado e seco; forro/shaft/varanda 13–19 mm; ≥ 20 mm acima de 30 °C com UR ≥ 80 %, Daikin) | material | Procede nos dois sentidos |
| H-AC16 | Tubulação de alumínio | material | **Não procede** (garantia) |
| H-AC17 | Par pré-isolado em bobina × montagem no local | material | Condicional |
| H-AC18 | Prumada coletiva de dreno × drenos individuais | trajeto | Condicional (shaft com acesso) |
| H-AC19 | Destino do dreno: pluvial × esgoto, nunca os dois interligados | coordenação | Correção (NBR 8160 4.1.3.1) |
| H-AC20 | Eliminar bomba de dreno pela posição do ponto | trajeto | Procede (não em cassete) |
| H-AC21 | Duto de painel PIR × chapa + lã | material | Condicional (aceitação do bombeiro) |
| H-AC22 | Difusores de catálogo e quantidade pelo alcance | material | Condicional |
| H-AC23 | Recuperação de energia (ERV): incluir ou retirar | escopo | Caso a caso |
| H-AC24 | Garagem: ventilação natural (SP 0,006 m²/m³; SC lados opostos) × mecânica | geometria | Condicional |
| H-AC25 | Garagem mecânica pelo critério certo (SP 5 ren./h contínuas; SC 300 m³/h por vaga + CO 40 ppm) | capacidade/opex | Procede pelo critério da praça |
| H-AC26 | Exaustão de banheiro coletiva × individual (IT-09 SP: prumada incombustível) | escopo | Condicional |
| H-AC27 | Escada pressurizada × ventilada quando o bombeiro admite | segurança | Condicional (PPCI) |
| H-AC28 | Inversor × damper de alívio na pressurização | controle | **SP procede · SC não procede** |
| H-AC29 | GMG e ventilador reserva na pressurização residencial ≤ 80 m | segurança | SP condicional · SC não procede |
| H-AC30 | Agrupar circuitos de split (H-P6) | quantidade | **Não procede** como regra |
| H-AC31 | Demanda de AC na entrada e cascata no trafo (H-P7) | capacidade | Condicional (alto risco; a CELESC não tem parcela de AC para apartamento — a demanda vem só da área, e somar o AC por cima é critério conservador permitido) |
| H-AC32 | Um ponto de força pelo lado certo do modelo | coordenação | Condicional (modelo definido) |
| H-AC33 | Nível da infra seca escrito no memorial (espera × frigorígena × com equipamento) | escopo | Decisão de memorial |
| H-AC34 | Compra em escala e padronização de modelos | compra | Trilha de compra — fora do montante |
| H-AC35 | Base da condensadora em laje técnica × suporte em fachada | geometria | Condicional |

**Armadilhas já conhecidas no HVAC (não repetir):** citar NBR 16655 como norma de segurança de refrigerante (é NBR 16069 /
ISO 5149); citar NBR 16401-3:2024 (cancelada em 06/2025, usar 2008); levantar só a horizontal da planta; contar a linha
desenhada como um tubo; aceitar cobre 1/32" em 5/8" e 3/4"; copiar o padrão de pressurização de SP numa obra de SC;
tratar como erro o AC somado por cima da demanda por área da CELESC (é conservador e permitido) ou descer ao mínimo num
prédio todo climatizado; tratar opex como capex.

---

## ARMADILHAS (padrões que CAÍRAM na validação — não repetir)

Do Obra M (47→17, 82% especulativo expurgado):
1. **Estado-atual por adjetivo, não citação de prancha** ("sobredimensionado", "excessivo") → quando leram a prancha, o projeto já estava certo.
2. **Número de unidades presumido** — 5 REs que caíram citavam "68 unidades"; o prédio tinha 221. Número inventado = impressão digital da especulação.
3. **20 de 47 estavam INCORPORADAS** — projetista já fazia (1 ralo/box, caixa acoplada, PPR vs CPVC, hidrômetro setorizado).
4. **Extrapolar 1 caso para "sistemático"** — RE-021 alegava ~800m sobredimensionado (R$15-25k); campo achou 2 circuitos (R$100-400).
5. **Atacar capacidade/nível de proteção/segurança** (busway, SPDA, GMG) — risco alto, exige recálculo + reaprovação. As substitutas atacaram material/geometria.
6. **RE sem cálculo dentro e sem prancha citada = não-verificável.**

**Gabarito (uma frase):** campo primeiro, valor depois. Cite a prancha (PE-NNN) no Estado Atual, ponha o cálculo dentro da RE, prefira material/geometria a capacidade.

---

## Histórico de mineração
| Data | Projetos minerados | REs catalogadas |
|------|--------------------|-----------------|
| 2026-06-27 | obra-g2 (19), obra-l (6+OBS), obra-m (52→17), obra-t (7), obra-h (laudo EV), condominio-sp-save (laudo EV) | ~45 REs → 20 padrões prediais + 9 padrões EV |
| 2026-10-06 | obra-a (42 candidatas → 37 REs no relatório; arsenal de 65 itens históricos cruzado) | +23 padrões prediais (H-P21 a H-P43) |
| 2026-10-20 | pesquisa HVAC (manuais, ITs/INs SP e SC, SINAPI) — sem obra | +35 padrões H-AC1 a H-AC35; H-P6 (split) e H-P36 (SC pressurizada) restringidos |
| 2026-11-10 | obra-d (82 candidatas em 2 rodadas → 34 consolidadas + 16 sugestões; reengenharia sobre o levantamento R01) | +25 padrões (H-P64 a H-P88) |
| 2026-10-27 | obra-v (51 candidatas → 50 REs no relatório + 8 RA + 10 NP; validação do operador + verificações + sobreposições + preços pesquisados) | +20 padrões prediais (H-P44 a H-P63) |
