# -*- coding: utf-8 -*-
"""Corpo do e-mail de entrega (markdown da squad) -> área de transferência do Windows em HTML, para colar no Outlook.

Uso: python scripts/email-para-outlook.py EMAIL.md [--de TEXTO] [--ate TEXTO] [--so-arquivos DIR]

- Corpo: da primeira linha não vazia depois da saudação ("Bom dia"/"Boa tarde"/"Boa noite") até a linha que começa com
  "Atenciosamente" (inclusive). --de/--ate trocam o início/fim pelo começo de outra linha. A saudação (com as menções) e
  a assinatura ficam as do rascunho aberto no Outlook: o operador cola com Ctrl+V na linha abaixo da saudação.
- Converte parágrafos, **negrito**, listas "1." e "-", tabela markdown (cabeçalho navy, última linha cinza) e links;
  fonte Aptos 12 pt, a do Outlook novo.
- Grava CF_HTML com os offsets em BYTES UTF-8 + texto simples; põe os dois na área de transferência por .NET DataObject
  (PowerShell -STA, HTML como MemoryStream) e lê de volta os bytes crus pelo Win32. Sai com 1 se não baterem.
- --so-arquivos DIR: só grava cf_html.bin, texto.txt e previa.html em DIR (não mexe na área de transferência).

Por quê (lessons-learned R55.5): o Outlook novo (olk.exe) não tem COM; atualizar o rascunho pelo Graph troca o corpo
inteiro, apaga as imagens da assinatura (inline, fora da allowlist) e conflita com a janela aberta.
"""
import html
import os
import pathlib
import re
import subprocess
import sys
import tempfile

FONTE = "font-family:Aptos,Aptos_EmbeddedFont,Aptos_MSFontService,Calibri,Helvetica,sans-serif;font-size:12pt;color:rgb(0,0,0)"
SAUDACAO = re.compile(r"^(Bom dia|Boa tarde|Boa noite)\b")


def arg(nome):
    return sys.argv[sys.argv.index(nome) + 1] if nome in sys.argv else None


def recortar(linhas, de, ate):
    if de:
        i0 = next(i for i, l in enumerate(linhas) if l.startswith(de))
    else:
        s = next(i for i, l in enumerate(linhas) if SAUDACAO.match(l))
        i0 = next(i for i in range(s + 1, len(linhas)) if linhas[i].strip())
    i1 = next(i for i in range(i0, len(linhas)) if linhas[i].startswith(ate))
    return linhas[i0:i1 + 1]


def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    return re.sub(r"(https?://[^\s<]+)", r'<a href="\1">\1</a>', t)


def converter(corpo):
    H, txt, k = [], [], 0
    while k < len(corpo):
        l = corpo[k]
        if not l.strip():
            k += 1
            continue
        if re.match(r"\d+\. ", l):
            H.append(f'<ol style="{FONTE};margin-top:0">')
            while k < len(corpo) and re.match(r"\d+\. ", corpo[k]):
                H.append(f"<li style=\"margin-bottom:6px\">{inline(corpo[k].split('. ', 1)[1])}</li>")
                txt.append(corpo[k]); k += 1
            H.append("</ol>")
            continue
        if l.startswith("- "):
            H.append(f'<ul style="{FONTE};margin-top:0">')
            while k < len(corpo) and corpo[k].startswith("- "):
                H.append(f"<li>{inline(corpo[k][2:])}</li>"); txt.append(corpo[k]); k += 1
            H.append("</ul>")
            continue
        if l.startswith("|"):
            linhas = []
            while k < len(corpo) and corpo[k].startswith("|"):
                if not re.match(r"^\|[-:| ]+\|$", corpo[k]):
                    linhas.append([c.strip() for c in corpo[k].strip("|").split("|")])
                txt.append(corpo[k]); k += 1
            td = "border:1px solid #bfbfbf;padding:4px 10px;" + FONTE.replace("12pt", "11pt")
            H.append('<table style="border-collapse:collapse;margin:4px 0 12px 0">')
            for j, r in enumerate(linhas):
                tag = "th" if j == 0 else "td"
                bg = "background:#1f3a5f;color:#ffffff;" if j == 0 else ("background:#f2f2f2;" if j == len(linhas) - 1 else "")
                H.append("<tr>" + "".join(f'<{tag} style="{td}{bg}text-align:{"left" if c == 0 else "right"}">{inline(x)}</{tag}>'
                                          for c, x in enumerate(r)) + "</tr>")
            H.append("</table>")
            continue
        H.append(f'<p style="{FONTE};margin:0 0 12px 0">{inline(l)}</p>'); txt.append(l); k += 1
    texto = "\r\n\r\n".join(re.sub(r"\*\*(.+?)\*\*", r"\1", x) for x in txt)
    return "".join(H), texto


def cf_html(frag):
    pre = '<html><head><meta charset="utf-8"></head><body>\r\n<!--StartFragment-->'
    pos = "<!--EndFragment-->\r\n</body></html>"
    hdr = "Version:0.9\r\nStartHTML:{:010d}\r\nEndHTML:{:010d}\r\nStartFragment:{:010d}\r\nEndFragment:{:010d}\r\n"
    h0 = len(hdr.format(0, 0, 0, 0).encode())
    sf = h0 + len(pre.encode()); ef = sf + len(frag.encode()); eh = ef + len(pos.encode())
    return (hdr.format(h0, eh, sf, ef) + pre + frag + pos).encode("utf-8")


