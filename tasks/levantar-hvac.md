# Levantar HVAC — Linhas Frigorígenas, Dreno, Interligação, VRF, Dutos e Exaustão

**Task ID:** `levantar-hvac`
**Version:** 0.1 — 2026-10-20 (método por pesquisa; **ainda não rodado em obra**)
**Comando:** `*levantar-hvac`
**Dono técnico:** `@hvac-specialist` · **Coordena:** `@council-chief`
**Origem:** operador (20/10/2026): "se tornar o maior especialista em HVAC do mundo". Climatização ficou fora do Obra V
(6 DWG) por falta da disciplina.

**Fluxo e papéis:** os mesmos da elétrica e da hidráulica, `workflows/wf-levantamento.yaml` (operador decide · coordenador
abre, divide, confere e consolida · agentes leem · ferramenta calcula). Briefs: `templates/brief-agente-levantamento.md`.
**Números e regras:** `data/hvac-levantamento.yaml` (tabelas de fabricante, parede, isolamento, dreno, kits, VRF, dutos,
listas-modelo). **Critérios e normas:** `data/hvac-referencia.md`. **Preços:** `data/precos-hvac-referencia.yaml`.

## Princípios (além dos da elétrica e da hidráulica)
1. **A linha desenhada é DOIS tubos.** Líquido e sucção com Ø diferentes, cada um com seu isolamento, mais cabo de
   interligação e dreno. VRF com recuperação de calor tem três tubos até as caixas.
2. **Ø e limites saem do manual do modelo, nunca de "tabela de mercado".** O mesmo 24k sai com 1/4+1/2, 1/4+5/8 ou
   3/8+5/8. Sem modelo definido, a premissa é **convenção da obra** decidida pelo operador na abertura (par predominante ×
   pior caso) e gravada no `building.yaml` (R27.14). Cada célula leva no comentário "Ø sujeito ao fabricante".
3. **Verticais pelos cortes, com alturas de fabricante.** Os manuais cotam a **base** da evaporadora hi-wall (Midea ≥ 2,3 m;
   Elgin 2,30–2,70 m; Gree ≥ 2,50 m) — em pé-direito de 2,50–2,60 m o mínimo da Gree não cabe, então a altura é convenção
   da obra decidida pelo operador; saída dos tubos ≈ base; forro, laje e condensadora pelas cotas do projeto (R27.7).
   Linha sem vertical = erro.
4. **O gás é item próprio.** Carga adicional = max(0, L − pré-carga) × g/m do modelo; VRF soma parcelas fixas por externa,
   evaporadora e caixa. O SINAPI só paga a mão de obra por metro. Carrier 38CCVA vem com 500 g: orçar a carga inteira.
5. **Parede do cobre pelo fabricante.** 5/8" e 3/4" com 1,0 mm (o 1/32" de mercado fica abaixo do mínimo de Daikin, LG
   split, LG Multi V 5 — 0,99 mm pelo manual em português —, Samsung e Midea V6R); ≥ 3/4" em VRF Daikin VRV 5 e Samsung,
   barra meio-dura com curvas e luvas de solda. Isolamento da linha de gás de VRF: ≥ 120 °C (o elastomérico comum vai a 105 °C).
6. **Praça antes de critério.** Pressurização e garagem mudam entre SP (IT-13 e IT-15/2026) e SC (IN 9 e IN 10/2024). O
   levantamento desses sistemas conta os itens que a IT/IN da praça exige, não os de outro estado.
7. **Teste e vácuo têm tempo.** NBR 16655-2: retenção de 24 h e mínimo de 3 h de bomba — não cabem nas horas SINAPI;
   prever retorno da equipe (mobilização) por frente de teste.
8. **Mais de 50 % inferido não entra em total** (R27.31): traçado só "ponto a ponto", verticais sem corte e Ø sem modelo
   vão para `nao_medido_inferido` com valor e razão.

