"""Instalador da squad MEP Value Council: prepara a máquina num comando só (Windows, Mac ou Linux).

Uso, na raiz da squad:
  python ferramentas/instalar.py            instala o que falta e confere tudo no fim
  python ferramentas/instalar.py --conferir só confere (não instala nada)

O que faz:
  1. Cria o .venv da squad e instala o requirements.txt.
  2. Instala as ferramentas do sistema:
     - Poppler (imagem e texto das pranchas) e Tesseract com português (OCR);
     - CADCraft 0.17.1 (desenho do projeto elétrico), baixado do GitHub oficial com o SHA-256 conferido;
     - ODA File Converter (leitura de DWG, gratuito), pelo link direto do fabricante: MSI no Windows, pacote no Mac,
       AppImage extraído em ferramentas/bin/oda no Linux;
     - LibreDWG (conversor reserva de DWG) no Mac e no Linux.
     Windows pelo winget, Mac pelo Homebrew, Linux pelo apt (pede a senha do sudo).
  3. Confere cada peça e mostra uma tabela: OK, FALTA ou MANUAL, com o que fazer.

Fica manual (o instalador diz como):
  - a marca da empresa (cores, logo, responsável técnico): no Claude Code, /mvc-configurar-marca;
  - Microsoft Excel: programa pago. As etapas de EAP, preço e revisão que recalculam a planilha pelo Excel
    rodam só no Windows com Excel; o resto da squad roda sem ele.
"""
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import tarfile
import urllib.request
import zipfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIN = os.path.join(RAIZ, 'ferramentas', 'bin')
SO = platform.system()            # Windows, Darwin, Linux
ARQ = platform.machine().lower()  # amd64/x86_64, arm64/aarch64
CADCRAFT_VERSAO = '0.17.1'
CADCRAFT_URL = f'https://github.com/storytold/cadcraft/releases/download/v{CADCRAFT_VERSAO}/'
TESSDATA_URL = 'https://github.com/tesseract-ocr/tessdata_fast/raw/main/'
ODA_PAGINA = 'https://www.opendesign.com/guestfiles/oda_file_converter'
ODA_GET = 'https://www.opendesign.com/guestfiles/get?filename='
SO_CONFERIR = '--conferir' in sys.argv


def diz(msg):
    print(msg, flush=True)


def roda(cmd, **kw):
    diz('  $ ' + ' '.join(cmd))
    try:
        return subprocess.run(cmd, **kw).returncode
    except FileNotFoundError:
        diz(f'  (comando não encontrado: {cmd[0]})')
        return 127


def baixa(url, destino, tentativas=6):
    """Download com repetição: servidor lento ou conexão que cai continua de onde parou (Range)."""
    diz(f'  baixando {url}')
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    parcial = destino + '.parcial'
    total = None
    for n in range(1, tentativas + 1):
        ja = os.path.getsize(parcial) if os.path.exists(parcial) else 0
        cab = {'User-Agent': 'mvc-instalar'}
        if ja:
            cab['Range'] = f'bytes={ja}-'
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=cab), timeout=120) as r:
                if ja and r.status != 206:      # servidor não continua: recomeça
                    ja = 0
                tam = r.headers.get('Content-Length')
                total = (ja + int(tam)) if tam else total
                with open(parcial, 'ab' if ja else 'wb') as f:
                    shutil.copyfileobj(r, f, 1 << 20)
            if total is None or os.path.getsize(parcial) >= total:
                os.replace(parcial, destino)
                return destino
        except Exception as e:
            diz(f'  tentativa {n} de {tentativas} interrompida ({e}); continuando de {os.path.getsize(parcial) if os.path.exists(parcial) else 0} bytes')
    raise RuntimeError(f'download incompleto depois de {tentativas} tentativas: {url}')


def sha256(caminho):
    h = hashlib.sha256()
    with open(caminho, 'rb') as f:
        for bloco in iter(lambda: f.read(1 << 20), b''):
            h.update(bloco)
    return h.hexdigest()


def py_venv():
    return os.path.join(RAIZ, '.venv', 'Scripts' if SO == 'Windows' else 'bin', 'python' + ('.exe' if SO == 'Windows' else ''))


