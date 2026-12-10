# Falha 06 — Reutilização de nonce em AEAD

**Grupo:** 01 — Clínica Aurora  
**Integrantes:** Krystyan Douglas e Gabriel Siqueira  
**Data:** 07/12/2026

## 1. Hipótese

Avaliamos a reutilização de um nonce com a mesma chave em AES-GCM. Nossa hipótese é que os textos cifrados revelem uma relação XOR entre as mensagens originais quando a mesma sequência de cifragem for reutilizada.

## 2. Ambiente e execução

Utilizamos o script [`demonstrar_nonce.py`](demonstrar_nonce.py), Python e a classe `AESGCM` da biblioteca `cryptography`. O experimento utiliza AES-128-GCM, chave temporária aleatória, mensagens fictícias de mesmo tamanho, nonce de 12 bytes e tag de 16 bytes. Mantivemos a aplicação estável com AES-256-GCM e chaves de dados individuais.

No primeiro cenário ciframos as duas mensagens com a mesma chave e nonce. Separamos os últimos 16 bytes de cada resultado, correspondentes à tag, e calculamos o XOR apenas sobre os textos cifrados.

## 3. Comando de execução

```bash
python caderno/falhas/06-nonce-reuso/demonstrar_nonce.py
```

O script executa o cenário vulnerável e o reteste corrigido em uma única execução.

## 4. Evidências e resultados

```text
XOR das mensagens originais:
00000000000000000000000000000003

XOR dos textos cifrados:
00000000000000000000000000000003

Os resultados são iguais?
True
```

O resultado ocorre porque a mesma chave e nonce produzem a mesma sequência de cifragem no modo contador. Para os textos cifrados, sem as tags, temos:

- `C1 = P1 XOR S`
- `C2 = P2 XOR S`
- `C1 XOR C2 = P1 XOR P2`, pois `S XOR S = 0`.

A reutilização compromete a confidencialidade e também pode comprometer as garantias de autenticação do GCM.

## 5. Correção e reteste

Utilizamos dois nonces distintos para as duas operações com a mesma chave. Os valores fixos distintos do script servem apenas para a demonstração didática. No servidor estável utilizamos nonces aleatórios e uma DEK por arquivo.

Resultado registrado:

```text
Nonces diferentes: True
XOR dos textos cifrados igual ao XOR original: False
Mensagens recuperadas corretamente: True
```

## 6. Conclusão

Confirmamos a relação XOR no cenário de reutilização e sua ausência no reteste. A recuperação dos dados permaneceu funcional com nonces distintos. Mantivemos a regra de não reutilizar o mesmo par chave-nonce em AES-GCM.