## Ferramentas
| Passo | Ferramenta | O que dá |
|---|---|---|
| Inventário e leitura | `ler-dwg inventario/textos/blocos --layout` (DWG) · `pdftotext -layout` + pdfplumber (PDF) | TAGs, capacidades, legenda, notas, tabela de equipamentos, citação literal |
| Horizontal das linhas | `ler-dwg comprimentos ARQ --layout L --grep <camada da frigorígena>` (DWG) · `scripts/levantamento-vetor.py` (C1, PDF) | comprimento por camada **do que a prancha mostra**; conferir no recorte se a linha está desenhada simples, dupla ou em faixa antes de levar ao total (R23.7, R27.40) |
| Contagem de blocos | `ler-dwg blocos --layout` · `scripts/levantamento-simbolos.py` | evaporadoras, condensadoras, grelhas, difusores, dampers, exaustores |
| Recorte de prova | `ler-dwg recorte` · pdf-vision em agente isolado (R8.1) | imagem para cada dúvida |
| Cálculo | script da obra (Python com asserts) sobre `data/hvac-levantamento.yaml` | metros por Ø, isolamento em barras, dreno × 1,0549, cabo L + 1,5 m, kits, carga de gás |

**Gap aberto:** não há motor de HVAC na squad (nada equivalente a `hidraulica-tubos.py`). Na primeira obra, o cálculo
roda num script da obra; o que se repetir vira ferramenta da squad depois (KISS: estrutura só com uso real).

## Fluxo
1. **F0 — Abertura com o operador** (as três perguntas do wf-levantamento + as de HVAC):
   - escopo por sistema: só infra seca (nível 1 espera · nível 2 frigorígena embutida) × completo com equipamento;
   - fabricante/modelo definido? Se não, convenção da obra (par predominante × pior caso);
   - praça (SP ou SC) e ITs/INs do PPCI;
   - fronteiras: dreno (HVAC × hidrossanitário), ponto de força (HVAC especifica, elétrica levanta), dampers e
     pressurização (HVAC × PPCI), exaustão de garagem (HVAC × PPCI).
2. **F0.5 — Modelo do edifício:** `building.yaml` com modelo vertical por disciplina (R33.6), alturas de evaporadora e
   condensadora, cota de forro, multiplicadores e a convenção de Ø.
3. **F1 — Pré-leitura** (data/hvac-levantamento.yaml §7): sistema por ambiente, escopo, modelo e refrigerante, escala,
   cotas, notas (parede, isolamento, testes), destino do dreno, lado do ponto de força.
4. **F2 — Medição por linha:** `L = H + V + S`; metros por Ø (líquido e sucção separados); conferir cada linha contra o
   comprimento máximo, mínimo e desnível do modelo — o que estourar é achado de análise crítica, não só quantitativo.
5. **F3 — Contagem por linha e kits** (§7 e §8 do YAML): isolamento em barras de 2 m, fita só no aparente, cabo, eletroduto
   seco, dreno com conexões e sifões, suportes, passagens, caixa de espera, testes N2, vácuo, carga (serviço e gás), kits
   de evaporadora e condensadora.
6. **F4 — VRF** (se houver): nós e trechos, capacidade a jusante, Ø por trecho pela tabela do fabricante (divergência com o
   projeto = achado), limites e size-up, derivadores/headers/caixas HR, carga adicional com parcelas fixas, carga ÷ volume
   do menor ambiente.
7. **F5 — Dutos, exaustão, garagem e pressurização:** dutos em m² por bitola (curvas e peças à parte), kg de chapa,
   isolamento, acessórios; exaustão de banheiro por banheiro; itens de pressurização e garagem pela praça.
8. **F6 — Conferência:** o conferente refaz às cegas a medição das linhas no pavimento-tipo de maior multiplicador e a
   tabela de Ø contra o manual (R27.32, R33.5); toda diferença se resolve no desenho.
9. **F7 — Consolidação e entrega:** na base do operador (consolidada sem descrição repetida, R31.21/R33.7), comentário de
   origem por célula, descrições pelas listas-modelo (§11 do YAML), sem fonte nem ferramenta ao cliente (R6.11); fontes e
   confiança na memória interna.

## Estado (20/10/2026)
- Base de conhecimento pronta (tabelas de 7 fabricantes de split, 5 de VRF, cadernos SINAPI, normas e ITs/INs de SP e SC,
  preços out/2026). **Nenhuma obra levantada ainda:** sobra S, fita, suportes de leito e convenção de pior caso são
  critérios da squad a calibrar na primeira obra (teste cego, R27.36).
- Lacunas de fabricante: LG Dual Inverter residencial BR (manual não publicado), dutado da maioria das marcas, VRF com
  manual brasileiro (tensão/MCA BR), Gree VRF (Ø e derivadores), Hitachi e Fujitsu VRF.
