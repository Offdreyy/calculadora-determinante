"""
Calculadora de Determinante (2x2 ou 3x3)
=========================================

Projeto 2 (Determinante) - disciplina de matemática
Curso de Análise e Desenvolvimento de Sistemas.

O programa exibe um menu onde o usuário escolhe a ordem da matriz
(2x2 ou 3x3), lê os elementos, exibe a matriz, calcula o determinante
e informa se ele é igual ou diferente de zero.
"""

import math

# Maior valor absoluto aceito em um elemento. Sem um limite, multiplicar
# números gigantes ultrapassa a capacidade do float, o resultado vira
# "infinito" e o programa não consegue exibi-lo.
LIMITE_ELEMENTO = 1e100


def formatar_numero(valor):
    """
    Formata um número para exibição.

    Recebe: um número (int ou float).
    Devolve: uma string sem casas decimais se o número for inteiro
    (ex.: 14) ou com até 4 casas decimais, sem zeros inúteis, se for
    decimal (ex.: 1.5). Números muito pequenos, que com 4 casas
    apareceriam como zero, saem em notação científica (ex.: 1e-05).
    """
    # Se o valor é "praticamente" um número inteiro, mostramos sem casas
    # decimais (evita algo como "14.0").
    if abs(valor - round(valor)) < 1e-9:
        return str(int(round(valor)))
    # Um valor como 0.00001 não é zero, mas arredondado para 4 casas
    # viraria "0" e contradiria a mensagem "diferente de zero".
    if abs(valor) < 0.00005:
        return f"{valor:.4g}"
    texto = f"{valor:.4f}".rstrip("0").rstrip(".")
    return texto


def formatar_fator(valor):
    """
    Formata um número que vai aparecer dentro de uma conta.

    Recebe: um número (int ou float).
    Devolve: a string do número, entre parênteses se ele for negativo
    (ex.: "(-3)"), como se escreve no cálculo manual.
    """
    texto = formatar_numero(valor)
    if texto.startswith("-"):
        return f"({texto})"
    return texto


def validar_elemento(texto):
    """
    Valida o texto digitado para um elemento da matriz.

    Recebe: a string digitada.
    Devolve: uma tupla (valor, None) se o texto for válido, ou
    (None, mensagem) se for inválido.

    Aceita número com ponto ou vírgula como separador decimal. Está
    separada de ler_elemento (que usa input e print) para que a
    interface web use exatamente a mesma validação do terminal.
    """
    # Muitas pessoas digitam decimais com vírgula (padrão brasileiro);
    # convertemos para ponto antes de tentar transformar em float.
    texto_normalizado = texto.strip().replace(",", ".")
    mensagem_invalido = (
        "Valor inválido. Digite um número (use ponto ou vírgula para decimais)."
    )
    try:
        valor = float(texto_normalizado)
    except ValueError:
        return None, mensagem_invalido
    # float() também aceita "nan" (não é um número) e "inf"
    # (infinito), que não servem como elementos de uma matriz.
    if not math.isfinite(valor):
        return None, mensagem_invalido
    if abs(valor) > LIMITE_ELEMENTO:
        return None, "Valor inválido. O número é grande demais."
    return valor, None


def ler_elemento(nome):
    """
    Lê e valida um elemento numérico da matriz.

    Recebe: nome do elemento (ex.: "a11"), usado na pergunta ao usuário.
    Devolve: o valor digitado, já convertido para float.

    Se o valor digitado não for numérico ou for grande demais, avisa e
    pede o mesmo elemento de novo (não avança para o próximo).
    """
    while True:
        valor, mensagem = validar_elemento(input(f"Elemento {nome}: "))
        if mensagem is None:
            return valor
        print(mensagem)


def ler_matriz(n):
    """
    Lê todos os elementos de uma matriz quadrada de ordem n.

    Recebe: n (2 ou 3), a ordem da matriz.
    Devolve: a matriz como lista de listas, lida linha por linha
    (a11, a12, ..., a21, a22, ...).
    """
    matriz = []
    for i in range(n):
        linha = []
        for j in range(n):
            nome_elemento = f"a{i + 1}{j + 1}"
            linha.append(ler_elemento(nome_elemento))
        matriz.append(linha)
    return matriz


