# Etapa 07 — Proteção de sessão com HMAC-SHA-256

## 1. Identificação

- Projeto: Servidor Web Seguro — Clínica Aurora
- Equipe: Grupo 1
- Data: 06/12/2026

## 2. Objetivo

Proteger a sessão dos usuários, impedir a reutilização de tokens adulterados e limitar o tempo de autenticação.

## 3. Implementação

Foi configurado um token próprio de autenticação com HMAC-SHA-256.

O token contém o identificador do usuário e o instante de expiração. A assinatura é calculada com uma chave aleatória armazenada na variável de ambiente `AUTH_TOKEN_SECRET`, fora do repositório.

A validação utiliza `hmac.compare_digest()` para comparar as assinaturas em tempo constante.

O cookie `aurora_auth` utiliza:
- Secure;
- HttpOnly;
- SameSite=Lax;
- Validade de 30 minutos.

A sessão Flask também possui validade configurada de 30 minutos.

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

Os testes automatizados confirmaram a aceitação de tokens legítimos e a rejeição de tokens adulterados, expirados ou associados a outro usuário.

No navegador, a alteração do token provocou o encerramento da autenticação, o redirecionamento para o login e a remoção do cookie `aurora_auth`.

O logout também retornou à tela de login e removeu o cookie de autenticação.

A etapa demonstrou o uso de HMAC-SHA-256 para garantir a integridade do token e de cookies com atributos de segurança para proteger a sessão.