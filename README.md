# Laboratório de Falhas Controladas — Clínica Aurora

Parte 2 do projeto acadêmico de Engenharia da Computação — Grupo 1. Esta branch contém os sete experimentos, seus relatórios, scripts e evidências.

**Integrantes:** Krystyan Douglas e Gabriel Siqueira  
**Data:** 08/12/2026  
**Branch:** `lab/falhas-controladas`
**Repositório:** https://github.com/Sernenhum3/Projeto-Servidor-Web-Seguro

## Sumário

- [1. Acessar a Parte 2 neste computador](#1-acessar-a-parte-2-neste-computador)
- [2. Acessar em outro computador](#2-acessar-em-outro-computador)
- [3. Atualizar e registrar alterações](#3-atualizar-e-registrar-alterações)
- [4. Índice das sete falhas](#4-índice-das-sete-falhas)
- [5. Preparar o ambiente Python](#5-preparar-o-ambiente-python)
- [6. Comandos dos scripts](#6-comandos-dos-scripts)
- [7. Ferramentas auxiliares](#7-ferramentas-auxiliares)
  - [Falha 4 — Teste TLS com testssl.sh](#falha-4--teste-tls-com-testsslsh)
  - [Falha 7 — Wireshark](#falha-7--wireshark)
- [8. Arquivos locais e segurança](#8-arquivos-locais-e-segurança)

## 1. Acessar a Parte 2 neste computador

Abra o Git Bash:

```bash
cd /c/Projeto-Servidor-Web-Seguro-falhas
git branch --show-current
git status --short
code .
```

A branch esperada é `lab/falhas-controladas`.

A Parte 1 permanece na pasta `/c/Projeto-Servidor-Web-Seguro`, branch `main`. As duas pastas são worktrees separadas. Confira com:

```bash
git worktree list
```

Não faça merge da branch experimental na `main` sem revisão do grupo/professor.

## 2. Acessar em outro computador

O repositório é privado; a conta GitHub precisa ter permissão de acesso.

```bash
git clone https://github.com/Sernenhum3/Projeto-Servidor-Web-Seguro.git
cd Projeto-Servidor-Web-Seguro
git fetch origin
git switch --track origin/lab/falhas-controladas
code .
```

Para voltar à Parte 1 no mesmo clone:

```bash
git switch main
```

Para manter as duas versões em pastas separadas, use `git worktree` em vez de alternar branches na mesma pasta.

## 3. Atualizar e registrar alterações

Atualizar o laboratório:

```bash
git pull --ff-only origin lab/falhas-controladas
```

Conferir:

```bash
git status --short
git branch -vv
git log --oneline --decorate -10
```

Antes de cada commit, adicione somente os arquivos necessários:

```bash
git add caminho/do/arquivo
git diff --cached --check
git diff --cached --stat
git commit -m "tipo: descricao curta"
git push
```

## 4. Índice das sete falhas

| Nº | Relatório | Cenário |
|---|---|---|
| 01 | [Certificado inválido](caderno/falhas/01-certificado-invalido.md) | SAN incorreto e certificado expirado; OpenSSL e curl. |
| 02 | [CA intermediária](caderno/falhas/02-ca-intermediaria/02-ca-intermediaria.md) | `pathLen`, `keyUsage` e validação de cadeia com OpenSSL. |
| 03 | [Cliente revogado](caderno/falhas/03-cliente-revogado/03-cliente-revogado.md) | CRL, bloqueio do certificado antigo e acesso com certificado renovado. |
| 04 | [TLS antigo e cifras fracas](caderno/falhas/04-tls-fraco/04-tls-fraco.md) | TLS 1.0/1.1/1.2 e CBC; comparação antes/depois com `testssl.sh`. |
| 05 | [Hashes de senhas](caderno/falhas/05-hashes-fracos/05-hashes-fracos.md) | MD5, SHA-256 sem salt e Argon2id; 20 amostras, mediana e CSV. |
| 06 | [Reutilização de nonce](caderno/falhas/06-nonce-reuso/06-nonce-reuso.md) | AES-GCM com nonce repetido e reteste com nonces distintos. |
| 07 | [Cookies e tokens](caderno/falhas/07-cookie-token-inseguro/07-cookie-token-inseguro.md) | Cookie por HTTP, atributos de proteção e tokens com/sem HMAC. |

## 5. Preparar o ambiente Python

Requisitos: Git for Windows/Git Bash, Python, Docker Desktop para o teste `testssl.sh` e Wireshark com Npcap para a captura local.

Na raiz desta branch:

```bash
python -m venv .venv
source .venv/Scripts/activate
python -m pip install -r app/requirements.txt
```

Em terminais novos, ative o ambiente com:

```bash
source .venv/Scripts/activate
```

A `.venv` é local e ignorada pelo Git.

## 6. Comandos dos scripts

**Falha 5 — hashes:**

```bash
python caderno/falhas/05-hashes-fracos/gerar_base.py
python caderno/falhas/05-hashes-fracos/comparar_hashes.py
```

**Falha 6 — AES-GCM:**

```bash
python caderno/falhas/06-nonce-reuso/demonstrar_nonce.py
```

**Falha 7 — tokens/HMAC:**

```bash
python caderno/falhas/07-cookie-token-inseguro/demonstrar_hmac.py
```

**Falha 7 — cookie sem proteção:**

```bash
python caderno/falhas/07-cookie-token-inseguro/servidor_cookie.py
```

Acesse `http://127.0.0.1:8080`. Encerre com `Ctrl+C` no terminal do servidor. A evidência visual `caderno/falhas/07-cookie-token-inseguro/evidencia-cookie-http.png` está anexada ao relatório.

**Falha 7 — cookie protegido:**

```bash
python caderno/falhas/07-cookie-token-inseguro/servidor_cookie_seguro.py
```

Esse servidor usa os arquivos locais da Parte 1: `servidor/certificados/fullchain.crt` e `servidor/certificados/private/server.key`. Inicia HTTP em `127.0.0.1:8081` e HTTPS em `127.0.0.1:8443`. A chave privada não está no Git.

Exemplo de teste do cookie HTTPS (com o servidor seguro em execução):

```bash
curl --cacert ca/raiz/root-ca.crt --ssl-no-revoke --resolve portal.clinica-aurora.lab:8443:127.0.0.1 -c caderno/falhas/07-cookie-token-inseguro/cookies-teste.txt -i https://portal.clinica-aurora.lab:8443/
```

A opção `--ssl-no-revoke` corresponde ao teste específico com Schannel e não comprova a verificação de revogação. O arquivo `cookies-teste.txt` é temporário e ignorado pelo Git. O aviso Schannel `missing close_notify` pode aparecer após a resposta; registre-o como observação de encerramento TLS, não como resultado do atributo Secure.

## 7. Ferramentas auxiliares

### Falha 4 — Teste TLS com testssl.sh

O experimento utiliza um Nginx isolado em Docker, sem modificar o servidor principal.

Arquivos necessários:

- `caderno/falhas/04-tls-fraco/nginx-fraco.conf`
- `caderno/falhas/04-tls-fraco/nginx-seguro.conf`
- `caderno/falhas/04-tls-fraco/fullchain.crt`
- `caderno/falhas/04-tls-fraco/server.key` (arquivo local, não versionado).

O certificado e a chave privada precisam pertencer ao mesmo par criptográfico. Em outro computador, será necessário preparar um certificado e uma chave correspondentes seguindo os procedimentos da PKI.

**Reprodução do experimento:**

```bash
# Criar a rede experimental, caso ainda não exista
docker network inspect tls-falha04 >/dev/null 2>&1 || docker network create tls-falha04

# Limpar o contêiner experimental, caso exista
docker rm -f nginx-falha04 >/dev/null 2>&1 || true

# Iniciar a configuração vulnerável
MSYS_NO_PATHCONV=1 docker run -d \
  --name nginx-falha04 \
  --network tls-falha04 \
  -p 127.0.0.1:9446:443 \
  --mount "type=bind,source=$(pwd -W)/caderno/falhas/04-tls-fraco,target=/etc/nginx/certs,readonly" \
  --mount "type=bind,source=$(pwd -W)/caderno/falhas/04-tls-fraco/nginx-fraco.conf,target=/etc/nginx/conf.d/default.conf,readonly" \
  nginx:stable-alpine

# Testar protocolos e cifras
docker run --rm \
  --network tls-falha04 \
  ghcr.io/testssl/testssl.sh:3.2 \
  --protocols --cipher-per-proto nginx-falha04:443

# Substituir pela configuração corrigida
docker rm -f nginx-falha04

MSYS_NO_PATHCONV=1 docker run -d \
  --name nginx-falha04 \
  --network tls-falha04 \
  -p 127.0.0.1:9446:443 \
  --mount "type=bind,source=$(pwd -W)/caderno/falhas/04-tls-fraco,target=/etc/nginx/certs,readonly" \
  --mount "type=bind,source=$(pwd -W)/caderno/falhas/04-tls-fraco/nginx-seguro.conf,target=/etc/nginx/conf.d/default.conf,readonly" \
  nginx:stable-alpine

# Executar novamente a análise
docker run --rm \
  --network tls-falha04 \
  ghcr.io/testssl/testssl.sh:3.2 \
  --protocols --cipher-per-proto nginx-falha04:443

# Encerrar o ambiente experimental
docker rm -f nginx-falha04
docker network rm tls-falha04
```

### Falha 7 — Wireshark

Para capturar o tráfego HTTP:

1. Inicie `servidor_cookie.py`.
2. No Wireshark, selecione `Adapter for loopback traffic capture`.
3. Utilize o filtro:

```text
tcp.port == 8080
```

A captura do Wireshark está disponível em [`evidencia-cookie-http.png`](caderno/falhas/07-cookie-token-inseguro/evidencia-cookie-http.png) e integra o relatório da Falha 07.

## 8. Arquivos locais e segurança

Os relatórios e evidências não incluem as chaves privadas usadas nos experimentos. Alguns cenários de certificados/CA dependem de material local ignorado pelo Git; para reproduzi-los em outra máquina, gere novas chaves e certificados seguindo os procedimentos documentados. Não recupere chaves privadas do histórico e não publique `.key`, `.pem` privado, `.p12`, `.pfx`, `.env`, `.csr` ou `.srl`.

A `.gitignore` evita que esses arquivos sejam adicionados por engano, mas não remove arquivos já rastreados. Confira `git status --short` antes de cada commit.