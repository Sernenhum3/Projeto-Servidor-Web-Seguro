# Falha 06 — Reutilização de nonce em AEAD

## 1. Hipótese

A reutilização do mesmo nonce com a mesma chave
em AES-GCM compromete a segurança da criptografia.

## 2. Objetivo

Demonstrar experimentalmente a relação entre
os textos originais e os dados criptografados
quando ocorre reutilização de nonce.

## 3. Execução

Utilizar duas mensagens fictícias, uma chave
gerada localmente e um nonce fixo em ambiente controlado.

## 4. Evidências

Registrar os resultados da comparação
entre os XORs das mensagens e dos textos cifrados.