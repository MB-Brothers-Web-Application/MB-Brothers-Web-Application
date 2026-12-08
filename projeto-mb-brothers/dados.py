import csv
import os
import re
from datetime import date
from pathlib import Path
from secrets import token_hex
from tempfile import NamedTemporaryFile
from threading import RLock
from uuid import uuid4

from werkzeug.security import generate_password_hash


PASTA_PUBLICA = Path(__file__).resolve().parent / "data"
PASTA_PRIVADA = Path(os.environ.get("MB_DATA_DIR", PASTA_PUBLICA / "privado"))
TRAVA = RLock()
ALUNO = ("id", "nome", "nascimento", "telefone", "email", "modalidade",
         "responsavel_nome", "responsavel_telefone", "responsavel_vinculo",
         "responsavel_autorizacao")
USUARIO = ("id", "email", "senha_hash", "perfil", "aluno_id", "ativo")
TURMA = ("id", "nome", "modalidade", "dias", "horario", "instrutor", "nivel", "ativa")
ARQUIVOS = {"alunos.csv": ALUNO, "usuarios.csv": USUARIO, "turmas.csv": TURMA}


def ler(nome):
    caminho = PASTA_PRIVADA / nome
    if nome == "turmas.csv" and not caminho.exists():
        caminho = PASTA_PUBLICA / nome
    if not caminho.exists():
        return []
    with caminho.open(encoding="utf-8-sig", newline="") as arquivo:
        return list(csv.DictReader(arquivo))


def gravar(nome, linhas):
    PASTA_PRIVADA.mkdir(mode=0o700, parents=True, exist_ok=True)
    with NamedTemporaryFile(mode="w", encoding="utf-8", newline="",
                            dir=PASTA_PRIVADA, delete=False) as arquivo:
        temporario = Path(arquivo.name)
        try:
            escritor = csv.DictWriter(arquivo, fieldnames=ARQUIVOS[nome], extrasaction="ignore")
            escritor.writeheader()
            escritor.writerows(linhas)
            arquivo.flush()
            arquivo.close()
            os.replace(temporario, PASTA_PRIVADA / nome)
        finally:
            temporario.unlink(missing_ok=True)


def iniciar_dados():
    with TRAVA:
        for nome in ARQUIVOS:
            if not (PASTA_PRIVADA / nome).exists():
                gravar(nome, ler(nome))


def chave_local():
    if os.environ.get("MB_SECRET_KEY"):
        return os.environ["MB_SECRET_KEY"]
    PASTA_PRIVADA.mkdir(mode=0o700, parents=True, exist_ok=True)
    caminho = PASTA_PRIVADA / "chave.txt"
    try:
        with os.fdopen(os.open(caminho, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "w") as f:
            f.write(token_hex(32))
    except FileExistsError:
        pass
    return caminho.read_text(encoding="utf-8").strip()


def ler_alunos():
    return ler("alunos.csv")


def ler_usuarios():
    return ler("usuarios.csv")


def ler_turmas():
    return ler("turmas.csv")


def limpar(dados, chaves):
    return {chave: str(dados.get(chave) or "").strip() for chave in chaves if chave != "id"}


def email_valido(email):
    return len(email) <= 254 and re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email)


def telefone_valido(telefone):
    return re.fullmatch(r"[+()0-9 .-]+", telefone) and 10 <= len(re.sub(r"\D", "", telefone)) <= 13


def validar_aluno(dados):
    from catalogo import MODALIDADES

    aluno = limpar(dados, ALUNO)
    aluno["email"] = aluno["email"].lower()
    if len(aluno["nome"]) < 2 or not email_valido(aluno["email"]) or not telefone_valido(aluno["telefone"]):
        raise ValueError("Preencha nome, e-mail e telefone válidos.")
    try:
        nascimento = date.fromisoformat(aluno["nascimento"])
    except ValueError:
        raise ValueError("Informe uma data de nascimento válida.") from None
    hoje = date.today()
    idade = hoje.year - nascimento.year - ((hoje.month, hoje.day) < (nascimento.month, nascimento.day))
    if idade < 0 or idade > 120:
        raise ValueError("Informe uma data de nascimento válida.")
    if idade < 18:
        if not (aluno["responsavel_nome"] and aluno["responsavel_vinculo"]
                and telefone_valido(aluno["responsavel_telefone"])
                and aluno["responsavel_autorizacao"] in {"sim", "on", "1"}):
            raise ValueError("Para menores, informe os dados do responsável e confirme a autorização.")
        aluno["responsavel_autorizacao"] = "sim"
    else:
        for chave in ALUNO:
            if chave.startswith("responsavel_"):
                aluno[chave] = ""
    if aluno["modalidade"] and aluno["modalidade"] not in MODALIDADES:
        raise ValueError("Escolha uma modalidade válida.")
    return aluno


