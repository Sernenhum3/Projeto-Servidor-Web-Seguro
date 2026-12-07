# Falha 02 — CA intermediária sem restrições adequadas

## 1. Hipótese

Uma CA intermediária sem pathLen ou sem keyCertSign
pode permitir uma hierarquia fora da política de segurança
ou impedir a validação correta da cadeia.

## 2. Cenário A — Ausência de pathLen

Foi criada uma CA intermediária com CA:TRUE, sem pathLen
e com keyCertSign habilitado.

A cadeia experimental utilizada foi:

CA Raiz (pathLen:2)
-> CA Intermediária (sem pathLen)
-> CA Subordinada (pathLen:0)
-> Certificado de servidor.

Resultado: OK.

Em seguida, foi utilizada uma intermediária com pathLen:0
na mesma posição da cadeia.

Resultado:
error 25 at 2 depth lookup: path length constraint exceeded.

Conclusão: a restrição pathLen:0 impediu a utilização
de outra CA subordinada abaixo da intermediária.

Observação: a CA raiz também possui seu próprio limite
pathLen:2, que continua sendo aplicado.

## 3. Cenário B — Ausência de keyCertSign

Foi emitido um certificado de CA intermediária com:

- CA:TRUE.
- pathLen:1.
- keyUsage: somente cRLSign.
- Ausência de keyCertSign.

Resultado:
error 32 at 2 depth lookup:
key usage does not include certificate signing.

Também foram apresentados erros de certificado de CA
inválido e finalidade inadequada.

Conclusão: a intermediária não possui autorização
para assinar certificados.

## 4. Correção e reteste

Foi utilizada uma intermediária corrigida com:

- CA:TRUE.
- pathLen:0.
- keyCertSign.
- cRLSign.

Ela emitiu diretamente um certificado de servidor.

Resultado:
servidor-controle.crt: OK

Conclusão: a cadeia corrigida foi aceita pelo OpenSSL.

## 5. Evidências

Foram utilizados certificados de uma hierarquia
experimental, sem alterar as autoridades certificadoras
originais do projeto.

Os testes foram realizados com OpenSSL, utilizando
verificação da cadeia, finalidade e hostname.

## 6. Resultado geral

As duas configurações inadequadas foram identificadas:

- Ausência de pathLen: permite que a intermediária
  não imponha seu próprio limite de profundidade.
- Ausência de keyCertSign: impede a assinatura válida
  de certificados pela intermediária.

A configuração corrigida passou no reteste.

## 5. Comparação entre clientes

### OpenSSL

- Intermediária sem pathLen: cadeia aceita (OK).
- Intermediária com pathLen:0 e CA subordinada: erro 25,
  path length constraint exceeded.

### Windows Schannel — curl

- Intermediária sem pathLen: HTTP 200 OK.
- Intermediária com pathLen:0 e CA subordinada:
  curl 60, Schannel error 0x00000400.

Conclusão: os dois clientes identificaram a restrição
de profundidade, apresentando mensagens de erro diferentes.

## 6. Resultado geral

As falhas de pathLen e keyCertSign foram reproduzidas.
A configuração corrigida passou no reteste com OpenSSL.
