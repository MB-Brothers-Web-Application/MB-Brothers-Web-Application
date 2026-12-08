import os

from flask import Flask

from dados import chave_local, iniciar_dados


app = Flask(__name__)
app.config.update(
    SECRET_KEY=chave_local(),
    MAX_CONTENT_LENGTH=32 * 1024,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.environ.get("MB_COOKIE_SECURE") == "1",
)
iniciar_dados()
