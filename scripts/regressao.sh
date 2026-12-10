#!/usr/bin/env bash
# Regressão única da squad (Onda 3.3 do PLANO-SQUAD-10X, 30/11/2026). Rode ANTES e DEPOIS de mudar qualquer script
# compartilhado, regra de portão ou a skill do coordenador. Saída 0 = tudo como esperado; 1 = algo regrediu.
#
# Casos (linha de base de 30/11/2026, conferida pelas duas sessões, Obra P2 e Obra U):
#   motor de cabos ........ Obra T aptos A/B/C (regressao-tag.sh)
#   motor do viário ....... Obra F às cegas (regressao-viario.sh) — pulado se os PDFs não estiverem no disco
#   sanidade de texto ..... Obra P2 R00 com ≥ 60 ERRO (os erros reais da R00); Obra P2 R01 final com 0 (com o aceito do operador);
#                           planilha de teste com #REF! dá ERRO T8
#   preço G/H ............. Obra P2 R00 Água Fria: acha o adaptador 25 × 32 (G) e o conector CPVC 3" (H)
#   crivo ................. casos fixos: 6 ERRO esperados (falta sem foto, fora de escopo, premissa, sem efeito, retirado
#                           sem decisão, registro prometido que não existe)
#   página de validação ... página final do Obra P2 com 92 de 92 cartões OK
#   lições ................ índice com 747+ regras em 61+ categorias; a busca acha o R61.4
#   pacote por disciplina . hvac, pci-gas, spda, telecom e viario não voltam vazios e trazem as regras gerais da fase
#   referências ........... scripts/referencias.py: todo arquivo e comando citado existe, o config lista as tasks vivas, e a
#                           skill e o agente do coordenador têm os mesmos comandos e o mesmo texto de trabalho (versão de trabalho: skill
#                           não se gera do agente; as duas se escrevem à mão, e aqui só se confere a deriva)
set -u
SQ="$(cd "$(dirname "$0")/.." && pwd)"; RAIZ="$SQ"
PY="${PY:-${MVC_PYTHON:-python3}}"; [ -x "$PY" ] || PY=python3
OBRAP2="$SQ/data/projects/construtora-i-obra-p"
falhou=0
ok()    { echo "OK      $*"; }
falha() { echo "FALHA   $*"; falhou=1; }
pula()  { echo "PULADO  $*"; }

# 1. motores (os scripts próprios)
if [ -d "$SQ/data/projects/obra-t/findings/cabos/motor" ]; then
  bash "$SQ/scripts/regressao-tag.sh" >/tmp/regr_tag.$$ 2>&1 && ok "motor de cabos (TAG)" || { falha "motor de cabos (TAG)"; cat /tmp/regr_tag.$$; }
