# Padrão-ouro · Projeto elétrico residencial (reforma de apartamento)

> **Origem.** Apto 2703, R00 → R07 (04 a 06/11/2026), aprovado pelo operador: "ficou bom, esse a priori é o padrão".
> **Amostra de referência (imutável):** `data/referencias/projeto-eletrico-2703-R07/` (conferir com `sha256sum -c SHA256SUMS`).
> **Como se chega a ele:** `tasks/projetar-eletrica.md`, com a entrada mínima, o pipeline e os portões abaixo.
> **Regras:** Categoria 43 de `data/lessons-learned.md` (R43.1–R43.55; as superadas estão marcadas).

## 1. Jogo de folhas

| Folha | Papel · escala | Conteúdo |
|---|---|---|
| EL-01A · Planta de pontos e comandos | A1 · 1:25 | Base; símbolos girados na face da parede; conjuntos com "xN"; circuito junto ao símbolo e letra no interruptor; texto do original (G1) por ponto, na cor da situação; pontos de luz com círculo dividido (W / circuito / letra); tabela de COMANDOS; eletroduto em traço leve, sem marcas; balões "DET. X"; lista "G1-n" do texto que não coube |
| EL-01B · Planta de eletrodutos e enfiação | A1 · 1:25 | Base; eletrodutos (teto contínuo, piso tracejado); MARCAS em todo trecho e interligação (F, N, T, retorno com a letra, viajantes, ##seção ≠ 2,5, N2 do DR tipo A); etiqueta T/L com DN ≠ Ø20; símbolos só com o circuito; balões "DET. X" |
| EL-02 · Diagrama unifilar | A3 | QLG, geral, DR por grupo (neutros N1/N2), disjuntores, seções, posições no trilho, notas |
| EL-03 · Quadro de cargas | A3 | Circuitos (VA, W, V, fase, Ib, disjuntor, seção, ΔV, DR), demanda (método da concessionária), totais, atenção de entrada, trilhos e etiquetas |
| EL-04 · Detalhes | A3 | Enfiação por tipo de comando (simples, paralelo, intermediário), caixas, "como ler as marcas", notas de execução |
| EL-05 · Anexo de trechos | A3 | Cada trecho T e interligação L: de → para, tipo, DN, circuitos, condutores por circuito, comprimento |
| EL-06 · Cotas de locação | A1 · 1:25 | Toda caixa e ponto cotado à face (parede: ao longo da parede; teto/piso: x e y), cotas encadeadas, ≥ 4 mm entre paralelas, sem cruzar parede |
| EL-07 · Detalhes ampliados | A1 · 1:20 | Áreas densas, com as MESMAS marcas da EL-01B e o texto do original mandado da EL-01A |
| EL-08 · Identificação dos trechos | A1 · 1:25 | Base + eletrodutos; "T25 · 1-7-15" (e DN ≠ Ø20) em cada trecho e interligação; condutores: ver EL-05 |

Memorial (PDF + MD), planilha de material (xlsx) e PDF único (folhas + memorial) completam a entrega.

## 2. Memorial e planilha

- **Memorial:** objeto e documentos-base; premissas (confirmadas × a confirmar, por quem); previsão de carga (NBR 5410
  9.5.2) com os totais; circuitos (tabela) e dimensionamento (método, Iz, agrupamento, ΔV, proteção, DR); demanda pelo
  método da concessionária, com a fórmula e o % do geral; infraestrutura e enfiação; material; verificações antes de
  energizar (NBR 5410, seção 7); uma seção por revisão com o que mudou; documentos; assinatura do RT. Sem markdown cru.
- **Planilha:** resumo (identidade e totais de compra), lista de material por grupo com origem (contado / estimado /
  sobra), condutores por função, quadro de cargas com fórmulas.
- **Números:** nenhum digitado. Carga instalada, demanda e % do geral no memorial são conferidos contra a F6 (P16).

## 3. Convenção de representação

- Ponto de parede na face, girado com a parede (normal para dentro do cômodo); caixas no mesmo ponto = um CONJUNTO
  (haste perpendicular com os símbolos encadeados, "xN" ao lado, nunca sobre o símbolo).
- Tomada: triângulo cheio por altura (baixa vazia, média meio cheia, alta cheia); 20 A com círculo; 220 V com símbolo
  próprio marcado "220V". Interruptor: ○ simples, ● paralelo, ⊗ intermediário.
- Texto do original (G1): situação, quantidade, tipo, caixa, altura, literal da planta do cliente, na cor da situação
  (manter vermelho, alterar magenta, novo azul-escuro). Junto ao símbolo, só o circuito (e a letra).
- Folha de pontos do cliente prevalece sobre a de comandos; divergência vira registro (R43.36). Ponto criado pelo
  projetista só com aceite (R43.37).
- Interligação de luminárias em árvore mínima de segmentos retos; grupo de uma luminária não tem interligação.
- Equipamento definido pelo pedido/proposta do fornecedor; o candidato descartado não aparece em lugar nenhum (P15).

## 4. Metas numéricas (portões em `scripts/eletrica_portoes.py`)

| Medida | Meta (bloqueia) | R07 do 2703 |
|---|---|---|
| Sobreposição de texto, todas as folhas | 0 | 0 |
| Marcas × enfiação (F5); trecho sem bloco de marcas | 0 | 0 · 108/108 |
| Auditoria da rede (árvore, circuitos, 220/127 V, comandos, DR, agrupamento) | 0 achado | 0 |
| Pontos F1 desenhados; letra sem interruptor | 100 %; 0 | 68/68; 0 |
| Geolocalização: ponto a ≤ 1 cm da face e rotação ≤ 2° | 100 % | 67/67 |
| Pontos × folha de pontos (falta, sobra, removido) sem decisão registrada | 0 | 0 |
| Conjunto: literal × desenho × material | 0 divergência | 0 (46 conjuntos) |
| Cotas: ponto sem cota; cruzando parede; paralelas < 4 mm; forçadas | 0 | 0 |
| EL-08 × EL-05 | iguais | 108 = 108 |
| Chamada do texto do original cruzando eletroduto (no DXF); G1 sem lugar | 0 | 0 |
| Logotipo dentro do carimbo; referências cruzadas quebradas | todas; 0 | 9/9; 0 |
| Memorial: markdown cru; números × F6; folhas na lista | 0; iguais; todas | ok |
| Equipamento × proposta; descartado no PDF único | modelo no memorial; 0 | ok; 0 |
| **Atenção (não bloqueia):** G1 nas 3 regras (2 mm, ≤ 3 linhas, chamada ≤ 10 mm) | ≥ 60 % | 65 % (30/46) |
| **Atenção:** chamada de marca > 12 mm fora de área com detalhe 1:20 | 0 | 2 (R:SA-02, R:B2.C1) |

## 5. Identidade

Vem só de `projeto-eletrica.json` (`empresa`, `responsavel`, `registro`, `art`, `logo`). Sem esses campos, carimbo,
capa, assinatura e planilha ficam neutros. O logotipo entra no PDF reduzido e é conferido dentro do carimbo (P11).

## 6. Como sair no nível da R07 de primeira

1. Copiar `templates/entrada-projeto-eletrico.yaml` para `eletrico/entrada-projeto.yaml` e responder as 13 perguntas
   (`python3 scripts/eletrica_entrada.py`): item bloqueante "a confirmar" = parar e devolver a lista.
2. F1 a F6 por script (um por fase, com `assert`), dados de desenho e `projeto-eletrica.json` com `pipeline`,
   `conferencias_projeto`, `equipamentos`, `nao_usar` e a identidade — modelo: o 2703.
3. `python3 scripts/eletrica_pipeline.py` na pasta `eletrico/`: roda do zero e fecha com os portões. Entregar só com
   **APROVADO**, junto do relatório `revisao-{REV}/portoes-{REV}.md`.
