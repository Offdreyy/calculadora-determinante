"""
Testes automatizados da interface web.

Dividido em quatro partes:
- TesteValidarElemento: a validação do texto digitado.
- TestePassos: o passo a passo (passos_2x2 e passos_3x3).
- TesteApi: POST /api/determinante.
- TesteRotas: arquivos da página, caminhos inexistentes e métodos.

Nada usa a rede: a função aplicacao é chamada diretamente, com um
environ montado à mão.
"""

import io
import json
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch
from wsgiref.util import setup_testing_defaults

from determinante import main, passos_2x2, passos_3x3, validar_elemento
from servidor_web import LIMITE_CORPO, aplicacao

MSG_INVALIDO = "Valor inválido. Digite um número (use ponto ou vírgula para decimais)."
MSG_GRANDE = "Valor inválido. O número é grande demais."

MATRIZ_EXEMPLO = [[3, 1, 2], [2, 4, 1], [1, 2, 5]]


def chamar(metodo, caminho, corpo=b"", tamanho=None):
    """
    Chama a aplicação WSGI como se fosse uma requisição HTTP.

    Recebe: o método, o caminho, o corpo em bytes e, opcionalmente, o
    CONTENT_LENGTH (por padrão, o tamanho do corpo).
    Devolve: uma tupla (código de status, cabeçalhos, corpo em bytes).
    """
    environ = {
        "REQUEST_METHOD": metodo,
        "PATH_INFO": caminho,
        "CONTENT_LENGTH": str(len(corpo)) if tamanho is None else tamanho,
        "wsgi.input": io.BytesIO(corpo),
    }
    setup_testing_defaults(environ)
    resposta = {}

    def start_response(status, cabecalhos):
        resposta["status"] = int(status.split()[0])
        resposta["cabecalhos"] = dict(cabecalhos)

    conteudo = b"".join(aplicacao(environ, start_response))
    return resposta["status"], resposta["cabecalhos"], conteudo


def calcular(dados):
    """
    Envia os dados para a API.

    Recebe: o dicionário da requisição.
    Devolve: uma tupla (código de status, dicionário da resposta).
    """
    corpo = json.dumps(dados).encode("utf-8")
    status, _, conteudo = chamar("POST", "/api/determinante", corpo)
    return status, json.loads(conteudo.decode("utf-8"))


def pedido(matriz):
    """
    Monta a requisição de uma matriz, com os elementos como texto.

    Recebe: a matriz (lista de listas). Devolve: o dicionário.
    """
    return {
        "ordem": len(matriz),
        "elementos": [[str(valor) for valor in linha] for linha in matriz],
    }


class TesteValidarElemento(unittest.TestCase):
    """Testa a validação do texto digitado para um elemento."""

    def test_textos_validos(self):
        casos = [("4", 4.0), ("1,5", 1.5), (" -2 ", -2.0), ("1e100", 1e100)]
        for texto, esperado in casos:
            with self.subTest(texto=texto):
                self.assertEqual(validar_elemento(texto), (esperado, None))

    def test_textos_invalidos(self):
        for texto in ["abc", "nan", "inf", "", "1,2,3"]:
            with self.subTest(texto=texto):
                self.assertEqual(validar_elemento(texto), (None, MSG_INVALIDO))

    def test_numero_grande_demais(self):
        self.assertEqual(validar_elemento("1e101"), (None, MSG_GRANDE))
        self.assertEqual(validar_elemento("-1e101"), (None, MSG_GRANDE))