def exibir_matriz(matriz):
    """
    Exibe a matriz alinhada, no formato de barras (ex.: | 4  2 |).

    Recebe: a matriz (lista de listas).
    Devolve: nada (apenas imprime na tela).
    """
    n = len(matriz)
    # Convertemos cada elemento para texto primeiro, para poder calcular
    # a largura da maior célula e alinhar todas as colunas por ela.
    textos = [[formatar_numero(valor) for valor in linha] for linha in matriz]
    largura = max(len(texto) for linha in textos for texto in linha)

    print(f"\nMatriz informada ({n}x{n}):")
    for linha in textos:
        elementos_alinhados = [texto.rjust(largura) for texto in linha]
        print("| " + "  ".join(elementos_alinhados) + " |")


def determinante_2x2(matriz):
    """
    Calcula o determinante de uma matriz 2x2.

    Recebe: matriz 2x2 (lista de listas).
    Devolve: o determinante (float), calculado como ad - bc, ou seja,
    produto da diagonal principal (a11*a22) menos o produto da
    diagonal secundária (a12*a21).

    Função pura: não usa input nem print, só recebe e devolve valor,
    para poder ser testada isoladamente.
    """
    a11, a12 = matriz[0]
    a21, a22 = matriz[1]
    # Por que ad - bc? A matriz representa os coeficientes do sistema
    #     a*x + b*y = e
    #     c*x + d*y = f
    # Multiplicando a 1ª equação por d, a 2ª por b e subtraindo, o y é
    # eliminado e sobra (a*d - b*c)*x = e*d - b*f. Para isolar x é
    # preciso dividir por ad - bc: se esse número for zero, o sistema
    # não tem solução única (e a matriz não possui inversa).
    return a11 * a22 - a12 * a21


def determinante_3x3_sarrus(matriz):
    """
    Calcula o determinante de uma matriz 3x3 pela Regra de Sarrus.

    Recebe: matriz 3x3 (lista de listas).
    Devolve: o determinante (float).

    A Regra de Sarrus soma os produtos das 3 diagonais "principais"
    (que seguem a direção da diagonal principal, "descendo") e subtrai
    a soma dos produtos das 3 diagonais "secundárias" (que seguem a
    direção da diagonal secundária, "subindo").

    Função pura: não usa input nem print, para poder ser testada
    isoladamente.
    """
    a, b, c = matriz[0]  # a11, a12, a13
    d, e, f = matriz[1]  # a21, a22, a23
    g, h, i = matriz[2]  # a31, a32, a33

    # Para enxergar as diagonais, repetimos as duas primeiras colunas à
    # direita da matriz:
    #     a  b  c | a  b
    #     d  e  f | d  e
    #     g  h  i | g  h
    #
    # Diagonais principais (descem da esquerda para a direita):
    #     a*e*i  ->  a11*a22*a33
    #     b*f*g  ->  a12*a23*a31
    #     c*d*h  ->  a13*a21*a32
    soma_principal = a * e * i + b * f * g + c * d * h

    # Diagonais secundárias (sobem da esquerda para a direita):
    #     c*e*g  ->  a13*a22*a31
    #     a*f*h  ->  a11*a23*a32
    #     b*d*i  ->  a12*a21*a33
    soma_secundaria = c * e * g + a * f * h + b * d * i

    return soma_principal - soma_secundaria


# As funções passos_* montam o cálculo detalhado sem imprimir nada, e as
# funções exibir_calculo_* apenas imprimem o que elas devolvem. A
# separação existe para a interface web reaproveitar o mesmo passo a
# passo: assim o terminal e o navegador mostram sempre as mesmas contas.


def montar_diagonal(matriz, posicoes):
    """
    Monta os dados de uma diagonal usada no cálculo.

    Recebe: a matriz e as posições [linha, coluna] (a partir de 0) dos
    elementos da diagonal, na ordem em que são multiplicados.
    Devolve: um dicionário com "posicoes", "fatores" (strings) e
    "produto" (string).
    """
    fatores = []
    produto = 1
    for linha, coluna in posicoes:
        valor = matriz[linha][coluna]
        fatores.append(formatar_fator(valor))
        produto = produto * valor
    return {
        "posicoes": posicoes,
        "fatores": fatores,
        "produto": formatar_fator(produto),
    }


