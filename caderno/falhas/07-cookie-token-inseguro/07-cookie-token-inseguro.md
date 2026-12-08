# Falha 07 — Cookies e tokens desprotegidos

## 1. Hipótese

Cookies sem o atributo Secure podem ser transmitidos por conexões HTTP sem criptografia.

A ausência de HttpOnly permite que scripts executados na página acessem o cookie.

Tokens sem HMAC não possuem mecanismo de verificação de integridade, permitindo alterações não detectadas.

## 2. Objetivo

Demonstrar a exposição de cookies em uma comunicação HTTP e comparar o comportamento de tokens com e sem autenticação HMAC.

## 3. Execução

Foi criado um servidor HTTP local em Python, utilizando dados fictícios.

O servidor foi executado em 127.0.0.1:8080 e enviou um cookie sem os atributos Secure e HttpOnly.

A comunicação foi capturada utilizando o Wireshark, por meio da interface de loopback.

Também foi desenvolvido um script em Python para comparar tokens sem HMAC e tokens protegidos por HMAC-SHA256.

## 4. Evidências e resultados

### Cookies

Na captura realizada pelo Wireshark, foi identificado o seguinte cabeçalho:

```text
Cookie: lab_session=usuario-ficticio
```

O cookie foi transmitido em texto legível durante a comunicação HTTP.

Resultado: a captura de tela anexada abaixo mostra o fluxo TCP acompanhado no Wireshark. A requisição `GET /verificar HTTP/1.1` contém o cabeçalho `Cookie: lab_session=usuario-ficticio`, e a resposta `HTTP/1.0 200 OK` confirma que o servidor recebeu o cookie.

![Captura do Wireshark mostrando o cookie fictício na requisição HTTP](evidencia-cookie-http.png)

A imagem é a evidência visual da análise. O arquivo original de captura `.pcapng` não foi fornecido nesta atualização.

### Tokens

Foram realizados dois testes utilizando dados fictícios.

**Token sem HMAC:**
- Perfil original: visitante.
- Perfil alterado: administrador.
- Resultado: token alterado aceito pelo verificador experimental.

**Token com HMAC:**
- Conteúdo alterado mantendo a assinatura original.
- Resultado: token rejeitado.
- Motivo: assinatura HMAC inválida.

## 5. Correção

### Proteção dos cookies

A correção consiste em:

- Utilizar HTTPS para a comunicação.
- Configurar o atributo Secure.
- Configurar o atributo HttpOnly.
- Utilizar SameSite para reduzir riscos de requisições entre sites.

### Proteção dos tokens

Utilizar HMAC-SHA256 para autenticar o conteúdo dos tokens e verificar sua integridade antes de aceitá-los.

## 6. Reteste

### Cookies

Foi criado um segundo servidor experimental,
utilizando HTTPS e os atributos de proteção.

Configuração do cookie:

- Secure.
- HttpOnly.
- SameSite=Lax.

O cabeçalho Set-Cookie confirmou os três atributos.

O arquivo de cookies do curl registrou o atributo
HttpOnly e a indicação Secure.

Teste por HTTP:

Resultado: nenhum cookie recebido.

Conclusão: o atributo Secure impediu o envio
do cookie pela comunicação HTTP.

Teste por HTTPS:

Resultado: lab_session=usuario-ficticio recebido.

Conclusão: o cookie foi enviado normalmente
pela comunicação HTTPS.

Observação: o curl apresentou o aviso
missing close_notify após receber a resposta HTTP.
O encerramento TLS não foi realizado de maneira limpa,
mas a resposta HTTP e o cookie foram recebidos.

### Tokens

O script foi executado novamente com os seguintes resultados:

- Token sem HMAC alterado: aceito pelo verificador experimental.
- Token com HMAC alterado: rejeitado.
- Motivo: assinatura HMAC inválida.

O teste confirmou a detecção de alterações
no conteúdo do token protegido por HMAC.

## 7. Conclusão

O experimento demonstrou a exposição de cookies em uma comunicação HTTP e a ausência de verificação de integridade em tokens sem HMAC.

Foram identificadas medidas de correção para os dois problemas.

O reteste confirmou que o cookie protegido não foi enviado por HTTP e foi recebido por HTTPS. Os atributos Secure, HttpOnly e SameSite=Lax foram identificados no cabeçalho Set-Cookie. O teste de integridade dos tokens também confirmou a rejeição de conteúdo alterado quando protegido por HMAC.