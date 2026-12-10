# Instruções Técnicas do Corpo de Bombeiros de São Paulo (CBPMESP) — edição 2026

Base de conhecimento da squad para obras no Estado de São Paulo. Em SC valem as INs do CBMSC; em SP, estas ITs.

## Situação legal (lida no DOE em 09/12/2026)
- **Portaria nº CCB-021/812/2026, de 07/12/2026** (DOE, Atos Normativos, Comando do Corpo de Bombeiros), assinada pelo
  Cel PM Alexandre Coelho Boggi. Base: LC 1.257/2015 e **Decreto Estadual 69.118/2024** (Regulamento de Segurança contra
  Incêndio — RSCI). Vigência: **na data da publicação**.
- Atualiza **todas as ITs**, exceto: **IT 01/2025** (Procedimentos administrativos) e **IT 34/2025** (Hidrante urbano), que
  continuam vigentes; **IT 46** (edificações acima de 150 m, superaltas) em consolidação, publicação futura.
- Edições anteriores revogadas, «ressalvados os direitos adquiridos e as situações jurídicas consolidadas» (art. 4º).
- Pareceres técnicos revogados por terem sido incorporados às ITs (art. 5º): CCB-016/800/20 (baixo potencial de risco com
  PP), CCB-003/800/20 (armazenamento de açúcar), CCB-011/800/20 (galpões lonados), CCB-012/800/20 (conexões por crimpagem
  em hidrantes), CCB-015/800/20 (elevador de emergência), CCB-017/800/20 (dimensionamento da reserva de incêndio de
  hidrantes), CCB-003/800/24 (usina fotovoltaica), CCB-002/670/26 (estruturas removíveis de múltiplos níveis).
- Consulta pública de 03/09 a 22/11/2026 (Portarias 001/812/26 a 008/812/26). A portaria não descreve as mudanças de cada IT.

## Onde está cada coisa
- PDF oficial (56 anexos da portaria): `$MVC_BIBLIOTECA/normas/cbpmesp-it-2026/pdf/IT-XX[-Parte_N].pdf`
- Texto extraído (para busca e citação): `$MVC_BIBLIOTECA/normas/cbpmesp-it-2026/txt/IT-XX[-Parte_N].txt`
- Texto da portaria: `$MVC_BIBLIOTECA/normas/cbpmesp-it-2026/PORTARIA-CCB-021-812-2026.txt`
- **Decreto 69.118/2024 (RSCI)**, com as tabelas de classificação (1 a 3), existentes (4), até 750 m²/12 m (5), exigências por
  grupo (6A a 6M) e subsolo (7): `$MVC_BIBLIOTECA/normas/cbpmesp-it-2026/DECRETO-69118-2024-RSCI.txt` (ALESP,
  baixado em 09/12/2026; uma linha por fila de tabela). É ele que diz QUAIS medidas a edificação exige; as ITs dizem COMO.
- Ficha de cada IT (esta pasta): `IT-XX.md` — o que a squad precisa para projetar, levantar, orçar e analisar.
- Índice por assunto: `INDICE.md`.

## Como responder uma pergunta de incêndio em obra de SP
1. Ache a IT pelo `INDICE.md` e leia a ficha.
2. Confirme no texto da IT: `grep -n "termo" $MVC_BIBLIOTECA/normas/cbpmesp-it-2026/txt/IT-22.txt`.
3. Cite **IT, edição, item e página** (ex.: «IT 22/2026, item 5.8.2, p. 9»). Ficha é resumo; a letra da IT prevalece.
4. Edificação existente: veja a regra de adequação (IT 43 e o item de aplicação de cada IT) e os direitos adquiridos.
5. Não cite a edição 2025 como vigente (exceto IT 01 e IT 34).

## Modelo da ficha (IT-XX.md)
```
# IT XX/2026 — <título> (CBPMESP)
Fonte: Portaria CCB-021/812/2026 (DOE 07/12/2026). PDF/texto: biblioteca, IT-XX (<n> páginas). Relevância para instalações: alta | média | baixa.
## Quando se aplica
## Exigências (com item e página)          — números, dimensões, vazões, pressões, distâncias, autonomias, materiais
## Tabelas-chave (transcritas)             — só as que decidem projeto/quantidade/custo, com o número da tabela
## Edificação existente, AVCB e transição
## Interfaces                              — outras ITs, NBR citadas
## O que mudou em relação à edição anterior — só com a edição anterior em mãos; senão «edição anterior não comparada»
## Pontos de custo e de análise crítica   — o que muda quantidade ou preço, o que o projetista costuma errar
```
Regra: tudo com item e página; nada de memória ou de edição antiga; dúvida de leitura vira «a confirmar na IT».
