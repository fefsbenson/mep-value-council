---
name: mvc-configurar-marca
description: >
  Configura a identidade visual da empresa que usa a squad (cores, fontes, logo, responsável técnico e contato) e grava
  marca/marca.yaml, de onde o relatório técnico, a proposta, as planilhas e os diagramas tiram a marca. Use na primeira
  vez que for gerar relatório ou proposta, quando `python scripts/marca.py conferir` disser FALTA ou MARCA COM ERRO, ou
  quando pedirem "configura a minha marca", "troca o logo", "muda as cores dos documentos", "usa o meu design system".
---

# Configurar a marca

Os documentos da squad têm um layout só: capa escura com o logo, faixas e títulos na cor primária, números e linhas
finas na cor de acento, rodapé com o contato e assinatura do responsável técnico. Esta skill coleta a identidade da
empresa e grava `marca/marca.yaml`. A partir daí, todo PDF sai no mesmo padrão, com a marca de quem usa.

## Passo 1: ver o que já existe

```bash
python scripts/marca.py conferir
```

Se já houver marca e o pedido for trocar só um item (logo, cor, responsável), editar só esse campo em
`marca/marca.yaml` e pular para o passo 5.

## Passo 2: pedir o design system e o logo

Pedir ao usuário, em uma mensagem só:

1. **Design system**, em qualquer uma destas formas:
   - as cores da marca em hex (a principal e a de destaque);
   - um arquivo `DESIGN.md`, manual de marca em PDF, apresentação ou site da empresa, de onde extrair as cores e
     as fontes;
   - "não tenho": nesse caso, propor duas cores a partir do logo (a cor dominante vira a primária e a segunda cor
     vira o acento) e pedir o sim.
2. **Logo**: o arquivo (PNG com fundo transparente é o melhor; JPG com fundo branco também serve). Se houver as duas
   versões, a clara (para fundo escuro) e a escura (para fundo claro), pedir as duas.
3. **Dados do documento**: nome da empresa como deve aparecer, uma linha de descrição (o que a empresa faz),
   responsável técnico (nome, registro profissional, cargo) e contato (site, e-mail, telefone, cidade).
4. **Fontes** (opcional): arquivos `.ttf` da fonte de texto, de negrito e de título. Sem eles, sai Helvetica.

## Passo 3: extrair e decidir

- **Cores.** São obrigatórias só duas:
  - `primaria`: escura o bastante para texto branco por cima (contraste 4,5 ou mais), porque vira a capa, as faixas
    e os cabeçalhos de tabela;
  - `acento`: a cor de destaque, que precisa aparecer sobre a capa (contraste 3 ou mais).
  Os outros tons (`primaria_escura`, `fundo`, `cartao` etc.) saem derivados. Se o manual da marca tiver o tom exato
  de algum papel, ele entra em `cores.<papel>`.
  Se a cor principal da marca for clara (amarelo, verde-limão), ela vira o `acento`, e a `primaria` vem de um tom
  escuro do manual ou de um grafite.
- **Logo de uma versão só.** Gerar as duas versões:
  ```bash
  python scripts/marca.py logo caminho/do/logo.png
  ```
  O comando grava em `marca/` a versão clara (para a capa escura) e a original sem fundo (para as páginas claras).
  Ele não redesenha nada; só tira o fundo branco e pinta a forma de branco na versão clara.
- **Logo de duas versões.** Copiar os dois arquivos para `marca/`.
- **Fontes `.ttf`.** Copiar para `marca/fontes/` e apontar no yaml. Fonte do Google Fonts: baixar o `.ttf` da
  família pelo site do Google Fonts; se não for possível, deixar vazio (Helvetica).

## Passo 4: gravar `marca/marca.yaml`

Partir de `marca/marca.exemplo.yaml` (os nomes dos campos e os comentários explicam cada um). Caminhos de logo e
fonte são relativos à pasta `marca/`. Campos opcionais: `nome_curto` (nome longo demais para o corpo da proposta),
`prefixo_proposta` (prefixo do número, `PRP` se vazio) e `rodape`.

O `marca/marca.yaml` e o PDF de amostra ficam fora do git (`.gitignore`): a marca é de quem usa, não do pacote.

## Passo 5: conferir e mostrar a amostra

```bash
python scripts/marca.py conferir
python scripts/marca.py amostra
```

- `MARCA COM ERRO` (logo ou fonte não encontrados, contraste abaixo de 3): corrigir e conferir de novo.
- Avisos (contraste entre 3 e 4,5, responsável sem registro): mostrar ao usuário, que decide.
- Abrir `marca/amostra-marca.pdf` (capa com o logo, as cores com o nome de cada papel e o responsável técnico) e
  pedir a aprovação. Para ver o documento de verdade, gerar a demonstração do relatório:
  ```bash
  python .claude/skills/mvc-relatorio-tecnico/TEMPLATES/relatorio-html-antiorfao-reforcado.py .claude/skills/mvc-relatorio-tecnico/TEMPLATES/demo_relatorio.html saida/demo-relatorio.pdf
  ```

## Pronto quando

`python scripts/marca.py conferir` imprime `MARCA OK`, o usuário viu a amostra e aprovou. Depois disso, voltar ao
pedido que trouxe até aqui (relatório, proposta), se houver.

## Onde a marca aparece

| Saída | O que usa da marca |
|---|---|
| Relatório técnico (`/mvc-relatorio-tecnico`) | cores, fontes, logo, empresa, descrição, contato, responsável |
| Proposta (`/mvc-proposta-tecnica`, `scripts/gerar-proposta*.py`) | cores, logo, empresa, nome curto, contato, responsável, prefixo |
| Análise crítica (`scripts/motor/cartoes/gerar.py`) | logo e cores (pelo gerador do relatório), autor do PDF |
| Planilhas (lista mestra, painel, bases) | nome da empresa no cabeçalho, logo no painel, cores na lista mestra |
| Diagramas elétricos | nome da empresa no carimbo |
