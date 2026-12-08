from flask import redirect, render_template, url_for
from app import app
from catalogo import ler_csv

@app.route("/")
def home():
    return render_template("home.html")

@app.route("/turmas")
def turmas():
    return render_template("turmas.html")

@app.route("/servicos")
def servicos():
    return redirect(url_for("planos"))


@app.route("/planos")
def planos():
    try:
        cadastrados = ler_csv("planos.csv")
        planos_divulgados = [plano for plano in cadastrados if plano.get("nome", "").strip()]
        erro_planos = False
    except OSError:
        app.logger.exception("Não foi possível ler planos.csv")
        planos_divulgados, erro_planos = [], True

    return render_template("servicos.html", planos=planos_divulgados, erro_planos=erro_planos)
