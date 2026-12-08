import csv
from pathlib import Path


PASTA_DADOS = Path(__file__).resolve().parent / "data"


def ler_csv(nome_arquivo):
    """Lê os dados atuais sem depender do diretório de execução do Flask."""
    with (PASTA_DADOS / nome_arquivo).open(encoding="utf-8-sig", newline="") as arquivo:
        return list(csv.DictReader(arquivo))
