---
name: Filtro de Promessas
description: Ficha de medição do Combine para avaliar Wide Receivers do NFL Draft, em tema escuro de projeção.
colors:
  t0: "#0b1422"
  t1: "#111d2f"
  t2: "#182841"
  t3: "#22385a"
  t4: "#2f4a72"
  t5: "#3d5d8c"
  linha-controle: "#56749f"
  giz: "#eef2f7"
  giz-2: "#b6c3d4"
  giz-3: "#8b9cb4"
  campo: "#23804b"
  campo-claro: "#5cc488"
  crono: "#ff7a33"
  erro: "#ff5a5f"
  ressalva: "#e0b341"
  serie-1: "#3987e5"
  serie-2: "#d55181"
  serie-3: "#8a9a2e"
  serie-4: "#9085e9"
typography:
  display:
    fontFamily: "Barlow Condensed, Arial Narrow, sans-serif"
    fontSize: "4.5rem"
    fontWeight: 700
    lineHeight: 0.9
  headline:
    fontFamily: "Barlow Condensed, Arial Narrow, sans-serif"
    fontSize: "3rem"
    fontWeight: 700
    lineHeight: 1.05
    letterSpacing: "0.005em"
  headline-sm:
    fontFamily: "Barlow Condensed, Arial Narrow, sans-serif"
    fontSize: "2.25rem"
    fontWeight: 700
    lineHeight: 1.05
  title:
    fontFamily: "Barlow Condensed, Arial Narrow, sans-serif"
    fontSize: "1.5625rem"
    fontWeight: 600
    lineHeight: 1.05
    letterSpacing: "0.02em"
  title-sm:
    fontFamily: "Barlow Condensed, Arial Narrow, sans-serif"
    fontSize: "1.25rem"
    fontWeight: 600
    lineHeight: 1.1
    letterSpacing: "0.02em"
  body:
    fontFamily: "Barlow, Segoe UI, system-ui, sans-serif"
    fontSize: "1rem"
    fontWeight: 400
    lineHeight: 1.5
    fontFeature: "tnum"
  body-sm:
    fontFamily: "Barlow, Segoe UI, system-ui, sans-serif"
    fontSize: "0.9375rem"
    fontWeight: 400
    lineHeight: 1.5
  label:
    fontFamily: "Barlow Condensed, Arial Narrow, sans-serif"
    fontSize: "0.9375rem"
    fontWeight: 600
    lineHeight: 1.2
    letterSpacing: "0.1em"
  control:
    fontFamily: "Barlow Condensed, Arial Narrow, sans-serif"
    fontSize: "1.0625rem"
    fontWeight: 600
    lineHeight: 1
    letterSpacing: "0.06em"
  support:
    fontFamily: "Barlow, Segoe UI, system-ui, sans-serif"
    fontSize: "0.8125rem"
    fontWeight: 400
    lineHeight: 1.5
rounded:
  none: "0px"
spacing:
  e-1: "4px"
  e-2: "8px"
  e-3: "12px"
  e-4: "16px"
  e-5: "24px"
  e-6: "32px"
  e-7: "48px"
components:
  button:
    backgroundColor: "{colors.t0}"
    textColor: "{colors.giz}"
    typography: "{typography.control}"
    rounded: "{rounded.none}"
    padding: "0 16px"
    height: "44px"
  button-hover:
    backgroundColor: "{colors.t2}"
  button-primary:
    backgroundColor: "{colors.campo}"
    textColor: "#ffffff"
    typography: "{typography.control}"
    rounded: "{rounded.none}"
    padding: "0 16px"
    height: "44px"
  button-primary-hover:
    backgroundColor: "#2a915a"
  segment:
    backgroundColor: "{colors.t0}"
    textColor: "{colors.giz-2}"
    typography: "{typography.control}"
    rounded: "{rounded.none}"
    padding: "0 16px"
    height: "44px"
  segment-selected:
    backgroundColor: "{colors.campo}"
    textColor: "#ffffff"
  panel:
    backgroundColor: "{colors.t1}"
    rounded: "{rounded.none}"
    padding: "16px 24px"
  stamp:
    textColor: "{colors.giz-3}"
    typography: "{typography.label}"
    padding: "2px 6px 1px"
  stamp-draft:
    textColor: "{colors.crono}"
  track:
    backgroundColor: "{colors.t1}"
    height: "22px"
  input:
    backgroundColor: "{colors.t0}"
    textColor: "{colors.giz}"
    rounded: "{rounded.none}"
    height: "44px"
