# Plano — Interface web para a Calculadora de Determinante

> Documento de execução. Leia inteiro antes de começar e execute as fases **na ordem**.
> Cada fase termina com critérios de aceite e um comando de verificação; só avance quando todos passarem.

---

## 1. Diagnóstico do programa atual

`determinante.py` é um programa de terminal, didático, em Python 3 só com a biblioteca padrão.

| Parte | Função(ões) | Natureza | Reaproveitável na web? |
|---|---|---|---|
| Cálculo | `determinante_2x2`, `determinante_3x3_sarrus` | pura | **Sim, direto** |
| Classificação | `classificar_determinante` (tolerância `1e-9`) | pura | **Sim, direto** |
| Formatação | `formatar_numero`, `formatar_fator` | pura | **Sim, direto** |
| Validação de entrada | `ler_elemento` (vírgula→ponto, rejeita `nan`/`inf`, limite `1e100`) | mistura validação + `input()` | Precisa extrair a parte pura |
| Cálculo detalhado | `exibir_calculo_2x2`, `exibir_calculo_3x3` | mistura cálculo dos passos + `print()` | Precisa extrair a parte pura |
| Exibição / menu | `exibir_matriz`, `exibir_menu`, `ler_opcao_menu`, `perguntar_outra`, `main` | só terminal | Não — a web substitui |

Restrições herdadas dos prompts do projeto (devem continuar valendo):

- Python 3 **só com biblioteca padrão**, sem classes, sem recursos avançados.
- Textos e comentários em **português do Brasil**, estilo didático e comentado.
- Os **24 testes atuais** de `test_determinante.py` continuam passando, e a saída do terminal não muda.
- Não fazer commit.

### Pontos de UX do terminal que a web deve resolver

1. **Entrada linear e cega**: o usuário digita `a11`, `a12`... sem ver a forma da matriz enquanto digita.
2. **Erro tardio**: um valor inválido só é apontado depois do Enter, e não dá para voltar e corrigir um elemento anterior.
3. **Cálculo de Sarrus difícil de seguir**: a linha `3*4*5 + 1*1*1 + 2*2*2 = ...` não mostra *quais* posições formam cada diagonal, e esse é o ponto didático principal.
4. **Fluxo rígido**: para mudar um único número é preciso refazer a matriz inteira (menu → 9 elementos).
5. **Sem histórico**: o resultado anterior some quando começa um novo cálculo.

### 1.1 Requisitos das "Instruções do Prof." que a interface precisa cobrir

| Requisito (seção do PDF) | Como a interface atende |
|---|---|
| Receber os elementos (5) | Grade de campos com validação |
| Montar e **exibir a matriz** (5) | Grade preenchida + bloco **"Matriz informada · ordem N (N×N)"** no resultado |
| Calcular e informar o determinante (5) | `det(A)` em destaque + conta completa |
| Indicar se é igual ou diferente de zero (5) | Selo "Igual a zero" / "Diferente de zero" |
| Menu "Escolha a ordem da matriz: 1 – Matriz 2 × 2 / 2 – Matriz 3 × 3" (6) | Seletor com **exatamente esse texto** |
| Pelo menos 3 matrizes relacionadas ao problema (3.1) | Painel **"Exemplos da situação-problema"** com 4 matrizes (seção 3.5) |
| Identificar a ordem de cada matriz (3.2) | "ordem N (N×N)" no resultado, nos exemplos e no histórico |
| Demonstrar cálculo de ordem 2 e 3; Regra de Sarrus (3.4–3.6) | Passo a passo com destaque das diagonais |
| Comparar det = 0 e det ≠ 0 (3.7) | 2 exemplos singulares + 2 não singulares; selo "singular"/"não singular" nos exemplos e no histórico |
| Significado de det = 0, det ≠ 0 e relação com a inversa (3.8–3.10) | Texto de explicação abaixo do selo |
| Resolver à mão e mostrar que o programa dá o mesmo resultado (8) | Passo a passo no mesmo formato da conta manual + "Saída equivalente no terminal" (roteiro na seção 7) |

Investigação (seção 4) e Relatório (seção 7 do PDF) são entregas escritas, fora do escopo desta interface.

---

## 2. Decisões de arquitetura

### 2.1 Servidor em Python (WSGI, biblioteca padrão) + página estática

