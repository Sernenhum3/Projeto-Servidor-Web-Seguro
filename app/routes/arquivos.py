
import logging
from io import BytesIO
from pathlib import Path

from cryptography.exceptions import InvalidTag
from flask import (
    Blueprint,
    abort,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    send_file,
    session,
    url_for
)
from werkzeug.utils import secure_filename

from app.models.arquivo import (
    registrar_arquivo,
    listar_arquivos,
    buscar_arquivo
)
from app.security.arquivos import (
    salvar_arquivo_criptografado,
    carregar_arquivo_criptografado
)


arquivos = Blueprint("arquivos", __name__)


# Pagina de arquivos e envio de novos arquivos.
@arquivos.route("/arquivos", methods=["GET", "POST"])
def meus_arquivos():

    usuario_id = session.get("usuario_id")

    if usuario_id is None:
        flash("Faca login para acessar seus arquivos.", "erro")
        return redirect(url_for("autenticacao.login"))

    if request.method == "POST":

        enviado = request.files.get("arquivo")

        if enviado is None or not enviado.filename:
            flash("Selecione um arquivo.", "erro")
            return redirect(url_for("arquivos.meus_arquivos"))

        nome_original = secure_filename(enviado.filename)

        if not nome_original:
            flash("Nome de arquivo invalido.", "erro")
            return redirect(url_for("arquivos.meus_arquivos"))

        conteudo = enviado.read()

        identificador = salvar_arquivo_criptografado(
            conteudo,
            current_app.config["FILE_STORAGE_PATH"],
            current_app.extensions["file_master_key"]
        )

        cadastrado = registrar_arquivo(
            usuario_id,
            identificador,
            nome_original
        )

        if not cadastrado:
            caminho = (
                Path(current_app.config["FILE_STORAGE_PATH"])
                / f"{identificador}.json"
            )
            caminho.unlink(missing_ok=True)

            flash("Nao foi possivel registrar o arquivo.", "erro")
            return redirect(url_for("arquivos.meus_arquivos"))

        flash("Arquivo enviado e criptografado com sucesso!", "sucesso")

        return redirect(url_for("arquivos.meus_arquivos"))

    meus_arquivos = listar_arquivos(usuario_id)

    return render_template(
        "arquivos.html",
        arquivos=meus_arquivos
    )


# Download e descriptografia de um arquivo do proprio usuario.
@arquivos.route("/arquivos/<identificador>/download")
def baixar_arquivo(identificador):

    usuario_id = session.get("usuario_id")

    if usuario_id is None:
        flash("Faca login para baixar arquivos.", "erro")
        return redirect(url_for("autenticacao.login"))

    registro = buscar_arquivo(identificador, usuario_id)

    # Nao revela se um arquivo de outro usuario existe.
    if registro is None:
        abort(404)

    try:
        conteudo = carregar_arquivo_criptografado(
            registro["id"],
            current_app.config["FILE_STORAGE_PATH"],
            current_app.extensions["file_master_key"]
        )

    except (InvalidTag, OSError, ValueError, KeyError):
        current_app.logger.exception(
            "Falha na verificacao ou recuperacao de arquivo."
        )
        abort(500)

    return send_file(
        BytesIO(conteudo),
        mimetype="application/octet-stream",
        as_attachment=True,
        download_name=registro["nome_original"],
        max_age=0
    )
