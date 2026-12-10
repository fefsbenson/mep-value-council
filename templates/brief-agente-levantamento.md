# Brief — agente de levantamento ({{papel}}: leitor | ferramenteiro | conferente)

> Fluxo: `workflows/wf-levantamento.yaml`. Preencha os campos `{{…}}` e apague as seções dos outros papéis.
> Regra de ouro: o agente LÊ, o motor CALCULA, o operador DECIDE.

## Contexto (curto — aponte arquivos, não copie conteúdo)
- Projeto: {{nome}} · disciplina: {{elétrica | hidráulica}} · squad `mep-value-council`
- Modelo do edifício: `data/projects/{{slug}}/building.yaml` · legenda: `data/projects/{{slug}}/legenda-*.yaml`
- Insumos já gerados (C1–C4): `{{pasta}}/` → v/g/t/s/rascunho de cada prancha + imagem de auditoria
- Referência para validar (NÃO é fonte): {{lista do projetista | revisão anterior | gabarito}}
- Venv: `python`

## Lições desta frente (as que o operador já ensinou para esta fase e disciplina)
{{licoes}}
> Gerar com `python scripts/licoes.py pacote --fase {{fase}} --disciplina {{disciplina}} --max 25` e colar a saída aqui.
> Texto inteiro de uma regra: `python scripts/licoes.py regra R59.2`. Dúvida sobre um assunto: `python scripts/licoes.py buscar "termos"`.
> Decisão do operador sobre o assunto: `python scripts/licoes.py decisoes "termos"`. Prevalência: decisão do operador > regra de obra > regra geral.

## Seus arquivos (só você escreve neles)
{{lista}} — scripts compartilhados: {{nenhum | qual, com regressão}}

## LEITOR — tarefa
1. Rótulo e altura de cada nó (rascunho de símbolos + tabela de alturas do building.yaml).
2. Circuito e quadro de origem de cada grupo de tracinhos (mosaico); "-" para variante/fora do escopo.
3. `extras` só para o que não está desenhado (com nota); `excluir` com motivo (alimentador de outro dono, variante, contorno).
4. Rodar o motor; pronto quando: 0 divergências não justificadas; regressão intacta; estimativas listadas.

## FERRAMENTEIRO — tarefa
1. Problema: {{o que a ferramenta erra, com número}}. 2. Medir ANTES contra a referência. 3. Corrigir com mudança
pequena e retrocompatível. 4. Medir DEPOIS + regressão (TAG aptos A/B/C = 263,17 / 260,87 / 335,74 m/unid).

## CONFERENTE — tarefa
1. Refazer amostra ≥ 10 % dos trechos/pontos de {{bloco}} nos recortes. 2. Revisar todo aviso do motor.
3. Classificar cada diferença: erro do leitor × erro da ferramenta × ambiguidade do projeto.

## Regras (todas)
- Português com acentuação. Nunca `rm -rf`. Sem commit. Separar FATO de INFERÊNCIA; não chutar leitura.
- Trabalho longo: gravar resultado parcial em arquivo a cada etapa.
- Se o número não fecha: PARE e diga. Nunca ajustar para bater com a referência.

## Resposta final (≤ {{N}} palavras)
Números (com referência ao lado), o que foi ESTIMADO e por quê (metros por classe), perguntas ao operador numeradas
com impacto, arquivos criados/alterados.