class TestePassos(unittest.TestCase):
    """Testa os dados do passo a passo."""

    def test_texto_3x3_igual_ao_do_terminal(self):
        self.assertEqual(
            passos_3x3(MATRIZ_EXEMPLO)["texto"],
            [
                "Diagonais principais:  3*4*5 + 1*1*1 + 2*2*2 = 60 + 1 + 8 = 69",
                "Diagonais secundárias: 2*4*1 + 3*1*2 + 1*2*5 = 8 + 6 + 10 = 24",
                "det(A) = 69 - 24 = 45",
            ],
        )

    def test_texto_3x3_aparece_na_sessao_do_terminal(self):
        entradas = ["2"] + [str(v) for linha in MATRIZ_EXEMPLO for v in linha] + ["n"]
        saida = io.StringIO()
        with patch("builtins.input", side_effect=entradas):
            with redirect_stdout(saida):
                main()
        principais, secundarias, resultado = passos_3x3(MATRIZ_EXEMPLO)["texto"]
        self.assertIn(
            "\nCálculo pela Regra de Sarrus:\n"
            f"  {principais}\n  {secundarias}\n{resultado}\n",
            saida.getvalue(),
        )

    def test_posicoes_das_seis_diagonais(self):
        passos = passos_3x3(MATRIZ_EXEMPLO)
        self.assertEqual(passos["metodo"], "sarrus")
        self.assertEqual(
            [item["posicoes"] for item in passos["principais"]],
            [
                [[0, 0], [1, 1], [2, 2]],
                [[0, 1], [1, 2], [2, 0]],
                [[0, 2], [1, 0], [2, 1]],
            ],
        )
        self.assertEqual(
            [item["posicoes"] for item in passos["secundarias"]],
            [
                [[0, 2], [1, 1], [2, 0]],
                [[0, 0], [1, 2], [2, 1]],
                [[0, 1], [1, 0], [2, 2]],
            ],
        )
        self.assertEqual(
            [item["produto"] for item in passos["principais"]], ["60", "1", "8"]
        )
        self.assertEqual(
            [item["produto"] for item in passos["secundarias"]], ["8", "6", "10"]
        )
        self.assertEqual(passos["soma_principal"], "69")
        self.assertEqual(passos["soma_secundaria"], "24")

    def test_2x2_com_negativos_entre_parenteses(self):
        passos = passos_2x2([[-3, 2], [5, -1]])
        self.assertEqual(passos["metodo"], "2x2")
        self.assertEqual(passos["principais"][0]["fatores"], ["(-3)", "(-1)"])
        self.assertEqual(passos["principais"][0]["produto"], "3")
        self.assertEqual(passos["secundarias"][0]["fatores"], ["2", "5"])
        self.assertEqual(
            passos["texto"],
            ["Cálculo: (-3)*(-1) - 2*5 = 3 - 10", "det(A) = -7"],
        )


