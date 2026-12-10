# Template — Simbologia, notas gerais e carimbo neutro (projeto elétrico autoral)

Uso: `*projetar-eletrica`. A ferramenta `scripts/eletrica_folhas.py` desenha a simbologia e o carimbo; as notas gerais e
os textos próprios da obra vão no módulo de dados do projeto (`F7-desenho/dados_desenho.py`: `NOTAS_EL01`, `UNI`, `QC`,
`DIAG_FIOS`, `detalhes_projeto`). Convenção copiada da referência de mercado; nunca o desenho de terceiros (R43.19).

## Simbologia elétrica (EL-01)

| Símbolo | Significado |
|---|---|
| Círculo dividido: W em cima; circuito \| letra embaixo | Ponto de luz no teto (ponto de alimentação do grupo) |
| Círculo pequeno + rótulo "13h" | Luminária do grupo (spot, pendente) que não é o ponto de alimentação |
| Linha azul fina em traço-ponto | Fita/perfil LED 12 V (fonte no ponto de luz) |
| Círculo vazio / cheio / com X | Interruptor simples / paralelo / intermediário; rótulo com circuito e letras ("13abcdef") |
| Triângulo vazado / meio / cheio | Tomada baixa (h ≤ 0,50 m) / média / alta (h ≥ 2,00 m) |
| Triângulo com círculo | Tomada de 20 A |
| Quadrado com círculo | Ponto no piso ou rodabase |
| Linha laranja grossa (contínua / tracejada) | Eletroduto no teto ou parede / no piso; cantos chanfrados; ponto nas derivações |
| Círculo laranja com seta | Eletroduto que sobe (quadro → laje) |
| Retângulo cheio | Quadro de distribuição |
| Linha de chamada com marcas | Condutores: fase (traço vermelho) · neutro (traço azul com gancho à esquerda) · retorno (traço preto curto, letra do comando acima) · viajantes do grupo ("va", "4×va") · terra ("T" verde); circuito acima; "##seção" abaixo quando ≠ 2,5 mm²; Txx = trecho do anexo |

Medidas das marcas (mm de papel, do bloco de condutores do DWG de referência): traço 3,0 · espaçamento 2,4 · gancho 1,2 ·
"T" com haste 1,5 e barra 2,4 · retorno 1,8 (R43.20).

## Notas gerais — base (ajustar à obra)

1. Projeto conforme ABNT NBR 5410:2004. Condutores de cobre, isolação PVC 70 °C, 750 V; não cotados: 2,5 mm² (##1,5 iluminação; ##4,0 onde indicado).
2. Eletrodutos corrugados de PVC; não cotados: Ø20 (ver anexo EL-05). Até 3 circuitos por eletroduto; TUE de grande porte em eletroduto exclusivo quando indicado.
3. Marcas na linha de chamada: fase · neutro · retorno (letra do comando) · viajantes do mesmo grupo numa marca "v" + letra · terra. Circuito acima; ##seção abaixo quando ≠ 2,5 mm²; até 8 marcas por linha; Txx = trecho (EL-05).
4. Cores: fase preto (2ª fase de 220 V vermelho), neutro azul-claro, terra verde-amarelo, retorno e viajante cinza.
5. Neutro exclusivo por circuito; nenhum neutro compartilhado. O condutor de proteção (PE) nunca passa pelo DR.
6. Toda caixa de comando recebe F, N e PE (previsão de automação); comando three-way convencional.
7. Tomadas 127 V (F+N+PE) salvo indicação 220 V (F+F+PE), padrão NBR 14136. Alturas no rótulo do ponto (h, em m, do piso acabado).
8. Interligação entre luminárias de um mesmo grupo: R, N e PE ##1,5 (não marcada). Fitas LED: fonte no ponto de luz, carga ≤ 80 % da fonte.
9. (Próprio da obra: pontos pelo piso, cortes de contrapiso, remissão a EL-02 e EL-03.)
10. Desempenho (NBR 15575): previsão de pontos e circuitos conforme NBR 5410; verificar no local medidas e interferências antes da execução.

## Carimbo neutro (`projeto-eletrica.json`)

| Campo | Exemplo (caso de teste) |
|---|---|
| obra | Reforma Apto 2703 · endereço omitido |
| cliente | Cliente A |
| base | Arquitetura Arquiteta B, executivo R04 |
| responsavel | a preencher (ART) — sem logotipo nem empresa até o operador decidir quem assina |
| data / revisao | 04/11/2026 / R01 — `revisao` é a do CLIENTE: a primeira emissão é sempre R00 (R60.1) |
| revisao_interna | nossa contagem (ex.: R05); fica no json, na pasta e no `state.json`, nunca no carimbo |
| empresa / responsavel / registro / art / logo | só quando o operador manda assinar: copiar os campos do emissor do `projeto-eletrica.json` do caso de teste (`data/projects/reforma-cliente-a-2703/eletrico/`), ART «a preencher», logotipo da marca configurada (`marca/marca.yaml`, versão para fundo claro) (R60.12) |
| calibracao | mm_por_pt, origem_pt, folha_base, cotas, erro_max_pct |
| cadcraft | caminho do `cadcraft-cli` 0.17 |

Linhas fixas do carimbo: "Projeto elétrico — instalações elétricas de baixa tensão (NBR 5410:2004)" · "Desenho: CADCraft 0.17 ·
gerado das fases F1–F6" · "Medidas em metros, salvo indicação. Conferir no local." · ESCALA · DATA · REVISÃO · FOLHA.
