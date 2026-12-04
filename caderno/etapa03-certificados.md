# Etapa 03 — Emissão dos certificados

## 1. Identificação

- Projeto: Servidor Web Seguro — Clínica Aurora
- Equipe: Grupo 1
- Data: 03/12/2026
- Horário: [Preencher]
- Autor: [Nome dos integrantes]

## 2. Objetivo

Emitir e validar o certificado de autenticação do cliente,
utilizando a CA intermediária do projeto.

O certificado deve seguir a Ficha 01:

- Algoritmo: ECDSA P-256.
- Assinatura: SHA-384.
- Validade: 30 dias.
- Finalidade: clientAuth.

## 3. Hipótese

Esperamos que a CA intermediária consiga emitir um
certificado de cliente válido, utilizando ECDSA P-256,
com assinatura SHA-384 e validade de 30 dias.

Também esperamos que a cadeia de confiança seja
validada pela CA raiz.

## 4. Geração da chave privada

Foi gerada uma chave privada ECDSA P-256,
protegida por senha utilizando AES-256-CBC.

Comando:

```bash
openssl genpkey -algorithm EC \
-pkeyopt ec_paramgen_curve:prime256v1 \
-aes-256-cbc \
-out cliente/certificados/private/client.key
```

## Exportação PKCS#12

O certificado do cliente foi exportado para o formato
PKCS#12, incluindo a chave privada e o certificado
da CA intermediária.

Arquivo gerado:

`cliente/certificados/client.p12`

A exportação foi protegida por senha.

A validação foi realizada com:

```bash
openssl pkcs12 -info \
-in cliente/certificados/client.p12 \
-noout
```

Resultado observado:

- MAC SHA-256.
- PBES2 com PBKDF2.
- AES-256-CBC.
- Shrouded Keybag.
- Dois Certificate bags.

O arquivo PKCS#12 foi protegido pelo `.gitignore`,
não sendo publicado no GitHub.