# ------------------------------------------------------------------ 1. Python
def instalar_python():
    diz('\n1. Ambiente Python (.venv) e requirements.txt')
    if not os.path.exists(py_venv()):
        roda([sys.executable, '-m', 'venv', os.path.join(RAIZ, '.venv')])
    roda([py_venv(), '-m', 'pip', 'install', '--upgrade', 'pip', '-q'])
    roda([py_venv(), '-m', 'pip', 'install', '-r', os.path.join(RAIZ, 'requirements.txt'), '-q'])


# ------------------------------------------------------------------ 2. sistema
def path_usuario_windows(pasta):
    """Acrescenta a pasta ao PATH do usuário no Windows (vale para os próximos terminais e para o app reaberto)."""
    ps = ("$p=[Environment]::GetEnvironmentVariable('Path','User'); if(-not $p){$p=''}; "
          f"if(-not ($p -split ';' -contains '{pasta}')){{[Environment]::SetEnvironmentVariable('Path', ($p.TrimEnd(';')+';{pasta}'), 'User')}}")
    roda(['powershell', '-NoProfile', '-Command', ps])
    os.environ['PATH'] = os.environ.get('PATH', '') + os.pathsep + pasta


def var_usuario_windows(nome, valor):
    roda(['powershell', '-NoProfile', '-Command', f"[Environment]::SetEnvironmentVariable('{nome}','{valor}','User')"])
    os.environ[nome] = valor


def instalar_sistema():
    diz('\n2. Ferramentas do sistema')
    if SO == 'Windows':
        aceita = ['--accept-source-agreements', '--accept-package-agreements', '-e', '--silent']
        for pid in ('oschwartz10612.Poppler', 'tesseract-ocr.tesseract'):
            roda(['winget', 'install', '--id', pid] + aceita)
        for pasta in achar_pastas_windows():
            path_usuario_windows(pasta)
    elif SO == 'Darwin':
        if not shutil.which('brew'):
            diz('  Homebrew não encontrado. Instale pelo https://brew.sh e rode este instalador de novo.')
        else:
            roda(['brew', 'install', 'poppler', 'tesseract', 'tesseract-lang', 'libredwg'])
    else:
        sudo = [] if os.geteuid() == 0 else ['sudo']
        roda(sudo + ['apt-get', 'update', '-qq'])
        roda(sudo + ['apt-get', 'install', '-y', '-qq', 'poppler-utils', 'tesseract-ocr', 'tesseract-ocr-por'])
        if roda(sudo + ['apt-get', 'install', '-y', '-qq', 'libredwg-utils']) != 0:
            roda(sudo + ['apt-get', 'install', '-y', '-qq', 'libredwg-tools'])
    instalar_tessdata()
    instalar_cadcraft()
    instalar_oda()


def achar_pastas_windows():
    """Pastas bin do Poppler e do Tesseract que o winget instalou (nem sempre entram no PATH sozinhas)."""
    import glob
    achados = []
    locais = [os.environ.get('LOCALAPPDATA', ''), os.environ.get('ProgramFiles', r'C:\Program Files')]
    for base in locais:
        if not base:
            continue
        achados += glob.glob(os.path.join(base, 'Microsoft', 'WinGet', 'Packages', 'oschwartz10612.Poppler*', '*', 'Library', 'bin'))
        achados += glob.glob(os.path.join(base, 'Tesseract-OCR'))
    return [p for p in achados if os.path.isdir(p)]


def instalar_tessdata():
    """Português para o Tesseract, quando o pacote do sistema não trouxe."""
    if 'por' in idiomas_tesseract():
        return
    destino = os.path.join(BIN, 'tessdata')
    for lang in ('por', 'eng', 'osd'):
        alvo = os.path.join(destino, f'{lang}.traineddata')
        if not os.path.exists(alvo):
            try:
                baixa(TESSDATA_URL + f'{lang}.traineddata', alvo)
            except Exception as e:
                diz(f'  não baixou {lang}.traineddata: {e}')
    if SO == 'Windows':
        var_usuario_windows('TESSDATA_PREFIX', destino)
    else:
        os.environ['TESSDATA_PREFIX'] = destino
        diz(f'  acrescente ao seu perfil do terminal: export TESSDATA_PREFIX="{destino}"')


def idiomas_tesseract():
    exe = shutil.which('tesseract')
    if not exe:
        return []
    r = subprocess.run([exe, '--list-langs'], capture_output=True, text=True)
    return r.stdout.split()


