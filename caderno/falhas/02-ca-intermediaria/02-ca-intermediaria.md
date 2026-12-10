# Falha 02 — CA intermediária sem restrições adequadas

## 1. Hipótese

As extensões `basicConstraints` e `keyUsage` controlam, respectivamente, os limites da hierarquia de certificação e as operações permitidas para uma autoridade certificadora. Foram avaliados quatro cenários: ausência de `pathLen`, `keyUsage` contendo somente `cRLSign`, ausência completa de `keyUsage` e ausência simultânea de `pathLen` e `keyUsage`.

## 2. Ambiente experimental

Os testes utilizaram uma hierarquia de certificação separada das autoridades certificadoras originais do projeto. A CA raiz experimental foi configurada com `pathLen:2`; os certificados de teste foram assinados com as chaves privadas experimentais correspondentes. Nenhuma configuração ou certificado da CA principal foi substituído.

Os certificados públicos e arquivos de extensões usados nos testes estão nesta pasta. As chaves privadas não são versionadas. Assim, os comandos desta documentação permitem repetir as validações com os certificados registrados; uma nova emissão exige as chaves privadas locais do laboratório.

## 3. Cenários executados

### Cenário 1 — Intermediária sem pathLen

A intermediária foi emitida com `CA:TRUE`, sem `pathLen` e com `keyCertSign, cRLSign`. A cadeia com uma CA subordinada e um certificado de servidor foi aceita.

Ao substituir a intermediária pela versão com `pathLen:0`, a validação da mesma CA subordinada falhou:

```text
error 25 at 2 depth lookup:
path length constraint exceeded.
```

Conclusão: sem `pathLen`, a intermediária não impõe um limite próprio para CAs subordinadas. Com `pathLen:0`, ela não permite outra CA abaixo dela. O limite `pathLen:2` da raiz continua sendo aplicado.

### Cenário 2 — keyUsage contendo somente cRLSign

Foi utilizado o certificado `intermediaria-keyusage-isolado.crt`, gerado a partir de `intermediaria-keyusage-isolado.ext`. Essa configuração mantém `CA:TRUE` e `pathLen:1`, mas define `keyUsage` somente como `cRLSign`, sem `keyCertSign`. O limite de profundidade permite a CA subordinada, isolando o efeito da ausência de `keyCertSign`.

Resultado observado no Git Bash com OpenSSL:

```text
error 79 at 2 depth lookup: invalid CA certificate
error 32 at 2 depth lookup: key usage does not include certificate signing
error caderno/falhas/02-ca-intermediaria/servidor-subordinado.crt: verification failed
```

O OpenSSL apresentou dois diagnósticos para o certificado intermediário: ele foi considerado uma CA inválida para a cadeia e, especificamente, a extensão `keyUsage` não permite a assinatura de certificados. A validação rejeitou a cadeia, como esperado para este cenário.

### Cenário 3 — Ausência completa da extensão keyUsage

O certificado foi inspecionado com:

```text
X509v3 Basic Constraints: critical
    CA:TRUE, pathlen:0
```

A inspeção não apresentou a extensão `X509v3 Key Usage`, confirmando sua ausência completa.

A validação da cadeia do certificado final foi executada com:

```bash
openssl verify -verbose -show_chain \
  -CAfile "$DIR/root-teste.crt" \
  -untrusted "$DIR/intermediaria-sem-keyusage.crt" \
  "$DIR/servidor-emitido-sem-keyusage.crt"
```

Resultado:

```text
servidor-emitido-sem-keyusage.crt: OK
Chain:
depth=0: portal.falha-lab.test (untrusted)
depth=1: CA Intermediaria Sem pathLen - Teste (untrusted)
depth=2: CA Raiz Experimental
```

Conclusão: neste ensaio, a ausência da extensão `keyUsage` não impediu a validação da cadeia pelo OpenSSL. Isso difere do cenário 2, em que a extensão existe, mas restringe o uso a `cRLSign`.

### Cenário 4 — Ausência simultânea de pathLen e keyUsage

O certificado foi inspecionado com:

```text
X509v3 Basic Constraints: critical
    CA:TRUE
```

A inspeção não apresentou `pathlen` em `Basic Constraints` nem a extensão `X509v3 Key Usage`.

Para validar a cadeia completa, foi criado um pacote temporário com o certificado da CA subordinada e a versão da intermediária sem as duas restrições. A cadeia foi verificada com:

```bash
cat "$DIR/subordinada-sem-pathlen.crt" \
    "$DIR/intermediaria-sem-pathlen-sem-keyusage.crt" \
    > "$DIR/cadeia-teste4-intermediarias.pem"

openssl verify -verbose -show_chain \
  -CAfile "$DIR/root-teste.crt" \
  -untrusted "$DIR/cadeia-teste4-intermediarias.pem" \
  "$DIR/servidor-subordinado.crt"
```

Resultado:

```text
servidor-subordinado.crt: OK
Chain:
depth=0: portal.falha-lab.test (untrusted)
depth=1: CA Subordinada Experimental (untrusted)
depth=2: CA Intermediaria Sem pathLen - Teste (untrusted)
depth=3: CA Raiz Experimental
```

