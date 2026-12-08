# Falha 06 — Reutilização de nonce em AEAD

## 1. Hipótese

A reutilização do mesmo nonce com a mesma chave
em AES-GCM compromete a segurança da criptografia.

## 2. Objetivo

Demonstrar experimentalmente a relação entre
os textos originais e os dados criptografados
quando ocorre reutilização de nonce.

## 3. Execução

Foi desenvolvido um script em Python utilizando AES-GCM.

Foram utilizadas duas mensagens fictícias,
uma chave gerada localmente e o mesmo nonce
nas duas operações de criptografia.

## 4. Evidências

Resultado do XOR das mensagens originais:

00000000000000000000000000000003

Resultado do XOR dos textos cifrados:

00000000000000000000000000000003

Comparação dos resultados:

True

O experimento demonstrou que a reutilização
do nonce permite estabelecer uma relação entre
as mensagens originais e os textos cifrados.

## 5. Correção

A correção consiste em utilizar um nonce exclusivo
para cada operação de criptografia realizada
com a mesma chave.

No experimento corrigido, foram utilizados
nonces diferentes para as duas mensagens.

## 6. Reteste

Após a alteração, o script foi executado novamente.

Resultados:

- Nonces diferentes: True.
- XOR dos textos cifrados igual ao XOR original: False.
- Mensagens recuperadas corretamente: True.

As duas mensagens foram descriptografadas
e validadas com sucesso.

## 7. Análise e conclusão

A primeira execução demonstrou o problema
causado pela reutilização de nonce em AES-GCM.

Após a correção, foram utilizados nonces diferentes
para cada operação.

O reteste confirmou a recuperação das mensagens
e não apresentou a mesma relação XOR observada
na situação de reutilização.

Conclui-se que cada operação AES-GCM deve utilizar
um nonce único para a mesma chave.