---

# Design System: Filtro de Promessas

## Overview

**Creative North Star: "Ficha de medição do Combine"**

Cada Wide Receiver é lido como no dia do teste. O percentil é uma pista cronometrada de 0 a 100, a nota é um numeral de placar e o dado ausente é um campo carimbado no lugar onde o valor estaria. A interface é uma ficha técnica em tema escuro, feita para a sala projetada: contraste alto, texto que não desce de 13px, numerais tabulares em toda parte.

O mundo é construído com uma escala tonal única de marinho e grafite (`t0` a `t5`), que dá todas as superfícies e filetes, e com três cores de papel fixo: verde de campo para estado ativo e seleção, laranja de cronômetro só para "nota acima do Draft" e para a ação sugerida, vermelho só para erro. Barlow Condensed em caixa alta dá voz a títulos, rótulos, controles e numerais; Barlow carrega o texto corrido. Cantos retos, filetes de 1px, uma única elevação (painel sobre fundo).

A densidade é de prancheta de avaliador: listas longas de linhas de 58px, cada uma com posição, foto, identificação, logo, pista e numeral. Nada some: teste não realizado, faixa de incerteza e mediana do grupo continuam visíveis na própria pista.

**Key Characteristics:**
- Escala tonal marinho/grafite como única fonte de superfície e filete.
- Papéis de cor fixos: verde = ativo/seleção, laranja = nota acima do Draft e ação sugerida, vermelho = erro.
- A pista cronometrada (régua 0–100, faixa hachurada, barra a partir do zero, mediana) repetida no ranking, no perfil e no Comparar.
- Carimbos inclinados no lugar do dado ausente ou do destaque.
- Cantos retos em tudo, filetes de 1px, sem sombra de elevação.
- Condensada em caixa alta com tracking para toda voz de interface; numerais tabulares.

## Colors

Uma rampa fria quase preta para estrutura, branco giz para texto e três acentos de papel exclusivo.

### Primary
- **Verde de campo** (`campo`): preenchimento do estado ativo, com texto branco por cima: segmento selecionado do cenário, botão primário, aba selecionada no celular, checkbox, seleção de texto.
- **Verde de campo claro** (`campo-claro`): o mesmo papel quando o verde é traço ou texto sobre o escuro: sublinhado da aba ativa, faixa do slider, anel de foco, nome do cenário no topo, barras das medições do perfil, indicador de carregamento.

### Secondary
- **Laranja de cronômetro** (`crono`): exclusivo da nota acima do Draft (barra e numeral da linha divergente, carimbo NOTA > DRAFT) e do rótulo "Ação sugerida" com seu quadrado de 10px.

