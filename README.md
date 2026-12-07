# Servidor Web Seguro e Laboratório de Falhas Controladas

Projeto acadêmico de Engenharia da Computação — **Grupo 1**  
Ambiente de laboratório isolado, com dados 100% sintéticos.

## 1. Objetivo

Construir um servidor web com HTTPS (somente TLS 1.3), uma infraestrutura própria de certificados digitais, autenticação mTLS e uma aplicação Flask com login protegido por Argon2id e sessões assinadas com HMAC-SHA-256. Também serão implementadas a criptografia de arquivos e sete falhas controladas em um ambiente isolado.

## 2. Ficha de configuração — Grupo 1

| Parâmetro | Configuração |
|---|---|
| Domínio principal | `portal.clinica-aurora.lab` |
| SANs | `portal.clinica-aurora.lab`, `www.clinica-aurora.lab`, IP `10.20.1.10` |
| Validade | Raiz: 10 anos; intermediária: 5 anos; servidor: 90 dias; cliente: 30 dias |
| Assinatura das CAs | ECDSA P-384 / SHA-384 |
| Chaves do servidor e cliente | ECDSA P-256 |
| TLS | Somente TLS 1.3 |
| Curvas | X25519 e secp256r1 |
| Cifras TLS 1.3 | TLS_AES_128_GCM_SHA256 e TLS_CHACHA20_POLY1305_SHA256 |
| Meta Argon2id | Aproximadamente 150 ms; memória máxima de 64 MiB; 2 threads |

## 3. Acesso ao repositório

O repositório é privado. Para acessá-lo, sua conta GitHub precisa ter permissão de colaborador.

Clone o projeto:

```bash
git clone https://github.com/Sernenhum3/Projeto-Servidor-Web-Seguro.git
cd Projeto-Servidor-Web-Seguro
```

Abra no VS Code:

```bash
code .
```

Para atualizar uma cópia já existente:

```bash
git pull origin main
```

## 4. Requisitos para executar o laboratório

Na máquina local, instale e inicie:

- Git for Windows, usando Git Bash;
- Docker Desktop com o mecanismo Linux em execução;
- Docker Compose v2;
- OpenSSL disponível no Git Bash.

Confira as ferramentas:

```bash
git --version
docker --version
docker compose version
openssl version
```

## 5. Arquivos locais necessários

**O repositório não contém chaves privadas nem senhas.** Isso é intencional. Um clone do GitHub, sozinho, não é suficiente para iniciar o servidor: os arquivos privados devem ser gerados localmente ou provisionados pelo procedimento autorizado da equipe.

O serviço Nginx precisa, no mínimo, dos seguintes arquivos:

- `servidor/certificados/fullchain.crt` — certificado do servidor e cadeia intermediária;
- `servidor/certificados/private/server.key` — chave privada do servidor;
- `ca/cliente/ca-bundle.crt` — autoridades confiáveis para mTLS;
- `ca/crl/ca-chain.crl` — CRLs usadas na verificação;
- `servidor/site/` — páginas servidas pelo Nginx.

Para testar o acesso administrativo com mTLS, também são necessários:

- `cliente/certificados/client.crt`;
- `cliente/certificados/private/client.key`;
- `ca/intermediaria/intermediate-ca.crt`;
- `ca/raiz/root-ca.crt`.

A chave privada da CA raiz permanece fora do repositório, no armazenamento offline do responsável pela CA. A chave da CA intermediária também deve permanecer protegida. **Nunca envie chaves privadas, arquivos PKCS#12 com credenciais ou senhas para o GitHub, nem compartilhe a chave privada de um integrante com outro.** Cada usuário deve manter sua própria chave de cliente.

Antes de iniciar, confira os arquivos locais:

```bash
test -f servidor/certificados/fullchain.crt && echo "fullchain: OK" || echo "fullchain: FALTA"
test -f servidor/certificados/private/server.key && echo "server.key: OK" || echo "server.key: FALTA"
test -f ca/cliente/ca-bundle.crt && echo "ca-bundle: OK" || echo "ca-bundle: FALTA"
test -f ca/crl/ca-chain.crl && echo "CRL: OK" || echo "CRL: FALTA"
```

Se algum arquivo necessário estiver faltando, não tente contornar a proteção nem procure uma chave privada no histórico do Git. Gere uma chave local e siga o procedimento de emissão de certificado da equipe.

