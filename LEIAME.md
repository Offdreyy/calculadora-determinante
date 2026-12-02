# Calculadora de Determinante

Programa de terminal em Python que calcula o determinante de uma
matriz 2x2 ou 3x3 informada pelo usuário (Projeto 2 - Determinante).

## O que o programa faz

- Exibe um menu para escolher a ordem da matriz (2x2, 3x3 ou sair).
- Lê os elementos da matriz, um a um, validando a entrada (aceita
  número com ponto ou vírgula; se o valor não for numérico, for `nan`
  ou `inf`, ou passar de 1e100 em valor absoluto, pede o mesmo elemento
  de novo).
- Exibe a matriz informada, alinhada em formato de barras.
- Calcula o determinante:
  - ordem 2: `a11*a22 - a12*a21`;
  - ordem 3: Regra de Sarrus.
- Mostra o cálculo detalhado e o valor de `det(A)`.
- Informa se o determinante é igual a zero (matriz singular, sem
  inversa) ou diferente de zero (matriz não singular, com inversa).
- Depois de cada cálculo, pergunta se o usuário quer calcular outra
  matriz; volta ao menu até o usuário escolher sair.

## Como executar o programa

```
python determinante.py
```

## Interface web

O mesmo cálculo também pode ser usado no navegador. A página envia os
elementos para um servidor local, que usa as funções de
`determinante.py` (só a biblioteca padrão do Python, sem instalar
nada e sem precisar de internet).

Para iniciar, dentro da pasta do projeto:

```
py servidor_web.py
```

O navegador abre em <http://127.0.0.1:8000> (para não abrir sozinho,
use `py servidor_web.py --sem-navegador`). Para encerrar, volte ao
terminal e pressione `Ctrl+C`. O servidor atende apenas o próprio
computador.

A tela oferece a escolha da ordem, a matriz preenchida em grade, o
determinante com a classificação, o passo a passo (Regra de Sarrus com
destaque das diagonais), quatro exemplos da situação-problema, o
histórico da sessão e a saída equivalente no terminal.

## Como rodar os testes

```
python -m unittest -v
```

O resultado da última execução está salvo em `resultado_testes.txt`.

## Exemplo de sessão

```
=== Calculadora de Determinante ===

Escolha a ordem da matriz:
1 - Matriz 2 x 2
2 - Matriz 3 x 3
0 - Sair
Opção: 2
Elemento a11: 3
Elemento a12: 1
Elemento a13: 2
Elemento a21: 2
Elemento a22: 4
Elemento a23: 1
Elemento a31: 1
Elemento a32: 2
Elemento a33: 5

Matriz informada (3x3):
| 3  1  2 |
| 2  4  1 |
| 1  2  5 |

Cálculo pela Regra de Sarrus:
  Diagonais principais:  3*4*5 + 1*1*1 + 2*2*2 = 60 + 1 + 8 = 69
  Diagonais secundárias: 2*4*1 + 3*1*2 + 1*2*5 = 8 + 6 + 10 = 24
det(A) = 69 - 24 = 45
Resultado: o determinante é DIFERENTE de zero (matriz não singular, possui inversa).

Deseja calcular outra matriz? (s/n): n
Programa encerrado.
```

## Estrutura do projeto

```
determinante.py     Lógica do cálculo + programa de terminal
servidor_web.py     Servidor local (wsgiref) que serve web/ e a API
web/                Interface: index.html, estilo.css, app.js
test_determinante.py, test_servidor_web.py   Testes (unittest)
resultado_testes.txt                          Saída da última execução
plano-interface-web.md                        Plano de execução da interface web
prompt-1-*.md, prompt-2-*.md                  Prompts do projeto
```

## Como funciona (arquitetura)

- `determinante.py` concentra as funções puras: `determinante_2x2`,
  `determinante_3x3_sarrus`, `classificar_determinante` (tolerância
  `1e-9`), `validar_elemento` e os passos do cálculo
  (`passos_2x2`, `passos_3x3`). O terminal e a web usam as mesmas
  funções, então os dois dão sempre o mesmo resultado.
- `servidor_web.py` é uma aplicação WSGI da biblioteca padrão. Serve os
  arquivos de `web/` e expõe um único endpoint.
- `web/app.js` monta a grade da matriz, chama a API e exibe o resultado,
  o passo a passo, o histórico e a saída equivalente do terminal.

### API

`POST /api/determinante`

Requisição (elementos como texto, exatamente como digitados):

```json
{"ordem": 2, "elementos": [["4", "2"], ["3", "5"]]}
```

Resposta 200:

```json
{"ok": true, "ordem": 2, "matriz": [["4","2"],["3","5"]], "det": "14",
 "classificacao": "...", "singular": false, "passos": [...], "terminal": "..."}
```

Resposta 400: `{"ok": false, "erros": {"a11": "mensagem", ...}}` quando
algum elemento é inválido (não numérico, `nan`, `inf` ou acima de
1e100), ou `{"ok": false, "mensagem": "Requisição inválida."}` quando
o formato do JSON está errado.

## Requisitos

Python 3 (somente biblioteca padrão; nenhuma instalação extra).