```
navegador (HTML + CSS + JS puro)
        │  POST /api/determinante  (JSON)
        ▼
servidor_web.py  ── wsgiref.simple_server (stdlib)
        │  importa
        ▼
determinante.py  ── funções puras (as mesmas que os testes cobrem)
```

- **Por que servidor e não só JavaScript?** O cálculo, a validação e a formatação ficam em **um único lugar**, já testado (`determinante.py`). Reescrever em JS duplicaria a lógica e as regras (tolerância, limite `1e100`, notação científica, parênteses em negativos) e elas poderiam divergir.
- **Por que `wsgiref` e não `http.server`?** `http.server` exige criar uma subclasse de `BaseHTTPRequestHandler`; o projeto proíbe classes. Em WSGI a aplicação é **uma função** `aplicacao(environ, start_response)`, e o servidor de desenvolvimento `wsgiref.simple_server` vem na biblioteca padrão.
- **Front-end sem framework**: HTML, CSS e JavaScript puros, sem build, sem CDN (funciona offline).
- O servidor devolve os números **já formatados** (strings), então a web mostra exatamente o que o terminal mostraria.

### 2.2 Estrutura de arquivos ao final

```
FRANCISCO/
├── determinante.py          (alterado: extrai funções puras; saída do terminal igual)
├── servidor_web.py          (novo: aplicação WSGI + rotas)
├── web/
│   ├── index.html           (novo)
│   ├── estilo.css           (novo)
│   └── app.js               (novo)
├── test_determinante.py     (inalterado — 24 testes)
├── test_servidor_web.py     (novo: testes das funções extraídas e da API)
├── LEIAME.md                (atualizado: seção "Interface web")
└── resultado_testes.txt     (regerado)
```

---

## 3. Proposta de UX

### 3.1 Princípios

1. **A matriz é a interface.** Os campos ficam dispostos como a própria matriz, entre barras verticais — o usuário vê o que está montando.
2. **Uma tela só.** Sem páginas, sem menu: escolher a ordem, preencher, ver o resultado e o passo a passo no mesmo lugar.
3. **Erro no lugar e na hora.** Cada campo valida ao sair dele, com a mesma mensagem do terminal, e o botão Calcular aponta o primeiro campo inválido.
4. **Ensinar, não só responder.** O passo a passo destaca, na matriz, as posições que formam cada produto.
5. **Teclado primeiro.** Dá para fazer tudo sem mouse.

### 3.2 Mapeamento terminal → web

| Terminal | Web |
|---|---|
| Menu `1 - 2x2 / 2 - 3x3` | Seletor de duas opções no topo, com o texto do enunciado: **Escolha a ordem da matriz** · "1 – Matriz 2 × 2" · "2 – Matriz 3 × 3" |
| `0 - Sair` | Não existe (fechar a aba). O servidor para com Ctrl+C |
| `Opção inválida` | Impossível por construção (só duas opções clicáveis) |
| `Elemento a11:` ... um por vez | Grade de campos; rótulo `a11` como texto de apoio no campo |
| `Valor inválido...` e repete | Borda de erro + mensagem sob o campo; foco volta para ele |
| `Matriz informada` | A grade preenchida e, no resultado, o bloco **"Matriz informada · ordem N (N×N)"** com a matriz alinhada entre barras |
| `Cálculo: ...` / `Regra de Sarrus` | Painel "Passo a passo" com destaque das diagonais |
| `Resultado: IGUAL/DIFERENTE de zero` | Valor de `det(A)` em destaque + selo "Singular" / "Não singular" com a explicação |
| `Deseja calcular outra matriz? (s/n)` | Basta editar e calcular de novo; botão **Limpar**; resultado anterior vai para o **Histórico** |

### 3.3 Fluxo principal

```
Abrir página (2×2 selecionado, foco em a11)
   → digitar valores (Tab/Enter avança; setas navegam na grade)
   → Calcular (botão ou Enter no último campo)
        ├─ algum campo inválido → marca os campos, foca o primeiro, nada é enviado
        └─ tudo válido → POST /api/determinante
              ├─ erro do servidor por campo → mesma marcação acima
              └─ sucesso → mostra det(A), selo, passo a passo; adiciona ao histórico
   → editar qualquer campo → resultado fica "desatualizado" (esmaecido) até recalcular
```

