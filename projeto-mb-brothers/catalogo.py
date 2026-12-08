import csv
from pathlib import Path


PASTA_DADOS = Path(__file__).resolve().parent / "data"


def ler_csv(nome_arquivo):
    """Lê os dados atuais sem depender do diretório de execução do Flask."""
    with (PASTA_DADOS / nome_arquivo).open(encoding="utf-8-sig", newline="") as arquivo:
        return list(csv.DictReader(arquivo))


MODALIDADES = {
    "musculacao": "Musculação",
    "jiu-jitsu": "Jiu-jitsu",
    "muay-thai": "Muay-thai",
    "boxe": "Boxe",
    "kick-boxing": "Kick-boxing",
    "mma": "MMA",
    "sparring": "Sparring",
}


def consultar_turmas(modalidade):
    """Filtra registros ativos; alterações no CSV aparecem na próxima consulta."""
    turmas = []
    for turma in ler_csv("turmas.csv"):
        if (turma.get("ativa") or "").strip().lower() != "sim":
            continue
        codigo = (turma.get("modalidade") or "").strip()
        if codigo not in MODALIDADES or not (turma.get("nome") or "").strip():
            continue
        if modalidade and codigo != modalidade:
            continue
        turma["modalidade_nome"] = MODALIDADES[codigo]
        turmas.append(turma)
    turmas.sort(key=lambda turma: turma["modalidade_nome"].casefold())
    return turmas