def validar_turma(dados):
    from catalogo import MODALIDADES

    turma = limpar(dados, TURMA)
    if not all(turma[chave] for chave in ("nome", "dias", "horario", "instrutor", "nivel")):
        raise ValueError("Preencha nome, dias, horário, instrutor e nível da turma.")
    if turma["modalidade"] not in MODALIDADES:
        raise ValueError("Escolha uma modalidade válida.")
    turma["ativa"] = {"não": "nao"}.get(turma["ativa"], turma["ativa"])
    if turma["ativa"] not in {"sim", "nao"}:
        raise ValueError("Selecione a situação da turma.")
    return turma


def senha_valida(senha):
    return 8 <= len(senha) <= 128


def achar(linhas, registro_id):
    return next((linha for linha in linhas if linha["id"] == registro_id), None)


def salvar_aluno(dados, registro_id=None):
    aluno = validar_aluno(dados)
    senha = dados.get("senha", "")
    if senha and not senha_valida(senha):
        raise ValueError("A senha precisa ter entre 8 e 128 caracteres.")

    with TRAVA:
        alunos, usuarios = ler_alunos(), ler_usuarios()
        anteriores = [linha.copy() for linha in alunos]
        anterior = achar(alunos, registro_id) if registro_id else None
        if registro_id and not anterior:
            raise KeyError(registro_id)
        conta = next((u for u in usuarios if registro_id and u["aluno_id"] == registro_id), None)
        if any(a["email"] == aluno["email"] and a["id"] != registro_id for a in alunos):
            raise ValueError("Já existe um cadastro com esse e-mail.")
        if any(u["email"] == aluno["email"] and u is not conta for u in usuarios):
            raise ValueError("Já existe uma conta com esse e-mail.")

        aluno["id"] = registro_id or uuid4().hex
        if anterior:
            anterior.update(aluno)
        else:
            alunos.append(aluno)

        if conta:
            conta["email"] = aluno["email"]
            if senha:
                conta["senha_hash"] = generate_password_hash(senha)
        elif senha:
            usuarios.append({"id": uuid4().hex, "email": aluno["email"],
                              "senha_hash": generate_password_hash(senha),
                              "perfil": "aluno", "aluno_id": aluno["id"], "ativo": "sim"})

        gravar("alunos.csv", alunos)
        if conta or senha:
            try:
                gravar("usuarios.csv", usuarios)
            except OSError:
                gravar("alunos.csv", anteriores)
                raise
        return aluno


def excluir_aluno(registro_id):
    with TRAVA:
        alunos, usuarios = ler_alunos(), ler_usuarios()
        if not achar(alunos, registro_id):
            return False
        gravar("alunos.csv", [a for a in alunos if a["id"] != registro_id])
        try:
            gravar("usuarios.csv", [u for u in usuarios if u["aluno_id"] != registro_id])
        except OSError:
            gravar("alunos.csv", alunos)
            raise
        return True


def salvar_turma(dados, registro_id=None):
    turma = validar_turma(dados)
    with TRAVA:
        turmas = ler_turmas()
        anterior = achar(turmas, registro_id) if registro_id else None
        if registro_id and not anterior:
            raise KeyError(registro_id)
        turma["id"] = registro_id or uuid4().hex
        if anterior:
            anterior.update(turma)
        else:
            turmas.append(turma)
        gravar("turmas.csv", turmas)
        return turma


def excluir_turma(registro_id):
    with TRAVA:
        turmas = ler_turmas()
        turma = achar(turmas, registro_id)
        if not turma:
            return False
        turma["ativa"] = "nao"
        gravar("turmas.csv", turmas)
        return True


def criar_admin(email, senha):
    email = email.strip().lower()
    if not email_valido(email) or not senha_valida(senha):
        raise ValueError("Informe e-mail válido e senha de 8 a 128 caracteres.")
    with TRAVA:
        usuarios = ler_usuarios()
        if any(u["email"] == email for u in usuarios) or any(a["email"] == email for a in ler_alunos()):
            raise ValueError("Já existe um cadastro com esse e-mail.")
        usuarios.append({"id": uuid4().hex, "email": email,
                          "senha_hash": generate_password_hash(senha), "perfil": "admin",
                          "aluno_id": "", "ativo": "sim"})
        gravar("usuarios.csv", usuarios)