### 3.4 Comportamentos detalhados

**Escolha da ordem**
- Trocar 2×2 → 3×3 **preserva** os valores de `a11..a22` e adiciona campos vazios; 3×3 → 2×2 descarta a 3ª linha/coluna. Se havia valores que serão descartados, mostrar aviso discreto: "Linha e coluna 3 removidas." (sem diálogo de confirmação — o histórico permite recuperar).
- Ao trocar, o resultado atual é limpo.

**Campos**
- `inputmode="decimal"` (teclado numérico no celular), `type="text"` (para aceitar vírgula).
- Aceita ponto ou vírgula; valida ao sair do campo (`blur`) e ao calcular — não a cada tecla (não brigar com quem ainda está digitando "-" ou "1,").
- Mensagens idênticas ao terminal:
  - "Valor inválido. Digite um número (use ponto ou vírgula para decimais)."
  - "Valor inválido. O número é grande demais."
- Campo vazio ao calcular: "Preencha este elemento."
- Navegação: `Tab`/`Shift+Tab` na ordem a11→a12→…; `Enter` avança e, no último campo, calcula; setas ↑↓←→ movem na grade quando o cursor está no início/fim do texto.

**Ações**
- **Calcular** (primário).
- **Limpar** (secundário): esvazia os campos, limpa o resultado, foca `a11`.
- **Exemplos da situação-problema** (painel próprio, abaixo da entrada): as 4 matrizes da seção 3.5. Clicar troca a ordem se preciso, preenche os campos e calcula. Cada item mostra título, ordem, uma frase de contexto, `det` e o selo "singular"/"não singular".

**Resultado**
- Bloco **"Matriz informada · ordem N (N×N)"** com a matriz alinhada entre barras (atende "exibir a matriz" e "identificar a ordem").
- `det(A) = 45` em tamanho grande, fonte monoespaçada.
- Selo:
  - `≠ 0` → **"Não singular — possui inversa"**
  - `= 0` → **"Singular — não possui inversa"**
  - Texto explícito sempre presente (não depender só da cor).
- Região com `aria-live="polite"` para leitor de tela anunciar o resultado.

**Passo a passo**
- 2×2: mini-matriz com a diagonal principal (a11, a22) e a secundária (a12, a21) marcadas, e a conta `4*5 - 2*3 = 20 - 6`, `det(A) = 14`.
- 3×3 (Sarrus):
  - Matriz ampliada com as **duas primeiras colunas repetidas** à direita (colunas repetidas em tom mais claro), exatamente como o comentário de `determinante_3x3_sarrus`.
  - Lista de 6 produtos: 3 em "Diagonais principais (+)" e 3 em "Diagonais secundárias (−)".
  - **Passar o mouse ou focar** um produto destaca na matriz ampliada as 3 células daquela diagonal e desenha a linha da diagonal.
  - Linhas finais: soma principal, soma secundária, `det(A) = 69 - 24 = 45`.
- Painel aberto por padrão no desktop, recolhível (`<details>`) no celular.

**Histórico**
- Até 10 cálculos da sessão (memória do navegador, `sessionStorage`), mais recente no topo: miniatura da matriz, ordem, `det` e selo "singular"/"não singular" (permite comparar det = 0 e det ≠ 0 lado a lado).
- Na primeira visita, começa com um exemplo de det = 0 e um de det ≠ 0.
- Clicar num item recarrega a matriz nos campos e o resultado.
- Botão "Limpar histórico".

**Estados da tela**
| Estado | O que aparece |
|---|---|
| Inicial | Campos vazios, painel de resultado com texto de apoio "Preencha a matriz e clique em Calcular." |
| Com erro | Campos com erro marcados; resumo acima do botão: "2 elementos precisam de correção." |
| Calculando | Botão desabilitado com "Calculando…" (só aparece se passar de ~150 ms) |
| Resultado | det, selo, passo a passo |
| Desatualizado | Resultado esmaecido + aviso "A matriz mudou — calcule de novo." |
| Servidor fora do ar | Faixa de erro: "Não foi possível falar com o servidor. Ele está rodando (`py servidor_web.py`)?" |

### 3.5 Matrizes da situação-problema

