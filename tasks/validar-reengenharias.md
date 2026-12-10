# Validar Reengenharias — Página com Banco, Leitura, Aplicação e Liberação do Relatório

**Task ID:** `validar-reengenharias`
**Version:** 1.0 — 30/11/2026 (fusão de `validate-reengineerings` 1.0 com `apply-validation` 1.0)
**Comando:** `*validar-reengenharias` (absorve `*validate-reengineerings` e `*apply-validation`)
**Dono:** `@council-chief` · **Com:** `@value-engineer` (consolidação e 2ª rodada)
**Origem:** auditoria 4.3 (`data/AUDITORIA-AGENTES-TASKS.md`): página com banco e leitura do banco formam um ciclo só.
**Antes desta:** `tasks/reengenhar.md` · **Depois:** `tasks/generate-report.md`.

## Para que serve
O operador decide cada reengenharia antes de qualquer relatório. Ele marca na página, a squad lê o banco, aplica, recalcula o
montante e só então libera o `generate-report`. A validação é **interna**, entre o operador e a squad. O cliente recebe tudo pela
primeira vez, e nenhum texto ao cliente diz "validado", "aprovado" ou fala em rodada (R57.3, R49.1).

**Regra de fluxo:** nenhum relatório de reengenharias sai sem `validation_status = "validated"` no `state.json`.

## Entradas
- `reeng/agentes/*_calc.json` (valores), `reeng/precos/precos_reeng_*.json`, `reeng/CONFERENCIA.md` (vereditos),
  `reeng/LOTE-CORRECOES.md`, `reeng/recortes/`, `reeng/croquis/` e `state.json`.
- Arsenal e novas ideias de cada frente (seções próprias do `<FRENTE>.md`).

## Passos
### A. Montar e publicar a página (1ª rodada)
1. **Fonte única** em `reports/validacao-reeng/`:
   - `base.py` carrega `CALC` (os `_calc.json`), `PR` (preços revisados) e os vereditos da conferência;
   - `d_<frente>.py`, um módulo por frente;
   - `data_<obra>.py` com travas: IDs únicos, grupos excludentes, soma por disciplina = soma por grupo, nenhum R$ digitado;
   - `meta_<obra>.py`, `template.html` e `build.py`.

   O `build.py` confere por assert cada valor de card contra o `_calc.json`, barra nome de outra obra (lista `OUTRAS_OBRAS`) e
   jargão interno (agente, script, calc.json) e grava `validacao-<obra>.html` + `imagens-usadas.json`.
2. **Abas, em três camadas (R22.7)**:
   - Comece aqui;
   - Reengenharias sobre a R00 (aplicável e condicional);
   - Fora da R00, com o ganho estimado (R56.15);
   - Fora do total e sugestões (R46.1);
   - Lote de correções, com o efeito na R00 (R57.6);
   - Alertas (→ análise crítica R+1);
   - Derrubadas pela conferência;
   - Arsenal histórico;
   - Novas ideias.
3. **Cada cartão leva a prova (R61.4):**
   - código da prancha com revisão, folha e vista;
   - trecho literal do projeto;
   - recorte marcado de lado ≥ 1.600 px DENTRO do cartão, que abre o original no clique;
   - tabela antes × depois com o valor dos dois lados, projeto e proposta (R58.8c), e o efeito em R$.

   Quando várias decisões tocam o mesmo total, a página mostra o quadro único por local e peça e diz que elas não se somam (R61.5).
   Controles: procede / ajustar / descartar / dúvida + nota. Nas novas ideias: encaixa / talvez / não.
4. **Publicar** como Artifact com a capacidade `db` (carregar antes a skill `artifact-capabilities`):
   - coleção `"validacao"`, chave = id do item;
   - os recortes de `imagens-usadas.json` vão em `files`;
   - o resumo exportável fica como reserva.
5. **Portão da página:** baixar o `index.html` **publicado** (Artifact `read`, `path=index.html`) e rodar
   `python3 scripts/pagina-validacao-conferir.py index.html PASTA_IMAGENS --processo <cartões sem prancha>`.
   - Passa com 0 cartão com problema e com o número de cartões achados igual ao da página; 0 achado não aprova nada.
   - Olhar 3 recortes com os próprios olhos.
6. **`state.json`:**
   - `validation_status = "in_review"`;
   - em `reengenharias`: `artefato_validacao`, `colecao`, `publicado_em`, contagens e potencial.

   Mandar o link ao operador e PARAR (HALT).

### B. Ler o banco e aplicar
7. **Ler:** `ArtifactData` `list` na coleção `"validacao"` da URL publicada → `reports/validacao-reeng/validacao_r1.json`
   (id → decisão, nota). Transcrever em `reeng/validacao-operador-AAAA-MM-DD.txt`, a fonte de verdade, com a contagem
   (procede · ajustar · descartar · dúvida · sem marcar).
   - **Alternativa:** resumo colado pelo operador (botão "Exportar resumo", formato antigo: `RE-NN — título` /
     `Decisão:` / `Valor/medida:` / `Notas:`). Em formato livre, mapear cada id citado à decisão e à nota. O texto vai para o
     mesmo `.txt`.
