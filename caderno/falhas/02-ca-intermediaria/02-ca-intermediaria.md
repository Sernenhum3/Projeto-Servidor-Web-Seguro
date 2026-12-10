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

Foi emitido um certificado intermediário com `CA:TRUE`, `pathLen:1` e `keyUsage` contendo somente `cRLSign`, sem `keyCertSign`.

Resultado:

```text
error 32 at 2 depth lookup:
key usage does not include certificate signing.
```

Conclusão: a extensão está presente, mas não autoriza a assinatura de certificados. A validação rejeitou a cadeia.

### Cenário 3 — Ausência completa da extensão keyUsage

<badge> Pendente de execução </badge>

Este cenário ainda precisa ser executado e validado no ambiente experimental. A configuração planejada remove a extensão `keyUsage` por completo, mantendo `CA:TRUE` e `pathLen:0`. Não há resultado confirmado a registrar nesta versão.

Para concluir o cenário, será necessário emitir a intermediária experimental com essa extensão ausente, inspecionar o certificado com `openssl x509 -text` e validar a cadeia do certificado final. O resultado só será registrado após a execução e conferência dos comandos.

### Cenário 4 — Ausência simultânea de pathLen e keyUsage

<badge> Pendente de execução </badge>

Este cenário também ainda precisa ser executado e validado. A configuração planejada mantém `CA:TRUE`, mas omite tanto `pathLen` quanto a extensão `keyUsage`. Não há resultado confirmado a registrar nesta versão.

A validação deverá demonstrar a cadeia com uma CA subordinada e um certificado final, usando a versão da intermediária emitida com ambas as restrições ausentes. O resultado será documentado somente após a execução e conferência do OpenSSL.

## 4. Comandos para repetir as validações

Execute a partir da raiz do repositório, no Git Bash. Os arquivos `.pem` abaixo são apenas pacotes temporários de certificados públicos; podem ser recriados com `cat` e não precisam ser versionados.

```bash
DIR="caderno/falhas/02-ca-intermediaria"

# Cenário 1: intermediária sem pathLen — cadeia aceita
cat "$DIR/subordinada-sem-pathlen.crt" "$DIR/intermediaria-sem-pathlen.crt" > "$DIR/cadeia-teste1.pem"
openssl verify -verbose -show_chain -CAfile "$DIR/root-teste.crt" -untrusted "$DIR/cadeia-teste1.pem" "$DIR/servidor-subordinado.crt"

# Cenário 1: substituir pela intermediária com pathLen:0 — erro 25
cat "$DIR/subordinada-sem-pathlen.crt" "$DIR/intermediaria-com-pathlen.crt" > "$DIR/cadeia-teste1-limite.pem"
openssl verify -verbose -show_chain -CAfile "$DIR/root-teste.crt" -untrusted "$DIR/cadeia-teste1-limite.pem" "$DIR/servidor-subordinado.crt"

# Cenário 2: keyUsage somente cRLSign — erro 32
cat "$DIR/subordinada-sem-pathlen.crt" "$DIR/intermediaria-sem-keycertsign.crt" > "$DIR/cadeia-teste2.pem"
openssl verify -verbose -show_chain -CAfile "$DIR/root-teste.crt" -untrusted "$DIR/cadeia-teste2.pem" "$DIR/servidor-subordinado.crt"

# Cenário 3: sem keyUsage — cadeia aceita
openssl verify -verbose -show_chain -CAfile "$DIR/root-teste.crt" -untrusted "$DIR/intermediaria-sem-keyusage.crt" "$DIR/servidor-emitido-sem-keyusage.crt"

# Cenário 4: sem pathLen e sem keyUsage — cadeia aceita
cat "$DIR/subordinada-sem-pathlen.crt" "$DIR/intermediaria-sem-pathlen-sem-keyusage.crt" > "$DIR/cadeia-teste4-intermediarias.pem"
openssl verify -verbose -show_chain -CAfile "$DIR/root-teste.crt" -untrusted "$DIR/cadeia-teste4-intermediarias.pem" "$DIR/servidor-subordinado.crt"
```

Os resultados esperados são: aceitação no primeiro teste, erro 25 no segundo, erro 32 no terceiro e aceitação nos cenários 3 e 4. O OpenSSL pode apresentar linhas adicionais de diagnóstico, mas os códigos e resultados de validação devem corresponder aos registros acima.

## 5. Situação dos quatro cenários

| Cenário | Configuração avaliada | Situação |
|---|---|---|
| 1. Sem pathLen | `CA:TRUE`; `keyCertSign, cRLSign` | Executado: cadeia com subordinada aceita; com `pathLen:0`, erro 25. |
| 2. keyUsage somente cRLSign | `CA:TRUE`; `pathLen:1`; `cRLSign` | Executado: erro 32, sem autorização para assinar certificados. |
| 3. Sem keyUsage | `CA:TRUE`; `pathLen:0` | Pendente de execução e validação. |
| 4. Sem pathLen e sem keyUsage | `CA:TRUE` | Pendente de execução e validação. |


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

## 7. Conclusão parcial

Até esta atualização, foram confirmados dois cenários: a ausência de `pathLen` permitiu uma cadeia com CA subordinada, enquanto `keyUsage` contendo somente `cRLSign` impediu a validação da assinatura de certificados.

Os cenários de ausência completa de `keyUsage` e de ausência simultânea de `pathLen` e `keyUsage` permanecem pendentes. A conclusão geral do experimento será atualizada após a execução desses dois testes.

Para a CA intermediária do servidor estável, devem permanecer `pathLen:0`, `keyCertSign` e `cRLSign`.
