# Falha 07 — Cookies e tokens desprotegidos

# Falha 07 — Cookies e tokens desprotegidos

## 1. Hipótese

Cookies sem os atributos Secure e HttpOnly podem ficar expostos durante a comunicação.

Tokens sem HMAC não possuem um mecanismo de verificação de integridade, permitindo alterações no conteúdo sem que sejam identificadas.

## 2. Objetivo

Demonstrar a exposição de cookies em uma comunicação HTTP e comparar o comportamento de tokens com e sem autenticação HMAC.

## 3. Execução

Foi criado um servidor HTTP local em Python, utilizando dados fictícios.

O servidor foi executado no endereço `127.0.0.1:8080`, enviando um cookie sem os atributos Secure e HttpOnly.

A comunicação foi capturada utilizando o Wireshark, por meio da interface de loopback.

Também foi desenvolvido um script em Python para comparar tokens sem HMAC e tokens protegidos por HMAC-SHA256.

## 4. Resultados — Cookies

Na captura realizada pelo Wireshark, foi identificado o seguinte cabeçalho:

```text
Cookie: lab_session=usuario-ficticio
```

O cookie foi transmitido em texto legível durante a comunicação HTTP.

**Resultado:** a captura confirmou a exposição do cookie na comunicação sem criptografia.

## 5. Resultados — Tokens

Foram realizados dois testes utilizando dados fictícios.

**Token sem HMAC:**
- Conteúdo original: perfil visitante.
- Conteúdo alterado: perfil administrador.
- Resultado: token alterado aceito pelo verificador experimental.

**Token com HMAC:**
- Conteúdo alterado mantendo a assinatura original.
- Resultado: token rejeitado.
- Motivo: assinatura HMAC inválida.

## 6. Conclusão

O experimento demonstrou os riscos de utilizar cookies sem os atributos de proteção e tokens sem mecanismos de verificação de integridade.

Para melhorar a segurança, os cookies devem utilizar os atributos Secure e HttpOnly, além de serem transmitidos por HTTPS.

Os tokens devem possuir mecanismos de autenticação e integridade, como HMAC, para detectar alterações em seu conteúdo.