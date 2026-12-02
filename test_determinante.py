"""
Testes automatizados para determinante.py.

Dividido em três partes:
- TesteFuncoesPuras: testa determinante_2x2, determinante_3x3_sarrus e
  classificar_determinante com valores calculados à mão.
- TesteMenu: testa o programa completo (menu, leitura, opção inválida
  etc.) simulando a entrada do usuário com unittest.mock.
- TesteEntradasIncomuns: testa nan, infinito, números gigantes, números
  muito pequenos e números negativos.
"""

import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from determinante import (
    classificar_determinante,
    determinante_2x2,
    determinante_3x3_sarrus,
    main,
)


class TesteFuncoesPuras(unittest.TestCase):
    """
    Testa as funções puras de cálculo e classificação do determinante.

    Há um método para cada caso da tabela, para que cada um apareça em
    sua própria linha no relatório (o unittest só detalha os subTest
    que falham).
    """

    def verificar_caso(self, matriz, det_esperado, classificacao_esperada):
        """
        Calcula o determinante da matriz e confere o valor e a
        classificação.

        Recebe: a matriz, o determinante esperado e a classificação
        esperada. Devolve: nada (falha o teste se algo não bater).
        """
        with self.subTest(matriz=matriz):
            if len(matriz) == 2:
                det = determinante_2x2(matriz)
            else:
                det = determinante_3x3_sarrus(matriz)
            self.assertAlmostEqual(det, det_esperado)
            self.assertEqual(classificar_determinante(det), classificacao_esperada)

    def test_caso_01_2x2_diferente_de_zero(self):
        self.verificar_caso([[4, 2], [3, 5]], 14, "diferente de zero")

    def test_caso_02_2x2_igual_a_zero(self):
        self.verificar_caso([[4, 6], [2, 3]], 0, "igual a zero")

    def test_caso_03_3x3_diferente_de_zero(self):
        self.verificar_caso(
            [[3, 1, 2], [2, 4, 1], [1, 2, 5]], 45, "diferente de zero"
        )

    def test_caso_04_3x3_igual_a_zero(self):
        self.verificar_caso([[2, 1, 3], [1, 4, 2], [3, 5, 5]], 0, "igual a zero")

    def test_caso_05_identidade_2x2(self):
        self.verificar_caso([[1, 0], [0, 1]], 1, "diferente de zero")

    def test_caso_06_identidade_3x3(self):
        self.verificar_caso(
            [[1, 0, 0], [0, 1, 0], [0, 0, 1]], 1, "diferente de zero"
        )

    def test_caso_07_2x2_com_negativos(self):
        self.verificar_caso([[-3, 2], [5, -1]], -7, "diferente de zero")

    def test_caso_08_2x2_com_decimal(self):
        self.verificar_caso([[1.5, 2], [3, 4]], 0, "igual a zero")

    def test_caso_09_3x3_linhas_dependentes(self):
        self.verificar_caso([[1, 2, 3], [4, 5, 6], [7, 8, 9]], 0, "igual a zero")

    def test_caso_10_3x3_diagonal(self):
        self.verificar_caso(
            [[2, 0, 0], [0, 3, 0], [0, 0, 4]], 24, "diferente de zero"
        )


def executar_programa(entradas):
    """
    Executa main() simulando as entradas do usuário e devolve a saída
    (tudo que seria impresso na tela) como uma única string.

    Recebe: entradas, lista de strings na ordem em que seriam digitadas.
    Devolve: a saída completa do programa, como string.
    """
    saida = io.StringIO()
    with patch("builtins.input", side_effect=entradas):
        with redirect_stdout(saida):
            main()
    return saida.getvalue()


