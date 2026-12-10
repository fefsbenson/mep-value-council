"""Raiz dos dados de projeto (PDFs, gabarito, saídas), separada do código.

Ordem: argumento `--dados DIR` > variável de ambiente MEP_VIARIO_DADOS > pasta atual. Os caminhos relativos das configs
(pdf, saida, mascara_de.pdf) e do gabarito são resolvidos a partir dessa raiz. O código e as regras podem viver no
repositório da squad e os dados do cliente ficam fora dele.
"""
import os, sys


def entra_na_raiz(argv=None):
    """Tira `--dados DIR` de argv, devolve os demais argumentos com caminhos absolutos e muda para a raiz dos dados."""
    argv = list(sys.argv[1:] if argv is None else argv)
    raiz = os.environ.get("MEP_VIARIO_DADOS")
    if "--dados" in argv:
        i = argv.index("--dados"); raiz = argv[i + 1]; del argv[i:i + 2]
    resto = [os.path.abspath(a) if not a.startswith("-") and os.path.exists(a) else a for a in argv]
    if raiz: os.chdir(raiz)
    return resto
