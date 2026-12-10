# Etapa 08 — Proteção de dados em repouso

**Projeto:** Servidor Web Seguro — Clínica Aurora  
**Equipe:** Grupo 1 — Krystyan Douglas e Gabriel Siqueira  
**Data:** 08/12/2026

## 1. Objetivo

Implementar o armazenamento seguro de arquivos enviados pelos usuários, protegendo seu conteúdo contra acesso direto aos dados armazenados no servidor.

## 2. Implementação

Utilizamos criptografia autenticada AES-256-GCM.

Cada arquivo recebe uma chave de dados (DEK) individual, gerada aleatoriamente com 256 bits. Essa chave é utilizada para criptografar o conteúdo do arquivo.

A DEK também é protegida por uma chave mestra de 256 bits, armazenada fora do repositório.

Para cada operação de criptografia são utilizados nonces aleatórios de 12 bytes. Os dados adicionais autenticados (AAD) vinculam os registros aos seus identificadores.

O armazenamento contém os metadados necessários para a recuperação:
- Identificador e versão do formato.
- Nonce, texto cifrado e tag do arquivo.
- Nonce, texto cifrado e tag da DEK.

O conteúdo original não é armazenado em texto puro na pasta de arquivos criptografados. Os nomes originais, proprietários e datas permanecem legíveis no SQLite. A proteção implementada se refere ao conteúdo persistido no armazenamento cifrado; os buffers temporários do upload não fazem parte dessa garantia. O limite do Flask é 16 MiB, mas o Nginx não possui `client_max_body_size` explícito, portanto o proxy pode recusar uploads maiores antes do Flask.

## 3. Proteção da chave mestra

A chave mestra é armazenada em arquivo externo ao repositório:

`C:\CA-Offline-Grupo1\private\file-master.env`

O Docker Compose disponibiliza esse arquivo ao container Flask por meio de um secret, sem incorporá-lo à imagem da aplicação.

A aplicação verifica durante a inicialização se a chave está configurada e possui 32 bytes.

## 4. Controle de acesso

O gerenciamento de arquivos exige autenticação.

Cada registro de arquivo está associado ao usuário responsável pelo envio. No download, a aplicação verifica se o arquivo pertence ao usuário autenticado.

A descriptografia e a validação da tag de autenticação são realizadas antes de disponibilizar o conteúdo.

## 5. Testes realizados

| Teste | Resultado |
|---|---|
| Carregamento da chave mestra no container | Aprovado |
| Upload de arquivo | Aprovado |
| Armazenamento do conteúdo criptografado | Aprovado |
| Download e recuperação do conteúdo original | Aprovado |
| Bloqueio de acesso por outro usuário | Aprovado — HTTP 404 |
| Rejeição de arquivo com conteúdo adulterado | Aprovado |
| Descriptografia dentro do container Docker | Aprovado |

O teste de recuperação dentro do container confirmou que o conteúdo descriptografado era idêntico ao arquivo original.

## 6. Resultado

A aplicação passou a armazenar arquivos utilizando AES-256-GCM, com uma DEK individual por arquivo e proteção da chave de dados por uma chave mestra externa ao projeto.

Os testes confirmaram a recuperação dos arquivos legítimos, a restrição de acesso entre usuários e a rejeição de conteúdo adulterado.


## 7. Arquivos responsáveis e procedimento de verificação

- `app/security/arquivos.py`: DEK de 256 bits, dois nonces de 12 bytes, tags de 16 bytes, AAD e AES-GCM para conteúdo e DEK.
- `app/routes/arquivos.py`: upload, download, controle por proprietário e tratamento de `InvalidTag` (HTTP 500 antes do envio do conteúdo).
- `app/models/arquivo.py`: metadados e consulta vinculada ao usuário.
- `app/config.py`, `app/__init__.py` e `docker-compose.yml`: carregamento e validação da chave mestra externa.

Inicialização e acompanhamento dos serviços da aplicação:

```bash
docker compose up -d --build
docker compose ps
docker compose logs --since=10m flask-app nginx
```

Realizamos os testes funcionais pela aplicação. O procedimento de verificação utiliza somente contas e arquivos sintéticos:

1. Enviar um arquivo de teste e conferir a existência do registro cifrado em `app/instance/arquivos/` (JSON com nonce, ciphertext, tag e DEK protegida). Base64 é codificação, não a proteção criptográfica.
2. Baixar o arquivo e comparar os bytes com o original; como verificação complementar no Git Bash, `cmp arquivo-original.txt arquivo-baixado.txt` ou `sha256sum arquivo-original.txt arquivo-baixado.txt` (substituir pelos nomes efetivos).
3. Confirmar que uma segunda conta sintética não consegue baixar o arquivo da primeira.
4. Em cópia descartável do ambiente/dados, alterar um byte do conteúdo cifrado, solicitar download e verificar que a aplicação recusa a recuperação antes da entrega. Preservar o original e retestar após restaurá-lo. Não modificar documentos reais nem a chave mestra.

A chave mestra deve permanecer fora do repositório. A perda dessa chave impede recuperar as DEKs protegidas por ela. As verificações utilizam apenas arquivos e contas sintéticos.