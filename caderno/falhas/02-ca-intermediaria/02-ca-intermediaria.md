# Falha 02 — CA intermediária sem restrições adequadas

## 1. Hipótese

Uma CA intermediária sem pathLen ou sem keyCertSign
pode permitir uma hierarquia fora da política de segurança
ou impedir a validação correta da cadeia.

## 2. Execução

Foram realizados dois cenários experimentais,
utilizando uma hierarquia de certificação separada
das autoridades certificadoras originais do projeto.

### Cenário A — Ausência de pathLen

Foi criada uma CA intermediária com CA:TRUE,
sem pathLen e com keyCertSign habilitado.

A cadeia experimental utilizada foi:

CA Raiz (pathLen:2)
-> CA Intermediária (sem pathLen)
-> CA Subordinada (pathLen:0)
-> Certificado de servidor.

Resultado: OK.

Em seguida, foi utilizada uma intermediária
com pathLen:0 na mesma posição da cadeia.

Resultado:

error 25 at 2 depth lookup:
path length constraint exceeded.

Conclusão: a restrição pathLen:0 impediu
a utilização de outra CA subordinada abaixo
da intermediária.

A CA raiz também possui seu próprio limite
pathLen:2, que continua sendo aplicado.

### Cenário B — Ausência de keyCertSign

Foi emitido um certificado de CA intermediária
com as seguintes características:

- CA:TRUE.
- pathLen:1.
- keyUsage: somente cRLSign.
- Ausência de keyCertSign.

Resultado:

error 32 at 2 depth lookup:
key usage does not include certificate signing.

Também foram apresentados erros de certificado
de CA inválido e finalidade inadequada.

Conclusão: a intermediária não possui autorização
para assinar certificados.

## 3. Evidências e comparação entre clientes

Os testes foram realizados com certificados
de uma hierarquia experimental, sem alterar
as autoridades certificadoras originais do projeto.

### OpenSSL

- Intermediária sem pathLen: cadeia aceita (OK).
- Intermediária com pathLen:0 e CA subordinada:
  erro 25 — path length constraint exceeded.

### Windows Schannel — curl

- Intermediária sem pathLen: HTTP 200 OK.
- Intermediária com pathLen:0 e CA subordinada:
  curl 60, Schannel error 0x00000400.

Conclusão: os dois clientes apresentaram
comportamentos compatíveis com a restrição
de profundidade, utilizando mensagens diferentes.

## 4. Correção

Foi utilizada uma CA intermediária corrigida,
com as seguintes extensões:

- CA:TRUE.
- pathLen:0.
- keyCertSign.
- cRLSign.

A intermediária corrigida foi utilizada para
emitir diretamente um certificado de servidor.

## 5. Reteste

Certificado utilizado: servidor-controle.crt

Resultado:

servidor-controle.crt: OK

Conclusão: a cadeia corrigida foi aceita pelo OpenSSL.

## 6. Conclusão geral

Os dois cenários inadequados foram reproduzidos:

- Ausência de pathLen: a intermediária não impôs
  seu próprio limite de profundidade.
- Ausência de keyCertSign: a intermediária não
  conseguiu assinar certificados validamente.

Após a correção das extensões da CA intermediária,
o certificado de servidor de controle foi aceito
na verificação realizada pelo OpenSSL.