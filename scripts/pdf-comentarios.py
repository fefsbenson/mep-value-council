# -*- coding: utf-8 -*-
"""Lê os comentários que o operador fez num PDF (marcações e notas) e lista página, tipo, texto do comentário e trecho marcado.
Uso: python scripts/pdf-comentarios.py ARQUIVO.pdf [--json SAIDA.json]
Notas vazias e marcações sem texto aparecem como "(sem texto)": costumam ser cliques acidentais; dizer isso ao operador.
A última linha informa até que página há comentário (o operador pode não ter lido o resto)."""
import json, sys
import pymupdf

arq = sys.argv[1]
d = pymupdf.open(arq)
out = []
for i, pg in enumerate(d, 1):
    for a in pg.annots() or []:
        tipo = a.type[1]
        txt = ""
        try:
            v = a.vertices
            if v and tipo in ("Highlight", "Underline", "StrikeOut", "Squiggly"):
                for k in range(0, len(v), 4):
                    txt += pg.get_text("text", clip=pymupdf.Quad(v[k:k + 4]).rect + (-1, -1, 1, 1)).strip() + " "
            else:
                txt = pg.get_text("text", clip=a.rect + (-2, -2, 2, 2)).strip()
        except Exception as e:
            txt = f"(erro ao ler o trecho: {e})"
        out.append({"pag": i, "tipo": tipo, "comentario": (a.info.get("content") or "").strip(), "autor": a.info.get("title", ""),
                    "trecho": " ".join(txt.split())[:700]})
com = [o for o in out if o["comentario"]]
for n, o in enumerate(com, 1):
    print(f"#{n} · p.{o['pag']} · {o['tipo']}\n   COMENTÁRIO: {o['comentario']}\n   TRECHO: {o['trecho'][:400]}\n")
vaz = [o for o in out if not o["comentario"]]
print(f"{len(com)} comentários com texto · {len(vaz)} sem texto (páginas {sorted({o['pag'] for o in vaz})}) · "
      f"última página comentada: {max([o['pag'] for o in out] or [0])} de {d.page_count}")
if "--json" in sys.argv:
    json.dump(out, open(sys.argv[sys.argv.index("--json") + 1], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
