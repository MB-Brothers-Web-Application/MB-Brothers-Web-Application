from flask import redirect, render_template, request, url_for
from app import app
from catalogo import MODALIDADES, consultar_turmas, ler_csv

@app.route("/")
def home():
    return render_template("home.html")

@app.route("/turmas")
def turmas():
    modalidade = request.args.get("modalidade", "").strip().lower()
    modalidade_invalida = bool(modalidade and modalidade not in MODALIDADES)
    erro_turmas = False
    turmas_disponiveis = []

    if not modalidade_invalida:
        try:
            turmas_disponiveis = consultar_turmas(modalidade)
        except OSError:
            app.logger.exception("Não foi possível ler turmas.csv")
            erro_turmas = True

    return render_template(
        "turmas.html",
        modalidades=MODALIDADES,
        modalidade_selecionada=modalidade,
        modalidade_invalida=modalidade_invalida,
        erro_turmas=erro_turmas,
        turmas=turmas_disponiveis,
    )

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
