import base64
import hashlib
import hmac
import json


# Chave fictícia, exclusiva para o experimento
CHAVE = b"chave-ficticia-laboratorio-2026"


def codificar(dados):
    conteudo = json.dumps(dados, separators=(",", ":")).encode()
    return base64.urlsafe_b64encode(conteudo).rstrip(b"=").decode()


def decodificar(token):
    token += "=" * (-len(token) % 4)
    conteudo = base64.urlsafe_b64decode(token)
    return json.loads(conteudo)


def gerar_assinatura(conteudo):
    return hmac.new(
        CHAVE,
        conteudo.encode(),
        hashlib.sha256
    ).digest()


# Dados fictícios
usuario = {
    "usuario": "usuario-ficticio",
    "perfil": "visitante"
}

usuario_alterado = {
    "usuario": "usuario-ficticio",
    "perfil": "administrador"
}


# PARTE 1 — Token sem HMAC
token_original = codificar(usuario)
token_alterado = codificar(usuario_alterado)

print("=== TOKEN SEM HMAC ===")

dados_recebidos = decodificar(token_alterado)

print("Token alterado foi aceito.")
print("Perfil recebido:", dados_recebidos["perfil"])


# PARTE 2 — Token com HMAC
conteudo = codificar(usuario)
assinatura = gerar_assinatura(conteudo)

token_assinado = (
    conteudo + "." +
    base64.urlsafe_b64encode(assinatura).decode()
)

# Alteração dos dados, mantendo a assinatura original
conteudo_alterado = codificar(usuario_alterado)

token_modificado = (
    conteudo_alterado + "." +
    base64.urlsafe_b64encode(assinatura).decode()
)

print("\n=== TOKEN COM HMAC ===")

parte_dados, parte_assinatura = token_modificado.split(".")

assinatura_recebida = base64.urlsafe_b64decode(parte_assinatura)
assinatura_esperada = gerar_assinatura(parte_dados)

if hmac.compare_digest(assinatura_recebida, assinatura_esperada):
    print("Token aceito.")
else:
    print("Token rejeitado.")
    print("Motivo: assinatura HMAC inválida.")