def passos_2x2(matriz):
    """
    Monta o passo a passo do determinante de uma matriz 2x2.

    Recebe: matriz 2x2 (lista de listas).
    Devolve: um dicionário com "metodo", "principais", "secundarias" e
    "texto" (as linhas do cálculo, como aparecem no terminal).
    """
    principal = montar_diagonal(matriz, [[0, 0], [1, 1]])
    secundaria = montar_diagonal(matriz, [[0, 1], [1, 0]])
    det = determinante_2x2(matriz)

    conta = "*".join(principal["fatores"]) + " - " + "*".join(secundaria["fatores"])
    return {
        "metodo": "2x2",
        "principais": [principal],
        "secundarias": [secundaria],
        "texto": [
            f"Cálculo: {conta} = {principal['produto']} - {secundaria['produto']}",
            f"det(A) = {formatar_numero(det)}",
        ],
    }


def passos_3x3(matriz):
    """
    Monta o passo a passo da Regra de Sarrus para uma matriz 3x3.

    Recebe: matriz 3x3 (lista de listas).
    Devolve: um dicionário com "metodo", "principais", "secundarias",
    "soma_principal", "soma_secundaria" e "texto" (as linhas do cálculo,
    como aparecem no terminal, sem o título e sem o recuo).
    """
    a, b, c = matriz[0]
    d, e, f = matriz[1]
    g, h, i = matriz[2]

    # Mesmas diagonais (e mesma ordem) de determinante_3x3_sarrus.
    principais = [
        montar_diagonal(matriz, [[0, 0], [1, 1], [2, 2]]),  # a*e*i
        montar_diagonal(matriz, [[0, 1], [1, 2], [2, 0]]),  # b*f*g
        montar_diagonal(matriz, [[0, 2], [1, 0], [2, 1]]),  # c*d*h
    ]
    secundarias = [
        montar_diagonal(matriz, [[0, 2], [1, 1], [2, 0]]),  # c*e*g
        montar_diagonal(matriz, [[0, 0], [1, 2], [2, 1]]),  # a*f*h
        montar_diagonal(matriz, [[0, 1], [1, 0], [2, 2]]),  # b*d*i
    ]
    soma_principal = a * e * i + b * f * g + c * d * h
    soma_secundaria = c * e * g + a * f * h + b * d * i
    det = determinante_3x3_sarrus(matriz)

    # Escreve as duas linhas das diagonais: "contas = produtos = soma".
    linhas = []
    for rotulo, diagonais, soma in [
        ("Diagonais principais:  ", principais, soma_principal),
        ("Diagonais secundárias: ", secundarias, soma_secundaria),
    ]:
        contas = " + ".join("*".join(item["fatores"]) for item in diagonais)
        produtos = " + ".join(item["produto"] for item in diagonais)
        linhas.append(f"{rotulo}{contas} = {produtos} = {formatar_numero(soma)}")
    linhas.append(
        f"det(A) = {formatar_fator(soma_principal)} - "
        f"{formatar_fator(soma_secundaria)} = {formatar_numero(det)}"
    )

    return {
        "metodo": "sarrus",
        "principais": principais,
        "secundarias": secundarias,
        "soma_principal": formatar_numero(soma_principal),
        "soma_secundaria": formatar_numero(soma_secundaria),
        "texto": linhas,
    }


def exibir_calculo_2x2(matriz):
    """
    Exibe o cálculo detalhado do determinante de uma matriz 2x2.

    Recebe: a matriz 2x2.
    Devolve: nada (apenas imprime na tela).
    """
    conta, resultado = passos_2x2(matriz)["texto"]
    print(f"\n{conta}")
    print(resultado)


def exibir_calculo_3x3(matriz):
    """
    Exibe o cálculo detalhado do determinante de uma matriz 3x3 pela
    Regra de Sarrus.

    Recebe: a matriz 3x3.
    Devolve: nada (apenas imprime na tela).
    """
    principais, secundarias, resultado = passos_3x3(matriz)["texto"]
    print("\nCálculo pela Regra de Sarrus:")
    print(f"  {principais}")
    print(f"  {secundarias}")
    print(resultado)


