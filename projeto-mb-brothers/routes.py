from flask import render_template
from app import app

@app.route("/")
def home():
    return render_template("home.html")

@app.route("/turmas")
def turmas():
    return render_template("turmas.html")

@app.route("/servicos")
def servicos():
    return render_template("servicos.html")