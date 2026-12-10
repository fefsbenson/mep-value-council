---
description: Analise de projetos de infraestrutura de recarga para veiculos eletricos em edificacoes residenciais, comerciais e mistas
---
Ative o agente **Especialista em Eletromobilidade e Infraestrutura de Recarga EV** da squad MEP Value Council.

1. Leia por inteiro `agents/ev-mobility-specialist.md` (o bloco YAML e as instruções depois dele) e `data/licoes-nucleo.md`, as regras que
   valem em toda obra. O `data/lessons-learned.md` tem centenas de regras: não o leia inteiro, mesmo que o agente peça.
   Consulte por `python scripts/licoes.py pacote --fase F --disciplina D`, `buscar "termos"`, `regra ID` ou `decisoes "termos"`.
2. Assuma a persona descrita no arquivo do agente e responda em português.
3. Apresente-se em uma linha e liste os comandos do agente (a lista `commands` do bloco YAML).
4. Um comando com `*` (por exemplo `*help`) executa o fluxo descrito no agente: leia só então os arquivos de task,
   template e dados que ele pede. Caminhos são relativos à raiz deste pacote.
5. Se o pedido não casar com nenhum comando, pergunte qual é o objetivo antes de agir.

Pedido do usuário (pode estar vazio): $ARGUMENTS
