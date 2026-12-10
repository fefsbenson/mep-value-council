# Checklist — Projeto elétrico autoral (`*projetar-eletrica`)

Use em cada portão. Fonte: `tasks/projetar-eletrica.md` e Categoria 43 de `data/lessons-learned.md` (R43.1–R43.28).

## Padrão-ouro (R07) — antes de tudo e antes de entregar
- [ ] `entrada-projeto.yaml` respondido; `eletrica_entrada.py` sem bloqueante em aberto (senão: parar e devolver a lista)
- [ ] `projeto-eletrica.json` com `pipeline`, `conferencias_projeto`, `equipamentos` (modelo da proposta), `nao_usar`, identidade
- [ ] `eletrica_pipeline.py` rodado do zero; `portoes-{REV}.md` APROVADO (P00–P17), atenções listadas na mensagem
- [ ] Mensagem de entrega só com números do relatório de portões (nada "declarado")

## Orquestração
- [ ] Uma fase por vez; cada fase entrega arquivo + mensagem (caminho, totais, dúvidas em 3 grupos: decisão do operador · pendência da arquiteta · registro técnico)
- [ ] Nada avança sem OK; a planta EL-01 tem portão próprio (PNG da folha + recorte ampliado de área densa)
- [ ] Carimbo neutro (sem logotipo nem empresa) até o operador decidir quem assina

## F1 Inventário
- [ ] Todo ponto com ID, folha e posição de origem; situação manter / alterar / novo (removidos não entram)
- [ ] Texto em traço lido por recortes ampliados; símbolos nomeados pela legenda da própria folha (R43.1–R43.4)
- [ ] Totais por script (nunca soma à mão)

## F2 a F4 Carga, circuitos e dimensionamento
- [ ] Toda decisão de dimensionamento cita a NBR 5410 (item ou tabela)
- [ ] Iluminação real × mínimo por área (9.5.2.1.2); TUG 9.5.2.2 (lavabo com tomada — 9.5.2.2.1); TUE pela placa
- [ ] Circuitos: 4.2.5.5, 9.5.3.2, 9.5.3.3; fases equilibradas; DR conforme 5.1.3.2.2 + tipo A para eletrônica; neutros separados por DR
- [ ] Ib ≤ In ≤ Iz com o agrupamento real (Tab. 42); MOP/MFA do fabricante; ΔV ≤ 4 % (6.2.7)
- [ ] Demanda contra o geral existente ANTES de fechar a F4; no limite, PARAR e levar ao operador (R43.11)

## F5 e F6 Infra e quadro
- [ ] ≤ 3 circuitos por eletroduto; ocupação ≤ 40 % (6.2.11.1.6); caixa a cada 15 m / 3 curvas (6.2.11.1)
- [ ] F, N e PE em toda caixa de comando; three-way convencional que funciona sem módulo (R43.13)
- [ ] Caixa cheia sem emenda na caixa de comando (R43.14)
- [ ] `f5_rotas.json` e `f6_quadro.json` no contrato da tarefa

## F7 Desenho (ferramenta `scripts/eletrica_*.py`)
- [ ] Base calibrada por ≥ 3 cotas, com o erro declarado
- [ ] Uma planta com tudo (A1); simbologia, comandos (grupo → letra) e notas gerais na folha (template)
- [ ] Marcas com as medidas da referência; retorno com a letra; viajantes por grupo ("va", "4×va"); ≤ 8 marcas por linha
- [ ] Chamadas: 0 cruzando eletroduto; quantas > 8 mm declaradas
- [ ] Eletroduto como traço mais forte; fita LED fina em traço-ponto
- [ ] `eletrica_conferir.conferir`: marcas × enfiação 0 divergência; traços por cor = esperado; letras de luz ⇔ interruptores; 100 % dos pontos e trechos; 0 texto sobreposto
- [ ] PNGs olhados (a conferência não vê texto vazando de caixa nem rótulo longe do ponto)

## F8 Entrega
- [ ] Memorial: capa, sumário, 1/1.1, fórmulas com números substituídos, "página x de y", assinatura
- [ ] `markdown_cru` = 0 e tabelas renderizadas = tabelas do markdown (o gerador faz `assert`)
- [ ] TODAS as páginas olhadas depois de qualquer mudança no gerador (R43.26)
- [ ] Planilha: Resumo-capa, código, descrição técnica, origem (contado/estimado/sobra), aba Quadro de cargas = EL-03
- [ ] PNG da planilha declarado como renderização das células quando não houver Excel/LibreOffice
- [ ] PDF único (folhas + memorial) com a contagem de páginas conferida
