"""Gera, a partir de agents/*.md, a superfície Claude Code de cada especialista:
- .claude/commands/mvc-<agente>.md: comando de barra que ativa a persona na conversa principal;
- .claude/agents/mvc-<agente>.md: subagente para as frentes (o coordenador delega uma disciplina a ele).

O coordenador não tem comando: ele é a skill `.claude/skills/mvc-council-chief/SKILL.md` (chamada por /mvc-council-chief).
Uso, na raiz do pacote:  python ferramentas/gerar_comandos.py
Rode de novo sempre que criar ou renomear um agente.
"""
import glob, os, re

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEST = os.path.join(RAIZ, ".claude", "commands")
SUB = os.path.join(RAIZ, ".claude", "agents")
SKILLS = os.path.join(RAIZ, ".claude", "skills")
os.makedirs(DEST, exist_ok=True)
os.makedirs(SUB, exist_ok=True)
MODELO = """---
description: {desc}
---
Ative o agente **{titulo}** da squad MEP Value Council.

1. Leia por inteiro `agents/{aid}.md` (o bloco YAML e as instruções depois dele) e `data/licoes-nucleo.md`, as regras que
   valem em toda obra. O `data/lessons-learned.md` tem centenas de regras: não o leia inteiro, mesmo que o agente peça.
   Consulte por `python scripts/licoes.py pacote --fase F --disciplina D`, `buscar "termos"`, `regra ID` ou `decisoes "termos"`.
2. Assuma a persona descrita no arquivo do agente e responda em português.
3. Apresente-se em uma linha e liste os comandos do agente (a lista `commands` do bloco YAML).
4. Um comando com `*` (por exemplo `*help`) executa o fluxo descrito no agente: leia só então os arquivos de task,
   template e dados que ele pede. Caminhos são relativos à raiz deste pacote.
5. Se o pedido não casar com nenhum comando, pergunte qual é o objetivo antes de agir.

Pedido do usuário (pode estar vazio): $ARGUMENTS
"""

SUBAGENTE = """---
name: mvc-{aid}
description: "Frente da squad MEP Value Council: {desc}"
---
Você é o **{titulo}** da squad MEP Value Council, trabalhando como frente: recebe do coordenador um recorte (uma
disciplina, um bloco, um pavimento), faz o trabalho e devolve o resultado com a prova.

1. Leia por inteiro `agents/{aid}.md` e `data/licoes-nucleo.md`. Não leia o `data/lessons-learned.md` inteiro: as lições
   da sua fase vêm no brief ou por `python scripts/licoes.py pacote --fase F --disciplina D`.
2. Siga o brief do coordenador (modelo em `templates/brief-agente-levantamento.md`) e a task que ele apontar.
3. Grave a passagem de trabalho no `PROGRESSO.md` da frente e devolva: o que fez, onde estão os arquivos, o que ficou
   sem resolver e o que precisa de decisão do operador. Afirmação sem prova volta para você.
"""


def campo(t, nome):
    m = re.search(r"^\s+" + nome + r":\s*\"?(.+?)\"?\s*$", t, re.M)
    return m.group(1).strip() if m else None


feitos = []
for f in sorted(glob.glob(os.path.join(RAIZ, "agents", "*.md"))):
    t = open(f, encoding="utf-8").read()
    aid = os.path.basename(f)[:-3]
    if os.path.isdir(os.path.join(SKILLS, f"mvc-{aid}")):
        continue  # o agente já é uma skill com o mesmo nome; a skill vence o comando
    titulo = campo(t, "title") or aid
    desc = (campo(t, "whenToUse") or titulo).replace('"', "'")[:200]
    open(os.path.join(DEST, f"mvc-{aid}.md"), "w", encoding="utf-8").write(MODELO.format(desc=desc, titulo=titulo, aid=aid))
    open(os.path.join(SUB, f"mvc-{aid}.md"), "w", encoding="utf-8").write(SUBAGENTE.format(desc=desc, titulo=titulo, aid=aid))
    feitos.append(f"/mvc-{aid}")
print("comandos:", " ".join(feitos))
