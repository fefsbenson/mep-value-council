# -*- coding: utf-8 -*-
"""Valida o JSON dos cartões da análise crítica contra data/modelo/cartao.schema.json e confere o que o esquema não alcança.

O arquivo é {"obra", "documento", "revisao", "cartoes": [cartão, ...]}; cada cartão segue o esquema (um elemento). O cartão
retirado fica na mesma lista, com decisao.acao = "retira", a marca do operador e o motivo: ele não vai ao documento, mas o
crivo precisa vê-lo (R61.2: retirada sem marca do operador é ERRO e volta como proposta na página de validação).

Conferências além do esquema (o esquema não sabe ordem nem disco):
  - id único; cartão mantido com o prefixo da disciplina (AC-ELE-NN na disciplina ELE);
  - numeração em sequência em cada disciplina (01, 02...), na ordem do arquivo, e a ordem do efeito (bloqueia → imprecisão →
    confirmação → sem efeito): o documento lista primeiro o que bloqueia (R37.9);
  - recorte existe no disco; recorte com menos de 1.600 px de largura sai como AVISO (régua do recorte, R61.4; o recorte novo
    sai de scripts/motor/cartoes/recorte.py, que já recusa menos que isso);
  - citação literal presente no texto do cartão ou na legenda de um recorte (senão a citação não prova a frase, R58.5): AVISO;
  - recorte com «regiao» null (herdado sem a janela registrada): AVISO.

Validador: usa o pacote jsonschema quando ele existe no Python que roda; senão, um validador interno com as palavras-chave que
o esquema usa (type, required, properties, additionalProperties, enum, const, pattern, minLength, minItems, maxItems, items,
uniqueItems, minimum, oneOf, allOf, if/then/else, not, contains/minContains). A regressão roda os dois e compara.

Uso:  python scripts/motor/cartoes/esquema.py CARTOES.json [--base RAIZ]   (sai com 1 se houver ERRO)
"""
import importlib.util
import json
import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
SQ = os.path.abspath(os.path.join(AQUI, "..", "..", ".."))
ESQUEMA = os.path.join(SQ, "data", "modelo", "cartao.schema.json")
CRIVO_PY = os.path.join(SQ, "scripts", "analise-critica-crivo.py")
PESO = {"bloqueia": 0, "imprecisao": 1, "confirmacao": 2, "sem_efeito": 3}
REGUA_PX = 1600


# ─────────────────────────────────────────────── validador interno (subconjunto do draft 2020-12 que o esquema usa)
_TIPOS = {"object": dict, "array": list, "string": str, "boolean": bool, "null": type(None)}


def _tipo_ok(v, t):
    if isinstance(t, list):
        return any(_tipo_ok(v, x) for x in t)
    if t == "integer":
        return isinstance(v, int) and not isinstance(v, bool)
    if t == "number":
        return isinstance(v, (int, float)) and not isinstance(v, bool)
    return isinstance(v, _TIPOS[t])