class TesteMenu(unittest.TestCase):
    """Testa o menu e o fluxo completo do programa (determinante.py)."""

    def test_opcao_1_matriz_2x2_diferente_de_zero(self):
        saida = executar_programa(["1", "4", "2", "3", "5", "n"])
        self.assertIn("det(A) = 14", saida)
        self.assertIn("DIFERENTE de zero", saida)

    def test_opcao_2_matriz_3x3_exemplo(self):
        saida = executar_programa(
            ["2", "3", "1", "2", "2", "4", "1", "1", "2", "5", "n"]
        )
        # O enunciado pede "det(A) = 45", mas o exemplo de sessão mostra a
        # linha completa da Regra de Sarrus; conferimos o formato do exemplo.
        self.assertIn("det(A) = 69 - 24 = 45", saida)

    def test_opcao_1_matriz_2x2_igual_a_zero(self):
        saida = executar_programa(["1", "4", "6", "2", "3", "n"])
        self.assertIn("det(A) = 0", saida)
        self.assertIn("IGUAL a zero", saida)

    def test_opcao_2_matriz_3x3_igual_a_zero(self):
        saida = executar_programa(
            ["2", "2", "1", "3", "1", "4", "2", "3", "5", "5", "n"]
        )
        # Mesmo caso do teste 3x3 acima: o enunciado pede "det(A) = 0", mas
        # no 3x3 a linha mostra também as duas somas.
        self.assertIn("det(A) = 61 - 61 = 0", saida)
        self.assertIn("IGUAL a zero", saida)

    def test_opcao_invalida_depois_sai(self):
        saida = executar_programa(["5", "abc", "0"])
        self.assertEqual(saida.count("Opção inválida"), 2)
        self.assertIn("Programa encerrado.", saida)

    def test_elemento_invalido_pede_de_novo(self):
        saida = executar_programa(["1", "abc", "4", "2", "3", "5", "n"])
        self.assertIn("Valor inválido", saida)
        self.assertIn("det(A) = 14", saida)
        self.assertIn("DIFERENTE de zero", saida)

    def test_resposta_invalida_em_calcular_outra(self):
        saida = executar_programa(["1", "4", "2", "3", "5", "talvez", "n"])
        self.assertIn("Resposta inválida", saida)
        self.assertIn("Programa encerrado.", saida)

    def test_dois_calculos_seguidos(self):
        saida = executar_programa(
            [
                "1", "4", "2", "3", "5", "s",
                "2", "3", "1", "2", "2", "4", "1", "1", "2", "5", "n",
            ]
        )
        self.assertIn("det(A) = 14", saida)
        self.assertIn("det(A) = 69 - 24 = 45", saida)


class TesteEntradasIncomuns(unittest.TestCase):
    """Testa entradas fora do comum, que poderiam quebrar o programa."""

    def test_nan_e_infinito_pedem_de_novo(self):
        saida = executar_programa(
            ["1", "nan", "inf", "-inf", "4", "2", "3", "5", "n"]
        )
        self.assertEqual(saida.count("Valor inválido"), 3)
        self.assertIn("det(A) = 14", saida)

    def test_numero_grande_demais_pede_de_novo(self):
        saida = executar_programa(["1", "1e200", "4", "2", "3", "5", "n"])
        self.assertIn("grande demais", saida)
        self.assertIn("det(A) = 14", saida)

    def test_maior_valor_aceito_nao_quebra_3x3(self):
        saida = executar_programa(
            ["2", "1e100", "0", "0", "0", "1e100", "0", "0", "0", "1e100", "n"]
        )
        self.assertIn("DIFERENTE de zero", saida)

    def test_determinante_muito_pequeno_nao_aparece_como_zero(self):
        saida = executar_programa(["1", "0,00001", "0", "0", "1", "n"])
        self.assertIn("det(A) = 1e-05", saida)
        self.assertIn("DIFERENTE de zero", saida)

    def test_negativos_entre_parenteses_2x2(self):
        saida = executar_programa(["1", "-3", "2", "5", "-1", "n"])
        self.assertIn("Cálculo: (-3)*(-1) - 2*5 = 3 - 10", saida)
        self.assertIn("det(A) = -7", saida)

    def test_negativos_entre_parenteses_3x3(self):
        saida = executar_programa(
            ["2", "-1", "0", "0", "0", "2", "0", "0", "0", "3", "n"]
        )
        self.assertIn("(-1)*2*3 + 0*0*0 + 0*0*0 = (-6) + 0 + 0 = -6", saida)
        self.assertIn("det(A) = (-6) - 0 = -6", saida)


if __name__ == "__main__":
    unittest.main()