else pula "motor de cabos: dados do TAG ausentes"; fi
if ls "$OBRAP2/viario/modelo-vila-flora/"*.pdf >/dev/null 2>&1; then
  # a saída vai para uma pasta temporária com atalhos para as entradas: a regressão não grava nada na pasta da obra
  tv="$(mktemp -d)"; for e in modelo-vila-flora cfg_vila_flora.yaml regua_vila_flora_esperado.json; do ln -s "$OBRAP2/viario/$e" "$tv/$e"; done
  bash "$SQ/scripts/regressao-viario.sh" "$tv" >/tmp/regr_via.$$ 2>&1 && ok "motor do viário (Obra F)" || { falha "motor do viário"; tail -5 /tmp/regr_via.$$; }
  rm -f "$tv"/saida/* "$tv"/log/* "$tv"/modelo-vila-flora "$tv"/cfg_vila_flora.yaml "$tv"/regua_vila_flora_esperado.json; rmdir "$tv"/saida "$tv"/log "$tv" 2>/dev/null
else pula "motor do viário: PDFs do Obra F fora do disco"; fi

# 2. sanidade de texto
R00="$OBRAP2/levantamento-obra-p2/r00/integracao/SAIDA-R00"; R01="$OBRAP2/levantamento-obra-p2/r00/integracao/SAIDA-R01"
if [ -d "$R00" ] && [ -d "$R01" ]; then
  n00=$("$PY" "$SQ/scripts/sanidade-texto.py" "$R00" 2>/dev/null | head -1 | grep -oP '\d+(?= ERRO)')
  [ "${n00:-0}" -ge 60 ] && ok "sanidade de texto: Obra P2 R00 com $n00 ERRO (≥ 60)" || falha "sanidade de texto: Obra P2 R00 com ${n00:-?} ERRO (esperado ≥ 60)"
  ac="$(mktemp)"; printf 'alvenaria ou pré-moldada\n' > "$ac"
  n01=$("$PY" "$SQ/scripts/sanidade-texto.py" "$R01" --aceitos "$ac" 2>/dev/null | head -1 | grep -oP '\d+(?= ERRO)')
  [ "${n01:-x}" = "0" ] && ok "sanidade de texto: Obra P2 R01 final com 0 ERRO" || falha "sanidade de texto: Obra P2 R01 final com ${n01:-?} ERRO (esperado 0)"
else pula "sanidade de texto: planilhas do Obra P2 ausentes"; fi

# 3. preço G/H
AF="$OBRAP2/revisao-operador-r00/entrada/Levantamento - Água Fria - Obra P2 - R00.xlsx"
if [ -f "$AF" ]; then
  s=$("$PY" "$SQ/scripts/lista-precos-coerentes.py" "$AF" --aba "LISTA DE MATERIAL · CONSOLIDADA" 2>/dev/null)
  grep -q "G .*Adaptador Soldável Curto DN25" <<<"$s" && grep -q "H .*Conector Macho CPVC DN89" <<<"$s" \
    && ok "preço G/H: acha o adaptador 25 × 32 e o conector CPVC 3\"" || falha "preço G/H: não achou os dois casos do Obra P2"
else pula "preço G/H: planilha anotada do Obra P2 ausente"; fi

# 4. crivo (casos fixos)
cj="$(mktemp --suffix=.json)"
cat > "$cj" <<'EOF'
{"crivo": {"OK-DIV": {"escopo": "sim: água fria", "falha": "divergência: planta Ø25 e isométrico Ø20 no mesmo trecho", "leitura": "planta e isométrico", "efeito": "compatibilização: o projetista corrige", "tipo": "divergencia", "fontes": ["planta", "isométrico"]},
           "SEM-FOTO": {"escopo": "sim", "falha": "falha: extintor ausente", "leitura": "PCI", "efeito": "material: 240 extintores", "tipo": "falta_no_desenho"},
           "FORA": {"escopo": "não: cabeamento de telecom", "falha": "premissa", "leitura": "x", "efeito": "sem efeito", "tipo": "especificacao"}},
 "mantidos": {"OK-DIV": {"fotos": []}, "SEM-FOTO": {"fotos": []}, "FORA": {}},
 "retirados": {"SEM-DECISAO": {"motivo": "premissa na consideração 12", "decisao": null}, "COM-DECISAO": {"motivo": "escala plotada", "decisao": "A31"}},
 "registros": []}
EOF
c=$(python3 "$SQ/scripts/analise-critica-crivo.py" "$cj" 2>/dev/null)
grep -q "OK-DIV" <<<"$c" && falha "crivo: a divergência com duas fontes do projeto deveria passar" || true
ne=$(grep -c '^ERRO' <<<"$c"); [ "$ne" -ge 6 ] && ok "crivo: $ne ERRO nos casos ruins, divergência boa passa" || falha "crivo: $ne ERRO (esperado ≥ 6)"

# 5. página de validação
PG="$OBRAP2/reports/prova-conectores-r01/pagina"
if [ -f "$PG/index.html" ]; then
  p=$("$PY" "$SQ/scripts/pagina-validacao-conferir.py" "$PG/index.html" "$PG/img/v" --processo s04,s22,s23 2>/dev/null | tail -1)
  grep -q "92 cartões · 92 OK" <<<"$p" && ok "página de validação: Obra P2 92 de 92" || falha "página de validação: $p"
else pula "página de validação: página do Obra P2 ausente"; fi

# 6. lições
l=$(python3 "$SQ/scripts/licoes.py" indice 2>/dev/null)
nr=$(grep -oP '^\d+(?= regras)' <<<"$l"); nc=$(grep -oP '\d+(?= categorias)' <<<"$l")
[ "${nr:-0}" -ge 747 ] && [ "${nc:-0}" -ge 61 ] && python3 "$SQ/scripts/licoes.py" buscar "página validação prova" | grep -q R61.4 \
  && ok "lições: $nr regras em $nc categorias; a busca acha o R61.4" || falha "lições: ${nr:-?} regras, ${nc:-?} categorias, ou a busca não achou o R61.4"

# 5b. sanidade T8: planilha com fórmula quebrada (#REF!) é ERRO
t8="$(mktemp -d)"
"$PY" - "$t8" <<'PYEOF'
import sys, openpyxl
wb = openpyxl.Workbook(); ws = wb.active; ws.title = 'LISTA DE MATERIAL · CONSOLIDADA'
ws.append(['Item', 'Descrição', 'Unid.', 'Qtde']); ws.append([1, 'Tubo PVC soldável 25 mm', 'm', '#REF!'])
wb.save(sys.argv[1] + '/Levantamento - Teste T8.xlsx')
PYEOF
"$PY" "$SQ/scripts/sanidade-texto.py" "$t8" 2>/dev/null | grep -q "ERRO T8" && ok "sanidade T8: acusa #REF! na planilha" || falha "sanidade T8: não acusou o #REF!"
rm -f "$t8/Levantamento - Teste T8.xlsx"; rmdir "$t8" 2>/dev/null

# 5b2. sanidade T9/T10 (Obra D EAP R03 → ConstrutoraC, 07/12/2026): bitola em aberto e quadro sem invólucro são ERRO; a peça certa passa
t9="$(mktemp -d)"
"$PY" - "$t9" <<'PYEOF'
import sys, openpyxl
wb = openpyxl.Workbook(); ws = wb.active; ws.title = 'LISTA GLOBAL'
ws.append(['Disciplina', 'Categoria', 'Especificação', 'Descrição', 'Unid.', 'Qtd.'])
for d in ['Joelho 45° SR (Ø a definir)', 'Quadro Q1P-CD1 — quadro de distribuição do condomínio (conjunto montado)',
          'Joelho 90º Esgoto Série Reforçada | PVC | 75mm',
          'Quadro de Distribuição de Embutir | PVC | 63x45,6x8,6cm (AxLxP), 3 linhas x 18 módulos DIN (54)']:
    ws.append(['HS', 'X', 'Conexão', d, 'un', 1])
wb.save(sys.argv[1] + '/EAP - Teste T9.xlsx')
PYEOF
s9=$("$PY" "$SQ/scripts/sanidade-texto.py" "$t9" --cadastro-cliente 2>/dev/null)
[ "$(grep -c 'ERRO T9' <<<"$s9")" = 1 ] && [ "$(grep -c 'ERRO T10' <<<"$s9")" = 1 ] \
  && ok "sanidade T9/T10: acusa Ø a definir e quadro sem invólucro, passa a peça de catálogo" || falha "sanidade T9/T10: $(head -1 <<<"$s9")"
rm -f "$t9/EAP - Teste T9.xlsx"; rmdir "$t9" 2>/dev/null

# 5b3. conferência de cadastro e mercado (R65.6): fora da série, descontinuada e combinação inexistente são acusadas; peça boa passa
tk="$(mktemp -d)"
"$PY" - "$tk" <<'PYEOF'
import sys, openpyxl
wb = openpyxl.Workbook(); ws = wb.active; ws.title = 'LISTA GLOBAL'
ws.append(['Disciplina', 'Categoria / Sistema', 'Especificação', 'Descrição', 'Unid.', 'Qtd.', 'Preço', 'Total', 'Ref. Origem'])
for c, d in [('TUBOS PVC ESGOTO', 'Tubo Esgoto Série Normal 25mm'), ('CPVC', 'Bucha de Redução Soldável | CPVC Aquatherm | 73x35mm'),
             ('CONEXÕES PVC ESGOTO', 'Junção Simples 100 x 40mm'), ('CONEXÕES PVC ESGOTO', 'Joelho 90º Esgoto Série Reforçada | PVC | 75mm'),
             ('GÁS', 'Tê de Redução (prensar) | PEX Multicamada para Gás | 32x20x32mm'),
             ('ELETRODUTOS', 'Eletroduto de PVC flexível corrugado Ø2" — embutido no piso'), ('ELETRODUTOS', 'Eletroduto corrugado PEAD Ø2" — embutido no piso'),
             ('PROTEÇÃO', 'Fusível HH 17,5 kV 31,5 A (IEC 60282-1)'),
             ('ESGOTO', 'Sifão de copo p/ pia e lavatório 1" - 2"'), ('ÁGUA FRIA', 'Válvula de Controle de Nível (boia) 3" — entrada da caixa'),
             ('ÁGUA FRIA', 'Cotovelo PEX 25 x 20 mm'), ('ELETRODUTOS', 'Eletroduto Corrugado Flexível Reforçado (Laranja) Ø1.1/2" (Prumada)'),
             ('CONEXÕES PVC ESGOTO', 'Redução Excêntrica SR 100 x 50mm'),
             ('ESGOTO', 'Sifão universal de PVC, sanfonado com copo, entrada 1" (aceita 7/8" a 1.1/2"), saída DN 50 — pia e lavatório'),
             ('ELETRODUTOS', 'Eletroduto corrugado de PEAD (tipo Kanalex), Ø1.1/2" — prumada'),
             ('ÁGUA FRIA', 'Tubo bainha para PEX DN 25: duto corrugado flexível de PEAD DN 40 (DI ≥ 30 mm)'),
             ('CONEXÕES PVC ESGOTO', 'Redução Excêntrica SR 100 x 75mm')]:
    ws.append(['HS', c, 'Conexão', d, 'un', 1, 1, 1, 'Levantamento X R00 · LISTA!A1'])
wb.save(sys.argv[1] + '/EAP - Teste K.xlsx')
PYEOF
sk=$("$PY" "$SQ/scripts/conferir-cadastro.py" "$tk/EAP - Teste K.xlsx" 2>/dev/null)
[ "$(grep -c '^K2 ' <<<"$sk")" = 1 ] && [ "$(grep -c '^K3 ' <<<"$sk")" = 1 ] && [ "$(grep -c '^K4 ' <<<"$sk")" = 7 ] && ! grep -q 'Série Reforçada | PVC | 75mm\|PEX Multicamada\|| Eletroduto corrugado PEAD\|| Fusível\|| Sifão universal\|| Eletroduto corrugado de PEAD\|| Tubo bainha para PEX\|| Redução Excêntrica SR 100 x 75mm' <<<"$sk" \
  && ok "conferência de cadastro: acusa esgoto 25, bucha 73x35, junção 100x40, corrugado de PVC de 2\" e 1.1/2\" laranja, sifão 1\"×2\", boia 3\", cotovelo PEX 25×20 e redução SR 100×50; passa joelho SR 75, tê PEX, PEAD, fusível 31,5 A e os substitutos" || falha "conferência de cadastro: $(head -1 <<<"$sk")"
rm -f "$tk/EAP - Teste K.xlsx"; rmdir "$tk" 2>/dev/null

# 5c. fase A (modelo de dados e catálogo): casos de ouro de 30/11/2026
SP="$SQ/data/projects"
if [ -d "$SP/construtora-i-obra-p/levantamento-obra-p2/r00/integracao/SAIDA-R01" ]; then
  r=$(python3 "$SQ/scripts/motor/catalogo.py" conferir "$SP/construtora-i-obra-p/levantamento-obra-p2/r00/integracao/SAIDA-R01" 2>/dev/null | tail -1)
  echo "$r" | grep -q "^857 descrições: 856 geradas iguais pelo catálogo, 1 com grafia diferente da oficial, 0 fora do catálogo" \
    && ok "catálogo: gera 856 das 857 descrições do Obra P2 R01 e lista a 1 diferença" || falha "catálogo: $r"
  python3 "$SQ/scripts/motor/modelo.py" validar item "$SP"/construtora-i-obra-p/levantamento-obra-p2/r00/*/itens.json \
    --contrato "$SP/construtora-i-obra-p/levantamento-obra-p2/r00/integracao/obra-integracao-r00.yaml" >/dev/null 2>&1 \
    && ok "modelo: os 2.114 itens do Obra P2 passam no esquema" || falha "modelo: itens do Obra P2 recusados"
