"""Extrai as anotações do operador de um PDF revisado (destaques, comentários, tinta, caixas de texto).

Para cada anotação, grava: página, tipo, comentário literal, texto marcado por baixo, o código do cartão mais próximo acima
(AC-, RE-, NL-, PR-, DC-, N-, R2-) e um recorte de contexto. Assim cada anotação vira uma linha rastreável de decisão, e
nenhuma se perde. Origem: Obra U, 26/11/2026, com 56 anotações na análise crítica e 5 no relatório de reengenharias
(Categoria 58).

Uso: python scripts/pdf-anotacoes-extrair.py PDF_ANOTADO PASTA_SAIDA
Saída: PASTA_SAIDA/anotacoes.json e PASTA_SAIDA/recortes/pNNN_NNN.png. Requer PyMuPDF (pymupdf)."""
import sys, json, os, pymupdf
pdf, out = sys.argv[1], sys.argv[2]
os.makedirs(os.path.join(out, "recortes"), exist_ok=True)
doc = pymupdf.open(pdf)
res = []
for pno, page in enumerate(doc, 1):
    for a in page.annots() or []:
        t = a.type[1]
        info = a.info
        r = a.rect
        under = ""
        if t in ("Highlight", "Underline", "StrikeOut", "Squiggly"):
            qs = a.vertices or []
            parts = []
            for i in range(0, len(qs), 4):
                q = pymupdf.Quad(qs[i:i+4]).rect
                parts.append(page.get_textbox(q))
            under = " ".join(" ".join(parts).split())
        else:
            under = " ".join(page.get_textbox(r + (-60, -20, 60, 20)).split())[:600]
        # contexto: cartão/código mais próximo acima
        blocos = page.get_text("blocks")
        acima = [b for b in blocos if b[1] <= r.y1]
        codigo = ""
        import re
        for b in sorted(acima, key=lambda b: -b[1]):
            m = re.search(r"\b(AC-[A-Z]+-\d+|RE-[A-Z-]+\d+[ab]?|NL-\d+|PR-\d+|DC-\d+|R2-[A-Z-]+\d+[ab]?|N-[A-Z]+-\d+)\b", b[4])
            if m: codigo = m.group(1); break
        clip = (r + (-120, -80, 120, 80)) & page.rect
        fn = f"recortes/p{pno:03d}_{len(res)+1:03d}.png"
        page.get_pixmap(clip=clip, dpi=110).save(os.path.join(out, fn))
        res.append({"n": len(res)+1, "pagina": pno, "tipo": t, "comentario": (info.get("content") or "").strip(),
                    "autor": info.get("title", ""), "texto_marcado": under, "codigo_proximo": codigo, "recorte": fn})
json.dump(res, open(os.path.join(out, "anotacoes.json"), "w"), ensure_ascii=False, indent=1)
print(len(res), "anotações")
from collections import Counter; print(Counter(x["tipo"] for x in res))
