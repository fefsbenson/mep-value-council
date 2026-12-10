# Referência IMUTÁVEL · Projeto elétrico Apto 2703 · R07 (padrão-ouro aprovado em 06/11/2026)

Amostra do entregável no nível do padrão-ouro (`data/padrao-ouro-projeto-eletrico-residencial.md`). NÃO EDITAR: para
conferir a integridade, nesta pasta: `sha256sum -c SHA256SUMS`. Uma nova referência vai para outra pasta.

- `Projeto-eletrico-2703-R07.pdf` — PDF único (EL-01A, EL-01B, EL-02 a EL-08 e memorial, 21 páginas)
- `F8-memorial-R07.pdf/.md`, `F8-material-R05.xlsx` (a planilha não mudou desde a R05)
- `folhas/` — PDF e PNG de cada folha, `el01_log.json` (métricas)
- `portoes-R07.md/.json` — relatório dos portões (APROVADO: 18 aprovados, 1 atenção, 0 reprovados)
- `entrada-projeto.yaml`, `projeto-eletrica.json` — entrada mínima e configuração usadas
- Origem viva (insumos e scripts por fase): `data/projects/reforma-cliente-a-2703/eletrico/`; réplica do zero:
  `data/projects/replica-2703-r07/eletrico/` (byte a byte igual à R07).

**No pacote público:** o nome do cliente, o endereço da obra e o nome da arquiteta do projeto-base foram tarjados nos
PDFs e nas imagens e trocados nos textos ("Cliente A", "Arquiteta B", "endereço omitido"). O conteúdo técnico é o da R07
aprovada. As pastas de origem citadas acima (`data/projects/...`) não acompanham o pacote. O `SHA256SUMS` foi refeito
sobre estes arquivos.