else pula "fase A: Obra P2 ausente"; fi
if [ -d "$SP/obra-u/levantamento/r00/integracao/SAIDA-R01/entradas" ]; then
  r=$(python3 "$SQ/scripts/motor/modelo.py" validar item "$SP"/obra-u/levantamento/r00/integracao/SAIDA-R01/entradas/*/itens.json \
      --contrato "$SP/obra-u/levantamento/r00/integracao/obra-integracao-r00.yaml" 2>/dev/null | tail -1)
  echo "$r" | grep -q "12724 registros de item em 27 arquivos · 84 erros" \
    && ok "modelo: acusa os 84 itens do Obra U R01 fora do contrato (76 sem evidência, 8 sem prancha)" || falha "modelo Obra U: $r"
else pula "fase A: entradas do Obra U R01 ausentes"; fi

# 5d. fase B (motor de levantamento): o motor regera, item a item, os valores entregues (quantidade por coluna e preço)
if [ -d "$SP/construtora-i-obra-p/levantamento-obra-p2/r00/integracao/SAIDA-R01" ]; then
  r=$(python3 "$SQ/scripts/motor/provar.py" "$SQ/data/motor/obras/obra-p2-r01.yaml" "$SP/construtora-i-obra-p/levantamento-obra-p2/r00/integracao/SAIDA-R01" 2>&1 | tail -1)
  [ "$r" = "PROVA OK: o motor regera os valores entregues, item a item" ] && ok "motor: regera o Obra P2 R01 (7 planilhas com a de cabos, 857 itens, quantidade e preço ao centavo)" || falha "motor Obra P2 R01: $r"
else pula "motor: Obra P2 R01 ausente"; fi
if [ -f "$SQ/data/motor/obras/obrau-r01.yaml" ] && [ -d "$SP/obra-u/levantamento/r00/integracao/SAIDA-R01-PRECIFICADA" ]; then
  r=$(python3 "$SQ/scripts/motor/provar.py" "$SQ/data/motor/obras/obrau-r01.yaml" "$SP/obra-u/levantamento/r00/integracao/SAIDA-R01-PRECIFICADA" 2>&1 | tail -1)
  [ "$r" = "PROVA OK: o motor regera os valores entregues, item a item" ] && ok "motor: regera o Obra U R01" || falha "motor Obra U R01: $r"
else pula "motor: Obra U R01 ausente nesta máquina (ou sem camada)"; fi

# 5e. fase C (livro de correções): a R00 mais o livro dá as frentes da R01, o motor sobre elas dá a R01 entregue, e o placar
#     sai do livro (a base da R00 é a cópia de antes da R01, em data/projects/construtora-i-obra-p/motor-ouro/, fora do git)
LV="$SQ/data/motor/livros/obra-p2-r01.yaml"
if [ -d "$SP/construtora-i-obra-p/motor-ouro/antes-r01-20261126/frentes" ]; then
  python3 "$SQ/scripts/motor/livro.py" conferir "$LV" --final "$SP/construtora-i-obra-p/levantamento-obra-p2/r00" 2>&1 | tail -1 | grep -q "^LIVRO CONFERE" \
    && ok "livro: a R00 mais os 9 lotes e as 3 edições dá exatamente as frentes da R01" || falha "livro: não reconstrói as frentes da R01"
  python3 "$SQ/scripts/motor/livro.py" provar "$LV" --motor "$SQ/data/motor/obras/obra-p2-r01.yaml" \
    --entregue "$SP/construtora-i-obra-p/levantamento-obra-p2/r00/integracao/SAIDA-R01" 2>&1 | tail -1 | grep -q "^PROVA DO LIVRO OK" \
    && ok "livro: a R01 refeita pelo livro e pelo motor bate com a entregue item a item (7 planilhas)" || falha "livro: a R01 refeita não bate"
  python3 "$SQ/scripts/motor/livro.py" placar "$LV" --csv 2>&1 | tail -1 | grep -q "^PLACAR CONFERE" \
    && ok "livro: o placar sai do livro igual ao registrado (104 marcas; 22 cobradas na planilha, 13 na análise)" || falha "livro: placar diferente"
  python3 "$SQ/scripts/motor/provar.py" "$SQ/data/motor/obras/obra-p2-r00.yaml" "$SP/construtora-i-obra-p/levantamento-obra-p2/r00/integracao/SAIDA-R00" 2>&1 | tail -1 \
    | grep -q "^PROVA OK" && ok "motor: regera também o Obra P2 R00 (7 planilhas, 784 itens)" || falha "motor: Obra P2 R00 não bate"
else pula "fase C: a cópia da R00 (motor-ouro) não está nesta máquina"; fi

# 5f. fase E (esteira com memória): numa cópia temporária do Obra P2, só refaz a etapa cuja entrada mudou
r=$(python3 "$SQ/scripts/motor/teste_esteira.py" 2>&1 | tail -1)
case "$r" in "ESTEIRA OK"*) ok "esteira: só refaz o que mudou (4 rodadas na cópia do Obra P2)";; PULADO*) pula "esteira: Obra P2 ausente";; *) falha "esteira: $r";; esac

# 5g. fase D (cartões da análise como dados): o esquema e o crivo acusam o ruim e aceitam o bom (17 casos fixos)
python3 "$SQ/scripts/motor/cartoes/teste_cartoes.py" 2>&1 | tail -1 | grep -q "autoteste: OK" && ok "cartões: esquema e crivo nos 17 casos fixos" || falha "cartões: autoteste"

# 5h. fase D (cartões): a análise do Obra P2 R01 regerada dos cartões; sem a marca do operador o gerador para nas 2 retiradas
#     (URB-03, URB-06) e as lista como proposta; em rascunho sai com código 4 e o HTML-contrato é o da R01, byte a byte
if [ -f "$SQ/data/modelo/exemplos/obra-p2-r01-cartoes.json" ] && [ -f "$SP/construtora-i-obra-p/reports/analise-unica-r00/contrato.html" ]; then
  tc="$(mktemp -d)"
  "$PY" "$SQ/scripts/motor/cartoes/gerar.py" --cartoes "$SQ/data/modelo/exemplos/obra-p2-r01-cartoes.json" --config "$SQ/data/modelo/exemplos/obra-p2-r01-analise.yaml" \
    --saida "$tc/a" --sem-pdf >/dev/null 2>&1; c1=$?
  pr=$(python3 -c "import json;d=json.load(open('$tc/a/propostas_validacao.json'));print(','.join(sorted(x.get('origem') or x.get('id') for x in (d if isinstance(d,list) else d.get('propostas',[])))))" 2>/dev/null)
  "$PY" "$SQ/scripts/motor/cartoes/gerar.py" --cartoes "$SQ/data/modelo/exemplos/obra-p2-r01-cartoes.json" --config "$SQ/data/modelo/exemplos/obra-p2-r01-analise.yaml" \
    --saida "$tc/b" --sem-pdf --rascunho >/dev/null 2>&1; c2=$?
  cmp -s "$tc/b/contrato.html" "$SP/construtora-i-obra-p/reports/analise-unica-r00/contrato.html"; c3=$?
  rm -r "$tc"
  [ $c1 = 1 ] && [ "$pr" = "URB-03,URB-06" ] && [ $c2 = 4 ] && [ $c3 = 0 ] \
    && ok "cartões: a análise do Obra P2 R01 sai dos cartões (contrato idêntico); para nas 2 retiradas sem marca (URB-03, URB-06)" \
    || falha "cartões: sem rascunho $c1 (esperado 1), propostas «$pr», rascunho $c2 (esperado 4), contrato idêntico $c3 (esperado 0)"
else pula "cartões: exemplos ou contrato do Obra P2 ausentes"; fi

# 5i. fase B (planilha escrita): o motor ESCREVE as planilhas com fórmulas, o Excel as recalcula e a consolidada recalculada
#     é a entregue, item a item (só onde há Excel: Windows via PowerShell)
if command -v powershell.exe >/dev/null 2>&1 && [ -d "$SP/construtora-i-obra-p/levantamento-obra-p2/r00/integracao/SAIDA-R01" ]; then
  for caso in "obra-p2-r01|construtora-i-obra-p/levantamento-obra-p2/r00/integracao/SAIDA-R01|Obra P2 R01 (7 planilhas)" \
              "obrau-r01|obra-u/levantamento/r00/integracao/SAIDA-R01-PRECIFICADA|Obra U R01 (8 planilhas)"; do
    IFS='|' read -r cfgn entr rot <<<"$caso"
    [ -d "$SP/$entr" ] || { pula "planilha escrita $rot: entregue ausente nesta máquina"; continue; }
    te="$(mktemp -d)"
    r=$(python3 "$SQ/scripts/motor/escrever.py" "$SQ/data/motor/obras/$cfgn.yaml" --saida "$te" --excel --provar "$SP/$entr" 2>&1 | tail -1)
    rm -r "$te"
    case "$r" in "PROVA DA PLANILHA OK"*) ok "planilha escrita pelo motor e recalculada pelo Excel = entregue: $rot";; *) falha "planilha escrita $rot: $r";; esac
  done
else pula "planilha escrita: sem Excel nesta máquina"; fi

# 5j. escritor de bases: o motor escreve as planilhas NO MODELO DO CLIENTE (bases da ConstrutoraC, com a formatação delas), com os textos
#     do documento (considerações, menu, lista mestra); o Excel recalcula e a consolidada é a entregue, item a item; as abas são as
#     da entregue (o Dashboard só entra na comparação quando a camada tem motor.painel_de) e as três abas de texto da planilha escrita são as entregues, célula a célula
bases_caso() {   # rótulo · camada · entregue · pasta-modelo · --so (opcional)
  local rot="$1" cam="$2" ent="$3" mod="$4" so="${5:-}"
  if ! command -v powershell.exe >/dev/null 2>&1 || [ ! -d "$mod" ] || [ ! -d "$ent" ]; then pula "bases do cliente ($rot): sem Excel, sem as bases-modelo ou sem a entregue nesta máquina"; return; fi
  local tb; tb="$(mktemp -d)"
  local lg; lg="$(mktemp)"
  python3 "$SQ/scripts/motor/bases.py" "$cam" --saida "$tb" ${so:+--so "$so"} --excel --provar "$ent" >"$lg" 2>&1
  local r; r=$(grep -v '^[[:space:]]*$' "$lg" | tail -1)   # a mensagem do Excel termina em linha em branco: a última NÃO vazia
  local cauda; cauda=$( { grep -m1 -E 'Excel não recalculou|Error|PARADO|FALHOU' "$lg"; grep -v '^[[:space:]]*$' "$lg" | grep -v 'warn' | tail -3; } | cut -c1-200 | tr '\n' '|')
  rm -f "$lg"
  local ab; ab=$(python3 - "$tb" "$ent" "$SQ/scripts/motor" "$cam" <<'PYEOF'
import sys, os, glob, openpyxl
sys.path.insert(0, sys.argv[3]); import provar_textos as PT, levantamento as LV
painel = bool((LV.ler_config(sys.argv[4]).get('motor') or {}).get('painel_de'))   # com painel na camada, o Dashboard também é comparado
abas_ruins, cel, ruins = 0, 0, 0
for f in glob.glob(os.path.join(sys.argv[1], '*.xlsx')):
    e = os.path.join(sys.argv[2], os.path.basename(f))
    a = [n for n in openpyxl.load_workbook(f, read_only=True).sheetnames if painel or not n.startswith('Dashboard')]
    b = [n for n in openpyxl.load_workbook(e, read_only=True).sheetnames if painel or not n.startswith('Dashboard')]
    abas_ruins += a != b
    n, d = PT.comparar(f, e, [n for n in a if n.upper().startswith(('CONSIDERA', 'MENU', 'LISTA MESTRA'))]); cel += n; ruins += len(d)
print(abas_ruins, cel, ruins)
PYEOF
)
  for f in "$tb"/*.xlsx; do rm -f "$f"; done; rmdir "$tb" 2>/dev/null
  set -- $ab
  case "$r" in "PROVA DA BASE OK"*)
    if [ "${1:-x}" = "0" ] && [ "${3:-x}" = "0" ]; then ok "bases do cliente ($rot): Excel = entregue item a item, mesmas abas, textos $2 de $2 células"
    else falha "bases do cliente ($rot): valores OK; abas diferentes em ${1:-?} planilha(s), ${3:-?} de ${2:-?} células de texto diferentes"; fi;;
    *) falha "bases do cliente ($rot): ${cauda:-sem saída}";; esac
}
bases_caso "Obra P2 R01, 6 planilhas" "$SQ/data/motor/obras/obra-p2-r01.yaml" "$SP/construtora-i-obra-p/levantamento-obra-p2/r00/integracao/SAIDA-R01" \
  "$SP/construtora-i-obra-p/levantamento-obra-p2/r00/integracao/bases-modelo"
# Obra U: a aba do local sem itens fica (com o aviso) — o escritor só faz isso com o pedido local_vazio (pedido-bases-textos.md)
if grep -q "local_vazio" "$SQ/scripts/motor/bases.py"; then
  bases_caso "Obra U R01, 7 planilhas" "$SQ/data/motor/obras/obrau-r01.yaml" "$SP/obra-u/levantamento/r00/integracao/SAIDA-R01-PRECIFICADA" \
    "$SP/obra-u/levantamento/r00/integracao/bases/modelo" "ELE,AF,HS,LUM,IRR,PCI,FOT"
else pula "bases do cliente (Obra U R01): o bases.py ainda não mantém a aba do local sem itens (pedido local_vazio)"; fi
# 5k. textos do documento: considerações, menu e lista mestra escritos na base, célula a célula = a entregue (Obra P2 e Obra U)
for c in "obra-p2-r01:construtora-i-obra-p/levantamento-obra-p2/r00/integracao/SAIDA-R01:6 planilhas do Obra P2 R01" \
         "obrau-r01:obra-u/levantamento/r00/integracao/SAIDA-R01-PRECIFICADA:7 planilhas do Obra U R01"; do
  IFS=: read -r cam ent rot <<<"$c"
  if [ -d "$SP/$ent" ]; then
    r=$(python3 "$SQ/scripts/motor/provar_textos.py" "$SQ/data/motor/obras/$cam.yaml" "$SP/$ent" 2>&1 | tail -1)
    case "$r" in "PROVA DOS TEXTOS OK"*) ok "textos do documento: $rot iguais à entregue, célula a célula";; *) falha "textos do documento ($rot): $r";; esac
  else pula "textos do documento: $rot ausente"; fi
done

# 6b. memória que carrega (Onda 1): ativação sem o arquivo inteiro; núcleo com ids reais; pacote de preço começa por preço;
#     regras por fase instaladas; decisões do operador consultáveis
SKA="$RAIZ/.claude/skills/mvc-council-chief/SKILL.md"
if grep -q "Read the lessons-learned file" "$SQ/agents/council-chief.md" "$SKA" 2>/dev/null; then
  falha "ativação: ainda manda ler o lessons-learned inteiro (para na Categoria 26)"
elif grep -q "licoes-nucleo.md" "$SQ/agents/council-chief.md" && grep -q "licoes-nucleo.md" "$SKA"; then
  ok "ativação: núcleo + licoes.py no lugar do arquivo inteiro"
else falha "ativação: a skill ou o agente não manda ler o data/licoes-nucleo.md"; fi
nn=$(python3 - "$SQ" <<'PYEOF'
import re,json,sys
sq=sys.argv[1]; t=open(f'{sq}/data/licoes-nucleo.md',encoding='utf8').read()
ids=set(re.findall(r'\bR\d+\.\d+\b',t)); idx={r['id'] for r in json.load(open(f'{sq}/data/licoes-indice.json',encoding='utf8'))}
print(len(ids), len(ids-idx))
PYEOF
)
read -r nids nfalta <<<"$nn"
[ "${nfalta:-1}" = "0" ] && [ "${nids:-0}" -ge 25 ] && ok "núcleo: $nids ids, todos existem" || falha "núcleo: ${nids:-?} ids, ${nfalta:-?} inexistentes"
python3 "$SQ/scripts/licoes.py" pacote --fase preco --max 1 | grep -qiE "pre[çc]o" && ok "pacote de preço começa por regra de preço" || falha "pacote de preço não começa por regra de preço"
nreg=$(ls "$RAIZ/.claude/rules"/mep-licoes-*.md 2>/dev/null | wc -l); [ "$nreg" -ge 14 ] && ok "regras por fase: $nreg arquivos em .claude/rules" || falha "regras por fase: $nreg arquivos (esperado ≥ 14)"
python3 "$SQ/scripts/licoes.py" decisoes "bainha" | grep -q "BAINHA" && ok "decisões do operador: a busca acha a dos tubos bainha" || falha "decisões do operador: busca vazia"

# 6b2. pacote por disciplina: nome de comando (hvac, pci-gas, viario, telecom) e disciplina sem regra na fase (spda) não voltam
#      vazios, e o pacote traz as regras gerais da fase junto com as da disciplina
pv=""; for d in hvac pci-gas spda telecom viario; do n=$(python3 "$SQ/scripts/licoes.py" pacote --fase levantamento --disciplina $d --max 20 2>/dev/null | grep -c '^- '); [ "$n" -ge 20 ] || pv="$pv $d=$n"; done
[ -z "$pv" ] && ok "pacote por disciplina: hvac, pci-gas, spda, telecom e viario com 20 regras cada" || falha "pacote por disciplina curto:$pv"

# 6c. placar: o arquivo existe e a ferramenta lê
python3 "$SQ/scripts/placar.py" ver 2>/dev/null | grep -q "Obra P2 R00" && ok "placar: linha de base do Obra P2 R00 registrada" || falha "placar: linha de base ausente"

# 6d. todos os scripts da squad compilam (pega erro de sintaxe antes de uma frente tropeçar nele)
nc=0; for f in "$SQ"/scripts/*.py; do python3 -m py_compile "$f" 2>/dev/null || { nc=$((nc+1)); echo "        não compila: $(basename "$f")"; }; done
[ $nc = 0 ] && ok "scripts: todos compilam ($(ls "$SQ"/scripts/*.py | wc -l))" || falha "scripts: $nc não compilam"

# 6e. portão: aprova a R01 final do Obra P2 e reprova a R00 (selos de teste vão para uma pasta temporária e somem)
if [ -d "$R01" ] && [ -d "$R00" ]; then
  tmpo="teste-regressao-$$"; mkdir -p "$SQ/data/projects/$tmpo"
  ac2="$(mktemp)"; printf 'alvenaria ou pré-moldada\n' > "$ac2"
  "$PY" "$SQ/scripts/portao.py" --obra "$tmpo" --revisao R01 --planilhas "$R01" --aceitos "$ac2" \
    --recontagem "$OBRAP2/revisao-operador-r00/sanidade/conferencia_valor_A.md" >/dev/null 2>&1; a1=$?
  "$PY" "$SQ/scripts/portao.py" --obra "$tmpo" --revisao R00 --planilhas "$R00" >/dev/null 2>&1; a0=$?
  rm -f "$SQ/data/projects/$tmpo/portao/"*.json; rmdir "$SQ/data/projects/$tmpo/portao" "$SQ/data/projects/$tmpo" 2>/dev/null
  [ $a1 = 0 ] && [ $a0 = 1 ] && ok "portão: aprova a R01 final do Obra P2 e reprova a R00" || falha "portão: R01 → $a1 (esperado 0), R00 → $a0 (esperado 1)"
else pula "portão: planilhas do Obra P2 ausentes"; fi

# 7. referências: arquivos e comandos citados existem, config em dia, skill × agente sem deriva
python3 "$SQ/scripts/referencias.py" >/tmp/regr_ref.$$ 2>&1 && ok "referências: $(tail -1 /tmp/regr_ref.$$)" || { falha "referências: $(tail -1 /tmp/regr_ref.$$)"; head -20 /tmp/regr_ref.$$; }

rm -f /tmp/regr_tag.$$ /tmp/regr_via.$$ /tmp/regr_ref.$$
[ $falhou = 0 ] && echo "REGRESSÃO OK" || echo "REGRESSÃO FALHOU"
exit $falhou
