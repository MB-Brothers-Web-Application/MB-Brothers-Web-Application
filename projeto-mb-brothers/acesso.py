from functools import wraps
from hmac import compare_digest
from secrets import token_urlsafe

from flask import abort, g, redirect, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from dados import achar, ler_usuarios


HASH_INEXISTENTE = generate_password_hash(token_urlsafe(24))


def autenticar(email, senha):
    if not senha or len(senha) > 128 or len(email) > 254:
        return None
    conta = next((u for u in ler_usuarios() if u["email"] == email.strip().lower()), None)
    confere = check_password_hash(conta["senha_hash"] if conta else HASH_INEXISTENTE, senha)
    if confere and conta and conta["ativo"] == "sim":
        return conta
    return None


def usuario_atual():
    if "usuario" not in g:
        identificador = session.get("usuario_id")
        g.usuario = achar(ler_usuarios(), identificador) if identificador else None
        if g.usuario and g.usuario["ativo"] != "sim":
            g.usuario = None
    return g.usuario


def permitir(perfil):
    def decorar(funcao):
        @wraps(funcao)
        def verificar(*args, **kwargs):
            conta = usuario_atual()
            if not conta:
                return redirect(url_for("login"))
            if conta["perfil"] != perfil:
                abort(403, "Sua conta não tem acesso a esta página.")
            return funcao(*args, **kwargs)
        return verificar
    return decorar


somente_admin = permitir("admin")
somente_aluno = permitir("aluno")


def csrf_token():
    if "_csrf" not in session:
        session["_csrf"] = token_urlsafe(32)
    return session["_csrf"]


def configurar_acesso(app):
    @app.before_request
    def proteger_formularios():
        if request.method == "POST":
            token = session.get("_csrf", "")
            enviado = request.form.get("csrf_token", "")
            if not token or not compare_digest(token.encode(), enviado.encode()):
                abort(400, "Abra o formulário novamente antes de enviar.")

    @app.context_processor
    def contexto():
        return {"csrf_token": csrf_token, "conta_atual": usuario_atual()}
