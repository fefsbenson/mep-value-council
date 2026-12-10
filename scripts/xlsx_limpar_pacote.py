"""Limpa o pacote de uma planilha antes de ir ao cliente: vínculos externos e nomes definidos legados (planilha-base com lixo de
outras empresas — decisão do operador no ObraM, 18/10/2026) e o painel oculto de suplemento que a base guarda (xl/webextensions,
propriedade «claude.fileId»). Mantém só área de impressão, títulos e filtro que apontam para abas da própria pasta; cada XML alterado
é validado (R31.9). Uso: python3 xlsx_limpar_pacote.py ARQ.xlsx  (ou import limpar_pacote)"""
import re, shutil, sys, zipfile
import openpyxl


def limpar_pacote(arq):
    import html as _h, xml.dom.minidom
    tmp = arq + ".tmp"; n = {"vinculos": 0, "nomes": 0, "webext": 0}
    with zipfile.ZipFile(arq) as zi, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zo:
        abas = re.findall(r'<sheet name="([^"]+)"', zi.read("xl/workbook.xml").decode())
        for it in zi.infolist():
            fn = it.filename
            if fn.startswith("xl/externalLinks/"): n["vinculos"] += 1; continue
            if fn.startswith("xl/webextensions/"): n["webext"] += 1; continue
            b = zi.read(fn)
            if fn == "xl/workbook.xml":
                t = re.sub(r"<externalReferences>.*?</externalReferences>", "", b.decode(), flags=re.S)
                def dn(m_):
                    nome = re.search(r'name="([^"]+)"', m_.group(1)).group(1); v_ = _h.unescape(m_.group(2))
                    ok = (nome in ("_xlnm.Print_Area", "_xlnm._FilterDatabase", "_xlnm.Print_Titles") or re.match(r"^Z_[0-9A-F_]+_\.wvu\.", nome)) \
                         and not re.search(r"\[\d+\]|#REF|#N/A", v_) \
                         and any(("'" + a_ + "'!") in v_ or (a_ + "!") in v_ for a_ in abas)
                    return m_.group(0) if ok else ""
                antes = len(re.findall(r"<definedName ", t))
                t = re.sub(r"<definedName ([^>]*)>(.*?)</definedName>", dn, t, flags=re.S)
                n["nomes"] = antes - len(re.findall(r"<definedName ", t)); b = t.replace("<definedNames></definedNames>", "").encode()
            elif fn == "xl/_rels/workbook.xml.rels":
                b = re.sub(r'<Relationship [^>]*Type="[^"]*/externalLink"[^>]*/>', "", b.decode()).encode()
            elif fn == "_rels/.rels":
                b = re.sub(r'<Relationship [^>]*Target="[^"]*webextensions/[^"]*"[^>]*/>', "", b.decode()).encode()
            elif fn == "[Content_Types].xml":
                b = re.sub(r'<Override PartName="/xl/(externalLinks|webextensions)/[^"]*"[^>]*/>', "", b.decode()).encode()
            if fn.endswith(".xml") or fn.endswith(".rels"): xml.dom.minidom.parseString(b)
            zo.writestr(it, b)
    shutil.move(tmp, arq)
    with zipfile.ZipFile(arq) as z_:
        for n_ in ("xl/workbook.xml", "xl/_rels/workbook.xml.rels", "[Content_Types].xml", "_rels/.rels"):
            t_ = z_.read(n_).decode("utf8", "ignore"); assert "externalLink" not in t_ and "webextension" not in t_, n_
    openpyxl.load_workbook(arq, read_only=True).close()
    return n


if __name__ == "__main__":
    print(limpar_pacote(sys.argv[1]))
