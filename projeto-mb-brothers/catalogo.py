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


DESCRICOES = {
    "muay-thai": "Conhecida como a arte das oito armas, o Muay Thai utiliza punhos, cotovelos, joelhos e canelas. Uma modalidade intensa que combina técnica, resistência e estratégia.",
    "jiu-jitsu": "Uma arte marcial baseada em técnicas de luta agarrada, imobilizações e finalizações. O Jiu-Jitsu valoriza a técnica e a estratégia, permitindo que atletas de diferentes portes físicos possam praticar.",
    "boxe": "Uma das modalidades de combate mais tradicionais do mundo. O Boxe trabalha golpes com os punhos, movimentação, defesa e velocidade, exigindo técnica e concentração.",
    "kick-boxing": "O Kickboxing combina técnicas de socos e chutes, trabalhando velocidade, potência e precisão. É uma excelente opção para quem procura condicionamento e técnicas de combate.",
    "mma": "O Mixed Martial Arts reúne diferentes artes marciais, combinando técnicas de luta em pé, quedas e combate no solo. Uma modalidade completa que exige preparo físico, estratégia e versatilidade.",
    "musculacao": "Treinos com pesos e aparelhos para desenvolver força e resistência, com exercícios adaptados a diferentes níveis.",
    "sparring": "Treino de combate controlado para praticar técnica, defesa e tempo de reação com um parceiro.",
}


def consultar_turmas(filtro):
    from dados import ler_turmas

    grupos = {}
    for turma in ler_turmas():
        ativa = (turma.get("ativa") or "").strip().lower()
        codigo = (turma.get("modalidade") or "").strip()
        nome = (turma.get("nome") or "").strip()
        if ativa != "sim" or codigo not in MODALIDADES or not nome:
            continue
        if filtro and codigo != filtro:
            continue
        if codigo not in grupos:
            grupos[codigo] = []
        grupos[codigo].append(turma)
    return grupos