def _validar(v, s, caminho="", erros=None):
    erros = [] if erros is None else erros
    if s is True or not s:
        return erros
    ini = len(erros)
    if "type" in s and not _tipo_ok(v, s["type"]):
        erros.append(f"{caminho or '/'}: tipo {type(v).__name__}, esperado {s['type']}")
        return erros
    if "const" in s and v != s["const"]:
        erros.append(f"{caminho}: {v!r} diferente de {s['const']!r}")
    if "enum" in s and v not in s["enum"]:
        erros.append(f"{caminho}: {v!r} fora de {s['enum']}")
    if isinstance(v, str):
        if len(v) < s.get("minLength", 0):
            erros.append(f"{caminho}: texto com menos de {s['minLength']} caracteres")
        if "pattern" in s and not re.search(s["pattern"], v):
            erros.append(f"{caminho}: «{v[:60]}» não casa com {s['pattern']}")
    if isinstance(v, (int, float)) and not isinstance(v, bool) and "minimum" in s and v < s["minimum"]:
        erros.append(f"{caminho}: {v} menor que {s['minimum']}")
    if isinstance(v, list):
        if len(v) < s.get("minItems", 0):
            erros.append(f"{caminho}: {len(v)} itens, mínimo {s['minItems']}")
        if "maxItems" in s and len(v) > s["maxItems"]:
            erros.append(f"{caminho}: {len(v)} itens, máximo {s['maxItems']}")
        if s.get("uniqueItems") and len({json.dumps(x, sort_keys=True) for x in v}) < len(v):
            erros.append(f"{caminho}: itens repetidos")
        if "items" in s:
            for i, x in enumerate(v):
                _validar(x, s["items"], f"{caminho}/{i}", erros)
        if "contains" in s:
            n = sum(1 for x in v if not _validar(x, s["contains"], "", []))
            if n < s.get("minContains", 1):
                erros.append(f"{caminho}: só {n} item(ns) atendem «contains», mínimo {s.get('minContains', 1)}")
    if isinstance(v, dict):
        for k in s.get("required", []):
            if k not in v:
                erros.append(f"{caminho}/{k}: obrigatório")
        props = s.get("properties", {})
        for k, x in v.items():
            if k in props:
                _validar(x, props[k], f"{caminho}/{k}", erros)
            elif s.get("additionalProperties") is False:
                erros.append(f"{caminho}/{k}: campo fora do esquema")
    for sub in s.get("allOf", []):
        _validar(v, sub, caminho, erros)
    if "oneOf" in s:
        ok = sum(1 for sub in s["oneOf"] if not _validar(v, sub, caminho, []))
        if ok != 1:
            erros.append(f"{caminho}: {ok} alternativas do oneOf servem (deve ser 1)")
    if "not" in s and not _validar(v, s["not"], caminho, []):
        erros.append(f"{caminho}: casa com o que «not» proíbe")
    if "if" in s:
        if not _validar(v, s["if"], caminho, []):
            if "then" in s:
                _validar(v, s["then"], caminho, erros)
        elif "else" in s:
            _validar(v, s["else"], caminho, erros)
    return erros


def esquema():
    return json.load(open(ESQUEMA, encoding="utf-8"))


def validar_cartao(c, s=None, motor="auto"):
    """Lista de erros do esquema para um cartão. motor: auto (jsonschema se houver), jsonschema ou interno."""
    s = s or esquema()
    if motor in ("auto", "jsonschema"):
        try:
            import jsonschema
            return [f"/{'/'.join(str(p) for p in e.absolute_path)}: {e.message[:200]}"
                    for e in jsonschema.Draft202012Validator(s).iter_errors(c)]
        except ImportError:
            if motor == "jsonschema":
                raise
    return _validar(c, s)


# ─────────────────────────────────────────────── carga e conferências
def carregar(caminho):
    d = json.load(open(caminho, encoding="utf-8"))
    assert isinstance(d, dict) and isinstance(d.get("cartoes"), list), "o arquivo precisa de uma lista «cartoes»"
    return d


def resolver(caminho, base):
    return caminho if os.path.isabs(caminho) else os.path.join(base, caminho)


def mantidos(doc):
    return [c for c in doc["cartoes"] if c["decisao"]["acao"] != "retira"]


def retirados(doc):
    return [c for c in doc["cartoes"] if c["decisao"]["acao"] == "retira"]