### Configuração local da aplicação Flask

O Compose lê as chaves da aplicação a partir de `app/.env`. Crie esse arquivo uma única vez, na raiz do repositório, com o Git Bash:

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

As duas variáveis recebem chaves aleatórias distintas. `app/.env` é um arquivo local ignorado pelo Git; não o publique nem compartilhe. Não regenere essas chaves a cada inicialização: a troca invalida as sessões e os tokens emitidos anteriormente.

## 6. Iniciar e administrar o servidor

Com o Docker Desktop em execução, os arquivos locais necessários presentes e `app/.env` configurado, execute os comandos na raiz do repositório.

Validar o Compose sem imprimir valores das variáveis de ambiente:

```bash
docker compose config --quiet
```

Construir e iniciar a aplicação Flask/Gunicorn e o Nginx:

```bash
docker compose up -d --build
```

Conferir os serviços:

```bash
docker compose ps
```

Validar a configuração do Nginx:

```bash
docker compose exec nginx nginx -t
```

Consultar os logs dos dois serviços:

```bash
docker compose logs --since=10m flask-app nginx
```

Parar o ambiente sem apagar o banco local:

```bash
docker compose down
```

## 7. Acessar e testar o portal local

O serviço utiliza o domínio `portal.clinica-aurora.lab`.

Para abrir no navegador do Windows, adicione ao arquivo `C:\Windows\System32\drivers\etc\hosts` (editado como administrador):

```text
127.0.0.1 portal.clinica-aurora.lab
127.0.0.1 www.clinica-aurora.lab
```

Depois, limpe o cache DNS em um PowerShell como administrador:

```powershell
ipconfig /flushdns
```

Para que o Chrome confie no certificado do laboratório, importe `ca/raiz/root-ca.crt` no repositório **Autoridades de Certificação Raiz Confiáveis** do Windows. Importe somente o certificado público da raiz; nunca importe nem compartilhe a chave privada `root-ca.key`.

Para os testes pelo terminal, use `--resolve` para direcionar o domínio ao servidor local sem depender do arquivo `hosts`:

**Página de login — HTTPS:**

```bash
curl --cacert ca/raiz/root-ca.crt \
  --resolve portal.clinica-aurora.lab:443:127.0.0.1 \
  https://portal.clinica-aurora.lab/login
```

Em algumas instalações do curl para Windows (Schannel), a verificação de revogação do certificado do servidor pode exigir uma adaptação para o teste local. Se isso ocorrer, use `--ssl-no-revoke` apenas nesse teste de laboratório e registre a condição; não desative a validação do certificado ou do hostname.

As rotas públicas da aplicação são:

- `/cadastro` — criação de conta;
- `/login` — autenticação;
- `/painel` — área do usuário autenticado;
- `/logout` — encerramento da sessão por POST.

**Área administrativa sem certificado de cliente:**

```bash
curl -i --cacert ca/raiz/root-ca.crt \
  --resolve portal.clinica-aurora.lab:443:127.0.0.1 \
  https://portal.clinica-aurora.lab/admin/
```

Resultado esperado: `HTTP 403 Forbidden`.

**Área administrativa com certificado de cliente válido (mTLS):**

```bash
openssl s_client \
  -connect 127.0.0.1:443 \
  -servername portal.clinica-aurora.lab \
  -tls1_3 \
  -cert cliente/certificados/client.crt \
  -cert_chain ca/intermediaria/intermediate-ca.crt \
  -key cliente/certificados/private/client.key \
  -CAfile ca/raiz/root-ca.crt \
  -verify 2 \
  -verify_hostname portal.clinica-aurora.lab \
  -verify_return_error \
  -quiet
```

Digite a senha da chave do cliente diretamente no terminal, se for solicitada. Quando a sessão OpenSSL estiver conectada, digite **dentro da sessão OpenSSL** (não no prompt do Git Bash):

```http
GET /admin/ HTTP/1.1
Host: portal.clinica-aurora.lab
Connection: close
```

Pressione Enter duas vezes depois da última linha. Resultado esperado: `HTTP 200 OK`.

Atualmente, `/admin/` apresenta uma página HTML estática protegida por mTLS. As rotas públicas `/cadastro`, `/login` e `/painel` são servidas pela aplicação Flask atrás do Nginx, com senhas protegidas por Argon2id e token de autenticação assinado com HMAC-SHA-256.