PS_GRAVAR = r"""param([string]$Dir)
Add-Type -AssemblyName System.Windows.Forms
$ms = New-Object IO.MemoryStream(,[IO.File]::ReadAllBytes((Join-Path $Dir 'cf_html.bin')))
$do = New-Object System.Windows.Forms.DataObject
$do.SetData('HTML Format', $ms)
$do.SetData([System.Windows.Forms.DataFormats]::UnicodeText, [IO.File]::ReadAllText((Join-Path $Dir 'texto.txt'), [Text.Encoding]::UTF8))
[System.Windows.Forms.Clipboard]::SetDataObject($do, $true)
Add-Type -TypeDefinition @"
using System; using System.Runtime.InteropServices;
public static class ClipCru {
  [DllImport("user32.dll")] static extern bool OpenClipboard(IntPtr h); [DllImport("user32.dll")] static extern bool CloseClipboard();
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] static extern uint RegisterClipboardFormat(string f);
  [DllImport("user32.dll")] static extern IntPtr GetClipboardData(uint f);
  [DllImport("kernel32.dll")] static extern IntPtr GlobalLock(IntPtr h); [DllImport("kernel32.dll")] static extern bool GlobalUnlock(IntPtr h);
  [DllImport("kernel32.dll")] static extern UIntPtr GlobalSize(IntPtr h);
  public static byte[] Html() { if (!OpenClipboard(IntPtr.Zero)) return new byte[0]; try { IntPtr h = GetClipboardData(RegisterClipboardFormat("HTML Format"));
    if (h == IntPtr.Zero) return new byte[0]; int n = (int)GlobalSize(h); IntPtr p = GlobalLock(h); byte[] b = new byte[n]; Marshal.Copy(p, b, 0, n); GlobalUnlock(h); return b; } finally { CloseClipboard(); } }
}
"@
[IO.File]::WriteAllBytes((Join-Path $Dir 'volta.bin'), [ClipCru]::Html())
[IO.File]::WriteAllText((Join-Path $Dir 'volta.txt'), [System.Windows.Forms.Clipboard]::GetText(), (New-Object Text.UTF8Encoding($false)))
"""


def win(p):
    return subprocess.run(["wslpath", "-w", str(p)], capture_output=True, text=True, check=True).stdout.strip()


def main():
    md = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8").splitlines()
    corpo = recortar(md, arg("--de"), arg("--ate") or "Atenciosamente")
    frag, texto = converter(corpo)
    so = arg("--so-arquivos")
    if so:
        d = pathlib.Path(so)
    else:   # pasta temporária do Windows: o PowerShell lê e escreve ali sem passar por \\wsl.localhost
        # saída em UTF-8: o caminho tem acento (usuário "Brandão") e o console do Windows responde em cp850
        wt = subprocess.run(["powershell.exe", "-NoProfile", "-Command",
                             "[Console]::OutputEncoding = [Text.Encoding]::UTF8; [IO.Path]::GetTempPath()"],
                            capture_output=True, text=True, encoding="utf-8", check=True).stdout.strip()
        d = pathlib.Path(subprocess.run(["wslpath", "-u", wt], capture_output=True, text=True, check=True).stdout.strip()) / "email-outlook"
    d.mkdir(parents=True, exist_ok=True)
    cf = cf_html(frag)
    (d / "cf_html.bin").write_bytes(cf)
    (d / "texto.txt").write_text(texto, encoding="utf-8-sig")
    (d / "previa.html").write_text(f"<html><head><meta charset='utf-8'></head><body>{frag}</body></html>", encoding="utf-8")
    resumo = (f"corpo: {len(corpo)} linhas · {frag.count('<p ')} parágrafos · {frag.count('<table')} tabela(s) · "
              f"{frag.count('<a href')} link(s) · início: {corpo[0][:50]!r} · fim: {corpo[-1][:30]!r}")
    if so:
        print(resumo); print("arquivos em", d); return 0
    ps = d / "gravar.ps1"; ps.write_text(PS_GRAVAR, encoding="utf-8-sig")
    r = subprocess.run(["powershell.exe", "-NoProfile", "-STA", "-ExecutionPolicy", "Bypass", "-File", win(ps), "-Dir", win(d)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        print(r.stdout[-800:], r.stderr[-800:]); return 1
    volta = (d / "volta.bin").read_bytes().rstrip(b"\x00")
    with open(d / "volta.txt", encoding="utf-8", newline="") as f:   # sem newline="" o \r\n vira \n e o texto "difere"
        volta_txt = f.read()
    ok_html, ok_txt = volta == cf, volta_txt == texto
    print(resumo)
    print(f"área de transferência: HTML idêntico ao gerado = {ok_html} · texto idêntico = {ok_txt}")
    if not (ok_html and ok_txt):
        return 1
    print("Pronto: no rascunho do Outlook, clique na linha abaixo da saudação e cole (Ctrl+V).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
