/*
 * Interação da Calculadora de Determinante.
 *
 * As contas NÃO são feitas aqui: a página envia os textos digitados para
 * o servidor, que usa as funções de determinante.py e devolve o
 * resultado já formatado.
 */
(function () {
  "use strict";

  // ---------- Constantes ----------

  // Mesmo limite e mesmas mensagens de determinante.py. A validação daqui
  // serve só para avisar rápido; a decisão final é do servidor.
  const LIMITE_ELEMENTO = 1e100;
  const MSG_INVALIDO = "Valor inválido. Digite um número (use ponto ou vírgula para decimais).";
  const MSG_GRANDE = "Valor inválido. O número é grande demais.";
  const MSG_VAZIO = "Preencha este elemento.";
  const FORMATO_NUMERO = /^[+-]?(\d+(\.\d*)?|\.\d+)(e[+-]?\d+)?$/i;

  const CHAVE_HISTORICO = "determinante-historico";
  const TAMANHO_HISTORICO = 10;

  // Matrizes da situação-problema: linha = setor, coluna = recurso.
  // Só os valores ficam aqui; os determinantes vêm do servidor.
  const EXEMPLOS = [
    {
      titulo: "Setores A e B · CPU e memória",
      contexto: "Cada setor usa uma combinação diferente dos dois recursos.",
      valores: [["4", "2"], ["3", "5"]]
    },
    {
      titulo: "Setores A e B · configuração redundante",
      contexto: "O setor A usa exatamente o dobro do setor B: as linhas são proporcionais.",
      valores: [["4", "6"], ["2", "3"]]
    },
    {
      titulo: "Três setores · CPU, memória e disco",
      contexto: "Três setores com necessidades independentes entre si.",
      valores: [["3", "1", "2"], ["2", "4", "1"], ["1", "2", "5"]]
    },
    {
      titulo: "Três setores · um setor dependente",
      contexto: "O setor C usa a soma dos recursos de A e B: linha 3 = linha 1 + linha 2.",
      valores: [["2", "1", "3"], ["1", "4", "2"], ["3", "5", "5"]]
    }
  ];

  // ---------- Elementos da página ----------
  const porId = (id) => document.getElementById(id);
  const formulario = porId("formulario");
  const grade = porId("matriz");
  const campos = Array.from(grade.querySelectorAll("input"));
  const caixaErros = porId("erros");
  const avisoOrdem = porId("aviso-ordem");
  const botaoCalcular = porId("botao-calcular");
  const faixaServidor = porId("faixa-servidor");
  const painelResultado = porId("resultado");
  const passos = porId("passos");
  const terminal = porId("terminal");
  const listaHistorico = porId("lista-historico");
  const telaLarga = window.matchMedia("(min-width: 900px)");

  // ---------- Estado ----------
  let ordem = 2;
  let valoresDoResultado = null; // textos que geraram o resultado na tela
  let pedidoAtual = 0;           // permite ignorar respostas atrasadas
  let pedidosPendentes = 0;
  let historico = [];
  let semearHistorico = false;   // só na primeira visita
  let ponteiroPressionado = false;

  // ---------- Utilidades ----------

  // Cria um elemento com classe e texto opcionais.
  function criar(tag, classe, texto) {
    const elemento = document.createElement(tag);
    if (classe) elemento.className = classe;
    if (texto !== undefined) elemento.textContent = texto;
    return elemento;
  }

  // Cria um elemento do desenho SVG.
  function criarSvg(tag, atributos) {
    const elemento = document.createElementNS("http://www.w3.org/2000/svg", tag);
    for (const [nome, valor] of Object.entries(atributos)) {
      elemento.setAttribute(nome, valor);
    }
    return elemento;
  }

  // Escreve a matriz em linhas de texto, com as colunas alinhadas.
  function alinharMatriz(matriz) {
    const largura = Math.max(...matriz.flat().map((texto) => texto.length));
    return matriz
      .map((linha) => linha.map((texto) => texto.padStart(largura)).join("  "))
      .join("\n");
  }

  function nomeElemento(linha, coluna) {
    return "a" + (linha + 1) + (coluna + 1);
  }

  function campo(linha, coluna) {
    return porId(nomeElemento(linha, coluna));
  }

  function camposVisiveis() {
    return campos.filter((c) => !c.classList.contains("oculto"));
  }

  // Textos digitados, no formato de matriz (lista de linhas).
  function valoresDigitados() {
    return Array.from({ length: ordem }, (_, i) =>
      Array.from({ length: ordem }, (_, j) => campo(i, j).value.trim())
    );
  }

  function preencher(valores) {
    valores.forEach((linha, i) => linha.forEach((texto, j) => { campo(i, j).value = texto; }));
  }

  // ---------- Validação e erros ----------

  // Devolve a mensagem de erro do texto, ou null se ele for válido.
  function validar(texto) {
    const normalizado = texto.trim().replace(/,/g, ".");
    if (normalizado === "") return MSG_VAZIO;
    if (!FORMATO_NUMERO.test(normalizado)) return MSG_INVALIDO;
    const valor = Number(normalizado);
    if (!Number.isFinite(valor)) return MSG_INVALIDO;
    if (Math.abs(valor) > LIMITE_ELEMENTO) return MSG_GRANDE;
    return null;
  }

  function marcar(c, mensagem) {
    c.classList.toggle("campo--erro", Boolean(mensagem));
    c.setAttribute("aria-invalid", mensagem ? "true" : "false");
    if (mensagem) {
      c.dataset.erro = mensagem;
      c.setAttribute("aria-describedby", "erro-" + c.id);
    } else {
      delete c.dataset.erro;
      c.removeAttribute("aria-describedby");
    }
  }

  // Redesenha o resumo e as mensagens que aparecem sob a grade.
  function desenharErros() {
    const comErro = camposVisiveis().filter((c) => c.dataset.erro);
    caixaErros.replaceChildren();
    caixaErros.hidden = comErro.length === 0;
    if (!comErro.length) return;

    const resumo = comErro.length === 1
      ? "1 elemento precisa de correção."
      : comErro.length + " elementos precisam de correção.";
    comErro.forEach((c) => {
      const paragrafo = criar("p", "erro");
      paragrafo.id = "erro-" + c.id;
      paragrafo.append(criar("strong", null, c.id), " " + c.dataset.erro);
      caixaErros.append(paragrafo);
    });
    caixaErros.append(criar("p", "erros-resumo", resumo));
  }

  function limparErros() {
    campos.forEach((c) => marcar(c, null));
    desenharErros();
  }

  // Validação ao sair do campo. Campo vazio só é cobrado ao calcular.
  function validarAoSair(c) {
    if (c.classList.contains("oculto")) return;
    if (c.value.trim() === "") {
      if (c.dataset.erro !== MSG_VAZIO) marcar(c, null);
    } else {
      marcar(c, validar(c.value));
    }
    desenharErros();
  }

  function focarCampo(c) {
    c.focus();
    c.select();
  }

  // ---------- Ordem da matriz ----------

  function aplicarOrdem(novaOrdem) {
    let descartou = false;
    campos.forEach((c) => {
      const fora = Number(c.dataset.linha) >= novaOrdem || Number(c.dataset.coluna) >= novaOrdem;
      if (fora) {
        if (c.value.trim() !== "") descartou = true;
        c.value = "";
      }
      c.classList.toggle("oculto", fora);
    });
    ordem = novaOrdem;
    porId("ordem-" + novaOrdem).checked = true;
    grade.className = "matriz matriz--" + novaOrdem;
    grade.setAttribute("aria-label", "Matriz " + novaOrdem + " por " + novaOrdem);
    avisoOrdem.hidden = !descartou;
    avisoOrdem.textContent = descartou ? "Linha e coluna 3 removidas." : "";
    limparErros();
    limparResultado();
  }

  // ---------- Conversa com o servidor ----------

  async function pedirCalculo(valores) {
    const resposta = await fetch("/api/determinante", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ ordem: valores.length, elementos: valores }),
      signal: AbortSignal.timeout(10000)
    });
    return resposta.json();
  }

  function mostrarServidorForaDoAr() {
    faixaServidor.replaceChildren(
      "Não foi possível falar com o servidor. Ele está rodando (",
      criar("code", null, "py servidor_web.py"),
      ")?"
    );
    faixaServidor.hidden = false;
  }

  // Valida, envia a matriz e mostra o resultado.
  async function calcular({ guardarNoHistorico = true } = {}) {
    let primeiroInvalido = null;
    camposVisiveis().forEach((c) => {
      const mensagem = validar(c.value);
      marcar(c, mensagem);
      if (mensagem && !primeiroInvalido) primeiroInvalido = c;
    });
    desenharErros();
    avisoOrdem.hidden = true;
    if (primeiroInvalido) {
      focarCampo(primeiroInvalido);
      return;
    }

    const valores = valoresDigitados();
    const meuPedido = ++pedidoAtual;
    pedidosPendentes++;
    // "Calculando…" só aparece se a resposta demorar.
    const espera = setTimeout(() => {
      botaoCalcular.disabled = true;
      botaoCalcular.textContent = "Calculando…";
    }, 150);

    let dados = null;
    try {
      dados = await pedirCalculo(valores);
    } catch (erro) {
      dados = null;
    } finally {
      clearTimeout(espera);
      pedidosPendentes--;
      if (pedidosPendentes === 0) {
        botaoCalcular.disabled = false;
        botaoCalcular.textContent = "Calcular";
      }
    }
    // Se o usuário já pediu outra coisa, esta resposta é descartada.
    if (meuPedido !== pedidoAtual) return;

    if (dados && dados.ok) {
      faixaServidor.hidden = true;
      mostrarResultado(dados, valores);
      if (guardarNoHistorico) adicionarAoHistorico(dados, valores);
      conferirDesatualizado();
      rolarAteResultado();
    } else if (dados && dados.erros) {
      faixaServidor.hidden = true;
      camposVisiveis().forEach((c) => marcar(c, dados.erros[c.id] || null));
      desenharErros();
      const primeiro = camposVisiveis().find((c) => c.dataset.erro);
      if (primeiro) focarCampo(primeiro);
    } else if (dados && dados.mensagem) {
      faixaServidor.textContent = dados.mensagem;
      faixaServidor.hidden = false;
    } else {
      mostrarServidorForaDoAr();
    }
  }

  // ---------- Resultado ----------

  function limparResultado() {
    pedidoAtual++;
    valoresDoResultado = null;
    painelResultado.classList.remove("resultado--desatualizado");
    porId("aviso-desatualizado").hidden = true;
    porId("resultado-vazio").hidden = false;
    porId("resultado-resumo").hidden = true;
    passos.hidden = true;
    terminal.hidden = true;
  }

  // Esmaece o resultado quando a matriz digitada já não é a calculada.
  function conferirDesatualizado() {
    if (!valoresDoResultado) return;
    const mudou = JSON.stringify(valoresDigitados()) !== JSON.stringify(valoresDoResultado);
    painelResultado.classList.toggle("resultado--desatualizado", mudou);
    porId("aviso-desatualizado").hidden = !mudou;
  }

  // Se o resultado estiver fora da tela (ex.: no celular), rola até ele.
  function rolarAteResultado() {
    const topo = painelResultado.getBoundingClientRect().top;
    if (topo < 0 || topo > window.innerHeight * 0.75) {
      painelResultado.scrollIntoView({ block: "start" });
    }
  }

  function mostrarResultado(dados, valores) {
    valoresDoResultado = valores;
    const n = dados.ordem;

    porId("resultado-vazio").hidden = true;
    const resumo = porId("resultado-resumo");
    // Esconder e mostrar de novo repete a transição do resultado.
    resumo.hidden = true;
    void resumo.offsetWidth;
    resumo.hidden = false;

    porId("matriz-informada").textContent = alinharMatriz(dados.matriz);
    porId("rotulo-ordem").textContent = "Matriz informada · ordem " + n + " (" + n + "×" + n + ")";
    porId("det-valor").textContent = dados.det;

    const selo = porId("selo");
    selo.className = "selo " + (dados.singular ? "selo--alerta" : "selo--ok");
    selo.textContent = dados.singular
      ? "Igual a zero · Singular — não possui inversa"
      : "Diferente de zero · Não singular — possui inversa";
    porId("explicacao").textContent = dados.singular
      ? "Como o determinante é zero, a matriz não tem inversa e o sistema de equações associado não tem solução única."
      : "Como o determinante é diferente de zero, a matriz tem inversa e o sistema de equações associado tem solução única.";

    mostrarPassos(dados);

    porId("terminal-saida").textContent = dados.terminal;
    terminal.hidden = false;
  }

  // ---------- Passo a passo ----------

  /*
   * Converte as posições de uma diagonal (na matriz original) para a
   * matriz ampliada do Sarrus, em que as colunas 1 e 2 se repetem à
   * direita. A coluna inicial é a da célula mais à esquerda no desenho:
   * a de cima nas diagonais principais (que descem) e a de baixo nas
   * secundárias (que sobem). Colunas à esquerda dela estão na repetição.
   */
  function posicoesNoDesenho(posicoes, tipo, ampliada) {
    if (!ampliada) return posicoes;
    const inicial = tipo === "principal" ? posicoes[0][1] : posicoes[posicoes.length - 1][1];
    return posicoes.map(([linha, coluna]) => [linha, coluna < inicial ? coluna + 3 : coluna]);
  }

  // Desenha a matriz em SVG com as linhas das diagonais por cima.
  function desenharDiagrama(dados) {
    const n = dados.ordem;
    const ampliada = dados.passos.metodo === "sarrus";
    const colunas = ampliada ? 5 : 2;
    const maiorTexto = Math.max(...dados.matriz.flat().map((texto) => texto.length));
    const larguraCelula = Math.max(52, maiorTexto * 11 + 24);
    const alturaCelula = 44;
    const margemX = 24;
    const margemY = 12;
    const largura = margemX * 2 + colunas * larguraCelula;
    const altura = margemY * 2 + n * alturaCelula;
    const centroX = (coluna) => margemX + coluna * larguraCelula + larguraCelula / 2;
    const centroY = (linha) => margemY + linha * alturaCelula + alturaCelula / 2;

    const svg = criarSvg("svg", {
      width: largura,
      height: altura,
      viewBox: "0 0 " + largura + " " + altura,
      role: "img",
      "aria-label": ampliada
        ? "Matriz ampliada, com as duas primeiras colunas repetidas, e as seis diagonais da Regra de Sarrus"
        : "Matriz 2 por 2 com a diagonal principal e a diagonal secundária"
    });

    const diagonais = new Map();
    for (const [tipo, lista] of [["principal", dados.passos.principais], ["secundaria", dados.passos.secundarias]]) {
      lista.forEach((diagonal, indice) => {
        const celulas = posicoesNoDesenho(diagonal.posicoes, tipo, ampliada);
        const grupo = criarSvg("g", { class: "diagonal diagonal--" + tipo });
        grupo.dataset.chave = tipo + indice;
        grupo.dataset.celulas = JSON.stringify(celulas);
        celulas.forEach(([linha, coluna]) => {
          grupo.append(criarSvg("rect", {
            x: margemX + coluna * larguraCelula + 4,
            y: margemY + linha * alturaCelula + 4,
            width: larguraCelula - 8,
            height: alturaCelula - 8,
            rx: 8
          }));
        });
        // A linha vai da primeira à última célula, um pouco além delas.
        const [primeira, ultima] = [celulas[0], celulas[celulas.length - 1]];
        const x1 = centroX(primeira[1]), y1 = centroY(primeira[0]);
        const x2 = centroX(ultima[1]), y2 = centroY(ultima[0]);
        const comprimento = Math.hypot(x2 - x1, y2 - y1);
        const sobraX = ((x2 - x1) / comprimento) * 16;
        const sobraY = ((y2 - y1) / comprimento) * 16;
        grupo.append(criarSvg("line", {
          x1: x1 - sobraX, y1: y1 - sobraY, x2: x2 + sobraX, y2: y2 + sobraY
        }));
        svg.append(grupo);
        diagonais.set(tipo + indice, grupo);
      });
    }

    for (let linha = 0; linha < n; linha++) {
      for (let coluna = 0; coluna < colunas; coluna++) {
        const texto = criarSvg("text", {
          x: centroX(coluna),
          y: centroY(linha) + 6,
          "text-anchor": "middle",
          class: coluna >= n ? "repetida" : ""
        });
        texto.textContent = dados.matriz[linha][coluna % n];
        svg.append(texto);
      }
    }

    // Barras da matriz original (as colunas repetidas ficam de fora).
    for (const x of [margemX - 4, margemX + n * larguraCelula + 4]) {
      svg.append(criarSvg("line", { class: "barra", x1: x, y1: margemY, x2: x, y2: altura - margemY }));
    }

    porId("diagrama").replaceChildren(svg);
    return { svg, diagonais };
  }

  function mostrarPassos(dados) {
    const detalhes = dados.passos;
    const sarrus = detalhes.metodo === "sarrus";
    porId("passos-titulo").textContent = sarrus
      ? "Passo a passo · Regra de Sarrus"
      : "Passo a passo · diagonais 2×2";
    porId("passos-dica").textContent = (sarrus
      ? "Repetimos as duas primeiras colunas à direita. "
      : "Produto da diagonal principal menos o produto da diagonal secundária. ")
      + "Passe o mouse ou o foco do teclado em um produto para ver a diagonal na matriz.";

    const { svg, diagonais } = desenharDiagrama(dados);
    const botoes = [];

    function destacar(chave) {
      svg.classList.toggle("com-destaque", chave !== null);
      diagonais.forEach((grupo, nome) => grupo.classList.toggle("ativa", nome === chave));
      botoes.forEach((b) => b.classList.toggle("ativa", b.dataset.chave === chave));
    }

    // Ao tirar o mouse, volta ao produto que está com o foco, se houver.
    function destacarFocado() {
      const focado = botoes.find((b) => b === document.activeElement);
      destacar(focado ? focado.dataset.chave : null);
    }

    const grupos = [
      ["principal", detalhes.principais, "principais", "Diagonal principal",
        sarrus ? "Diagonais principais (+)" : "Diagonal principal (+)", detalhes.soma_principal],
      ["secundaria", detalhes.secundarias, "secundarias", "Diagonal secundária",
        sarrus ? "Diagonais secundárias (−)" : "Diagonal secundária (−)", detalhes.soma_secundaria]
    ];

    grupos.forEach(([tipo, lista, sufixo, nomeFalado, titulo, soma]) => {
      porId("titulo-" + sufixo).textContent = titulo;
      porId("lista-" + sufixo).replaceChildren(...lista.map((diagonal, indice) => {
        const botao = criar("button", "produto");
        botao.type = "button";
        botao.dataset.chave = tipo + indice;
        botao.append(
          criar("span", null, diagonal.fatores.join(" × ")),
          criar("strong", null, "= " + diagonal.produto)
        );
        const elementos = diagonal.posicoes.map(([i, j]) => nomeElemento(i, j)).join(" vezes ");
        botao.setAttribute(
          "aria-label",
          nomeFalado + ": " + elementos + " igual a " + diagonal.produto.replace(/[()]/g, "")
        );
        botao.addEventListener("mouseenter", () => destacar(botao.dataset.chave));
        botao.addEventListener("mouseleave", destacarFocado);
        botao.addEventListener("focus", () => destacar(botao.dataset.chave));
        botao.addEventListener("blur", () => destacar(null));
        botao.addEventListener("click", () => destacar(botao.dataset.chave));
        botoes.push(botao);
        const item = criar("li");
        item.append(botao);
        return item;
      }));
      const paragrafoSoma = porId("soma-" + sufixo);
      paragrafoSoma.hidden = !sarrus;
      paragrafoSoma.textContent = sarrus ? "soma = " + soma : "";
    });

    // No 3×3 as somas já aparecem acima; basta a última linha da conta.
    porId("conta-final").textContent = sarrus
      ? detalhes.texto[detalhes.texto.length - 1]
      : detalhes.texto.join("\n");
    passos.hidden = false;
  }

  // ---------- Exemplos ----------

  function criarEtiqueta(singular) {
    return criar(
      "span",
      "etiqueta " + (singular ? "etiqueta--alerta" : "etiqueta--ok"),
      singular ? "singular" : "não singular"
    );
  }

  function carregarMatriz(valores) {
    aplicarOrdem(valores.length);
    avisoOrdem.hidden = true;
    preencher(valores);
  }

  // Cria os botões dos exemplos e devolve o lugar do det de cada um.
  function desenharExemplos() {
    return EXEMPLOS.map((exemplo) => {
      const n = exemplo.valores.length;
      const botao = criar("button", "cartao-botao");
      botao.type = "button";
      const texto = criar("span", "cartao-texto");
      texto.append(
        criar("strong", null, exemplo.titulo),
        criar("span", null, "ordem " + n + " (" + n + "×" + n + ")"),
        criar("span", null, exemplo.contexto)
      );
      const dados = criar("span", "cartao-dados");
      dados.append(criar("span", "cartao-det", "det = …"));
      botao.append(texto, dados);
      botao.addEventListener("click", () => {
        carregarMatriz(exemplo.valores);
        calcular();
      });
      const item = criar("li");
      item.append(botao);
      porId("lista-exemplos").append(item);
      return dados;
    });
  }

  // Pede ao servidor o det de cada exemplo, um de cada vez.
  async function calcularExemplos(lugares) {
    const resultados = [];
    try {
      for (const [indice, exemplo] of EXEMPLOS.entries()) {
        const dados = await pedirCalculo(exemplo.valores);
        lugares[indice].replaceChildren(
          criar("span", "cartao-det", "det = " + dados.det),
          criarEtiqueta(dados.singular)
        );
        resultados.push(itemDeHistorico(dados, exemplo.valores));
      }
    } catch (erro) {
      mostrarServidorForaDoAr();
      return;
    }
    // Primeira visita: um det = 0 e um det ≠ 0, para comparar.
    if (semearHistorico) {
      semearHistorico = false;
      historico = historico.concat(resultados[3], resultados[2]).slice(0, TAMANHO_HISTORICO);
      salvarHistorico();
      desenharHistorico();
    }
  }

  // ---------- Histórico ----------

  function itemDeHistorico(dados, valores) {
    return { valores, matriz: dados.matriz, det: dados.det, singular: dados.singular };
  }

  // sessionStorage pode estar bloqueado ou cheio; a página segue sem ele.
  function lerHistorico() {
    try {
      const salvo = JSON.parse(sessionStorage.getItem(CHAVE_HISTORICO));
      if (!Array.isArray(salvo)) return null;
      return salvo.filter((item) =>
        item && Array.isArray(item.valores) && Array.isArray(item.matriz)
      );
    } catch (erro) {
      return null;
    }
  }

  function salvarHistorico() {
    try {
      sessionStorage.setItem(CHAVE_HISTORICO, JSON.stringify(historico));
    } catch (erro) {
      // Sem armazenamento, o histórico vale só enquanto a página estiver aberta.
    }
  }

  function adicionarAoHistorico(dados, valores) {
    historico.unshift(itemDeHistorico(dados, valores));
    historico = historico.slice(0, TAMANHO_HISTORICO);
    salvarHistorico();
    desenharHistorico();
  }

  function desenharHistorico() {
    porId("historico-vazio").hidden = historico.length > 0;
    listaHistorico.replaceChildren(...historico.map((registro) => {
      const n = registro.valores.length;
      const botao = criar("button", "cartao-botao");
      botao.type = "button";
      const informacoes = criar("span", "cartao-dados");
      informacoes.append(
        criar("span", "cartao-ordem", "ordem " + n + " (" + n + "×" + n + ")"),
        criar("span", "cartao-det", "det = " + registro.det),
        criarEtiqueta(registro.singular)
      );
      botao.append(criar("span", "barras", alinharMatriz(registro.matriz)), informacoes);
      botao.setAttribute(
        "aria-label",
        "Carregar matriz " + n + " por " + n + ", determinante " + registro.det + ", "
        + (registro.singular ? "singular" : "não singular")
      );
      botao.addEventListener("click", () => {
        carregarMatriz(registro.valores);
        calcular({ guardarNoHistorico: false });
      });
      const item = criar("li");
      item.append(botao);
      return item;
    }));
  }

  // ---------- Eventos ----------

  formulario.addEventListener("submit", (evento) => {
    evento.preventDefault();
    calcular();
  });

  [2, 3].forEach((n) => {
    porId("ordem-" + n).addEventListener("change", () => {
      aplicarOrdem(n);
      campo(0, 0).focus();
    });
  });

  porId("botao-limpar").addEventListener("click", () => {
    campos.forEach((c) => { c.value = ""; });
    avisoOrdem.hidden = true;
    limparErros();
    limparResultado();
    campo(0, 0).focus();
  });

  porId("botao-limpar-historico").addEventListener("click", () => {
    semearHistorico = false;
    historico = [];
    salvarHistorico();
    desenharHistorico();
  });

  document.addEventListener("pointerdown", () => { ponteiroPressionado = true; }, true);
  ["pointerup", "pointercancel"].forEach((tipo) => {
    document.addEventListener(tipo, () => { ponteiroPressionado = false; }, true);
  });

  grade.addEventListener("focusout", (evento) => {
    const c = evento.target;
    if (ponteiroPressionado) {
      // A mensagem de erro empurra os botões para baixo. Esperamos o
      // clique terminar para o botão não "fugir" do mouse.
      document.addEventListener("pointerup", () => setTimeout(() => validarAoSair(c)), { once: true });
    } else {
      validarAoSair(c);
    }
  });

  grade.addEventListener("input", (evento) => {
    if (evento.target.dataset.erro) {
      marcar(evento.target, null);
      desenharErros();
    }
    avisoOrdem.hidden = true;
    conferirDesatualizado();
  });

  // Enter avança (e calcula no último campo); as setas andam na grade.
  grade.addEventListener("keydown", (evento) => {
    if (evento.altKey || evento.ctrlKey || evento.metaKey || evento.shiftKey) return;
    const c = evento.target;
    const linha = Number(c.dataset.linha);
    const coluna = Number(c.dataset.coluna);
    const { selectionStart: inicio, selectionEnd: fim } = c;
    const tamanho = c.value.length;
    const tudoSelecionado = inicio === 0 && fim === tamanho;
    let destino = null;

    if (evento.key === "Enter") {
      evento.preventDefault();
      const visiveis = camposVisiveis();
      const proximo = visiveis[visiveis.indexOf(c) + 1];
      if (proximo) destino = proximo;
      else formulario.requestSubmit();
    } else if (evento.key === "ArrowUp" && linha > 0) {
      destino = campo(linha - 1, coluna);
    } else if (evento.key === "ArrowDown" && linha < ordem - 1) {
      destino = campo(linha + 1, coluna);
    } else if (evento.key === "ArrowLeft" && coluna > 0 && inicio === 0 && (fim === 0 || tudoSelecionado)) {
      destino = campo(linha, coluna - 1);
    } else if (evento.key === "ArrowRight" && coluna < ordem - 1 && fim === tamanho && (inicio === tamanho || tudoSelecionado)) {
      destino = campo(linha, coluna + 1);
    }

    if (destino) {
      evento.preventDefault();
      focarCampo(destino);
    }
  });

  // Passo a passo aberto no computador e recolhido no celular.
  telaLarga.addEventListener("change", () => { passos.open = telaLarga.matches; });

  // ---------- Início ----------
  const salvo = lerHistorico();
  historico = salvo || [];
  semearHistorico = salvo === null;
  passos.open = telaLarga.matches;
  // O navegador pode restaurar a opção marcada ao recarregar a página.
  aplicarOrdem(2);
  desenharHistorico();
  campo(0, 0).focus();
  calcularExemplos(desenharExemplos());
})();