## 8. CRL — revogação de certificados

As CRLs da CA intermediária e da CA raiz são reunidas em `ca/crl/ca-chain.crl` e configuradas no Nginx por meio de `ssl_crl`.

Os testes já realizados demonstraram:

- certificado de cliente válido: aceito pelo Nginx (`HTTP 200 OK`);
- certificado de teste revogado: rejeitado pelo Nginx (`HTTP 400 — SSL certificate error`).

A emissão, revogação, geração e validação das CRLs estão registradas em [caderno/etapa06-crl.md](caderno/etapa06-crl.md).

**Pendência do enunciado:** ainda é necessário publicar a CRL por HTTP, incluir a URL na extensão CRL Distribution Points dos certificados aplicáveis e justificar no relatório o intervalo de atualização. Os certificados atualmente emitidos não possuem essa extensão.

## 9. Documentação do laboratório

- [Criação da CA raiz](caderno/etapa02-ca-raiz.md)
- [Emissão dos certificados](caderno/etapa03-certificados.md)
- [Configuração do servidor HTTPS e mTLS](caderno/etapa05-servidor.md)
- [Geração, revogação e integração da CRL](caderno/etapa06-crl.md)
- [Login com Argon2id](caderno/etapa06-login.md)
- [Proteção de sessão com HMAC-SHA-256](caderno/etapa07-sessao.md)
- [Proteção de dados em repouso com AES-256-GCM](caderno/etapa08-dados-repouso.md)
- `caderno/falhas/` — registros das falhas controladas da Parte 2.

O caderno deve registrar hipóteses antes dos testes, comandos executados, evidências, conclusões e, nas falhas, correções e retestes. Nunca inclua chaves privadas ou senhas.

## 10. Andamento conforme o enunciado

### Parte 1 — Construção

| Etapa | Situação | Observação |
|---|---|---|
| 1. Ambiente e ficha | Concluída | Repositório, estrutura e ficha do Grupo 1 registrados. |
| 2. CA | Concluída | CA raiz e intermediária criadas e validadas. |
| 3. Certificados | Concluída | Certificados de servidor e cliente emitidos e cadeia verificada. |
| 4. CRL | Em andamento | CRLs geradas, revogação testada e Nginx integrado; falta publicação HTTP, extensão CRL Distribution Points e justificativa do intervalo. |
| 5. Servidor web | Em andamento | HTTPS TLS 1.3, HSTS, mTLS e confiança da CA raiz no Chrome funcionando; faltam o teste formal de recusa de TLS 1.2 e a verificação com testssl.sh. |
| 6. Login | Concluída | Cadastro e autenticação Flask com Argon2id, medições de parâmetros e hashes com salts aleatórios. |
| 7. Sessão | Concluída | Cookies protegidos, validade de 30 minutos, token HMAC-SHA-256 e testes de adulteração e logout. |
| 8. Dados em repouso | Concluída | AES-256-GCM, DEK individual por arquivo e chave mestra externa; upload, download, isolamento entre usuários e rejeição de adulteração testados. |

### Parte 2 — Sete falhas controladas

**Ainda não iniciada como etapa formal.** O teste de revogação feito durante a construção da CRL foi uma validação funcional da Parte 1; não substitui o exercício controlado número 3.

As sete falhas exigidas são:

1. Certificado expirado ou SAN incorreto.
2. CA intermediária sem pathLen e keyUsage adequados.
3. Certificado de cliente revogado.
4. Versões antigas de TLS ou cifras fracas.
5. Hashes MD5 ou SHA-256 sem sal, em comparação com Argon2id.
6. Reutilização de nonce em AEAD.
7. Cookie ou token desprotegido.

A Parte 2 será feita **uma falha por vez**, em branch, cópia ou contêiner separado da versão estável. Para cada falha, registrar: hipótese antes da execução, injeção da falha, evidência, correção e reteste. Usar somente dados sintéticos e o ambiente do laboratório.

## 11. Regras de segurança

- Não versionar chaves privadas, senhas, arquivos `.env` ou PKCS#12 com material secreto.
- Manter a chave privada da CA raiz offline e fora do repositório.
- Não utilizar dados reais.
- Executar falhas somente no ambiente isolado do projeto.
- Não desativar a validação de certificados para fazer os testes passarem.
