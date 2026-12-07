
import base64
import json
import os
import uuid

from pathlib import Path

from cryptography.hazmat.primitives.ciphers.aead import AESGCM


TAMANHO_TAG = 16
TAMANHO_NONCE = 12


def codificar(dados):
    return base64.urlsafe_b64encode(dados).decode("ascii")


def decodificar(dados):
    return base64.b64decode(
        dados,
        altchars=b"-_",
        validate=True
    )


def validar_chave_mestra(chave_mestra):
    if not isinstance(chave_mestra, bytes):
        raise ValueError("A chave mestra deve estar em bytes.")

    if len(chave_mestra) != 32:
        raise ValueError("A chave mestra deve possuir 256 bits.")


def dados_autenticados(finalidade, identificador):
    return (
        f"clinica-aurora:{finalidade}:v1:{identificador}"
    ).encode("utf-8")


def salvar_arquivo_criptografado(
    conteudo,
    diretorio,
    chave_mestra
):
    validar_chave_mestra(chave_mestra)

    if not isinstance(conteudo, bytes):
        raise ValueError("O conteudo deve estar em bytes.")

    diretorio = Path(diretorio)
    diretorio.mkdir(parents=True, exist_ok=True)

    # Identificador aleatorio para o arquivo.
    identificador = str(uuid.uuid4())

    # Gera uma DEK aleatoria de 256 bits para este arquivo.
    dek = AESGCM.generate_key(bit_length=256)

    # Criptografa o conteudo usando AES-256-GCM.
    nonce_arquivo = os.urandom(TAMANHO_NONCE)

    resultado = AESGCM(dek).encrypt(
        nonce_arquivo,
        conteudo,
        dados_autenticados("arquivo", identificador)
    )

    texto_cifrado = resultado[:-TAMANHO_TAG]
    tag_arquivo = resultado[-TAMANHO_TAG:]

    # Protege a DEK usando a chave mestra.
    nonce_dek = os.urandom(TAMANHO_NONCE)

    resultado_dek = AESGCM(chave_mestra).encrypt(
        nonce_dek,
        dek,
        dados_autenticados("dek", identificador)
    )

    dek_cifrada = resultado_dek[:-TAMANHO_TAG]
    tag_dek = resultado_dek[-TAMANHO_TAG:]

    # Armazena os dados criptografados e seus metadados.
    registro = {
        "versao": 1,
        "id": identificador,
        "nonce": codificar(nonce_arquivo),
        "ciphertext": codificar(texto_cifrado),
        "tag": codificar(tag_arquivo),
        "dek_nonce": codificar(nonce_dek),
        "dek_ciphertext": codificar(dek_cifrada),
        "dek_tag": codificar(tag_dek)
    }

    destino = diretorio / f"{identificador}.json"
    temporario = diretorio / f".{identificador}.tmp"

    try:
        with temporario.open("x", encoding="utf-8") as arquivo:
            json.dump(registro, arquivo)

        os.replace(temporario, destino)

    finally:
        if temporario.exists():
            temporario.unlink()

    return identificador


def carregar_arquivo_criptografado(
    identificador,
    diretorio,
    chave_mestra
):
    validar_chave_mestra(chave_mestra)

    # Impede que o identificador seja usado como caminho arbitrario.
    identificador = str(uuid.UUID(identificador))

    diretorio = Path(diretorio)
    caminho = diretorio / f"{identificador}.json"

    with caminho.open("r", encoding="utf-8") as arquivo:
        registro = json.load(arquivo)

    if registro.get("versao") != 1:
        raise ValueError("Versao de arquivo nao suportada.")

    if registro.get("id") != identificador:
        raise ValueError("Identificador de arquivo invalido.")

    # Recupera e autentica a DEK usando a chave mestra.
    nonce_dek = decodificar(registro["dek_nonce"])
    dek_cifrada = decodificar(registro["dek_ciphertext"])
    tag_dek = decodificar(registro["dek_tag"])

    if len(nonce_dek) != TAMANHO_NONCE:
        raise ValueError("Nonce da DEK invalido.")

    if len(tag_dek) != TAMANHO_TAG:
        raise ValueError("Tag da DEK invalida.")

    dek = AESGCM(chave_mestra).decrypt(
        nonce_dek,
        dek_cifrada + tag_dek,
        dados_autenticados("dek", identificador)
    )

    if len(dek) != 32:
        raise ValueError("DEK recuperada possui tamanho invalido.")

    # Descriptografa o arquivo e verifica sua autenticidade.
    nonce = decodificar(registro["nonce"])
    texto_cifrado = decodificar(registro["ciphertext"])
    tag = decodificar(registro["tag"])

    if len(nonce) != TAMANHO_NONCE:
        raise ValueError("Nonce do arquivo invalido.")

    if len(tag) != TAMANHO_TAG:
        raise ValueError("Tag do arquivo invalida.")

    return AESGCM(dek).decrypt(
        nonce,
        texto_cifrado + tag,
        dados_autenticados("arquivo", identificador)
    )
