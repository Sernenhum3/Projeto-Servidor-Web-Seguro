# Servidor Web Seguro — Clínica Aurora

Projeto acadêmico de Engenharia da Computação — Grupo 1.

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

- `etapa02-ca-raiz.md` — criação da CA raiz;
- `etapa03-certificados.md` — emissão dos certificados finais de servidor e cliente;
- `etapa04-ca-intermediaria.md` — criação, assinatura e validação da CA intermediária;
- `etapa05-servidor.md` — Nginx, HTTPS, TLS 1.3, HSTS e mTLS;
- `etapa06-crl.md` — emissão, revogação e integração de CRLs;
- `etapa06-login.md` — autenticação com Argon2id;
- `etapa07-sessao.md` — sessões e HMAC-SHA-256;
- `etapa08-dados-repouso.md` — proteção de arquivos com AES-256-GCM.

### Requisitos

- Git for Windows e Git Bash;
- Docker Desktop com contêineres Linux;
- Docker Compose v2;
- OpenSSL disponível no Git Bash.

Confira:

```bash
git --version
docker --version
docker compose version
openssl version
```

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

O Compose também utiliza a chave mestra externa em `C:/CA-Offline-Grupo1/private/file-master.env`. Esse arquivo deve conter `FILE_MASTER_KEY` e permanecer fora do repositório. Preserve a chave mestra original se já houver arquivos criptografados; substituí-la pode impedir a recuperação desses arquivos. Em outro computador, ajuste o caminho do secret no `docker-compose.yml` para o arquivo protegido dessa máquina.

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

As rotas principais são `/cadastro`, `/login`, `/painel` e `/logout`. Os testes administrativos com mTLS estão descritos em `caderno/etapa05-servidor.md`.

### Situação da Parte 1

| Etapa | Situação documentada |
|---|---|
| Ambiente e estrutura | Concluída |
| CA raiz e intermediária | Documentadas nas etapas 02 e 04; certificados públicos e configurações conferidos. |
| Certificados de servidor e cliente | Emitidos e utilizados nos testes; completar os dados e evidências que faltam no registro da etapa 03. |
| CRL | Concluída conforme `caderno/etapa06-crl.md`: emissão, revogação, publicação HTTP e validação pelo Nginx documentadas. |
| Servidor HTTPS/mTLS | Testes documentados em `caderno/etapa05-servidor.md`: TLS 1.3, rejeição de TLS 1.2, cifras, HSTS, mTLS e análise com `testssl.sh`. As capturas listadas na seção de evidências ainda devem ser anexadas, se exigidas. |
| Login Argon2id | Concluída; cadastro, autenticação e medições documentados. |
| Sessão HMAC-SHA-256 | Concluída; integridade do token, expiração, cookies e logout documentados. |
| Dados em repouso AES-256-GCM | Concluída; criptografia, recuperação, isolamento entre usuários e rejeição de adulteração documentados. |

## 6. Parte 2 — sete falhas controladas

A Parte 2 foi executada e documentada na branch publicada `lab/falhas-controladas`. Consulte o [índice das sete falhas](https://github.com/Sernenhum3/Projeto-Servidor-Web-Seguro/tree/lab/falhas-controladas/caderno/falhas).

Os experimentos usam dados fictícios e serviços locais/contêineres separados da versão estável. Não faça merge da branch experimental na `main` antes da revisão do grupo/professor.

## 7. Regras do repositório

- Trabalhe na `main` para mudanças da versão estável.
- Trabalhe em `lab/falhas-controladas` para os experimentos.
- Não use `git add .` sem conferir antes o que será incluído.
- Não versionar chaves privadas, arquivos `.env`, arquivos `.csr`/`.srl` gerados, bancos locais ou a chave mestra.
- `.gitignore` não remove arquivos já versionados; para deixar de rastreá-los sem apagar a cópia local, use `git rm --cached caminho`.
- O `.dockerignore` também deve excluir materiais privados do contexto de build.