Contexto do PDF: distribuição de recursos computacionais entre setores. Em todas, **linha = setor** e **coluna = recurso** (núcleos de CPU, GB de memória, TB de disco).

| Título | Ordem | Matriz | det | Frase de contexto |
|---|---|---|---|---|
| Setores A e B · CPU e memória | 2×2 | `4 2 / 3 5` | 14 | Cada setor usa uma combinação diferente dos dois recursos. |
| Setores A e B · configuração redundante | 2×2 | `4 6 / 2 3` | 0 | O setor A usa exatamente o dobro do setor B: as linhas são proporcionais. |
| Três setores · CPU, memória e disco | 3×3 | `3 1 2 / 2 4 1 / 1 2 5` | 45 | Três setores com necessidades independentes entre si. |
| Três setores · um setor dependente | 3×3 | `2 1 3 / 1 4 2 / 3 5 5` | 0 | O setor C usa a soma dos recursos de A e B: linha 3 = linha 1 + linha 2. |

Os quatro determinantes já são cobertos pelos testes atuais. Ficam como constante em `web/app.js` (os valores, não os resultados: o `det` exibido no painel vem da API, ao carregar a página, ou é calculado no clique).

---

## 4. Proposta de UI

### 4.1 Layout

**Desktop (≥ 900 px) — duas colunas**

```
┌──────────────────────────────────────────────────────────────────────┐
│  Calculadora de Determinante                                         │
│  Matrizes 2×2 e 3×3 · Regra de Sarrus                                │
├───────────────────────────────┬──────────────────────────────────────┤
│  ESCOLHA A ORDEM DA MATRIZ    │  RESULTADO                           │
│  [1 – Matriz 2×2|▣2 – Matriz 3×3]  | 3 1 2 |  Matriz informada ·     │
│                               │   | 2 4 1 |  ordem 3 (3×3)           │
│   ┃ [ 3 ]  [ 1 ]  [ 2 ] ┃     │   | 1 2 5 |                          │
│   ┃ [ 2 ]  [ 4 ]  [ 1 ] ┃     │   det(A) = 45                        │
│   ┃ [ 1 ]  [ 2 ]  [ 5 ] ┃     │   ● Diferente de zero · com inversa  │
│                               │                                      │
│  [ Calcular ]  [ Limpar ]     │  PASSO A PASSO (Regra de Sarrus)     │
│                               │   3  1  2 │ 3  1                     │
│  EXEMPLOS DA SITUAÇÃO-PROBLEMA│   2  4  1 │ 2  4                     │
│  ▸ Setores A e B (2×2)  14  ✓ │   1  2  5 │ 1  2                     │
│  ▸ A e B redundante (2×2) 0 ! │   Principais (+)                     │
│  ▸ Três setores (3×3)   45  ✓ │    3·4·5 = 60   1·1·1 = 1   2·2·2 = 8│
│  ▸ Setor dependente (3×3) 0 ! │    soma = 69                         │
│                               │   Secundárias (−)                    │
│  HISTÓRICO                    │    2·4·1 = 8    3·1·2 = 6   1·2·5 =10│
│  ▸ 3×3  det = 0   singular    │    soma = 24                         │
│  ▸ 3×3  det = 45  não singular│   det(A) = 69 − 24 = 45              │
└───────────────────────────────┴──────────────────────────────────────┘
```

**Celular (< 900 px) — coluna única**: cabeçalho → ordem → matriz → botões → exemplos → histórico → resultado → passo a passo (**recolhido por padrão**; aberto por padrão só a partir de 900 px).

### 4.2 Tokens visuais (CSS custom properties em `:root`)

| Token | Claro | Escuro | Uso |
|---|---|---|---|
| `--cor-fundo` | `#f7f7f5` | `#16171a` | fundo da página |
| `--cor-superficie` | `#ffffff` | `#1f2126` | cartões |
| `--cor-texto` | `#1c1d21` | `#e8e8ea` | texto principal |
| `--cor-texto-suave` | `#5c5f66` | `#a0a3ab` | rótulos, apoio |
| `--cor-borda` | `#d9dadd` | `#33363d` | campos, divisórias |
| `--cor-primaria` | `#2f5bd3` | `#7a9cff` | botão, foco, diagonais principais |
| `--cor-secundaria` | `#c2570c` | `#ffa45c` | diagonais secundárias |
| `--cor-erro` | `#b42318` | `#ff8a80` | campo inválido |
| `--cor-ok` | `#1f7a4d` | `#5fd39b` | selo "não singular" |
| `--cor-alerta` | `#8a5a00` | `#ffcc66` | selo "singular" |

