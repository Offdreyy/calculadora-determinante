"""
Interface web da Calculadora de Determinante
============================================

Servidor local, só com a biblioteca padrão, que entrega a página da
pasta web/ e responde ao cálculo em POST /api/determinante.

Todas as contas, validações e formatações vêm de determinante.py: a
página mostra exatamente o que o programa de terminal mostraria.

Como usar:
    py servidor_web.py                  (abre o navegador)
    py servidor_web.py --sem-navegador  (não abre o navegador)
"""

import io
import json
import sys
import webbrowser
from contextlib import redirect_stdout
from pathlib import Path
from wsgiref.simple_server import make_server

from determinante import (
    classificar_determinante,
    determinante_2x2,
    determinante_3x3_sarrus,
    exibir_calculo_2x2,
    exibir_calculo_3x3,
    exibir_classificacao,
    exibir_matriz,
    formatar_numero,
    passos_2x2,
    passos_3x3,
    validar_elemento,
)

# Escutamos só em 127.0.0.1 (o próprio computador). Assim ninguém na
# mesma rede consegue acessar o servidor, que é apenas para uso local e
# não foi feito para ficar exposto.
ENDERECO = "127.0.0.1"
PORTA = 8000

# Tamanho máximo do corpo de uma requisição (10 KB). Uma matriz 3x3
# ocupa bem menos que isso.
LIMITE_CORPO = 10 * 1024

PASTA_WEB = Path(__file__).resolve().parent / "web"

# Únicos arquivos que o servidor entrega. O caminho no disco vem deste
# dicionário, nunca do texto da URL, para que não seja possível pedir
# outros arquivos do computador (ex.: /../determinante.py).
ARQUIVOS = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/estilo.css": ("estilo.css", "text/css; charset=utf-8"),
    "/app.js": ("app.js", "text/javascript; charset=utf-8"),
}

ROTA_API = "/api/determinante"

TEXTOS_STATUS = {
    200: "200 OK",
    400: "400 Bad Request",
    404: "404 Not Found",
    405: "405 Method Not Allowed",
    413: "413 Content Too Large",
}


def saida_do_terminal(matriz, det):
    """
    Gera o texto que o programa de terminal imprimiria para a matriz.

    Recebe: a matriz (números) e o determinante.
    Devolve: uma string com a matriz, o cálculo e a classificação.

    Chamamos as próprias funções de exibição de determinante.py e
    guardamos o que elas imprimem. redirect_stdout muda a saída do
    programa inteiro, o que é seguro aqui porque este servidor atende
    uma requisição por vez.
    """
    saida = io.StringIO()
    with redirect_stdout(saida):
        exibir_matriz(matriz)
        if len(matriz) == 2:
            exibir_calculo_2x2(matriz)
        else:
            exibir_calculo_3x3(matriz)
        exibir_classificacao(det)
    return saida.getvalue().strip("\n")


def formato_valido(dados):
    """
    Confere se a requisição tem o formato esperado.

    Recebe: o conteúdo do JSON recebido.
    Devolve: True se for um dicionário com "ordem" 2 ou 3 e "elementos"
    como uma matriz ordem x ordem de textos.
    """
    if not isinstance(dados, dict):
        return False
    ordem = dados.get("ordem")
    # type(...) is int recusa também 2.0 e true.
    if type(ordem) is not int or ordem not in (2, 3):
        return False
    elementos = dados.get("elementos")
    if not isinstance(elementos, list) or len(elementos) != ordem:
        return False
    for linha in elementos:
        if not isinstance(linha, list) or len(linha) != ordem:
            return False
        if not all(isinstance(texto, str) for texto in linha):
            return False
    return True


def calcular_requisicao(dados):
    """
    Valida os dados recebidos e calcula o determinante.

    Recebe: o dicionário da requisição, ex.:
    {"ordem": 2, "elementos": [["4", "2"], ["3", "5"]]}.
    Devolve: uma tupla (status, resposta), em que status é o código HTTP
    (200 ou 400) e resposta é o dicionário que será enviado como JSON.

    Função pura: não depende de rede, para poder ser testada isoladamente.
    """
    if not formato_valido(dados):
        return 400, {"ok": False, "mensagem": "Requisição inválida."}

    ordem = dados["ordem"]
    matriz = []
    erros = {}
    # Validamos todas as células antes de responder, para a página poder
    # marcar de uma vez todos os campos que precisam de correção.
    for i in range(ordem):
        linha = []
        for j in range(ordem):
            valor, mensagem = validar_elemento(dados["elementos"][i][j])
            if mensagem is not None:
                erros[f"a{i + 1}{j + 1}"] = mensagem
            linha.append(valor)
        matriz.append(linha)

    if erros:
        return 400, {"ok": False, "erros": erros}

    if ordem == 2:
        det = determinante_2x2(matriz)
        passos = passos_2x2(matriz)
    else:
        det = determinante_3x3_sarrus(matriz)
        passos = passos_3x3(matriz)
    classificacao = classificar_determinante(det)

    return 200, {
        "ok": True,
        "ordem": ordem,
        "matriz": [[formatar_numero(valor) for valor in linha] for linha in matriz],
        "det": formatar_numero(det),
        "classificacao": classificacao,
        "singular": classificacao == "igual a zero",
        "passos": passos,
        "terminal": saida_do_terminal(matriz, det),
    }