8. **Transcrever em código:** `reports/validacao-reeng/r1_operador.py`, com `DEC[id] = (decisão, nota literal)` e um assert da
   contagem igual à do operador. A página v2 mostra essa marcação mesmo sem o banco.
9. **Aplicar item a item.** A leitura do operador prevalece. Quando a squad discorda, aplica assim mesmo e registra a pergunta
   com o bloco alternativo pronto (R61.6). Nunca deixa de aplicar em silêncio.
   - **procede:** mantém; o valor ou a medida que ele deu substitui a estimativa;
   - **ajustar:** aplica a nota e registra o antes → depois;
   - **descartar:** sai do total, com a justificativa dele, sem defender a versão original (R4.1);
   - **dúvida / sem marcar:** fica pendente e fora do total.

   Destino de cada item: consolidada · sugestão (R46.1) · correção do levantamento (lote) · análise crítica R+1 · descartada.
   Frase do operador que vale para outras obras → `data/decisoes-operador.jsonl` (id DO-NNN, frase literal, escopo, fonte).
10. **2ª rodada** quando ele pede ajuste, evidência, croqui ou ganho estimado:
    - `reeng/BRIEF-RODADA2.md` → frentes `R2-<FRENTE>` com `_calc.py` próprio (os mesmos portões do `reengenhar`);
    - página v2 com a aba "Para validar agora": a nota dele (amarelo), o que a squad fez (azul) e o destino proposto;
    - coleção própria (`validacao_r2`) ou chave `r2-<id>`.

    Repetir os passos 5 a 9.
11. **Recalcular o montante:** só material, das consolidadas com valor firme (R5.2). Sugestões, ganho fora da R00 e
    pendências ficam à parte. Excludentes entram uma vez. Nada de reinflar o que o operador filtrou (R4.5).
12. **Lote aprovado** → aplicar como no passo 9 do `reengenhar` (frente → preços → integrador → EAP) → planilhas R+1.
13. **Pacote do relatório:** `reports/relatorio-reeng-rNN/pacote/`.
    - `itens-validados.json`: `id`, `cod`, `destino`, `disc`, `status`, `valor{kind, base, lo, hi}`, `no_total`, `fora_base` e as
      notas do operador.
    - `meta.json`: totais de controle (consolidado, fora da R00, sugestão, contagens). O `build.py` do relatório confere os dois
      por assert.
14. **`state.json`:**
    - `validation_status = "validated"` e `validation_date`;
    - contadores, montante consolidado e `validation_note`;
    - `status = "report_pending"`.

    Isso libera o `*generate-report`.

## Portões
- **Página:** `scripts/pagina-validacao-conferir.py` sobre a página publicada (passo 5), e a página conferida pelo
  operador antes de ler o banco: sem marcação dele, nada se aplica.
- **Ordem com recibo** (`scripts/ordem.py`) para cada mudança de quantidade, preço ou fronteira que a validação manda às frentes.
- **Job longo** (regerar planilhas, EAP, imagens): `scripts/job.py`.
- **Cartões da análise crítica R+1** que saem da validação: `scripts/analise-critica-crivo.py` (cartão retirado sem a marca
  do operador barra).
- **Planilhas R+1:** `scripts/sanidade-texto.py PASTA --termos "<outras obras>"` e `scripts/portao.py --obra O --revisao R01
  --planilhas PASTA [--pagina index.html --imagens PASTA]` antes de copiar qualquer arquivo para a pasta da obra.
- **Texto ao cliente** (relatório): travas de linguagem do `generate-report` e asserts de termo proibido no `build.py`.

## Implementação de referência
- Obra U (padrão atual) — `data/projects/obra-u/reports/validacao-reeng/`:
  - `base.py`, `d_ele.py`, `d_hid.py`, `d_pci_gas.py`, `d_cli.py` e `d_cross.py`;
  - `data_obrau.py`, `meta_obrau.py`, `template.html` e `build.py`;
  - `r1_operador.py`, `d_r2.py` e `PROGRESSO.md`.
- Validações do Obra U transcritas, em `data/projects/obra-u/reeng/`: `validacao-operador-2026-11-20.txt` e
  `validacao-operador-2026-11-21-r2.txt`.
- Leitura do banco em JSON e 2ª rodada — `data/projects/obra-d/reports/validacao/`:
  - `validacao_r1.json` e `validacao_r2.json`;
  - `conferencia.py`, `decisoes_r2.py` e `estudos/`.
- Brief da consolidação: `data/projects/construtora-i-obra-p/reports/validacao-reeng/BRIEF-CONSOLIDACAO.md`.
- Pacote do relatório: `data/projects/obra-u/reports/relatorio-reeng-r01/pacote/` (`itens-validados.json`, `meta.json`).
- Formato antigo (só alternativa): `templates/field-validation-tmpl.html` (localStorage e "Exportar resumo").

## Não fazer
- Publicar página com cartão sem recorte, ou conferir a cópia local no lugar da publicada (R61.4).
- Manter no total item descartado, em dúvida ou sem marca; somar excludentes; reinflar faixas (R4.5).
- Gerar o relatório antes de `validation_status = "validated"`.
- Dizer ao cliente que algo foi validado, ou citar rodada, revisão interna ou outra obra (R57.3, R31.22).
