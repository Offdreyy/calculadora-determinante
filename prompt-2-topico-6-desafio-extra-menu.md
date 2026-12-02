# Prompt 2 — Tópico 6: desafio extra, menu de escolha da ordem (Claude Code no VS Code)

> **Status: ✅ Concluído e testado em 28/11/2026** — 24 testes aprovados (`py -B -m unittest -v`), com o relatório em `resultado_testes.txt`; menu, opções inválidas e sessão de exemplo conferidos.
> Nos testes 2 e 4 do menu, a saída 3x3 segue o formato do exemplo (`det(A) = 69 - 24 = 45` e `det(A) = 61 - 61 = 0`), e não o texto literal `det(A) = 45` e `det(A) = 0`.


## Contexto

Na etapa anterior você criou `determinante.py` (calcula o determinante de uma matriz 2x2 ou 3x3 informada pelo usuário) e `test_determinante.py`. Leia os dois arquivos antes de começar. Agora vou fazer o **Desafio extra** do Projeto 2: o programa passa a ter um **menu** para escolher a ordem da matriz e executa o cálculo correspondente. Continue usando **Python 3 com apenas a biblioteca padrão**, textos e comentários em **português do Brasil**, e o mesmo estilo didático e comentado.

## Tarefa

Altere `determinante.py` (não crie outro programa) para que ele funcione assim:

1. Ao iniciar, e depois de cada cálculo, exibir exatamente este menu:
   ```
   Escolha a ordem da matriz:
   1 - Matriz 2 x 2
   2 - Matriz 3 x 3
   0 - Sair
   Opção:
   ```
2. Opção `1`: executar o fluxo já existente para a matriz **2x2** (ler elementos, exibir a matriz, calcular `a11*a22 - a12*a21`, mostrar o cálculo detalhado, o `det(A)` e a classificação igual/diferente de zero).
3. Opção `2`: executar o fluxo já existente para a matriz **3x3** com a **Regra de Sarrus**.
4. Opção `0`: encerrar com a mensagem `Programa encerrado.`
5. Qualquer outra entrada (por exemplo `5`, `abc`, vazio): avisar `Opção inválida. Digite 1, 2 ou 0.` e mostrar o menu de novo, **sem encerrar e sem erro**.
6. Depois de cada cálculo, perguntar `Deseja calcular outra matriz? (s/n):`. Com `s` (ou `S`), voltar ao menu; com `n` (ou `N`), encerrar; com qualquer outra resposta, perguntar de novo.
7. Remover a pergunta antiga `Digite a ordem da matriz (2 ou 3):`, que o menu substitui. A função `ler_ordem()` deve ser trocada por uma função de menu (por exemplo `exibir_menu()` / `ler_opcao_menu()`), e a ordem n deve ser derivada da opção (opção 1 → n = 2; opção 2 → n = 3).

### Exemplo de sessão esperada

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

## Requisitos de código

- **Não duplique código**: as funções puras `determinante_2x2`, `determinante_3x3_sarrus` e `classificar_determinante` continuam as mesmas; o fluxo de ler, exibir, calcular e classificar deve ser uma função reutilizada pelas duas opções (por exemplo `processar_matriz(n)`), e o laço do menu fica em `main()`.
- Mantenha a tolerância `abs(det) < 1e-9` para decidir se o determinante é zero.
- Atualize os docstrings e comentários para refletir o menu; comente por que o laço do menu existe e como cada opção inválida é tratada.
- Nada de bibliotecas externas, classes ou recursos avançados.

## Testes

Mantenha todos os testes atuais de `test_determinante.py` passando e **acrescente** testes do menu usando `unittest.mock.patch("builtins.input", side_effect=[...])` e `unittest.mock.patch("builtins.print")` ou captura de `stdout`:

1. Sessão com opção `1`, elementos `4 2 3 5`, depois `n`: a saída deve conter `det(A) = 14` e `DIFERENTE de zero`.
2. Sessão com opção `2`, matriz da seção "Exemplo de sessão", depois `n`: deve conter `det(A) = 45`.
3. Sessão com opção `1`, matriz `[[4, 6], [2, 3]]`, depois `n`: deve conter `det(A) = 0` e `IGUAL a zero`.
4. Sessão com opção `2`, matriz `[[2, 1, 3], [1, 4, 2], [3, 5, 5]]`, depois `n`: deve conter `det(A) = 0` e `IGUAL a zero`.
5. Opção inválida (`5`, depois `abc`, depois `0`): deve mostrar `Opção inválida` duas vezes e encerrar sem erro.
6. Elemento inválido durante a leitura (`abc`, depois `4`): o programa pede o mesmo elemento de novo e segue normalmente.
7. Resposta inválida em "Deseja calcular outra matriz?" (`talvez`, depois `n`): pergunta de novo e encerra.
8. Dois cálculos seguidos (opção `1` com resposta `s`, depois opção `2` com resposta `n`): os dois resultados aparecem na mesma execução.

## Como trabalhar

1. Faça as alterações e os testes.
2. Rode `python -m unittest -v` e corrija até **todos** os testes (os antigos e os novos) passarem.
3. Salve a saída completa dos testes no arquivo `resultado_testes.txt` (a saída do `unittest` vai para o stderr, então redirecione os dois fluxos, por exemplo `python -m unittest -v > resultado_testes.txt 2>&1`; no PowerShell use `python -m unittest -v *> resultado_testes.txt`).
4. Crie também o arquivo `LEIAME.md`, curto, com: o que o programa faz, como executar (`python determinante.py`), como rodar os testes e um exemplo de sessão.
5. Não faça commit.

## Entrega

Ao final, me diga em poucas linhas: o que foi alterado, os arquivos novos (`resultado_testes.txt` e `LEIAME.md`), e quantos testes passaram. Se algum teste do relatório falhar, mostre o caso e o valor obtido em vez de ajustar o teste para passar.
