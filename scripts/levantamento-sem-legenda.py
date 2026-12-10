"""Dor 5 — símbolos da planta FORA da legenda (ou desenhados diferente): agrupa, conta e monta o mosaico para rotular.

Entrada: as saídas do `levantamento-simbolos.py` (campo `sem_legenda`) de várias pranchas do MESMO projetista.
1. Agrupa por forma (assinatura: traços inteiros no nó + código SHX encostado; mesma régua f1 do C4, 8 orientações).
2. Conta repetições por prancha e gera o MOSAICO numerado X01, X02… (símbolo desenhado + recorte da prancha).
3. Escreve a proposta YAML: `X01: {tipo: null, altura: null, exemplos: [...], assinatura: {...}}`. O agente rotula
   UMA vez por projetista (tipo com prefixo da família: quadro_, luz_, interruptor_, tomada_; ou `ignorar_…`) e cola as
   entradas no `legenda-<projetista>.yaml`. Na próxima rodada o `levantamento-simbolos.py` usa essas entradas como
   modelos (o nó casado ganha tipo/altura do rótulo).

Uso: python levantamento-sem-legenda.py s011.json s012.json … --mosaico sem-legenda.png --proposta x.yaml
       [--legenda legenda.yaml (numera depois dos X que já existem)] [--limiar 0.80]
"""
import argparse, json, pathlib, sys
import yaml, pymupdf
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from simbolos_assinatura import compara, desenho_da_assinatura  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("saidas", nargs="+")
ap.add_argument("--mosaico", required=True); ap.add_argument("--proposta", required=True)
ap.add_argument("--legenda"); ap.add_argument("--limiar", type=float, default=0.80)
a = ap.parse_args()

itens = []                                   # (prancha, nó, assinatura, pdf)
for arq in a.saidas:
    for vista, d in json.load(open(arq)).items():
        for x in d.get("sem_legenda", []):
            itens.append({"prancha": pathlib.Path(arq).stem, "vista": vista, "no": x["no"], "sig": x["assinatura"],
                          "achados": x.get("tipos_achados", []), "pdf": d.get("pdf")})

grupos = []                                  # o 1º membro é o representante
for it in itens:
    esc, g = max(((compara(g[0]["sig"], it["sig"]), g) for g in grupos), default=(0.0, None), key=lambda t: t[0])
    if g is not None and esc >= a.limiar: g.append(it)
    else: grupos.append([it])
grupos.sort(key=lambda g: (-len(g), g[0]["prancha"], g[0]["no"]))

rot = (yaml.safe_load(open(a.legenda)) or {}) if a.legenda else {}
n0 = max([int(str(k)[1:]) for k in rot if str(k).startswith("X") and str(k)[1:].isdigit()], default=0)
proposta, tiles = {}, []
for i, g in enumerate(grupos):
    xid = f"X{n0 + i + 1:02d}"; rep = g[0]
    cont = {}
    for it in g: cont[it["prancha"]] = cont.get(it["prancha"], 0) + 1
    proposta[xid] = {"tipo": None, "altura": None, "exemplos": [f"{it['prancha']}:{it['no']}" for it in g],
                     "achado_na_legenda": rep["achados"] or None, "assinatura": rep["sig"]}
    # tile: assinatura desenhada (o que o motor compara) + recorte da prancha em volta (contexto para o agente)
    sim = Image.fromarray(desenho_da_assinatura(rep["sig"]))
    ctx = None
    if rep["pdf"] and pathlib.Path(rep["pdf"]).exists():
        r = rep["sig"]["rect"]; m = max(12.0, 1.5 * rep["sig"]["tam"])
        page = pymupdf.open(rep["pdf"])[0]
        R = pymupdf.Rect(r[0] - m, r[1] - m, r[2] + m, r[3] + m) * page.rotation_matrix; R.normalize()
        pix = page.get_pixmap(dpi=200, clip=R)
        ctx = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
        if max(ctx.size) > 260: ctx.thumbnail((260, 260))
    W = 8 + sim.width + 8 + (ctx.width if ctx else 0) + 8; H = 30 + max(sim.height, ctx.height if ctx else 0) + 6
    t = Image.new("RGB", (max(W, 300), H), "white"); dr = ImageDraw.Draw(t); fonte = ImageFont.load_default(size=11)
    dr.text((4, 2), f"{xid}  n={len(g)}  " + "  ".join(f"{p}:{c}" for p, c in sorted(cont.items())), fill=(200, 0, 0), font=fonte)
    dr.text((4, 15), ("legenda: " + ",".join(rep["achados"]) if rep["achados"] else "fora da legenda") +
            f"  | ex.: {rep['prancha']}:{rep['no']}", fill=(60, 60, 60), font=fonte)
    t.paste(sim, (8, 30))
    if ctx: t.paste(ctx, (8 + sim.width + 8, 30))
    dr.rectangle([0, 0, t.width - 1, t.height - 1], outline=(180, 180, 180))
    tiles.append(t)

if tiles:
    cols = 2; Wc = max(t.width for t in tiles)
    rows = [tiles[i:i + cols] for i in range(0, len(tiles), cols)]
    M = Image.new("RGB", (Wc * cols, sum(max(t.height for t in r) + 4 for r in rows)), "white"); y = 0
    for r in rows:
        for j, t in enumerate(r): M.paste(t, (j * Wc, y))
        y += max(t.height for t in r) + 4
    M.save(a.mosaico)


class _Flow(yaml.SafeDumper):               # assinatura em linha (YAML legível: 1 traço por linha)
    pass


def _lista(d, v):
    plano = all(not isinstance(x, (list, dict)) for x in v)
    return d.represent_sequence("tag:yaml.org,2002:seq", v, flow_style=plano)


def _dic(d, v):
    return d.represent_mapping("tag:yaml.org,2002:map", v, flow_style="items" in v)


_Flow.add_representer(list, _lista); _Flow.add_representer(dict, _dic)
with open(a.proposta, "w") as f:
    f.write("# Proposta gerada por levantamento-sem-legenda.py — rotular `tipo` (prefixo da família: quadro_, luz_,\n"
            "# interruptor_, tomada_; ou ignorar_…) e `altura`, e colar no legenda-<projetista>.yaml. Leitura do agente.\n")
    yaml.dump(proposta, f, Dumper=_Flow, allow_unicode=True, sort_keys=False, width=200)
print(f"{len(itens)} símbolo(s) sem legenda em {len(a.saidas)} saída(s) → {len(grupos)} forma(s):")
for xid, p in proposta.items(): print(f"  {xid}: n={len(p['exemplos'])} {p['exemplos']} legenda={p['achado_na_legenda']}")
