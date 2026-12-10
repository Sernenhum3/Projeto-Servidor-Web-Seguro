# Servidor Web Seguro — Clínica Aurora

Projeto acadêmico de Segurança de Dados — Engenharia da Computação, Grupo 1 (Ficha 01).

**Integrantes:** Krystyan Douglas e Gabriel Siqueira.

Servidor HTTPS de laboratório com PKI própria, autenticação mTLS administrativa, cadastro/login Argon2id, sessões autenticadas por HMAC-SHA-256 e arquivos protegidos com AES-256-GCM. Apenas dados sintéticos, em rede isolada.

## Sumário

- [Ficha 01 — parâmetros obrigatórios](#ficha-01--parâmetros-obrigatórios)
- [Arquitetura](#arquitetura)
- [1. Organização do trabalho](#1-organização-do-trabalho)
- [2. Acessar o trabalho neste computador](#2-acessar-o-trabalho-neste-computador)
- [3. Acessar em outro computador](#3-acessar-em-outro-computador)
- [4. Atualizar e conferir o Git](#4-atualizar-e-conferir-o-git)
- [5. Parte 1 — servidor seguro](#5-parte-1--servidor-seguro)
  - [Requisitos](#requisitos)
  - [Arquivos locais necessários](#arquivos-locais-necessários)
  - [Iniciar o servidor](#iniciar-o-servidor)
  - [Acesso local](#acesso-local)
  - [Situação da Parte 1](#situação-da-parte-1)
- [6. Parte 2 — sete falhas controladas](#6-parte-2--sete-falhas-controladas)
- [7. Regras do repositório](#7-regras-do-repositório)

## Ficha 01 — parâmetros obrigatórios

| Parâmetro | Ficha 01 |
|---|---|
| Domínio principal | `portal.clinica-aurora.lab` |
| SANs do servidor | DNS `portal.clinica-aurora.lab`; DNS `www.clinica-aurora.lab`; IP `10.20.1.10` |
| Validade da raiz | 10 anos (3650 dias na implementação) |
| Validade da intermediária | 5 anos (1825 dias na implementação) |
| Validade do servidor | 90 dias |
| Validade do cliente | 30 dias |
| Chaves das CAs | ECDSA P-384 (`secp384r1`) |
| Chaves do servidor e cliente | ECDSA P-256 (`secp256r1` / `prime256v1`) |
| TLS | Somente TLS 1.3 |
| Grupos TLS | X25519 e secp256r1 |
| Suítes TLS | `TLS_AES_128_GCM_SHA256`, `TLS_CHACHA20_POLY1305_SHA256` |
| Argon2id | Aproximadamente 150 ms; máximo de 64 MiB; 2 threads |

A assinatura dos certificados finais é ECDSA-SHA384, feita pela intermediária P-384; as chaves dos titulares são P-256. A aplicação utiliza Argon2id com `t=8`, `m=65536 KiB`, `p=2`. As medianas registradas são 157,238 ms (geração) e 160,388 ms (verificação isolada).

## Arquitetura

```text
Navegador -- HTTPS/TLS 1.3 --> Nginx -- HTTP interno --> Flask/Gunicorn
                              |                        |-- SQLite (hashes e metadados)
                              |-- /admin/ (mTLS + CRL)  |-- arquivos AES-256-GCM
                              |-- /crl/ (HTTP público no laboratório)
CA raiz P-384 --> CA intermediária P-384 --> servidor e cliente P-256
```

A conexão TLS termina no Nginx; o proxy utiliza HTTP na rede interna do Docker. A chave privada da raiz fica fora do servidor e as chaves/segredos locais não são versionados.

O repositório está organizado em duas partes, mantidas em branches separadas para preservar a versão estável do servidor.

## 1. Organização do trabalho

| Parte | Branch | Conteúdo |
|---|---|---|
| Parte 1 | `main` | Servidor HTTPS, infraestrutura de certificados, mTLS e aplicação Flask. |
| Parte 2 | `lab/falhas-controladas` | Sete falhas controladas, evidências, correções e retestes. |

A Parte 2 já está publicada no GitHub: [abrir os relatórios das sete falhas](https://github.com/Sernenhum3/Projeto-Servidor-Web-Seguro/tree/lab/falhas-controladas/caderno/falhas).

**Não faça merge da branch experimental na `main` sem revisão e autorização do grupo/professor.**

## 2. Acessar o trabalho neste computador

Abra o Git Bash e entre na pasta correspondente.

**Parte 1 — servidor estável:**

```bash
cd /c/Projeto-Servidor-Web-Seguro
git branch --show-current
git status --short
code .
```

A branch esperada é `main`.

**Parte 2 — laboratório de falhas:**

```bash
cd /c/Projeto-Servidor-Web-Seguro-falhas
git branch --show-current
git status --short
code .
```

A branch esperada é `lab/falhas-controladas`.

As duas pastas são *worktrees* do mesmo repositório Git. Para conferir:

```bash
git worktree list
```

Não tente abrir a branch `main` na pasta experimental enquanto ela já estiver aberta na pasta principal. Use a pasta correspondente.

## 3. Acessar em outro computador

O repositório é privado; a conta GitHub precisa ter permissão de acesso.

Clone a versão principal:

```bash
git clone https://github.com/Sernenhum3/Projeto-Servidor-Web-Seguro.git
cd Projeto-Servidor-Web-Seguro
code .
```

Para acessar a branch experimental no mesmo clone:

```bash
git fetch origin
git switch --track origin/lab/falhas-controladas
```

Para voltar à versão principal:

```bash
git switch main
```

Para manter as duas branches em pastas separadas no mesmo computador, depois do clone e do `git fetch origin`, crie uma segunda worktree:

```bash
git worktree add --track -b lab/falhas-controladas ../Projeto-Servidor-Web-Seguro-falhas origin/lab/falhas-controladas
```

## 4. Atualizar e conferir o Git

Atualizar a Parte 1:

```bash
cd /c/Projeto-Servidor-Web-Seguro
git pull --ff-only origin main
```

Atualizar a Parte 2:

```bash
cd /c/Projeto-Servidor-Web-Seguro-falhas
git pull --ff-only origin lab/falhas-controladas
```

Comandos de conferência:

```bash
git status --short
git branch -vv
git worktree list
git log --oneline --decorate -10
```

Para registrar alterações, adicione apenas os arquivos necessários. Antes do commit, confira `git status --short` e `git diff --cached --check`:

```bash
git add caminho/do/arquivo
git diff --cached --check
git diff --cached --stat
git commit -m "tipo: descricao curta"
git push
```

## 5. Parte 1 — servidor seguro

A implementação principal está na branch `main`. A documentação das etapas está em `caderno/`:

| Etapa do PDF | Caderno |
|---|---|
| 01 — Ambiente e ficha | [etapa01-ambiente-ficha.md](caderno/etapa01-ambiente-ficha.md) |
| 02 — CA raiz e intermediária | [etapa02-ca.md](caderno/etapa02-ca.md) |
| 03 — Certificados | [etapa03-certificados.md](caderno/etapa03-certificados.md) |
| 04 — CRL | [etapa04-crl.md](caderno/etapa04-crl.md) |
| 05 — Servidor HTTPS | [etapa05-servidor.md](caderno/etapa05-servidor.md) |
| 06 — Login Argon2id | [etapa06-login.md](caderno/etapa06-login.md) |
| 07 — Sessão HMAC | [etapa07-sessao.md](caderno/etapa07-sessao.md) |
| 08 — Dados em repouso | [etapa08-dados-repouso.md](caderno/etapa08-dados-repouso.md) |

Medições originais: [geração Argon2id](caderno/medicoes-argon2.csv) e [verificação Argon2id](caderno/medicao-verificacao-argon2.csv).

Organizamos o caderno em oito etapas, com hipóteses, configurações, comandos, procedimentos de verificação, resultados e conclusões. Os experimentos de falhas controladas estão na branch `lab/falhas-controladas`.

### Requisitos

- Git for Windows e Git Bash;
- Docker Desktop com contêineres Linux;
- Docker Compose v2;
- Python (para medições locais) e dependências de `app/requirements.txt`;
- OpenSSL disponível no Git Bash.

Confira:

```bash
git --version
docker --version
docker compose version
openssl version
python --version
```

Versões registradas no ambiente:

| Ferramenta | Versão registrada |
|---|---|
| Git | 2.52.0 |
| Docker | 29.8.2 |
| Docker Compose | 5.5.1 |
| OpenSSL | 3.5.4 |
| Python | 3.14.0 |

### Arquivos locais necessários

Um clone do Git não contém chaves privadas, senhas, arquivos `.env` nem a chave mestra de criptografia. Esses arquivos precisam ser provisionados localmente. Não recupere chaves privadas do histórico do Git e não as envie ao GitHub.

Confira os arquivos necessários ao Nginx:

```bash
test -f servidor/certificados/fullchain.crt && echo "fullchain: OK" || echo "fullchain: FALTA"
test -f servidor/certificados/private/server.key && echo "server.key: OK" || echo "server.key: FALTA"
test -f ca/cliente/ca-bundle.crt && echo "ca-bundle: OK" || echo "ca-bundle: FALTA"
test -f ca/crl/ca-chain.crl && echo "CRL: OK" || echo "CRL: FALTA"
```

Crie `app/.env` uma única vez, sem sobrescrever um arquivo existente:

```bash
if [ ! -f app/.env ]; then
  printf "FLASK_SECRET_KEY=%s\nAUTH_TOKEN_SECRET=%s\n" \
    "$(openssl rand -hex 32)" \
    "$(openssl rand -hex 32)" > app/.env
  echo "app/.env criado."
else
  echo "app/.env já existe; arquivo preservado."
fi
```

O Compose também utiliza a chave mestra externa em `C:/CA-Offline-Grupo1/private/file-master.env`. Esse arquivo deve conter `FILE_MASTER_KEY` em hexadecimal (64 caracteres representando 32 bytes) e permanecer fora do repositório. Não exiba o conteúdo. Para uma instalação nova sem dados anteriores, gerar uma chave aleatória de 256 bits; para uma instalação existente, preservar a chave original. A chave privada do servidor deve corresponder ao certificado vigente. As chaves privadas são provisionadas localmente. Se estiverem indisponíveis, é necessário provisionar uma identidade de laboratório autorizada, sem sobrescrever os arquivos em uso. Preserve a chave mestra original se já houver arquivos criptografados; substituí-la pode impedir a recuperação desses arquivos. Em outro computador, ajuste o caminho do secret no `docker-compose.yml` para o arquivo protegido dessa máquina.

### Iniciar o servidor

Na raiz do repositório, com os arquivos locais provisionados e o Docker Desktop ativo:

```bash
docker compose config --quiet
docker compose up -d --build
docker compose ps
docker compose exec nginx nginx -t
```

Consultar logs:

```bash
docker compose logs --since=10m flask-app nginx
docker compose logs --tail=30 nginx
```

Parar os contêineres sem apagar dados locais:

```bash
docker compose down
```

Não use `docker compose down -v` como rotina de encerramento.

### Acesso local

Para abrir pelo navegador, adicione como administrador ao arquivo `C:\Windows\System32\drivers\etc\hosts`:

```text
127.0.0.1 portal.clinica-aurora.lab
127.0.0.1 www.clinica-aurora.lab
```

Depois execute `ipconfig /flushdns` no PowerShell como administrador. Para o navegador confiar no portal, importe somente o certificado público `ca/raiz/root-ca.crt` no repositório de Autoridades de Certificação Raiz Confiáveis do Windows.

Teste HTTPS sem alterar o arquivo `hosts`:

```bash
curl --cacert ca/raiz/root-ca.crt \
  --resolve portal.clinica-aurora.lab:443:127.0.0.1 \
  https://portal.clinica-aurora.lab/login
```

As rotas principais são `/cadastro`, `/login`, `/painel`, `/logout`, `/arquivos` e `/arquivos/<identificador>/download`. A área `/admin/` exige certificado de cliente vigente e não revogado. As CRLs são publicadas em `/crl/root-ca.crl` e `/crl/intermediate-ca.crl` por HTTP. O IP `10.20.1.10` é um SAN do certificado; o arquivo `hosts` acima usa loopback e não configura esse IP na rede. Os testes administrativos com mTLS estão descritos em `caderno/etapa05-servidor.md`.

### Situação da Parte 1

| Etapa | Situação e evidências |
|---|---|
| 01 — Ambiente | Estrutura do repositório, Ficha 01 e exclusão de segredos. |
| 02 — CA | Raiz e intermediária ECDSA P-384, extensões e hierarquia. |
| 03 — Certificados | Certificados P-256, SANs, cadeia e PKCS#12. |
| 04 — CRL | Revogação, publicação HTTP e validação de certificados. |
| 05 — Servidor | TLS 1.3, HSTS, mTLS e análise testssl.sh. |
| 06 — Login | Argon2id calibrado e medições em CSV. |
| 07 — Sessão | Cookies protegidos e tokens HMAC-SHA-256. |
| 08 — Arquivos | AES-256-GCM, DEKs individuais e chave mestra externa. |

Certificados e CRLs têm vencimento: conferir a validade antes da demonstração.

## 6. Parte 2 — sete falhas controladas

A Parte 2 está documentada na branch publicada `lab/falhas-controladas`. Consulte o [índice das sete falhas](https://github.com/Sernenhum3/Projeto-Servidor-Web-Seguro/tree/lab/falhas-controladas/caderno/falhas).

Os experimentos devem usar dados fictícios e serviços locais/contêineres separados da versão estável. Não faça merge da branch experimental na `main` antes da revisão do grupo/professor.

## 7. Regras do repositório

- Trabalhe na `main` para mudanças da versão estável.
- Trabalhe em `lab/falhas-controladas` para os experimentos.
- Não use `git add .` sem conferir antes o que será incluído.
- Não versionar chaves privadas, arquivos `.env`, arquivos `.csr`/`.srl` gerados, bancos locais ou a chave mestra.
- `.gitignore` não remove arquivos já versionados; para deixar de rastreá-los sem apagar a cópia local, use `git rm --cached caminho`.
- O `.dockerignore` também deve excluir materiais privados do contexto de build.