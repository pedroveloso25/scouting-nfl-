---
version: 1
slug: "app-assets-estilo-css"
primary_target: "app/assets/estilo.css"
related_targets: ["app/servidor.py","app/pages"]
---

# Superfície: aplicação Dash inteira (Ranking, Perfil, Comparar, Validação, Metodologia)

Modo: Operate. Público: Diretor de College Scouting (persona) e banca em demo projetada. Tarefa: achar quem estudar primeiro e por quê, trocar o cenário ao vivo, abrir o perfil, comparar, copiar o link. Restrições: rotas, parâmetros de URL, regras de texto e dados intocados; pt-BR; sem marca da NFL como identidade. Escolha: direção sorteada "Ficha de medição do Combine", esboço `.impeccable/mocks/decision/assigned.html`. Build code-led.

## Direction contract

THESIS: Cada WR lido como no dia do teste: o percentil é uma pista cronometrada de 0 a 100 com marcas a cada 10, a nota é um numeral de placar de tempo e o dado ausente é um campo carimbado. Recusa o painel claro com cartões arredondados de faixa lateral e a paleta padrão de gráfico.

OWN-WORLD: Escala tonal fixa de marinho e grafite (fundo quase preto azulado, painéis um passo acima, filetes dois passos acima), branco giz para texto, verde de campo para estado ativo e seleção (cenário, filtros), laranja de cronômetro reservado exclusivamente a "nota acima do Draft" e à ação sugerida, vermelho só para erro. Barlow Condensed em caixa alta com tracking para rótulos, títulos e numerais tabulares; Barlow para texto. Cantos retos, filetes de 1px, uma única elevação (painel sobre fundo). Raises: nada some, tudo carimba (ticket wallet); uma rampa tonal única como token de superfície (zone sheets); toda barra parte do zero sobre escala visível (labanotação).

STORY: Abre já no dado: a banca vê a classe, os líderes em pistas e a ação sugerida em segundos. Troca o cenário na faixa do topo e vê o texto e as pistas mudarem; clica num nome, abre o perfil com o cartão de medição; compara dois e copia o link.

FIRST VIEWPORT: Barra superior marinho (marca, navegação com aba ativa sublinhada em verde, cenário como faixa segmentada sempre visível). Abaixo, três zonas: filtros numa coluna estreita à esquerda; no centro, título da classe em display condensada grande e o ranking em pistas 0–100 (nome, pick e escola à esquerda, faixa hachurada, barra, numeral grande à direita, carimbo NOTA > DRAFT); à direita, a leitura com a Ação sugerida em destaque. Ação primária: a faixa de cenário e o clique no nome. No celular, filtros recolhidos acima, pistas em largura total, leitura abaixo do título.

FORM: Ficha de medição do Combine, posição 4 da minha lista ordenada de 7; seed:150585e21a8c888a. Assinatura: a pista cronometrada (régua 0–100 com marcas a cada 10, faixa hachurada, barra a partir do zero, numeral tabular), repetida no ranking, no perfil (cada indicador vira uma pista com valor bruto e carimbo NÃO TESTOU) e no Comparar. Movimento: barras crescem do zero em 180 ms ease-out ao trocar o cenário; nada mais anima; prefers-reduced-motion sem animação.

FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance
