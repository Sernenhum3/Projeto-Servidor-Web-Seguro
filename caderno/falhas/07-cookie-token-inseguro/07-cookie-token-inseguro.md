# Falha 07 — Cookies e tokens desprotegidos

**Grupo:** 01 — Clínica Aurora  
**Integrantes:** Krystyan Douglas e Gabriel Siqueira  
**Data:** 07/12/2026

## 1. Hipótese

Avaliamos a exposição de cookies em HTTP e a integridade de tokens de autenticação. Nossa hipótese é que cookies sem `Secure` possam trafegar em texto legível por HTTP, que `HttpOnly` restrinja a leitura direta por JavaScript e que um token sem HMAC não detecte alterações em seu conteúdo.

## 2. Ambiente e execução

Utilizamos servidores Python vinculados exclusivamente à interface de loopback e dados fictícios. O script [`servidor_cookie.py`](servidor_cookie.py) disponibiliza HTTP em `127.0.0.1:8080` e emite um cookie sem `Secure` e `HttpOnly`. Capturamos o tráfego local com Wireshark. O script [`demonstrar_hmac.py`](demonstrar_hmac.py) compara tokens com e sem HMAC-SHA-256.

```bash
python caderno/falhas/07-cookie-token-inseguro/servidor_cookie.py
```

Acessamos `http://127.0.0.1:8080` e a rota `/verificar`. Na interface de loopback do Wireshark, utilizamos o filtro:

```text
tcp.port == 8080
```

Para a demonstração de integridade:

```bash
python caderno/falhas/07-cookie-token-inseguro/demonstrar_hmac.py
```

## 3. Evidências e resultados

### Cookies em HTTP

A captura apresenta `GET /verificar HTTP/1.1`, o cabeçalho `Cookie: lab_session=usuario-ficticio` e a resposta `HTTP/1.0 200 OK`. O cookie fictício foi recebido em texto legível.

![Captura do Wireshark demonstrando o cookie fictício em HTTP](evidencia-cookie-http.png)

### Tokens

No verificador experimental sem HMAC, alteramos o perfil fictício de visitante para administrador, e o conteúdo foi aceito. No cenário protegido, modificamos o conteúdo e mantivemos o HMAC original. A comparação com `hmac.compare_digest` identificou a assinatura inválida e rejeitou o token. O teste é restrito ao verificador didático, não ao sistema real de autorização do Flask.

## 4. Correção

Utilizamos [`servidor_cookie_seguro.py`](servidor_cookie_seguro.py), que disponibiliza HTTP em `127.0.0.1:8081` e HTTPS em `127.0.0.1:8443`. O servidor HTTPS utiliza os certificados locais do laboratório e TLS 1.3 como versão mínima, emitindo o cabeçalho:

```text
Set-Cookie: lab_session=usuario-ficticio; Path=/; Secure; HttpOnly; SameSite=Lax
```

O atributo `Secure` restringe o transporte do cookie, `HttpOnly` restringe sua leitura direta por JavaScript e `SameSite=Lax` limita determinados envios entre sites. O HMAC-SHA-256 autentica o conteúdo dos tokens com uma chave secreta.

## 5. Comandos e resultados do reteste

```bash
python caderno/falhas/07-cookie-token-inseguro/servidor_cookie_seguro.py
```

Com o servidor em execução, o teste de recepção do cookie HTTPS utilizou:

```bash
curl --cacert ca/raiz/root-ca.crt --ssl-no-revoke \
  --resolve portal.clinica-aurora.lab:8443:127.0.0.1 \
  -c caderno/falhas/07-cookie-token-inseguro/cookies-teste.txt \
  -i https://portal.clinica-aurora.lab:8443/
```

A opção `--ssl-no-revoke` pertence a esse teste específico com Schannel e não constitui evidência de validação de revogação. Os testes normais do servidor estável mantêm a validação configurada. O aviso `missing close_notify` ocorreu após o recebimento da resposta HTTP e diz respeito ao encerramento TLS.

| Verificação | Resultado registrado |
|---|---|
| Cabeçalho Set-Cookie | Secure, HttpOnly e SameSite=Lax presentes |
| Arquivo de cookies do curl | Indicações Secure e HttpOnly presentes |
| Teste HTTP | Nenhum cookie recebido |
| Teste HTTPS | Cookie fictício recebido |
| Token sem HMAC alterado | Aceito pelo verificador experimental |
| Token com HMAC alterado | Rejeitado por assinatura inválida |

### Verificação isolada dos atributos

A comparação registrada utiliza endereços HTTP e HTTPS distintos. Para isolar o efeito de `Secure`, o procedimento de reprodução deve manter o mesmo hostname e o mesmo arquivo de cookies, variando apenas o protocolo e a porta dos serviços locais. O servidor protegido inclui uma página que consulta `document.cookie`; a ausência do cookie HttpOnly nessa leitura é o resultado esperado, ainda sem evidência de execução registrada. Esses controles complementam o cabeçalho observado e não devem ser confundidos com resultados já medidos.

## 6. Conclusão

Confirmamos a exposição do cookie fictício em HTTP e a rejeição de tokens adulterados quando protegidos por HMAC. Observamos os atributos de segurança na resposta HTTPS. Mantivemos HTTPS, Secure, HttpOnly, SameSite e HMAC-SHA-256 na aplicação estável, reconhecendo que a comprovação isolada dos atributos Secure e HttpOnly requer os controles de teste descritos.