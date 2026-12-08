from urllib.parse import urlencode

from flask import Blueprint, abort, current_app, flash, redirect, render_template, request, url_for

from acesso import somente_aluno, usuario_atual
from dados import achar, ler_alunos, salvar_aluno


perfil_aluno = Blueprint("perfil", __name__)


@perfil_aluno.route("/meu-cadastro", methods=["GET", "POST"])
@somente_aluno
def meu_cadastro():
    identificador = usuario_atual()["aluno_id"]
    dados = achar(ler_alunos(), identificador)
    if not dados:
        abort(404, "Cadastro não encontrado.")
    erro = ""
    if request.method == "POST":
        for campo in ("telefone", "email"):
            dados[campo] = request.form.get(campo, "")
        try:
            salvar_aluno(dados, identificador)
        except ValueError as falha:
            erro = str(falha)
        except KeyError:
            abort(404, "Cadastro não encontrado.")
        except OSError:
            current_app.logger.exception("Erro ao atualizar cadastro de aluno")
            erro = "Não foi possível atualizar o cadastro agora."
        else:
            flash("Seus dados foram atualizados.", "sucesso")
            return redirect(url_for("perfil.meu_cadastro"))
    return render_template("aluno/perfil.html", dados=dados, erro=erro)


@perfil_aluno.get("/matricula")
@somente_aluno
def matricula():
    mensagem = urlencode({"text": "Olá! Gostaria de informações para solicitar minha matrícula na MB Brothers."})
    whatsapp_url = f"https://wa.me/5583982151111?{mensagem}"
    return render_template("aluno/matricula.html", whatsapp_url=whatsapp_url)
