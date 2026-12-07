
import base64
import binascii
import hashlib
import hmac
import json
import time


def codificar_url(dados):
    return base64.urlsafe_b64encode(dados).rstrip(b"=").decode("ascii")


def decodificar_url(valor):
    padding = "=" * (-len(valor) % 4)

    return base64.b64decode(
        valor + padding,
        altchars=b"-_",
        validate=True
    )


def gerar_token(usuario_id, chave, validade_segundos=1800):
    if type(usuario_id) is not int or usuario_id <= 0:
        raise ValueError("Identificador de usuario invalido.")

    if not isinstance(chave, str) or not chave:
        raise ValueError("Chave HMAC nao configurada.")

    if type(validade_segundos) is not int or validade_segundos <= 0:
        raise ValueError("Validade do token invalida.")

    # Dados do usuario e instante de expiracao.
    dados = {
        "uid": usuario_id,
        "exp": int(time.time()) + validade_segundos
    }

    payload = json.dumps(
        dados,
        separators=(",", ":"),
        sort_keys=True
    ).encode("utf-8")

    payload_codificado = codificar_url(payload)

    # Assinatura HMAC-SHA-256.
    assinatura = hmac.new(
        chave.encode("utf-8"),
        payload_codificado.encode("ascii"),
        hashlib.sha256
    ).digest()

    assinatura_codificada = codificar_url(assinatura)

    return f"{payload_codificado}.{assinatura_codificada}"


def validar_token(token, usuario_id, chave):
    try:
        if not isinstance(token, str) or len(token) > 4096:
            return False

        if not isinstance(chave, str) or not chave:
            return False

        if type(usuario_id) is not int:
            return False

        partes = token.split(".")

        if len(partes) != 2:
            return False

        payload_codificado, assinatura_codificada = partes

        if not payload_codificado or not assinatura_codificada:
            return False

        assinatura_recebida = decodificar_url(
            assinatura_codificada
        )

        assinatura_esperada = hmac.new(
            chave.encode("utf-8"),
            payload_codificado.encode("ascii"),
            hashlib.sha256
        ).digest()

        # Comparacao de assinaturas em tempo constante.
        if not hmac.compare_digest(
            assinatura_recebida,
            assinatura_esperada
        ):
            return False

        payload = decodificar_url(
            payload_codificado
        )

        dados = json.loads(payload.decode("utf-8"))

        if not isinstance(dados, dict):
            return False

        token_usuario = dados.get("uid")
        expiracao = dados.get("exp")

        if type(token_usuario) is not int:
            return False

        if type(expiracao) is not int:
            return False

        if token_usuario != usuario_id:
            return False

        if expiracao <= int(time.time()):
            return False

        return True

    except (
        ValueError,
        TypeError,
        UnicodeDecodeError,
        binascii.Error,
        json.JSONDecodeError
    ):
        return False