Conclusão: o OpenSSL aceitou a cadeia com a intermediária sem `pathLen` e sem `keyUsage`. A CA subordinada foi emitida usando a mesma chave pública experimental; por isso, sua assinatura pôde ser verificada com a versão do certificado da intermediária que contém as duas restrições ausentes.

## 4. Comandos para repetir as validações

Execute a partir da raiz do repositório, no Git Bash. Os arquivos `.pem` abaixo são pacotes temporários de certificados públicos; podem ser recriados com `cat` e não precisam ser versionados.

```bash
DIR="caderno/falhas/02-ca-intermediaria"

# Cenário 1: intermediária sem pathLen — cadeia aceita
cat "$DIR/subordinada-sem-pathlen.crt" "$DIR/intermediaria-sem-pathlen.crt" > "$DIR/cadeia-teste1.pem"
openssl verify -verbose -show_chain -CAfile "$DIR/root-teste.crt" -untrusted "$DIR/cadeia-teste1.pem" "$DIR/servidor-subordinado.crt"

# Cenário 1: substituir pela intermediária com pathLen:0 — erro 25
cat "$DIR/subordinada-sem-pathlen.crt" "$DIR/intermediaria-com-pathlen.crt" > "$DIR/cadeia-teste1-limite.pem"
openssl verify -verbose -show_chain -CAfile "$DIR/root-teste.crt" -untrusted "$DIR/cadeia-teste1-limite.pem" "$DIR/servidor-subordinado.crt"

# Cenário 2: conferir CA:TRUE, pathLen:1 e somente cRLSign
openssl x509 -in "$DIR/intermediaria-keyusage-isolado.crt" -noout -text | grep -E -A4 "Basic Constraints|Key Usage"

# Validar a cadeia — deve falhar (erros 79 e 32)
cat "$DIR/subordinada-sem-pathlen.crt" "$DIR/intermediaria-keyusage-isolado.crt" > "$DIR/cadeia-teste2.pem"
openssl verify -verbose -show_chain -CAfile "$DIR/root-teste.crt" -untrusted "$DIR/cadeia-teste2.pem" "$DIR/servidor-subordinado.crt"

# Cenário 3: sem keyUsage — cadeia aceita
openssl verify -verbose -show_chain -CAfile "$DIR/root-teste.crt" -untrusted "$DIR/intermediaria-sem-keyusage.crt" "$DIR/servidor-emitido-sem-keyusage.crt"

# Cenário 4: sem pathLen e sem keyUsage — cadeia aceita
cat "$DIR/subordinada-sem-pathlen.crt" "$DIR/intermediaria-sem-pathlen-sem-keyusage.crt" > "$DIR/cadeia-teste4-intermediarias.pem"
openssl verify -verbose -show_chain -CAfile "$DIR/root-teste.crt" -untrusted "$DIR/cadeia-teste4-intermediarias.pem" "$DIR/servidor-subordinado.crt"
```

Os resultados observados foram: aceitação no primeiro teste, erro 25 no teste com `pathLen:0`, erro 32 no cenário com `keyUsage` somente `cRLSign`, e aceitação nos cenários 3 e 4. O OpenSSL pode apresentar linhas adicionais de diagnóstico; os resultados principais devem corresponder aos registros acima.

## 5. Comparação dos quatro cenários

| Cenário | Configuração avaliada | Resultado observado |
|---|---|---|
| 1. Sem pathLen | `CA:TRUE`; `keyCertSign, cRLSign` | Cadeia com subordinada aceita; com `pathLen:0`, erro 25. |
| 2. keyUsage somente cRLSign | `CA:TRUE`; `pathLen:1`; `cRLSign` | Erros 79 e 32: CA inválida e sem autorização para assinar certificados. |
| 3. Sem keyUsage | `CA:TRUE`; `pathLen:0` | Cadeia do certificado final aceita (`OK`). |
| 4. Sem pathLen e sem keyUsage | `CA:TRUE` | Cadeia com CA subordinada aceita (`OK`). |

## 6. Correção e reteste de controle

A configuração correta da intermediária do projeto mantém:

- `CA:TRUE`;
- `pathLen:0`;
- `keyCertSign`;
- `cRLSign`.

O certificado de controle `servidor-controle.crt`, emitido pela intermediária corrigida, foi validado:

```text
servidor-controle.crt: OK
```

A configuração corrigida limita a intermediária à emissão de certificados finais e mantém as permissões necessárias para assinar certificados e listas de revogação.

## 7. Conclusão geral

Os quatro cenários foram executados e validados. A ausência de `pathLen` permitiu uma cadeia com CA subordinada; `keyUsage` contendo somente `cRLSign` impediu a validação da assinatura de certificados; a ausência completa de `keyUsage` não impediu a validação da cadeia; e a ausência simultânea de `pathLen` e `keyUsage` também resultou em cadeia aceita pelo OpenSSL.

O experimento demonstra que a ausência de uma extensão não equivale à presença de uma extensão restritiva. Para a CA intermediária do servidor estável, foram mantidos `pathLen:0`, `keyCertSign` e `cRLSign`.
