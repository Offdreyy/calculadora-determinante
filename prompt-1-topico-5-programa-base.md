# Prompt 1 — Tópico 5: programa base do determinante (Claude Code no VS Code)

> **Status: ✅ Concluído e testado em 28/11/2026** — 24 testes aprovados (`py -B -m unittest -v`), incluindo os 10 casos da tabela abaixo, e saídas dos exemplos 2x2 e 3x3 conferidas.
> O item 1 (pergunta `Digite a ordem da matriz`) foi substituído pelo menu do Prompt 2.


## Contexto

Estou fazendo o Projeto 2 (Determinante) de uma disciplina de matemática do curso de Análise e Desenvolvimento de Sistemas. Preciso de um programa simples de terminal que calcula o determinante de uma matriz 2x2 ou 3x3 informada pelo usuário. O código será anexado a um relatório e apresentado em sala, então precisa ser **claro, didático e bem comentado**. Todo o texto exibido ao usuário, os comentários e os nomes de funções devem estar em **português do Brasil**.

## Tarefa

Crie o programa em **Python 3**, usando **apenas a biblioteca padrão** (nada de NumPy nem pip install), em um único arquivo `determinante.py`, mais um arquivo de testes `test_determinante.py`.

### O que o programa deve fazer

1. Perguntar a ordem da matriz com uma pergunta simples: `Digite a ordem da matriz (2 ou 3):`. Se a resposta não for 2 ou 3, avisar e perguntar de novo. (O menu numerado e o laço de repetição serão feitos em outra etapa; **não implemente isso agora**.)
2. Ler os elementos um a um, pedindo cada posição pelo nome (`Elemento a11:`, `Elemento a12:` ...). Aceitar números inteiros e decimais, com ponto ou vírgula (`1.5` e `1,5` valem o mesmo). Se o valor não for numérico, avisar e pedir **o mesmo elemento** de novo.
3. Montar a matriz (lista de listas) e **exibi-la** alinhada, no formato de barras:
   ```
   | 4  2 |
   | 3  5 |
   ```
4. Calcular o determinante:
   - ordem 2: `a11*a22 - a12*a21`;
   - ordem 3: **Regra de Sarrus** (soma dos produtos das 3 diagonais principais menos a soma dos produtos das 3 diagonais secundárias).
5. Mostrar o **cálculo detalhado** (para eu comparar com o cálculo manual na apresentação) e depois o valor de `det(A)`.
6. Informar se o determinante é **igual a zero** ou **diferente de zero**, dizendo também o significado: igual a zero = matriz singular, sem inversa; diferente de zero = matriz não singular, com inversa.

### Exemplo de saída esperada (ordem 2, matriz [[4, 2], [3, 5]])

```
=== Calculadora de Determinante ===
Digite a ordem da matriz (2 ou 3): 2
Elemento a11: 4
Elemento a12: 2
Elemento a21: 3
Elemento a22: 5

Matriz informada (2x2):
| 4  2 |
| 3  5 |

Cálculo: 4*5 - 2*3 = 20 - 6
det(A) = 14
Resultado: o determinante é DIFERENTE de zero (matriz não singular, possui inversa).
```

### Exemplo de saída esperada (ordem 3, matriz [[3, 1, 2], [2, 4, 1], [1, 2, 5]])

```
Cálculo pela Regra de Sarrus:
  Diagonais principais:  3*4*5 + 1*1*1 + 2*2*2 = 60 + 1 + 8 = 69
  Diagonais secundárias: 2*4*1 + 3*1*2 + 1*2*5 = 8 + 6 + 10 = 24
det(A) = 69 - 24 = 45
Resultado: o determinante é DIFERENTE de zero (matriz não singular, possui inversa).
```

Regras de apresentação do número: se o resultado for inteiro, mostre sem casas decimais (`14`, não `14.0`); se for decimal, mostre no máximo 4 casas, sem zeros inúteis.

## Requisitos de código

- Separe a lógica da interface. Funções sugeridas (pode ajustar os nomes, mantendo-os em português):
  - `ler_ordem()`, `ler_elemento(nome)`, `ler_matriz(n)`: entrada e validação;
  - `exibir_matriz(matriz)`: saída formatada;
  - `determinante_2x2(matriz)` e `determinante_3x3_sarrus(matriz)`: **funções puras**, sem `input` nem `print`, que recebem a matriz e devolvem o número (assim podem ser testadas sozinhas);
  - `classificar_determinante(det)`: devolve se é igual ou diferente de zero;
  - `main()`, chamada dentro de `if __name__ == "__main__":`.
- **Comparação com zero usa tolerância**: considere zero quando `abs(det) < 1e-9`, e explique em comentário por que (números decimais são armazenados de forma aproximada no computador).
- **Comentários didáticos**: um docstring em cada função dizendo o que faz, o que recebe e o que devolve; comentários curtos explicando a matemática (quais elementos formam cada diagonal de Sarrus, por que o determinante de ordem 2 é `ad - bc`). Comente o porquê, não repita o óbvio linha a linha.
- Código simples, no nível de um aluno de graduação: sem classes, sem decoradores, sem recursos avançados.

## Testes (`test_determinante.py`)

Use `unittest` (biblioteca padrão). Teste as funções puras de determinante e a de classificação com estes casos, cujos valores foram calculados à mão:

| # | Matriz | Ordem | det esperado | Classificação |
|---|--------|-------|--------------|---------------|
| 1 | [[4, 2], [3, 5]] | 2 | 14 | diferente de zero |
| 2 | [[4, 6], [2, 3]] | 2 | 0 | igual a zero |
| 3 | [[3, 1, 2], [2, 4, 1], [1, 2, 5]] | 3 | 45 | diferente de zero |
| 4 | [[2, 1, 3], [1, 4, 2], [3, 5, 5]] | 3 | 0 | igual a zero |
| 5 | [[1, 0], [0, 1]] | 2 | 1 | diferente de zero |
| 6 | identidade 3x3 | 3 | 1 | diferente de zero |
| 7 | [[-3, 2], [5, -1]] | 2 | -7 | diferente de zero |
| 8 | [[1.5, 2], [3, 4]] | 2 | 0 | igual a zero |
| 9 | [[1, 2, 3], [4, 5, 6], [7, 8, 9]] | 3 | 0 | igual a zero |
| 10 | [[2, 0, 0], [0, 3, 0], [0, 0, 4]] | 3 | 24 | diferente de zero |

Use `subTest` para que cada caso apareça separado no relatório de testes. Compare números com `assertAlmostEqual`.

## Como trabalhar

1. Crie os dois arquivos.
2. Rode `python -m unittest -v` e corrija até **todos** os testes passarem.
3. Rode o programa uma vez com a matriz do exemplo de ordem 2 e uma vez com a de ordem 3 e confira se a saída bate com os exemplos acima.
4. Não crie arquivos além dos dois pedidos. Não faça commit.

## Entrega

Ao final, me diga em poucas linhas: os arquivos criados, o comando para rodar o programa (`python determinante.py`) e o resultado dos testes (quantos passaram).