- Tema escuro por `@media (prefers-color-scheme: dark)`.
- Contraste mínimo WCAG AA (4,5:1 para texto). Validar cada par texto/fundo na Fase 6.
- Diagonais principais e secundárias também se diferenciam por **sinal (+/−) e estilo da linha** (contínua × tracejada), não só por cor.

**Tipografia**
- Texto: `system-ui, -apple-system, "Segoe UI", Roboto, sans-serif`.
- Números (campos, contas, det): `ui-monospace, "Cascadia Mono", Consolas, monospace` com `font-variant-numeric: tabular-nums`.
- Escala: 14 (apoio) / 16 (corpo) / 20 (títulos de seção) / 28 (título) / 40 (valor do det).

**Espaçamento e forma**
- Base 4 px (4, 8, 12, 16, 24, 32, 48).
- Raio: 8 px em campos e botões, 12 px em cartões.
- Campos da matriz: 72×48 px no desktop, 64×44 px no celular (alvo de toque ≥ 44 px); texto centralizado.
- Barras da matriz: `border-left`/`border-right` de 3 px na cor do texto, altura total da grade.

### 4.3 Componentes

| Componente | Elemento HTML | Notas |
|---|---|---|
| Seletor de ordem | `<fieldset>` com `<legend>Escolha a ordem da matriz</legend>` + 2 `<input type="radio">` estilizados ("1 – Matriz 2 × 2", "2 – Matriz 3 × 3") | acessível por setas, nativo; texto igual ao do enunciado |
| Matriz informada | `<span>` monoespaçado com barras laterais + rótulo "ordem N (N×N)" | no topo do resultado |
| Exemplos | `<ul>` de `<button>` (título, contexto, det, selo) | dados da seção 3.5 |
| Grade da matriz | `<div role="group" aria-label="Matriz 3 por 3">` com `<input>` | `aria-label="Elemento a11"`, `aria-invalid`, `aria-describedby` → mensagem |
| Mensagem de erro | `<p class="erro" id="erro-a11">` | aparece sob a grade, ligada ao campo |
| Botões | `<button type="submit">` dentro de `<form>` | Enter envia naturalmente |
| Resultado | `<section aria-live="polite">` | |
| Selo | `<span class="selo selo--ok">` | ícone ● + texto |
| Passo a passo | `<details open>` + tabela/grade + SVG para as linhas das diagonais | |
| Histórico | `<ol>` de `<button>` | |

### 4.4 Microinterações

- Foco visível: `outline: 3px solid var(--cor-primaria); outline-offset: 2px`.
- Resultado novo: transição de opacidade 150 ms. Respeitar `prefers-reduced-motion` (sem animação).
- Destaque de diagonal: células ganham fundo com 15 % da cor da diagonal; transição 120 ms.

---

## 5. Contrato da API

### `GET /` → `web/index.html`
### `GET /estilo.css`, `GET /app.js` → arquivos de `web/` (só esses; qualquer outro caminho → 404, sem servir arquivos arbitrários do disco)

### `POST /api/determinante`

Requisição:
```json
{ "ordem": 3, "elementos": [["3","1","2"],["2","4","1"],["1","2","5"]] }
```
Os elementos vão **como texto**, exatamente como digitados, para o servidor aplicar a mesma validação do terminal (vírgula, `nan`, `inf`, limite).

