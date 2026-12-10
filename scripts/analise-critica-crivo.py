"""Crivo da análise crítica: o que pode e o que não pode virar cartão (R58.1–R58.5 Obra U; R59.3, R59.4 e R61.2 Obra P2; nov/2026).

Duas lições do mesmo projeto, em sentidos opostos:
  - R00: o operador mandou tirar 50 cartões que não eram falha de projeto ("coisas muito óbvias") — escopo que não é nosso,
    premissa nossa tratada como dúvida, outra disciplina, falta apontada sem ler legenda e planta, cosmético sem efeito.
  - R01: a squad refiltrou por conta própria e tirou mais 51; o operador mandou voltar 19 (43 %). Quase todos eram o PROJETO
    SE CONTRADIZENDO: diâmetro diferente entre planta, detalhe e esquema; remissão à folha errada; diâmetro não escrito; lista
    que não existe; base de arquitetura do legal no lugar do executivo. A premissa que o levantamento adotou NÃO apaga a
    divergência: ela vai na consideração da planilha E o item fica na análise como confirmação, para o projetista corrigir.

Cada cartão mantido responde às 4 perguntas (escopo, falha, leitura, efeito) e tem um tipo:
  falta_no_desenho   → exige imagem da legenda e da planta que provam a ausência (o extintor "faltando" estava na hidráulica);
  documento_ausente  → exige a prova: a remissão no desenho e a ausência na lista mestra;
  divergencia        → o projeto diz duas coisas diferentes sobre a mesma peça ou trecho (fica, mesmo resolvida por premissa);
  especificacao      → a especificação está incompleta para comprar.
O efeito diz o que muda: material comprado, execução, ou compatibilização (o projetista precisa corrigir o documento).

Cartão retirado:
  - só sai com a marca do operador (campo "decisao", ex.: "A07" ou "r23"). Retirada por conta própria é PROPOSTA: vai à página
    de validação como "tirar (recomendado) / manter", nunca some do documento sem ele ver;
  - motivo que promete registro ("premissa na consideração 12") só passa se o registro existir.

Uso como módulo:   from analise_critica_crivo import conferir   (copiar para fontes/ do relatório ou importar pelo caminho)
Uso pela linha:    python scripts/analise-critica-crivo.py crivo.json
  crivo.json = {"crivo": {origem: {escopo, falha, leitura, efeito, tipo, prova?, fontes?: ["planta 301", "detalhe 109"]}},
                "mantidos": {origem: {"fotos": [...]}},
                "retirados": {origem: {"motivo": "...", "decisao": "A07" | null}},
                "registros": ["origem com consideração ou premissa", ...]}
Sai com código 1 se houver erro. Implementação de origem: data/projects/construtora-i-obra-p/reports/analise-unica-r00/fontes/crivo.py."""
import json
import re
import sys

TIPOS = {"falta_no_desenho", "documento_ausente", "divergencia", "especificacao"}


def _vazio(t):
    return not t or not str(t).strip()


def conferir(crivo, mantidos, retirados=None, registros=()):
    erros, avisos = [], []
    for o, c in mantidos.items():
        r = crivo.get(o)
        if not r:
            erros.append(f"{o}: cartão mantido sem crivo (escopo, falha, leitura, efeito, tipo)")
            continue
        for k in ("escopo", "falha", "leitura", "efeito"):
            if _vazio(r.get(k)):
                erros.append(f"{o}: crivo sem resposta para «{k}»")
        if not str(r.get("escopo", "")).lower().startswith("sim"):
            erros.append(f"{o}: fora do nosso escopo não é item da análise (infraestrutura seca e dispositivos; cabeamento e central "
                         f"que o projeto não traz não são falha)")
        if not re.match(r"(?i)falha|diverg", str(r.get("falha", ""))):
            erros.append(f"{o}: premissa nossa ou escolha legítima do projetista não é item da análise (falha = «{r.get('falha')}»)")
        if not re.match(r"(?i)(material|execu[çc][ãa]o|compatibiliza)", str(r.get("efeito", ""))):
            erros.append(f"{o}: o efeito precisa dizer o que muda no material, na execução ou na compatibilização; «sem efeito» não passa")
        if r.get("tipo") not in TIPOS:
            erros.append(f"{o}: tipo «{r.get('tipo')}» fora de {sorted(TIPOS)}")
        if r.get("tipo") == "falta_no_desenho" and not c.get("fotos"):
            erros.append(f"{o}: «falta no desenho» sem a imagem da legenda e da planta que provam a ausência")
        if r.get("tipo") == "documento_ausente" and _vazio(r.get("prova")):
            erros.append(f"{o}: «documento ausente» sem a prova (remissão no desenho + ausência na lista mestra)")
        # R58.2 + R61.2 (régua única, Obra U × Obra P2, 30/11/2026): a divergência que FICA é entre documentos construtivos do
        # projeto (planta, corte, detalhe, esquema, diagrama, memorial). Lista de materiais do projetista × desenho NÃO vira
        # cartão: o levantamento é nosso e a lista é só conferência interna.
        fontes = [str(f).lower() for f in (r.get("fontes") or [])]
        if r.get("tipo") == "divergencia" and fontes and all(re.search(r"lista|bom|quantitativo do projetista", f) for f in fontes):
            erros.append(f"{o}: divergência só entre a lista de materiais do projetista e o desenho não é item da análise (R58.2)")
        if r.get("tipo") == "divergencia" and fontes and len(set(fontes)) < 2:
            erros.append(f"{o}: divergência precisa de dois documentos do projeto que digam coisas diferentes (fontes = {fontes})")
    sobra = sorted(set(crivo) - set(mantidos))
    if sobra:
        avisos.append(f"crivo de cartão que não está no documento: {sobra}")
    for o, x in (retirados or {}).items():
        mot = str(x.get("motivo", ""))
        if _vazio(x.get("decisao")):
            erros.append(f"{o}: retirado sem a marca do operador — retirada por conta própria é proposta (página de validação), não ato")
        if re.search(r"(?i)na considera|premissa", mot) and o not in registros:
            erros.append(f"{o}: retirado com motivo «{mot[:80]}», mas o registro prometido não existe em consideração nem premissa")
    return erros, avisos


def main():
    if len(sys.argv) != 2 or sys.argv[1] in ("-h", "--help"):
        sys.exit(__doc__)
    d = json.load(open(sys.argv[1], encoding="utf-8"))
    erros, avisos = conferir(d.get("crivo", {}), d.get("mantidos", {}), d.get("retirados", {}), set(d.get("registros", [])))
    for a in avisos:
        print("aviso", a)
    for e in erros:
        print("ERRO", e)
    print(f"{len(d.get('mantidos', {}))} mantidos · {len(d.get('retirados', {}))} retirados · {len(erros)} ERRO · {len(avisos)} aviso")
    sys.exit(1 if erros else 0)


if __name__ == "__main__":
    main()
