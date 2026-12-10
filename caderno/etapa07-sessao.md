# Etapa 07 — Proteção de sessão com HMAC-SHA-256

**Projeto:** Servidor Web Seguro — Clínica Aurora  
**Equipe:** Grupo 1 — Krystyan Douglas e Gabriel Siqueira  
**Data:** 06/12/2026

## 2. Objetivo

Proteger a sessão dos usuários, impedir a reutilização de tokens adulterados e limitar o tempo de autenticação.

## 3. Implementação

Configuramos um token próprio de autenticação com HMAC-SHA-256.

O token contém o identificador do usuário e o instante de expiração. A assinatura é calculada com uma chave aleatória armazenada na variável de ambiente `AUTH_TOKEN_SECRET`, fora do repositório.

A validação utiliza `hmac.compare_digest()` para comparar as assinaturas em tempo constante.

O cookie `aurora_auth` utiliza:
- Secure;
- HttpOnly;
- SameSite=Lax;
- Validade de 30 minutos.

A sessão Flask também possui validade configurada de 30 minutos. A configuração `COOKIE_SECURE=1` do Docker habilita Secure; fora do Compose o padrão atual é desativado. O token usa Base64 URL-safe e HMAC, não criptografia. A aplicação verifica a associação do UID com a sessão Flask; o logout remove os cookies do navegador, mas não há revogação centralizada de cópias anteriores até a expiração. A proteção CSRF adicional usa um valor aleatório associado à sessão e valida os formulários POST.

## 4. Testes realizados

| Teste | Resultado |
|---|---|
| Geração de token válido | Aprovado |
| Token associado a outro usuário | Rejeitado |
| Token adulterado | Rejeitado |
| Token expirado | Rejeitado |
| Cookies com atributos de proteção | Conferidos no navegador |
| Logout e remoção do cookie de autenticação | Aprovado |

## 5. Evidências e conclusão

Os testes registrados confirmaram a aceitação de tokens legítimos e a rejeição de tokens adulterados, expirados ou associados a outro usuário.

No navegador, a alteração do token provocou o encerramento da autenticação, o redirecionamento para o login e a remoção do cookie `aurora_auth`.

O logout também retornou à tela de login e removeu o cookie de autenticação.

A etapa demonstrou o uso de HMAC-SHA-256 para garantir a integridade do token e de cookies com atributos de segurança para proteger a sessão.

## 6. Procedimento de verificação

Inicialização e acompanhamento dos serviços da aplicação:

```bash
docker compose up -d --build
docker compose ps
docker compose logs --since=10m flask-app nginx
```

Realizamos a validação funcional pela interface da aplicação. O procedimento de verificação consiste em:

1. Acessar o portal pelo navegador do laboratório e autenticar uma conta sintética.
2. Nas ferramentas de desenvolvedor, conferir Secure, HttpOnly, SameSite e expiração dos cookies `session` e `aurora_auth`; mascarar os valores em qualquer captura.
3. Verificar o comportamento de token válido, UID divergente, token alterado e expirado usando somente credenciais sintéticas próprias. As funções responsáveis são `gerar_token` e `validar_token` em `app/security/tokens.py`.
4. Encerrar a sessão e verificar o retorno à tela de login e a remoção do cookie.

As verificações devem utilizar contas sintéticas, sem expor chaves, senhas ou valores de cookies. Os atributos e a validade são conferidos nas ferramentas de desenvolvedor do navegador.