Resposta 200 (sucesso):
```json
{
  "ok": true,
  "ordem": 3,
  "matriz": [["3","1","2"],["2","4","1"],["1","2","5"]],
  "det": "45",
  "classificacao": "diferente de zero",
  "singular": false,
  "passos": {
    "metodo": "sarrus",
    "principais": [
      {"posicoes": [[0,0],[1,1],[2,2]], "fatores": ["3","4","5"], "produto": "60"},
      {"posicoes": [[0,1],[1,2],[2,0]], "fatores": ["1","1","1"], "produto": "1"},
      {"posicoes": [[0,2],[1,0],[2,1]], "fatores": ["2","2","2"], "produto": "8"}
    ],
    "secundarias": [
      {"posicoes": [[0,2],[1,1],[2,0]], "fatores": ["2","4","1"], "produto": "8"},
      {"posicoes": [[0,0],[1,2],[2,1]], "fatores": ["3","1","2"], "produto": "6"},
      {"posicoes": [[0,1],[1,0],[2,2]], "fatores": ["1","2","5"], "produto": "10"}
    ],
    "soma_principal": "69",
    "soma_secundaria": "24",
    "texto": [
      "Diagonais principais:  3*4*5 + 1*1*1 + 2*2*2 = 60 + 1 + 8 = 69",
      "Diagonais secundárias: 2*4*1 + 3*1*2 + 1*2*5 = 8 + 6 + 10 = 24",
      "det(A) = 69 - 24 = 45"
    ]
  }
}
```
- `fatores` e `produto` usam `formatar_fator` (negativos entre parênteses); `det` e as somas usam `formatar_numero` — igual ao terminal.
- `posicoes` usa índices a partir de 0 (linha, coluna) na matriz **original**; o front-end mapeia para a matriz ampliada.
- Para 2×2: `"metodo": "2x2"`, `principais` e `secundarias` com 1 item cada, sem as somas; `texto` com as duas linhas do terminal.

Resposta 400 (erro de validação):
```json
{ "ok": false, "erros": { "a12": "Valor inválido. O número é grande demais." } }
```
Resposta 400 (requisição malformada: JSON inválido, `ordem` ≠ 2/3, formato da matriz errado):
```json
{ "ok": false, "mensagem": "Requisição inválida." }
```
Limite do corpo da requisição: 10 KB (rejeitar acima disso com 413).

---

## 6. Fases de execução

> Comando de testes no Windows deste projeto: `py -B -m unittest -v` (o `python` não está no PATH).

### Fase 1 — Extrair funções puras de `determinante.py`

**Objetivo:** permitir que a web use validação e passo a passo sem `input()`/`print()`, **sem mudar a saída do terminal**.

Tarefas:
1. Criar `validar_elemento(texto)`:
   - Recebe: string digitada. Devolve: tupla `(valor, None)` se válido ou `(None, mensagem)` se inválido.
   - Mesma lógica atual: `strip`, vírgula→ponto, `float`, `math.isfinite`, `LIMITE_ELEMENTO`. Mesmas mensagens.
   - Reescrever `ler_elemento` para usar `validar_elemento` em laço (imprime a mensagem e pede de novo).
2. Criar `passos_2x2(matriz)` e `passos_3x3(matriz)`:
   - Devolvem o dicionário `passos` da seção 5 (com `texto` = linhas que o terminal imprime, sem o título "Cálculo pela Regra de Sarrus:").
   - Reescrever `exibir_calculo_2x2` / `exibir_calculo_3x3` para imprimir a partir de `passos_*`, mantendo exatamente os mesmos `print` (incluindo `\n`, título e recuo de 2 espaços nas linhas de diagonais do 3x3).
3. Docstrings no padrão do arquivo ("Recebe: ... Devolve: ...") e comentário explicando por que a separação existe (reuso pela interface web).

Critérios de aceite:
- `py -B -m unittest -v` → os **24 testes existentes passam** sem alterar `test_determinante.py`.
- Sessão de exemplo do LEIAME reproduz a mesma saída, caractere por caractere (conferir manualmente com `py determinante.py`).

### Fase 2 — Servidor WSGI e API (`servidor_web.py`)

Tarefas:
1. Função `aplicacao(environ, start_response)` que roteia por `PATH_INFO` e `REQUEST_METHOD`:
   - `GET /`, `/estilo.css`, `/app.js` → lê de `web/` (caminho montado a partir de um dicionário fixo de rotas, nunca do texto da URL). `Content-Type` correto e `charset=utf-8`.
   - `POST /api/determinante` → função `calcular_requisicao(dados)` (pura, recebe o dicionário e devolve `(status, resposta)`), que valida formato, chama `validar_elemento` em cada célula (coletando **todos** os erros, nome `aIJ`), calcula com `determinante_2x2`/`determinante_3x3_sarrus`, classifica com `classificar_determinante` e monta a resposta com `passos_*`.
   - Outros → 404 JSON `{ "ok": false, "mensagem": "Não encontrado." }`; método errado → 405.
