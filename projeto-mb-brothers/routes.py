from flask import redirect, render_template, request, url_for
from app import app
from catalogo import DESCRICOES, MODALIDADES, consultar_turmas, ler_csv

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