### Tertiary
- **Vermelho de erro** (`erro`): borda do aviso de erro e seu fundo a 10%. Nada mais.
- **Âmbar de ressalva** (`ressalva`): fundo do aviso informativo a 8%, com borda âmbar escura (#6b5a24).
- **Séries de jogador** (`serie-1` a `serie-4`: azul, magenta, oliva, violeta): identidade de cada jogador no Comparar (amostra, barra da pista, traços Plotly). A quarta série sempre leva traço tracejado como codificação extra. Validadas para daltonismo sobre `t1`; nenhuma lê como o laranja reservado.

### Neutral
- **Fundo de sala** (`t0`): fundo da página, de botões, segmentos e campos.
- **Painel** (`t1`): cartões, painéis, faixa de cenário, topo, trilho da pista.
- **Painel em destaque** (`t2`): hover de botão, segmento e mini cartão; fundo de tooltip.
- **Filete** (`t3`): toda borda de painel, divisória de linha, trilho e marcas da pista.
- **Eixo** (`t4`): eixos, borda inferior do cabeçalho de tabela, scrollbar.
- **Hachura** (`t5`): hachura da faixa possível na pista; cor de time padrão quando não há time.
- **Contorno de controle** (`linha-controle`): borda de todo controle interativo (botão, segmento, dropdown, campo, estado vazio tracejado), mantém >= 3:1 sobre `t0`/`t1`.
- **Giz** (`giz`): texto principal e a barra da nota.
- **Giz 2** (`giz-2`): texto secundário, lead, navegação inativa.
- **Giz 3** (`giz-3`): texto de apoio, rótulos, régua, mediana, carimbo ausente (>= 4,5:1 sobre `t0` e `t1`).

### Named Rules
**The Papel Fixo Rule.** Cada acento tem um único papel. Verde é estado ativo ou seleção; laranja é nota acima do Draft ou ação sugerida; vermelho é erro. Uma cor nova de destaque não entra: reaproveitar laranja para "importante" ou verde para "positivo" quebra a leitura da ficha inteira.

**The Rampa Única Rule.** Superfície e filete saem só de `t0`–`t5` (mais `linha-controle` para controles). Nada de cinza solto nem de transparência branca como superfície; as únicas camadas translúcidas aceitas são os estados de hover/realce internos do Dash e o realce `.melhor` de tabela.

**The Dois Lugares Rule.** Os tokens existem em `app/assets/estilo.css` e em `app/tema.py` (Plotly não lê CSS). Mudou um valor, muda nos dois, com o mesmo nome.

## Typography

**Display Font:** Barlow Condensed (com Arial Narrow), pesos 500/600/700, auto-hospedada em `app/assets/fonts`
**Body Font:** Barlow (com Segoe UI, system-ui), pesos 400/500/600, auto-hospedada

**Character:** A condensada em caixa alta com tracking é a voz do placar e da prancheta: títulos, rótulos, abas, botões e todo numeral. A Barlow regular é a voz da explicação, com os mesmos esqueletos, então as duas soam como uma família só. Numerais tabulares no corpo inteiro (`font-variant-numeric: tabular-nums`).

### Hierarchy
- **Display** (700, 4.5rem, 0.9): o numeral da nota no cartão de medição do perfil. Só ali.
- **Headline** (700, 3rem, 1.05, caixa alta): título de página e nome do jogador no perfil; cai para 2.25rem abaixo de 900px.
- **Title** (600, 1.5625rem, caixa alta, 0.02em): seções (h3) e o título do estado vazio. Numerais de posição no ranking usam este tamanho a 700 em `giz-3`.
- **Title pequeno** (600, 1.25rem, caixa alta): h4, títulos de gráfico, nomes nas linhas do ranking.
- **Body** (400, 1rem, 1.5): texto corrido; lead em `giz-2` com até 68ch, metodologia até 80ch. A ação sugerida sobe para 1.25rem (painel) ou 1.5625rem (faixa no perfil, até 60ch).
- **Label** (600, 0.9375rem, 0.1em, caixa alta, `giz-3`): rótulos de controle e de bloco de leitura, cabeçalhos de tabela (0.08em).
- **Controle** (600, 1.0625–1.125rem, 0.05–0.06em, caixa alta): botões, segmentos, abas, navegação, dropdown.
- **Apoio** (400, 0.8125rem): rodapé, notas, legenda, régua. Piso de tamanho: nada abaixo de 13px exceto o carimbo dentro da linha do ranking (12px, condensada 700).

### Named Rules
**The Voz Condensada Rule.** Tudo que é interface (título, rótulo, aba, botão, numeral) é Barlow Condensed em caixa alta com tracking; tudo que é frase é Barlow em caixa normal. Frase longa nunca vai em caixa alta.

**The Treze Pixels Rule.** A escala foi feita para leitura projetada: 13px é o mínimo para texto de apoio.

## Layout

Contêiner de até 1440px centralizado, com gutters de 32px (16px abaixo de 900px). Espaçamento em passos de 4 (`e-1` a `e-7`). Topo fixo de 64px em `t1` com marca, navegação em abas e o cenário atual à direita; abaixo, a faixa de cenário, que gruda sob o topo em telas acima de 900px.

O ranking é uma grade de três zonas: filtros em coluna de 220px à esquerda, lista central fluida, leitura de 340px à direita, ambas as laterais fixas ao rolar (top 152px). Em 1240px a leitura sobe para cima da lista; em 900px tudo vira uma coluna, os filtros viram um `details` recolhível e a ação sugerida aparece logo abaixo do título. O perfil usa duas colunas (0.9fr/1.1fr) que viram uma em 900px.

As linhas de pista compartilham uma grade fixa (`--col`: posição, foto 44px, identificação, logo 28px, pista, numeral) para que todas as réguas se alinhem verticalmente; abaixo de 600px a pista desce para uma segunda linha em largura total e o logo some. Alvos de toque mínimos de 44px em controles.

**The Régua Alinhada Rule.** Toda pista de uma lista usa a mesma coluna; a régua 0–100 fica acima e alinhada a ela. Uma pista fora da grade compartilhada deixa de ser comparável.

## Elevation & Depth

Sistema plano com uma única elevação: painel (`t1` com filete `t3` de 1px) sobre fundo (`t0`). Profundidade vem do passo tonal, nunca de sombra. Hover sobe um passo na rampa (`t0`→`t2` em controles, transparente→`t1` nas linhas).

### Shadow Vocabulary
- **Separação de rolagem** (`box-shadow: 0 8px 16px -12px rgba(0, 0, 0, 0.8)`): só na faixa de cenário quando ela gruda sob o topo, para separá-la do conteúdo que passa por baixo.

### Named Rules
**The Uma Elevação Rule.** Painel sobre fundo é o único nível. Nenhum cartão flutua; a única sombra existe para uma faixa fixa sobre conteúdo em rolagem.

## Shapes

Cantos retos em tudo (`rounded.none`), inclusive dropdowns e campos do Dash, forçados a 0. Filetes de 1px em `t3` separam painéis e linhas; controles usam 1px em `linha-controle`. Segmentos e abas no celular se encostam com margem de -1px, formando uma régua contínua de células. Três acentos de forma: a borda superior de 4px na cor do time no cartão de medição; o carimbo com borda de 1.5px em `currentColor` girado -2deg (tracejado quando é dado ausente); a hachura diagonal de 135deg que significa sempre "faixa possível". Ícones são de traço único (2px, ponta quadrada, junção em quina), pintados por máscara CSS com a cor do texto.

## Components

### Buttons
Sóbrios e retangulares, com voz de placar.
- **Shape:** cantos retos (0px), altura mínima de 44px, padding horizontal de 16px.
- **Padrão:** fundo `t0`, borda de 1px em `linha-controle`, texto `giz` em condensada 600, caixa alta, 0.06em; ícone opcional à esquerda ou direita com 8px de gap.
- **Primary:** fundo e borda `campo`, texto branco. Hover em #2a915a.
- **Hover / Focus:** padrão sobe para `t2` e a borda clareia para `giz-2`; a seta à direita anda 3px. Foco: contorno de 2px em `campo-claro`, offset 2px. Transição de 200ms `cubic-bezier(0.16, 1, 0.3, 1)`.
- **Voltar:** link sem caixa em condensada caixa alta `giz-2` com seta à esquerda.

### Faixa de cenário (controle segmentado)
O controle que move a página inteira.
- **Estilo:** painel `t1` com rótulo em condensada caixa alta; segmentos de 44px em `t0` com borda `linha-controle`, encostados.
- **Estado:** selecionado em `campo` sólido com texto branco; hover em `t2`. Foco visível no segmento via contorno `campo-claro`. Abaixo de 600px os segmentos viram grade de 3 colunas e o rótulo some.

### Cards / Containers
- **Corner Style:** reto (0px).
- **Background:** `t1`; mini cartões clicáveis em `t0` que sobem para `t2` com borda `linha-controle` no hover.
- **Shadow Strategy:** nenhuma (ver Elevation & Depth).
- **Border:** 1px `t3`.
- **Internal Padding:** 16px 24px em painéis; 24px na leitura.

### Inputs / Fields
- **Style:** dropdown e campo numérico em `t0`, borda 1px `linha-controle`, cantos retos, 44px, valor em condensada 600.
- **Focus:** contorno global de 2px `campo-claro`; hover da borda em `giz-2`.
- **Slider:** trilho de 4px em `t3`, faixa em `campo-claro`, polegar `giz` com borda `campo`. Checkbox com `accent-color` `campo`, 18px.

### Navigation
- **Topo:** abas em condensada 600, 1.125rem, caixa alta, `giz-2`; hover em `giz`; ativa em `giz` com sublinhado de 3px em `campo-claro` encostado no filete do topo; recebe `aria-current="page"`.
- **Subabas:** mesmo tratamento sobre filete `t3`; abaixo de 600px viram grade de células com borda `linha-controle` e a selecionada em `campo` sólido. Ganham papel de tab e navegação por setas via `acessibilidade.js`.

### A pista cronometrada (assinatura)
Régua 0–100 em trilho `t1` de 22px com borda `t3` e marcas verticais em `t3` a cada 10%. A faixa possível é uma hachura de 135deg em `t5`; a mediana do grupo é um traço de 2px em `giz-3` que ultrapassa o trilho em 4px; a barra da nota é `giz` (8px) partindo do zero. Na linha divergente, barra e numeral ficam `crono`. No perfil e no Comparar a pista encolhe para 18px com barra de 6px em `campo-claro` (perfil) ou na cor da série (Comparar). Sem valor, a pista fica vazia com um carimbo centralizado. Cada pista tem `role="img"` e `aria-label` com o percentil e a faixa. Movimento: a barra cresce do zero em 260ms `cubic-bezier(0.16, 1, 0.3, 1)` e a faixa surge em 260ms; nada disso roda com `prefers-reduced-motion`.

### Carimbo
Estado carimbado no lugar do dado. Condensada 700, 0.8125rem, caixa alta, 0.1em, borda de 1.5px na cor do texto, rotação de -2deg. Variantes: padrão em `giz-3`; NOTA > DRAFT em `crono`; ausente em `giz-3` tracejado.

### Linha do ranking
Link de linha inteira com 58px de altura mínima, filete superior `t3`, hover em `t1` e nome sublinhado em `campo-claro`. Posição em condensada 700 `giz-3`, foto 44px quadrada, nome em condensada caixa alta, pick e escola em `giz-3`, numeral em condensada 700 de 2rem à direita.

### Cartão de medição
Cabeçalho do perfil: foto de 184px sobre campo na cor do time (22% sobre `t1`), borda superior de 4px na cor do time, nome em headline, linhas de identificação com logos de 30px e, à direita, a nota em display com a pista e a faixa possível logo abaixo. A cor do time é só campo e filete; texto fica sempre nas cores do sistema.

### Leitura
Os três blocos de texto dinâmico na ordem Ação sugerida (maior, rótulo `crono` com quadrado de 10px), O que se destaca (itens separados por filete `t3`), O recorte (menor, `giz-3`). Empilhados no painel lateral; deitados em faixa no perfil e no Comparar.

### Avisos e estado vazio
Aviso: borda #6b5a24 e fundo âmbar a 8%, texto `giz` em 0.9375rem; variante de erro com borda `erro`. Estado vazio: borda tracejada `linha-controle` sobre `t1`, título em condensada 700 caixa alta, sugestão em `giz-2`.

## Do's and Don'ts

### Do:
- **Do** tirar toda superfície e filete da rampa `t0`–`t5`, com controles contornados em `linha-controle`.
- **Do** representar qualquer percentil como pista: régua 0–100, barra a partir do zero, mediana e faixa hachurada quando houver incerteza.
- **Do** carimbar o dado ausente no lugar do valor (carimbo tracejado em `giz-3`), nunca escondê-lo.
- **Do** reservar `crono` para nota acima do Draft e ação sugerida, e `campo`/`campo-claro` para estado ativo e seleção.
- **Do** manter cantos retos (0px), filetes de 1px e alvos de 44px.
- **Do** espelhar todo token novo em `app/tema.py` com o mesmo nome.
- **Do** codificar a quarta série do Comparar também por traço tracejado.

### Don't:
- **Don't** usar cartões arredondados com faixa lateral colorida nem painel claro; o mundo é a ficha escura de cantos retos.
- **Don't** usar a paleta padrão de gráfico do Plotly; figuras usam `tema.py`.
- **Don't** usar laranja para "importante", verde para "bom" ou vermelho fora de erro.
- **Don't** adicionar sombra de elevação a cartões ou painéis.
- **Don't** colocar texto abaixo de 13px nem frase longa em caixa alta.
- **Don't** pintar texto com a cor do time; ela fica em campo e filete.
- **Don't** usar marca da NFL como identidade visual; logos de times e escolas aparecem só como informação junto ao jogador.
