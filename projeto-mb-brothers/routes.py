from flask import flash, redirect, render_template, request, session, url_for
from app import app
from acesso import autenticar, configurar_acesso, usuario_atual
from catalogo import DESCRICOES, MODALIDADES, consultar_turmas, ler_csv


configurar_acesso(app)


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
        return redirect(url_for(endpoint if endpoint in app.view_functions else "home"))
    return render_template("login.html", erro=erro, email=request.form.get("email", ""))


@app.post("/logout")
def logout():
    session.clear()
    flash("Você saiu da sua conta.")
    return redirect(url_for("login"))