2. `main()`: `wsgiref.simple_server.make_server("127.0.0.1", 8000, aplicacao)`; imprimir `Servidor em http://127.0.0.1:8000 — pressione Ctrl+C para encerrar.`; tratar `KeyboardInterrupt` com `Servidor encerrado.`; abrir o navegador com `webbrowser.open` (opção `--sem-navegador` via `sys.argv` para não abrir).
3. Escutar só em `127.0.0.1` (não expor na rede). Comentar o motivo.
4. Criar `test_servidor_web.py` (unittest, sem rede — chamar `aplicacao` direto com `environ` montado e `wsgi.input = io.BytesIO(...)`):
   - `validar_elemento`: `"4"`, `"1,5"`, `" -2 "`, `"abc"`, `"nan"`, `"inf"`, `"1e101"`, `"1e100"`, `""`.
   - `passos_3x3` do exemplo → `texto` igual às linhas do LEIAME; posições das 6 diagonais corretas.
   - `passos_2x2` com negativos → fatores entre parênteses.
   - API: 2x2 `4 2 3 5` → `det "14"`, `singular false`; 2x2 `4 6 2 3` → `det "0"`, `singular true`; 3x3 exemplo → `det "45"`; 3x3 `[[2,1,3],[1,4,2],[3,5,5]]` → `det "0"`.
   - API: dois campos inválidos → 400 com os dois nomes em `erros`.
   - API: JSON malformado, `ordem: 4`, matriz 2x3 → 400 `Requisição inválida.`
   - Rotas: `GET /` → 200 HTML; `GET /../determinante.py` → 404; `GET /api/determinante` → 405.

Critérios de aceite:
- Todos os testes (antigos + novos) passam.
- `py servidor_web.py` sobe e `GET /` responde (pode ser com `web/index.html` provisório).

### Fase 3 — Estrutura HTML e CSS (sem JS)

Tarefas:
1. `web/index.html` (`lang="pt-BR"`, `<meta charset="utf-8">`, viewport): cabeçalho, `<form>` com seletor "Escolha a ordem da matriz" (texto da seção 4.3), grade 3×3 (linha/coluna 3 ocultáveis por classe), botões Calcular e Limpar, painel "Exemplos da situação-problema", histórico, seção de resultado, `<details>` passo a passo.
2. `web/estilo.css`: tokens da seção 4.2, tema escuro, grid de duas colunas ≥ 900 px, barras da matriz, estados (`.campo--erro`, `.resultado--desatualizado`, `.selo--ok`, `.selo--alerta`), foco visível, `prefers-reduced-motion`.
3. Sem dependências externas (nem fontes web).

Critérios de aceite:
- Página abre pelo servidor e o layout bate com o esboço da seção 4.1 em 1280 px e 375 px de largura.

### Fase 4 — Interação (`web/app.js`)

Tarefas (JS puro, comentários em pt-BR, sem bibliotecas):
1. Troca de ordem preservando valores (regra da seção 3.4) e foco em `a11`.
2. Validação no `blur` e no envio, espelhando `validar_elemento` **só para feedback rápido** (vazio, não numérico, `nan`/`inf`, > 1e100); a decisão final é do servidor.
3. Navegação por teclado (Enter, setas), Enter no último campo calcula.
4. `fetch("/api/determinante")`, tratamento de 400 (`erros` por campo), erro de rede (faixa de servidor fora do ar).
5. Renderização do resultado: bloco "Matriz informada · ordem N (N×N)", `det`, selo e explicação; estado "desatualizado" ao editar após calcular.
6. Botão Limpar e painel de exemplos com as 4 matrizes da seção 3.5 (clicar troca a ordem, preenche e calcula).
7. Histórico em `sessionStorage` (máx. 10) com selo singular/não singular; clicar recarrega. Na primeira visita, semear com um exemplo de det = 0 e um de det ≠ 0. Ler e gravar sempre dentro de `try/catch`.
8. `<details>` do passo a passo: `open` só quando `matchMedia("(min-width: 900px)")` for verdadeiro.

