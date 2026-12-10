# BRIEF — Diagnóstico de mudanças entre revisões de projeto · {EMPREENDIMENTO} · uso interno Tecnnika

> Template da task `revisar-levantamento` (Fase 3). Preencher os campos `{…}` e salvar em
> `data/projects/{slug}/findings/revisao-{data}/BRIEF.md`. Referência preenchida: `obra-t/findings/revisao-2408/BRIEF-DIFF.md`.

## Objetivo
Comparar as pranchas do pacote de {DATA_ANTIGA} (base da planilha {REV_PLANILHA} entregue) com o pacote de
{DATA_NOVA} e dizer, para CADA mudança, se ela altera a planilha de levantamento, em qual linha/aba/coluna e em
quanto. NÃO alterar planilha nenhuma — só diagnosticar.

## Pastas
- `old/` — pranchas da revisão-BASE de cada coluna (a que está no cabeçalho da planilha). {SOBRAS A IGNORAR}
- `new/` — pranchas novas (+ inéditas).
- `diff/NNN_overlay.png` + `diff/NNN_regions.json` (60 dpi) e `diff_hd/…_hd.*` (200 dpi) — `scripts/revisao-vdiff.py`.
  VERDE = entrou, VERMELHO = saiu, regiões numeradas em pontos PDF (origem no topo).
- `scripts/revisao-pair.py OLD NEW x0 y0 x1 y1 dpi out.png` — recorte ANTIGA | NOVA | DIFERENÇA (150–300 dpi para ler).
- `planilha_por_coluna.json` — linhas (rNN = descrição) e valores atuais por coluna; o multiplicador da coluna está na
  chave (valores são POR PAVIMENTO/UNIDADE).

## Fatos do projeto
- {camada de texto? escala das pranchas? deslocamento conferido?}
- {mapa prancha → aba/coluna; pares luz e força × sistemas; folhas de unidade e multiplicadores}
- {exclusões da planilha vigente — o que voltou a ter informação é INFRA_EXCLUIDA}

## Classificação obrigatória de cada região
- `QUANT` — muda quantitativo (ponto, caixa, eletroduto, quadro, luminária…) → linha rNN, aba, coluna, delta, contagem antes→depois.
- `CABO` — muda só fiação, circuito ou bitola de cabo (vai para o levantamento de cabos).
- `ANOTACAO` — texto, nota, legenda, cota, tag, numeração sem mudança física.
- `CARIMBO` — tabela de revisões, carimbo, tarjas. LEIA a linha da revisão nova (data + descrição literal).
- `INFRA_EXCLUIDA` — algo que a planilha excluiu e que agora tem informação suficiente para entrar.

## Armadilhas conhecidas (lições)
- Planta de pavimento que passa a desenhar o interior das unidades = cópia das folhas de unidade → NÃO soma na coluna do pavimento.
- A 60 dpi troca de algarismo passa despercebida: em folha de unidade (multiplicador alto), unifilar e tabela, use o HD.
- Lista/legenda × desenho: prevalece o desenho; registrar a divergência.
- Caixa extra na lista pode ser de outro dispositivo (sensor de teto, não exaustor): conferir contra o universo.

## Regras de evidência
- Citação literal entre aspas; FATO separado de INFERÊNCIA; ilegível = "não lido", nunca chute (R1.2).
- Contar símbolos de verdade, antigo e novo — nunca extrapolar (R10.4).
- Eletroduto: medir na escala conferida em cota; marcar ESTIMATIVA.

## Retorno
`result/diff_{GRUPO}.json`, uma chave por prancha:
```
{"PRANCHA": {"rev_nova_literal": "...", "resumo": "...",
   "regioes": [{"id": 1, "local": "...", "tipo": "QUANT|CABO|ANOTACAO|CARIMBO|INFRA_EXCLUIDA",
                "descricao": "FATO: ... / INFERÊNCIA: ...",
                "impacto_planilha": [{"aba": "...", "coluna": "H", "linha": "r74", "item": "...",
                                      "antes": n, "depois": n, "delta": n, "evidencia": "..."}]}],
   "duvidas": ["..."]}}
```
+ resumo em texto (< 1200 palavras): por prancha, o que mudou de verdade e o impacto líquido.