class TesteApi(unittest.TestCase):
    """Testa POST /api/determinante."""

    def verificar(self, matriz, det, singular):
        """
        Envia a matriz e confere o determinante e a classificação.

        Recebe: a matriz, o det esperado (string) e se ela é singular.
        Devolve: o dicionário da resposta.
        """
        status, resposta = calcular(pedido(matriz))
        self.assertEqual(status, 200)
        self.assertTrue(resposta["ok"])
        self.assertEqual(resposta["ordem"], len(matriz))
        self.assertEqual(resposta["det"], det)
        self.assertEqual(resposta["singular"], singular)
        self.assertEqual(
            resposta["classificacao"],
            "igual a zero" if singular else "diferente de zero",
        )
        return resposta

    def test_2x2_nao_singular(self):
        self.verificar([[4, 2], [3, 5]], "14", False)

    def test_2x2_singular(self):
        self.verificar([[4, 6], [2, 3]], "0", True)

    def test_3x3_nao_singular(self):
        resposta = self.verificar(MATRIZ_EXEMPLO, "45", False)
        self.assertEqual(
            resposta["matriz"], [["3", "1", "2"], ["2", "4", "1"], ["1", "2", "5"]]
        )
        self.assertEqual(resposta["passos"]["metodo"], "sarrus")

    def test_3x3_singular(self):
        self.verificar([[2, 1, 3], [1, 4, 2], [3, 5, 5]], "0", True)

    def test_virgula_decimal(self):
        status, resposta = calcular(
            {"ordem": 2, "elementos": [["1,5", "0"], ["0", "2"]]}
        )
        self.assertEqual(status, 200)
        self.assertEqual(resposta["matriz"][0][0], "1.5")
        self.assertEqual(resposta["det"], "3")

    def test_saida_equivalente_no_terminal(self):
        _, resposta = calcular(pedido(MATRIZ_EXEMPLO))
        self.assertTrue(resposta["terminal"].startswith("Matriz informada (3x3):"))
        self.assertIn("| 3  1  2 |", resposta["terminal"])
        self.assertIn("det(A) = 69 - 24 = 45", resposta["terminal"])
        self.assertIn("DIFERENTE de zero", resposta["terminal"])

    def test_dois_campos_invalidos(self):
        status, resposta = calcular(
            {"ordem": 2, "elementos": [["4", "abc"], ["1e101", "5"]]}
        )
        self.assertEqual(status, 400)
        self.assertEqual(
            resposta, {"ok": False, "erros": {"a12": MSG_INVALIDO, "a21": MSG_GRANDE}}
        )

    def test_requisicoes_malformadas(self):
        corpos = [
            b"{ isto nao e json",
            b"",
            b"\xff\xfe",
            b"[1, 2]",
            b"[" * 5000 + b"]" * 5000,
            json.dumps({"ordem": 4, "elementos": []}).encode(),
            json.dumps({"ordem": "2", "elementos": [["1", "2"], ["3", "4"]]}).encode(),
            json.dumps({"ordem": 2.0, "elementos": [["1", "2"], ["3", "4"]]}).encode(),
            json.dumps({"ordem": 2, "elementos": [["1", "2", "3"], ["4", "5", "6"]]}).encode(),
            json.dumps({"ordem": 2, "elementos": [[1, 2], [3, 4]]}).encode(),
            json.dumps({"ordem": 2}).encode(),
        ]
        for corpo in corpos:
            with self.subTest(corpo=corpo[:60]):
                status, _, conteudo = chamar("POST", "/api/determinante", corpo)
                self.assertEqual(status, 400)
                self.assertEqual(
                    json.loads(conteudo.decode("utf-8")),
                    {"ok": False, "mensagem": "Requisição inválida."},
                )

    def test_content_length_invalido(self):
        for tamanho in ["abc", "-1"]:
            with self.subTest(tamanho=tamanho):
                status, _, _ = chamar("POST", "/api/determinante", b"{}", tamanho)
                self.assertEqual(status, 400)

    def test_corpo_grande_demais(self):
        corpo = b" " * (LIMITE_CORPO + 1)
        status, _, _ = chamar("POST", "/api/determinante", corpo)
        self.assertEqual(status, 413)


class TesteRotas(unittest.TestCase):
    """Testa os arquivos da página, os caminhos inexistentes e os métodos."""

    def test_arquivos_da_pagina(self):
        casos = [
            ("/", "text/html"),
            ("/estilo.css", "text/css"),
            ("/app.js", "text/javascript"),
        ]
        for caminho, tipo in casos:
            with self.subTest(caminho=caminho):
                status, cabecalhos, conteudo = chamar("GET", caminho)
                self.assertEqual(status, 200)
                self.assertEqual(cabecalhos["Content-Type"], f"{tipo}; charset=utf-8")
                self.assertGreater(len(conteudo), 0)

    def test_nao_serve_outros_arquivos(self):
        for caminho in [
            "/../determinante.py",
            "/determinante.py",
            "/web/index.html",
            "/estilo.css/../../determinante.py",
        ]:
            with self.subTest(caminho=caminho):
                status, _, conteudo = chamar("GET", caminho)
                self.assertEqual(status, 404)
                self.assertEqual(
                    json.loads(conteudo.decode("utf-8")),
                    {"ok": False, "mensagem": "Não encontrado."},
                )

    def test_metodo_errado(self):
        for metodo, caminho in [("GET", "/api/determinante"), ("POST", "/")]:
            with self.subTest(metodo=metodo, caminho=caminho):
                status, _, _ = chamar(metodo, caminho)
                self.assertEqual(status, 405)


if __name__ == "__main__":
    unittest.main()