def responder(start_response, status, corpo, tipo, extras=()):
    """
    Envia uma resposta HTTP.

    Recebe: start_response (do WSGI), o código de status, o corpo em
    bytes, o Content-Type e cabeçalhos extras.
    Devolve: o corpo no formato que o WSGI espera (lista de bytes).
    """
    cabecalhos = [
        ("Content-Type", tipo),
        ("Content-Length", str(len(corpo))),
        # Faz o navegador sempre buscar a versão atual dos arquivos.
        ("Cache-Control", "no-cache"),
        ("X-Content-Type-Options", "nosniff"),
    ]
    cabecalhos.extend(extras)
    start_response(TEXTOS_STATUS[status], cabecalhos)
    return [corpo]


def responder_json(start_response, status, dados, extras=()):
    """
    Envia um dicionário como resposta JSON.

    Recebe: start_response, o código de status, o dicionário e
    cabeçalhos extras. Devolve: o corpo da resposta (lista de bytes).
    """
    corpo = json.dumps(dados, ensure_ascii=False).encode("utf-8")
    return responder(
        start_response, status, corpo, "application/json; charset=utf-8", extras
    )


def metodo_nao_permitido(start_response, permitido):
    """
    Responde 405 quando a rota existe, mas o método HTTP está errado.

    Recebe: start_response e o método aceito pela rota.
    Devolve: o corpo da resposta (lista de bytes).
    """
    return responder_json(
        start_response,
        405,
        {"ok": False, "mensagem": "Método não permitido."},
        [("Allow", permitido)],
    )


def atender_calculo(environ, start_response):
    """
    Lê o corpo de POST /api/determinante e responde com o cálculo.

    Recebe: environ e start_response (do WSGI).
    Devolve: o corpo da resposta (lista de bytes).
    """
    invalida = {"ok": False, "mensagem": "Requisição inválida."}
    try:
        tamanho = int(environ.get("CONTENT_LENGTH") or 0)
    except ValueError:
        return responder_json(start_response, 400, invalida)
    if tamanho < 0:
        return responder_json(start_response, 400, invalida)
    if tamanho > LIMITE_CORPO:
        return responder_json(
            start_response,
            413,
            {"ok": False, "mensagem": "Requisição grande demais."},
        )

    corpo = environ["wsgi.input"].read(tamanho)
    try:
        dados = json.loads(corpo.decode("utf-8"))
    except (ValueError, RecursionError):
        # ValueError cobre JSON malformado e texto que não é UTF-8;
        # RecursionError, um JSON com listas aninhadas demais.
        return responder_json(start_response, 400, invalida)

    status, resposta = calcular_requisicao(dados)
    return responder_json(start_response, status, resposta)


def aplicacao(environ, start_response):
    """
    Aplicação WSGI: escolhe o que fazer conforme o caminho e o método.

    Recebe: environ (dados da requisição) e start_response.
    Devolve: o corpo da resposta (lista de bytes).
    """
    caminho = environ.get("PATH_INFO") or "/"
    metodo = environ.get("REQUEST_METHOD", "GET")

    if caminho in ARQUIVOS:
        if metodo != "GET":
            return metodo_nao_permitido(start_response, "GET")
        nome, tipo = ARQUIVOS[caminho]
        corpo = (PASTA_WEB / nome).read_bytes()
        return responder(start_response, 200, corpo, tipo)

    if caminho == ROTA_API:
        if metodo != "POST":
            return metodo_nao_permitido(start_response, "POST")
        return atender_calculo(environ, start_response)

    return responder_json(
        start_response, 404, {"ok": False, "mensagem": "Não encontrado."}
    )


def main():
    """
    Inicia o servidor local e o mantém rodando até Ctrl+C.

    Recebe: nada (lê a opção --sem-navegador da linha de comando).
    Devolve: nada.
    """
    try:
        servidor = make_server(ENDERECO, PORTA, aplicacao)
    except OSError as erro:
        print(f"Não foi possível iniciar o servidor na porta {PORTA}: {erro}")
        print("Verifique se ele já está rodando em outro terminal.")
        sys.exit(1)

    url = f"http://{ENDERECO}:{PORTA}"
    with servidor:
        print(f"Servidor em {url} — pressione Ctrl+C para encerrar.", flush=True)
        if "--sem-navegador" not in sys.argv:
            webbrowser.open(url)
        try:
            servidor.serve_forever()
        except KeyboardInterrupt:
            print("\nServidor encerrado.")


if __name__ == "__main__":
    main()