def arquivo_cadcraft():
    a = 'arm64' if ARQ in ('arm64', 'aarch64') else 'x64'
    if SO == 'Windows':
        return f'cadcraft-{CADCRAFT_VERSAO}-windows-{a}-portable.zip'
    if SO == 'Darwin':
        return f'cadcraft-cli-{CADCRAFT_VERSAO}-macos-universal.zip'
    return f'cadcraft-{CADCRAFT_VERSAO}-linux-{"aarch64" if a == "arm64" else "x86_64"}.tar.gz'


def instalar_cadcraft():
    if achar_cadcraft():
        return
    nome = arquivo_cadcraft()
    pasta = os.path.join(BIN, 'cadcraft')
    try:
        somas = baixa(CADCRAFT_URL + 'SHA256SUMS.txt', os.path.join(pasta, 'SHA256SUMS.txt'))
        pacote = baixa(CADCRAFT_URL + nome, os.path.join(pasta, nome))
        esperado = next((l.split()[0] for l in open(somas, encoding='utf-8') if l.strip().endswith(nome)), None)
        if not esperado or sha256(pacote) != esperado:
            diz(f'  ERRO: o SHA-256 do {nome} não confere com o publicado; o arquivo foi descartado')
            os.remove(pacote)
            return
        if nome.endswith('.zip'):
            with zipfile.ZipFile(pacote) as z:
                z.extractall(pasta)
        else:
            with tarfile.open(pacote) as t:
                t.extractall(pasta)
        os.remove(pacote)
        cli = achar_cadcraft()
        if cli and SO != 'Windows':
            os.chmod(cli, 0o755)
        diz(f'  CADCraft {CADCRAFT_VERSAO} em {cli}')
    except Exception as e:
        diz(f'  não instalou o CADCraft: {e}')


def instalar_oda():
    """ODA File Converter (gratuito), pelos links diretos da página do fabricante."""
    cod = ("import sys; sys.argv = ['x']\n"
           f"sys.path.insert(0, {os.path.join(RAIZ, '.claude', 'skills', 'ler-dwg', 'scripts')!r})\n"
           "import dwg_ler; print(dwg_ler.ODA)")
    py = py_venv() if os.path.exists(py_venv()) else sys.executable
    r = subprocess.run([py, '-c', cod], capture_output=True, text=True)
    if r.returncode == 0 and r.stdout.strip():
        return
    pasta = os.path.join(BIN, 'oda')
    try:
        if SO == 'Windows':
            msi = baixa(ODA_GET + 'ODAFileConverter_QT6_vc16_amd64dll.msi', os.path.join(pasta, 'ODAFileConverter.msi'))
            diz('  o Windows vai pedir permissão para instalar o ODA File Converter: clique em Sim')
            roda(['msiexec', '/i', msi, '/passive', '/norestart'])
        elif SO == 'Darwin':
            a = 'arm64' if ARQ in ('arm64', 'aarch64') else 'x64'
            pkg = baixa(ODA_GET + f'ODAFileConverter_QT6_macOsX_{a}_15.0dll.pkg', os.path.join(pasta, 'ODAFileConverter.pkg'))
            diz('  o Mac vai pedir a sua senha para instalar o ODA File Converter')
            roda(['sudo', 'installer', '-pkg', pkg, '-target', '/'])
        else:
            img = baixa(ODA_GET + 'ODAFileConverter_QT6_lnxX64_11dll.AppImage', os.path.join(pasta, 'ODAFileConverter.AppImage'))
            os.chmod(img, 0o755)
            roda([img, '--appimage-extract'], cwd=pasta, stdout=subprocess.DEVNULL)
            os.remove(img)
    except Exception as e:
        diz(f'  não instalou o ODA File Converter ({e}); baixe pela página {ODA_PAGINA}')


# ------------------------------------------------------------------ 3. conferência
def achar_cadcraft():
    import glob
    cands = [os.environ.get('CADCRAFT_CLI', '')]
    cands += sorted(glob.glob(os.path.join(BIN, 'cadcraft', '**', 'cadcraft-cli*'), recursive=True))
    cands += [shutil.which('cadcraft-cli') or '']
    for c in cands:
        if c and os.path.isfile(c) and not c.endswith(('.1', '.d', '.txt')):
            return c
    return ''


