from cryptography.hazmat.primitives.ciphers.aead import AESGCM
import secrets


# Gerar uma chave temporária para o experimento
chave = AESGCM.generate_key(bit_length=128)
aesgcm = AESGCM(chave)

# Nonce fixo de 12 bytes, reutilizado apenas nesta demonstração
nonce = b"nonce-lab-01"

# Duas mensagens fictícias com o mesmo tamanho
mensagem1 = b"Mensagem teste A"
mensagem2 = b"Mensagem teste B"


def calcular_xor(a, b):
    return bytes(x ^ y for x, y in zip(a, b))


# Criptografar as duas mensagens usando a mesma chave e nonce
cifrado1 = aesgcm.encrypt(nonce, mensagem1, None)
cifrado2 = aesgcm.encrypt(nonce, mensagem2, None)

# Os últimos 16 bytes correspondem à tag de autenticação
texto_cifrado1 = cifrado1[:-16]
texto_cifrado2 = cifrado2[:-16]

# Comparar os XORs
xor_mensagens = calcular_xor(mensagem1, mensagem2)
xor_cifrados = calcular_xor(texto_cifrado1, texto_cifrado2)

print("EXPERIMENTO: REUTILIZAÇÃO DE NONCE EM AES-GCM")
print("-" * 48)

print("Mesmo nonce utilizado nas duas mensagens: Sim")
print("Mesmo tamanho das mensagens: Sim")

print("\nXOR das mensagens originais:")
print(xor_mensagens.hex())

print("\nXOR dos textos cifrados:")
print(xor_cifrados.hex())

print("\nOs resultados são iguais?")
print(xor_mensagens == xor_cifrados)

print("\n=== RETESTE APÓS A CORREÇÃO ===")

# Nonces diferentes para cada mensagem
nonce_corrigido1 = b"nonce-lab-02"
nonce_corrigido2 = b"nonce-lab-03"

# Criptografia com a mesma chave e nonces distintos
cifrado_corrigido1 = aesgcm.encrypt(
    nonce_corrigido1, mensagem1, None
)

cifrado_corrigido2 = aesgcm.encrypt(
    nonce_corrigido2, mensagem2, None
)

texto_corrigido1 = cifrado_corrigido1[:-16]
texto_corrigido2 = cifrado_corrigido2[:-16]

xor_corrigido = calcular_xor(
    texto_corrigido1,
    texto_corrigido2
)

print("Nonces diferentes:", nonce_corrigido1 != nonce_corrigido2)

print(
    "XOR dos textos cifrados igual ao XOR original:",
    xor_mensagens == xor_corrigido
)

print(
    "Mensagens recuperadas corretamente:",
    aesgcm.decrypt(nonce_corrigido1, cifrado_corrigido1, None) == mensagem1
    and aesgcm.decrypt(nonce_corrigido2, cifrado_corrigido2, None) == mensagem2
)