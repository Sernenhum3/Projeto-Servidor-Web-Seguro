
import hmac
import re
import secrets

from argon2.exceptions import (
    VerifyMismatchError,
    VerificationError,
    InvalidHashError
)

from flask import (
    Blueprint,
    abort,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for
)

from app.models.usuario import buscar_usuario, criar_usuario
from app.security.tokens import gerar_token, validar_token


autenticacao = Blueprint("autenticacao", __name__)


# Protecao CSRF e validacao do token de autenticacao.
@autenticacao.before_app_request
def proteger_requisicoes():

    # Verifica o token CSRF em todas as requisicoes POST.
    if request.method == "POST":
        esperado = session.get("_csrf_token")
        recebido = request.form.get("csrf_token", "")

        if (
            not esperado
            or not recebido
            or not hmac.compare_digest(esperado, recebido)
        ):
            abort(400)

    # Verifica o token HMAC de usuarios autenticados.
    usuario_id = session.get("usuario_id")

    if usuario_id is not None:
        nome_cookie = current_app.config["AUTH_TOKEN_COOKIE_NAME"]
        token = request.cookies.get(nome_cookie, "")
        chave = current_app.config["AUTH_TOKEN_SECRET"]

        if not validar_token(token, usuario_id, chave):
            session.clear()

            resposta = redirect(url_for("autenticacao.login"))

            resposta.delete_cookie(
                nome_cookie,
                path="/"
            )

            flash(
                "Sua sessao expirou ou nao e valida. Entre novamente.",
                "erro"
            )

            return resposta


# Disponibiliza um token CSRF para os templates.
@autenticacao.app_context_processor
def disponibilizar_csrf():

    def gerar_csrf_token():
        if "_csrf_token" not in session:
            session["_csrf_token"] = secrets.token_urlsafe(32)

        return session["_csrf_token"]

    return {"csrf_token": gerar_csrf_token}


# Pagina inicial.
@autenticacao.route("/")
def inicio():

    if "usuario_id" in session:
        return redirect(url_for("autenticacao.painel"))

    return redirect(url_for("autenticacao.login"))


# Cadastro de usuarios.
@autenticacao.route("/cadastro", methods=["GET", "POST"])
def cadastro():

    if request.method == "POST":
        nome_usuario = request.form.get("nome_usuario", "").strip()
        senha = request.form.get("senha", "")
        confirmacao = request.form.get("confirmacao", "")

        if not re.fullmatch(r"[A-Za-z0-9_.-]{3,32}", nome_usuario):
            flash(
                "O usuario deve ter de 3 a 32 caracteres "
                "e utilizar apenas letras, numeros, ponto, "
                "hifen ou sublinhado.",
                "erro"
            )
            return render_template("cadastro.html")

        if len(senha) < 12:
            flash("A senha deve possuir pelo menos 12 caracteres.", "erro")
            return render_template("cadastro.html")

        if senha != confirmacao:
            flash("As senhas nao coincidem.", "erro")
            return render_template("cadastro.html")

        hasher = current_app.extensions["password_hasher"]
        senha_hash = hasher.hash(senha)

        cadastrado = criar_usuario(nome_usuario, senha_hash)

        if not cadastrado:
            flash("Esse nome de usuario ja esta cadastrado.", "erro")
            return render_template("cadastro.html")

        flash("Cadastro realizado com sucesso! Faca seu login.", "sucesso")
        return redirect(url_for("autenticacao.login"))

    return render_template("cadastro.html")


# Login de usuarios.
@autenticacao.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":
        nome_usuario = request.form.get("nome_usuario", "").strip()
        senha = request.form.get("senha", "")

        usuario = buscar_usuario(nome_usuario)

        if usuario is None:
            flash("Usuario ou senha invalidos.", "erro")
            return render_template("login.html")

        hasher = current_app.extensions["password_hasher"]

        try:
            hasher.verify(usuario["senha_hash"], senha)

        except (VerifyMismatchError, VerificationError, InvalidHashError):
            flash("Usuario ou senha invalidos.", "erro")
            return render_template("login.html")

        # Inicia uma nova sessao apos a autenticacao.
        session.clear()
        session["usuario_id"] = usuario["id"]
        session["nome_usuario"] = usuario["nome_usuario"]
        session.permanent = True

        # Gera o token HMAC-SHA-256 do usuario.
        token = gerar_token(
            usuario["id"],
            current_app.config["AUTH_TOKEN_SECRET"],
            current_app.config["AUTH_TOKEN_MAX_AGE"]
        )

        flash("Login realizado com sucesso!", "sucesso")

        resposta = redirect(url_for("autenticacao.painel"))

        # Cookie separado, protegido e com validade de 30 minutos.
        resposta.set_cookie(
            current_app.config["AUTH_TOKEN_COOKIE_NAME"],
            token,
            max_age=current_app.config["AUTH_TOKEN_MAX_AGE"],
            secure=current_app.config["SESSION_COOKIE_SECURE"],
            httponly=True,
            samesite=current_app.config["SESSION_COOKIE_SAMESITE"],
            path="/"
        )

        return resposta

    return render_template("login.html")


# Area protegida do usuario.
@autenticacao.route("/painel")
def painel():

    if "usuario_id" not in session:
        flash("Faca login para acessar o painel.", "erro")
        return redirect(url_for("autenticacao.login"))

    return render_template(
        "painel.html",
        nome_usuario=session.get("nome_usuario")
    )


# Encerrar a sessao.
@autenticacao.route("/logout", methods=["POST"])
def logout():

    session.clear()

    flash("Voce saiu da sua conta.", "sucesso")

    resposta = redirect(url_for("autenticacao.login"))

    resposta.delete_cookie(
        current_app.config["AUTH_TOKEN_COOKIE_NAME"],
        path="/"
    )

    return resposta
