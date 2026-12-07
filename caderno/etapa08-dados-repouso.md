cat > caderno/etapa08-dados-repouso.md <<'EOF'
# Etapa 8 — Proteção de dados em repouso

## 1. Objetivo

Implementar o armazenamento seguro de arquivos enviados pelos usuários, protegendo seu conteúdo contra acesso direto aos dados armazenados no servidor.

## 2. Implementação

Foi utilizada criptografia autenticada AES-256-GCM.

Cada arquivo recebe uma chave de dados (DEK) individual, gerada aleatoriamente com 256 bits. Essa chave é utilizada para criptografar o conteúdo do arquivo.

A DEK também é protegida por uma chave mestra de 256 bits, armazenada fora do repositório.

Para cada operação de criptografia são utilizados nonces aleatórios de 12 bytes. Os dados adicionais autenticados (AAD) vinculam os registros aos seus identificadores.

O armazenamento contém os metadados necessários para a recuperação:
- Identificador e versão do formato.
- Nonce, texto cifrado e tag do arquivo.
- Nonce, texto cifrado e tag da DEK.

O conteúdo original não é armazenado em texto puro na pasta de arquivos criptografados.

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
EOF