def classificar_determinante(det):
    """
    Classifica o determinante como igual ou diferente de zero.

    Recebe: o determinante (float).
    Devolve: a string "igual a zero" ou "diferente de zero".

    Usamos uma tolerância (abs(det) < 1e-9) em vez de comparar com
    "== 0" porque números decimais são armazenados no computador de
    forma aproximada (ponto flutuante); um determinante que deveria
    ser exatamente zero pode aparecer como, por exemplo,
    0.0000000000000002 por erro de arredondamento.
    """
    if abs(det) < 1e-9:
        return "igual a zero"
    return "diferente de zero"


def exibir_classificacao(det):
    """
    Exibe a classificação do determinante e o seu significado.

    Recebe: o determinante (float).
    Devolve: nada (apenas imprime na tela).
    """
    classificacao = classificar_determinante(det)
    if classificacao == "igual a zero":
        print(
            "Resultado: o determinante é IGUAL a zero "
            "(matriz singular, não possui inversa)."
        )
    else:
        print(
            "Resultado: o determinante é DIFERENTE de zero "
            "(matriz não singular, possui inversa)."
        )


def processar_matriz(n):
    """
    Executa o fluxo completo para uma matriz de ordem n (2 ou 3):
    ler, exibir, calcular o determinante, exibir o cálculo detalhado
    e classificar o resultado.

    Recebe: n (2 ou 3), a ordem da matriz.
    Devolve: nada.

    Essa função existe para não duplicar o fluxo entre as opções 1 e 2
    do menu: as duas chamam processar_matriz, só muda a ordem.
    """
    matriz = ler_matriz(n)
    exibir_matriz(matriz)

    if n == 2:
        det = determinante_2x2(matriz)
        exibir_calculo_2x2(matriz)
    else:
        det = determinante_3x3_sarrus(matriz)
        exibir_calculo_3x3(matriz)

    exibir_classificacao(det)


def exibir_menu():
    """
    Exibe o menu de escolha da ordem da matriz.

    Recebe: nada. Devolve: nada (apenas imprime na tela).
    """
    print("\nEscolha a ordem da matriz:")
    print("1 - Matriz 2 x 2")
    print("2 - Matriz 3 x 3")
    print("0 - Sair")


def ler_opcao_menu():
    """
    Exibe o menu e lê a opção digitada pelo usuário.

    Recebe: nada.
    Devolve: a opção digitada, como string (sem validar o conteúdo;
    quem valida é o laço em main(), para poder tratar opção inválida
    sem encerrar o programa).
    """
    exibir_menu()
    return input("Opção: ").strip()


def perguntar_outra():
    """
    Pergunta se o usuário quer calcular outra matriz.

    Recebe: nada.
    Devolve: True se a resposta foi "s"/"S", False se foi "n"/"N".
    Qualquer outra resposta faz a pergunta se repetir.
    """
    while True:
        resposta = input("Deseja calcular outra matriz? (s/n): ").strip().lower()
        if resposta == "s":
            return True
        if resposta == "n":
            return False
        print("Resposta inválida. Digite 's' ou 'n'.")


def main():
    """
    Função principal: controla o laço do menu.

    O laço existe porque o programa deve voltar ao menu depois de cada
    cálculo (e também depois de uma opção inválida), encerrando apenas
    quando o usuário escolhe "0" ou responde "n" à pergunta sobre
    calcular outra matriz.
    """
    print("=== Calculadora de Determinante ===")

    while True:
        opcao = ler_opcao_menu()

        if opcao == "0":
            print("Programa encerrado.")
            break
        elif opcao == "1":
            processar_matriz(2)
        elif opcao == "2":
            processar_matriz(3)
        else:
            # Opção inválida: só avisa e volta ao topo do laço, que
            # mostra o menu de novo. Não encerra e não gera erro.
            print("Opção inválida. Digite 1, 2 ou 0.")
            continue

        print()
        if not perguntar_outra():
            print("Programa encerrado.")
            break


if __name__ == "__main__":
    main()