Critérios de aceite (testar manualmente no navegador):
- O seletor mostra exatamente "Escolha a ordem da matriz", "1 – Matriz 2 × 2" e "2 – Matriz 3 × 3".
- Os 4 exemplos da seção 3.5 dão 14, 0, 45 e 0, com os selos corretos (dois singulares e dois não singulares).
- O resultado sempre mostra a matriz informada e a ordem.
- Em 375 px o passo a passo abre recolhido; em 1280 px abre aberto.
- `abc` em `a12` e `1e101` em `a21` → os dois marcados, foco vai para `a12`, nada é enviado.
- `1,5` é aceito.
- Fluxo completo só com teclado.

### Fase 5 — Visualização do passo a passo

Tarefas:
1. 2×2: mini-matriz com diagonal principal (contínua, `--cor-primaria`) e secundária (tracejada, `--cor-secundaria`) e as linhas de `passos.texto`.
2. 3×3: matriz ampliada (5 colunas, colunas 4–5 com opacidade reduzida), lista dos 6 produtos agrupados em (+) e (−), somas e linha final.
3. Hover/foco em um produto → destaca as 3 células (`posicoes` mapeadas para a matriz ampliada: para diagonais principais, coluna = `j` ou `j+3` conforme a diagonal "desce" para a direita; para secundárias, a linha "sobe") e desenha a linha em SVG sobreposto.
4. Cada produto é focável (`tabindex="0"` ou `<button>`) com `aria-label` descritivo, ex.: "Diagonal principal: a11 vezes a22 vezes a33 igual a 60".

Critérios de aceite:
- No exemplo do LEIAME, cada um dos 6 produtos destaca as células certas (conferir com o comentário em `determinante_3x3_sarrus`).
- Números negativos aparecem entre parênteses nos fatores.

### Fase 6 — Acessibilidade e responsividade

Checklist:
- [ ] Todos os campos com `aria-label`, `aria-invalid` e `aria-describedby` corretos.
- [ ] Resultado anunciado por leitor de tela (`aria-live`).
- [ ] Contraste AA conferido para todos os pares de cor, nos dois temas.
- [ ] Nada depende só de cor (sinal +/−, linha contínua/tracejada, texto no selo).
- [ ] Alvos de toque ≥ 44 px; teclado numérico no celular (`inputmode="decimal"`).
- [ ] Zoom de 200 % sem quebrar o layout.
- [ ] `prefers-reduced-motion` respeitado.
- [ ] Testar em 375 px, 768 px e 1280 px de largura.

### Fase 7 — Documentação e verificação final

Tarefas:
1. `LEIAME.md`: nova seção "Interface web" — como iniciar (`py servidor_web.py`), endereço, como encerrar, e uma linha sobre o que a tela oferece. Manter as seções atuais.
2. Rodar tudo e salvar o relatório: `py -B -m unittest -v *> resultado_testes.txt` (PowerShell).
3. Conferir que `py determinante.py` continua funcionando como antes (terminal e web convivem).
4. Não fazer commit.

Entrega: informar em poucas linhas o que mudou em `determinante.py`, os arquivos novos, e quantos testes passaram. Se algum teste falhar, mostrar o caso e o valor obtido em vez de ajustar o teste.

---

## 7. Roteiro da apresentação (seção 8 das Instruções)

O professor pede para resolver um determinante à mão e depois mostrar que o programa chega ao mesmo resultado.

1. Antes: no computador da apresentação, rodar `py servidor_web.py` e conferir que a página abre. Deixar o terminal aberto.
2. No quadro: resolver à mão "Três setores · CPU, memória e disco" (`3 1 2 / 2 4 1 / 1 2 5`) pela Regra de Sarrus → det = 45.
3. Na página: clicar no exemplo, mostrar a matriz informada e passar o mouse nos 6 produtos, conferindo cada um com a conta do quadro.
4. Comparar com "Três setores · um setor dependente" (det = 0): explicar que a linha 3 é a soma das linhas 1 e 2, por isso a matriz não tem inversa e o sistema não tem solução única.
5. Abrir "Saída equivalente no terminal" (ou rodar `py determinante.py`) para mostrar que a interface usa o mesmo programa testado.

---

## 8. Fora do escopo (possíveis evoluções)

- Matrizes de ordem maior (Laplace/escalonamento).
- Calcular a inversa quando `det ≠ 0`.
- Exportar o passo a passo (imprimir/PDF via `@media print`).
- Publicar o servidor na rede (exigiria servidor de produção e revisão de segurança).
