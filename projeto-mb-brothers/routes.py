from urllib.parse import urlencode

from flask import abort, flash, redirect, render_template, request, session, url_for
from app import app
from admin import admin
from acesso import autenticar, configurar_acesso, somente_aluno, usuario_atual
from catalogo import DESCRICOES, MODALIDADES, consultar_turmas, ler_csv
from dados import achar, ler_alunos, salvar_aluno, senha_valida


configurar_acesso(app)
app.register_blueprint(admin)


@app.route("/")
def home():
    return render_template("home.html")

@app.route("/turmas")
def turmas():
    modalidade = request.args.get("modalidade", "").strip().lower()
    grupos = {}
    aviso = ""

    if modalidade and modalidade not in MODALIDADES:
        aviso = "Escolha uma modalidade disponível no filtro."
    else:
        try:
            grupos = consultar_turmas(modalidade)
            if not grupos:
                aviso = "Não há turmas ativas para esta seleção."
        except OSError:
            app.logger.exception("Não foi possível ler turmas.csv")
            aviso = "Não foi possível carregar as turmas agora. Tente novamente em instantes."

    return render_template("turmas.html", grupos=grupos, modalidades=MODALIDADES,
                           descricoes=DESCRICOES, modalidade_selecionada=modalidade, aviso=aviso)

@app.route("/servicos")
def servicos():
    return redirect(url_for("planos"))


@app.route("/planos")
def planos():
    try:
        cadastrados = ler_csv("planos.csv")
        planos_divulgados = [plano for plano in cadastrados if (plano.get("nome") or "").strip()]
        erro_planos = False
    except OSError:
        app.logger.exception("Não foi possível ler planos.csv")
        planos_divulgados, erro_planos = [], True

    return render_template("servicos.html", planos=planos_divulgados, erro_planos=erro_planos)


@app.route("/login", methods=["GET", "POST"])
def login():
    conta = usuario_atual()
    erro = ""
    if request.method == "POST":
        conta = autenticar(request.form.get("email", ""), request.form.get("senha", ""))
        if conta:
            session.clear()
            session["usuario_id"] = conta["id"]
        else:
            erro = "E-mail ou senha inválidos."
    if conta:
        endpoint = "admin.painel" if conta["perfil"] == "admin" else "perfil"
        return redirect(url_for(endpoint))
    return render_template("login.html", erro=erro, email=request.form.get("email", ""))


@app.post("/logout")
def logout():
    session.clear()
    flash("Você saiu da sua conta.")
    return redirect(url_for("login"))


@app.route("/cadastro", methods=["GET", "POST"])
def cadastro():
    if usuario_atual():
        return redirect(url_for("login"))
    dados = {}
    erro = ""
    if request.method == "POST":
        campos = ("nome", "nascimento", "telefone", "email", "responsavel_nome",
                  "responsavel_telefone", "responsavel_vinculo", "responsavel_autorizacao")
        dados = {campo: request.form.get(campo, "") for campo in campos}
        senha = request.form.get("senha", "")
        try:
            if not senha_valida(senha):
                raise ValueError("Escolha uma senha de 8 a 128 caracteres.")
            salvar_aluno({**dados, "senha": senha})
        except ValueError as falha:
            erro = str(falha)
        except OSError:
            app.logger.exception("Erro ao salvar cadastro de aluno")
            erro = "Não foi possível concluir o cadastro agora."
        else:
            flash("Cadastro concluído. Entre com seu e-mail e senha.", "sucesso")
            return redirect(url_for("login"))
    return render_template("aluno/cadastro.html", dados=dados, erro=erro)


@app.route("/meu-cadastro", methods=["GET", "POST"])
@somente_aluno
def perfil():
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
            app.logger.exception("Erro ao atualizar cadastro de aluno")
            erro = "Não foi possível atualizar o cadastro agora."
        else:
            flash("Seus dados foram atualizados.", "sucesso")
            return redirect(url_for("perfil"))
    return render_template("aluno/perfil.html", dados=dados, erro=erro)


@app.get("/matricula")
@somente_aluno
def matricula():
    mensagem = urlencode({"text": "Olá! Gostaria de informações para solicitar minha matrícula na MB Brothers."})
    whatsapp_url = f"https://wa.me/5583982151111?{mensagem}"
    return render_template("aluno/matricula.html", whatsapp_url=whatsapp_url)