def conferir(doc, base=SQ, motor="auto", ler_imagens=True):
    """(erros, avisos, erros_retirados) do arquivo inteiro: esquema de cada cartão + conferências de ordem, disco e citação.
    erros_retirados = erros de esquema de cartão retirado (ex.: retirada sem a marca do operador). Eles não mudam o documento:
    o gerador os leva à página de validação como proposta e só segue com --rascunho."""
    erros, avisos, e_ret = [], [], []
    s = esquema()
    vistos = set()
    for i, c in enumerate(doc["cartoes"]):
        cid = c.get("id", f"#{i}")
        alvo = e_ret if (c.get("decisao") or {}).get("acao") == "retira" else erros
        for e in validar_cartao(c, s, motor):
            alvo.append(f"{cid}: esquema {e}")
        if cid in vistos:
            erros.append(f"{cid}: id repetido")
        vistos.add(cid)
    if erros:
        return erros, avisos, e_ret
    ms = mantidos(doc)
    por_disc = {}
    for c in ms:
        if not c["id"].startswith(f"AC-{c['disciplina']}-"):
            erros.append(f"{c['id']}: o código não é da disciplina {c['disciplina']}")
        por_disc.setdefault(c["disciplina"], []).append(c)
    for d, cs in por_disc.items():
        nums = [int(c["id"].rsplit("-", 1)[1]) for c in cs]
        if nums != list(range(1, len(cs) + 1)):
            erros.append(f"disciplina {d}: códigos fora de sequência na ordem do arquivo {nums}")
        pesos = [PESO[c["efeito_levantamento"]["classe"]] for c in cs]
        if pesos != sorted(pesos):
            erros.append(f"disciplina {d}: a ordem precisa ser bloqueia → imprecisão → confirmação → sem efeito "
                         f"({[c['id'] + ':' + c['efeito_levantamento']['classe'] for c in cs]})")
    for c in ms:
        texto = " ".join([c["titulo"], *c["texto"].values(), c["efeito_levantamento"]["texto"]] +
                         [r["legenda"] for r in c["prova"]["recortes"]])
        plano = re.sub(r"\s+", " ", texto)
        for ci in c["prova"]["citacoes"]:
            if re.sub(r"\s+", " ", ci["texto"]) not in plano:
                avisos.append(f"{c['id']}: citação «{ci['texto'][:50]}» não aparece no texto nem nas legendas")
        for r in c["prova"]["recortes"]:
            p = resolver(r["caminho"], base)
            if not os.path.exists(p):
                erros.append(f"{c['id']}: recorte não encontrado {r['caminho']}")
                continue
            if r.get("regiao") is None:
                avisos.append(f"{c['id']}: recorte sem a janela registrada (herdado) {os.path.basename(p)}")
            if ler_imagens:
                from PIL import Image
                with Image.open(p) as im:
                    if im.width < REGUA_PX:
                        avisos.append(f"{c['id']}: recorte com {im.width} px de largura, abaixo da régua de {REGUA_PX} px "
                                      f"({os.path.basename(p)})")
    return erros, avisos, e_ret


# ─────────────────────────────────────────────── crivo (scripts/analise-critica-crivo.py, importado, nunca copiado)
def modulo_crivo():
    spec = importlib.util.spec_from_file_location("analise_critica_crivo", CRIVO_PY)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def entrada_crivo(doc):
    """crivo, mantidos, retirados e registros no formato de analise-critica-crivo.conferir. A chave é o id do cartão."""
    crivo, mant, ret, regs = {}, {}, {}, set()
    for c in mantidos(doc):
        r = dict(c["crivo"])
        r["fontes"] = [f"{f['tipo']}: {f['documento']}" for f in c.get("fontes", [])]
        crivo[c["id"]] = r
        mant[c["id"]] = {"fotos": [x["caminho"] for x in c["prova"]["recortes"]]}
    for c in retirados(doc):
        ret[c["id"]] = {"motivo": c.get("motivo", ""), "decisao": c["decisao"].get("marca")}
        if c.get("registro_retirada"):
            regs.add(c["id"])
    return crivo, mant, ret, regs


def rodar_crivo(doc):
    """(erros_mantidos, erros_retirados, avisos). Erro de retirado é o que não muda o documento: vai à página de validação."""
    m = modulo_crivo()
    crivo, mant, ret, regs = entrada_crivo(doc)
    erros, avisos = m.conferir(crivo, mant, ret, regs)
    ids_ret = set(ret)
    e_ret = [e for e in erros if e.split(":", 1)[0] in ids_ret]
    e_man = [e for e in erros if e not in e_ret]
    return e_man, e_ret, avisos


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        sys.exit(__doc__)
    base = sys.argv[sys.argv.index("--base") + 1] if "--base" in sys.argv else SQ
    doc = carregar(sys.argv[1])
    erros, avisos, e_ret = conferir(doc, base)
    for a in avisos:
        print("aviso", a)
    for e in e_ret:
        print("ERRO  (retirado)", e)
    for e in erros:
        print("ERRO ", e)
    ms, rs = mantidos(doc), retirados(doc)
    print(f"{len(ms)} mantidos · {len(rs)} retirados · {len(erros) + len(e_ret)} ERRO ({len(e_ret)} em retirado) · {len(avisos)} aviso")
    sys.exit(1 if erros or e_ret else 0)


if __name__ == "__main__":
    main()