def versao(cmd):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        return (r.stdout or r.stderr).strip().splitlines()[0] if (r.stdout or r.stderr).strip() else ''
    except Exception:
        return ''


def excel_windows():
    if SO != 'Windows':
        return False
    r = subprocess.run(['powershell', '-NoProfile', '-Command',
                        "try{$x=New-Object -ComObject Excel.Application; $v=$x.Version; $x.Quit(); $v}catch{''}"],
                       capture_output=True, text=True, timeout=120)
    return r.stdout.strip()


def conferir():
    diz('\n3. Conferência')
    linhas = []

    def poe(peca, ok, detalhe, falta, manual=False):
        linhas.append((peca, 'OK' if ok else ('MANUAL' if manual else 'FALTA'), detalhe if ok else falta))

    py = py_venv()
    libs = 'import fitz, pdfplumber, yaml, numpy, cv2, shapely, networkx, openpyxl, reportlab, PIL, ezdxf'
    ok_libs = os.path.exists(py) and subprocess.run([py, '-c', libs], capture_output=True).returncode == 0
    poe('Python e bibliotecas', ok_libs, py, 'rode de novo sem --conferir')
    v = versao(['pdftoppm', '-v'])
    poe('Poppler (pdftoppm)', bool(v), v, 'reinstale e reabra o app (PATH)')
    v = versao(['tesseract', '--version'])
    langs = idiomas_tesseract()
    poe('Tesseract', bool(v), f'{v} · idiomas: {" ".join(l for l in langs if l in ("por", "eng")) or "?"}',
        'reinstale e reabra o app (PATH)')
    cli = achar_cadcraft()
    poe('CADCraft', bool(cli), f'{versao([cli, "--version"]) if cli else ""} · {cli}', 'rode de novo sem --conferir')
    cod = ("import sys; sys.argv = ['x']\n"
           f"sys.path.insert(0, {os.path.join(RAIZ, '.claude', 'skills', 'ler-dwg', 'scripts')!r})\n"
           "import dwg_ler; print(dwg_ler.ODA); print(dwg_ler.LIBREDWG)")
    r = subprocess.run([py if os.path.exists(py) else sys.executable, '-c', cod], capture_output=True, text=True)
    oda, libre = (r.stdout.splitlines() + ['', ''])[:2] if r.returncode == 0 else ('', '')
    poe('ODA File Converter (DWG)', bool(oda), oda, f'rode de novo sem --conferir, ou instale pela página {ODA_PAGINA}')
    poe('LibreDWG (DWG, reserva)', bool(libre), libre, 'opcional: só entra se o ODA falhar', manual=True)
    if SO == 'Windows':
        xl = excel_windows()
        poe('Microsoft Excel', bool(xl), f'versão {xl}', 'programa pago; sem ele, EAP, preço e revisão não recalculam',
            manual=True)
    else:
        linhas.append(('Microsoft Excel', 'MANUAL', 'só no Windows: EAP, preço e revisão recalculam pelo Excel'))
    marca = os.path.exists(os.path.join(RAIZ, 'marca', 'marca.yaml')) or os.environ.get('MVC_MARCA')
    poe('Marca (relatório e proposta)', bool(marca), 'marca/marca.yaml',
        'no Claude Code, rode /mvc-configurar-marca (pede o design system e o logo)', manual=True)

    w = max(len(l[0]) for l in linhas)
    diz('')
    for peca, est, det in linhas:
        diz(f'  {est:6}  {peca:<{w}}  {det}')
    json.dump([dict(zip(('peca', 'estado', 'detalhe'), l)) for l in linhas],
              open(os.path.join(RAIZ, 'ferramentas', 'conferencia.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    faltas = [l for l in linhas if l[1] == 'FALTA']
    diz('\nTUDO PRONTO' if not faltas else f'\nFALTAM {len(faltas)} item(ns): veja a coluna da direita')
    if SO == 'Windows':
        diz('Feche e abra o app do Claude para ele enxergar o PATH novo.')
    return not faltas


if __name__ == '__main__':
    diz(f'MEP Value Council · instalador · {SO} {ARQ} · Python {platform.python_version()}')
    if not SO_CONFERIR:
        instalar_python()
        instalar_sistema()
    sys.exit(0 if conferir() else 1)
