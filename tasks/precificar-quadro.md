# Precificar Quadros Elétricos pelo Diagrama Unifilar (método de fabricante)

**Task ID:** `precificar-quadro`
**Version:** 1.0 — 2026-10-12
**Comando:** `*precificar-quadro`
**Origem:** operador (Obra T): "você precisa aprender a precificar quadro… com o diagrama você consegue: vê o que
tem dentro, levanta preço e considera como se fosse um fabricante de quadro, com o BDI de montagem."

## Task Anatomy

| Field | Value |
|-------|-------|
| **task_name** | Preço de quadro montado (fabricante) a partir dos componentes lidos no diagrama unifilar |
| **responsible_executor** | @council-chief (orquestra e decide a normalização) + agentes isolados de leitura por faixa de prancha (R8.1) |
| **execution_type** | `Agent` + motor determinístico (`scripts/quadro-precificar.py`) |
| **input** | diagramas unifilares e de comando (PDF/DWG) · lista de quadros da planilha (nomes e quantidades) · preço de algum quadro já conhecido (calibração, opcional) |
| **output** | preço unitário de cada quadro na planilha (comentário com a composição) · memória de cálculo interna (xlsx) · BOM e decisões arquivados em `findings/quadros/` |
| **implementação de referência** | `data/projects/obra-t/` — `findings/quadros/` (bom_*.json, normaliza.py, bom_norm.json, precos_quadros.json) e `reports/quadros/` (build_ops_r01.py, memoria.py) |

## Ferramentas

| Peça | Papel |
|---|---|
| `templates/brief-bom-quadros.md` | brief comum dos agentes de leitura: o que contar, tipos de componente, formato do JSON |
| `data/precos-quadros-referencia.yaml` | base PERMANENTE de preços de componentes (disjuntores DIN/caixa moldada, IDR, DPS, comando, NH, caixas, barramentos, miudezas), horas de montagem, ensaio e BDI do fabricante. Atualizar semestralmente (procedimento no cabeçalho) |
| `scripts/quadro-precificar.py BASE.yaml SAIDA.json BOM.json [--calibrar QUADRO=PRECO]` | motor: escolhe a caixa, o barramento e as miudezas, soma horas, aplica fator de compra e BDI; devolve linha a linha com a chave da base usada |
| `findings/quadros/normaliza.py` (por projeto) | decisões de engenharia sobre o BOM lido, uma regra por decisão, com motivo gravado |

## Método (o que um fabricante faz)

```
material  = (componentes + caixa + barramento + miudezas) × fator de compra (0,90 sobre vitrine)
montagem  = horas × R$/h   (por polo DIN, por componente de comando, item de porta, borne, soft-starter, caixa moldada,
                            barramento fabricado, preparo da caixa e horas fixas do tipo de quadro)
ensaio    = ensaio de rotina e documentação NBR IEC 61439 (por tipo)
preço     = (material + montagem + ensaio) × (1 + BDI do fabricante)      BDI = (1+DI)(1+L)/(1−T) − 1 ≈ 0,35
BDI equivalente sobre material = preço ÷ material − 1   ← o "BDI de montagem" que o comprador enxerga
```
Faixas observadas (TAG): QD de apartamento 0,65–0,70; distribuição 0,7–0,9; comando de bomba 0,5–1,1; QTA ~0,5.

## Fluxo

### Fase 0 — Contexto
1. Lista de quadros da planilha (nome, quantidade, quais já têm preço do operador — NÃO sobrescrever).
2. Exclusões/considerações vigentes sobre quadros; especificação de gerador (QTA pode vir com ele).

### Fase 1 — Leitura (agentes isolados, `templates/brief-bom-quadros.md`)
3. Visão geral das pranchas a ~40 dpi; dividir em faixas (2–4 agentes); quadro que cruza a divisa fica com quem o começa.
4. Cada agente: identificação, geral, DR/IDR, DPS, cada circuito (polos pelos traços do símbolo), reservas, comando
   (contatores, relés, disjuntor-motor, soft-starter, seletoras, botoeiras, sinaleiros, bornes), barramento, notas,
   tabelas de motores; FATO × INFERÊNCIA; dúvidas.

### Fase 2 — Normalização (decisão do council-chief, `normaliza.py` do projeto)
5. Barras de neutro/terra vêm com a caixa (só a 2ª barra de neutro entra como régua).
6. Corrente ausente → pela tabela de motores da prancha ou pela potência (ex.: 7,5 cv 220 V → 25 A).
7. QTA desenhado como "2 contatores + automatismo + intertravamento" = UMA chave de transferência (não somar os
   contatores à parte); corrente = proteção a montante.
8. Itens "opcional"/"condicional" fora, anotados. Variantes alternativas ("até 5 cv" × "acima de 5 cv"): só a que o
   memorial de cálculo confirma.
9. Ausência de DPS no diagrama: NÃO acrescentar — alertar.

### Fase 3 — Motor
10. `quadro-precificar.py` com `--calibrar` em todo quadro que o operador já precificou e nas referências de mercado
    da base (`calibracao_motor`). Regras do motor: caixa especificada no projeto prevalece ("…36 módulos"); armário
    por ocupação da placa com mínimo pela corrente do geral e por soft-starter; reserva NBR 5410 6.5.4.7 quando o
    diagrama desenha menos; barramento DIN incluso, armário com barra chata de cobre 3F+N+PE pela corrente.
11. Calibração divergente: decompor (cobre, chaves, caixa, horas) e MOSTRAR ao operador; nunca forçar o motor a bater
    num número nem trocar o preço do operador (TAG: QDC-15 R$ 15 mil × motor R$ 36,5 mil — só cobre + NH > R$ 18 mil).

### Fase 4 — Planilha e memória
12. Gravar pelo Excel (`revisao-apply-ops.ps1`): preço unitário + comentário com a composição legível (caixa,
    geral, IDR, nº de disjuntores, comando, reservas, ensaio NBR IEC 61439, alertas). Exclusão "quadros" sai e entra
    consideração com o critério. Dashboard: card de quadros e premissa atualizados.
13. Memória de cálculo INTERNA (xlsx: resumo, composição, premissas, decisões e dúvidas, calibração) na pasta do
    projeto com o prefixo "(Interno)". Nunca vai ao cliente (custo, BDI e horas são do fabricante/Tecnnika).
14. Auditoria (`revisao-auditar-planilha.py`) e comparativo item a item: a diferença tem de ser exatamente
    Σ preço × quantidade dos quadros.

## Gates
- Preço do operador é intocável; divergência vira relatório, não correção.
- Nenhum componente "inventado": o que não está no diagrama não entra no preço (vira alerta).
- Comentário ao cliente sem custo interno, BDI ou horas (R6.11 vale também: sem menção a ferramentas).
