"""Tokens do sistema visual "ficha de medição do Combine", lado Python.

O CSS (app/assets/estilo.css) declara os mesmos valores como custom properties em :root; as figuras Plotly não
leem CSS, então os gráficos importam daqui. Mudou um valor, mude nos dois lugares (os nomes são os mesmos).

Papéis fixos da cor (não reutilizar para outra coisa):
- escala marinho/grafite (T0..T5): superfícies e filetes, nada de cinza solto;
- GIZ: texto e a barra da nota;
- CAMPO (verde): estado ativo e seleção (cenário, filtros, aba);
- CRONO (laranja): exclusivo de "nota acima do Draft" e da ação sugerida;
- SERIES: identidade de jogador na comparação (validada para daltonismo no fundo escuro, ver graficos.py).
"""

# escala tonal (do fundo para os filetes)
T0 = "#0b1422"   # fundo da página
T1 = "#111d2f"   # painel
T2 = "#182841"   # painel em destaque / hover
T3 = "#22385a"   # filete forte, trilho da pista
T4 = "#2f4a72"   # eixo, marcas da régua
T5 = "#3d5d8c"   # hachura da faixa

GIZ = "#eef2f7"        # texto principal
GIZ_2 = "#b6c3d4"      # texto secundário
GIZ_3 = "#8b9cb4"      # texto de apoio (>= 4,5:1 sobre T0 e T1)

CAMPO = "#23804b"      # preenchimento de estado ativo (texto branco por cima)
CAMPO_CLARO = "#5cc488"  # verde como traço ou texto sobre o escuro
CRONO = "#ff7a33"      # nota acima do Draft / ação sugerida
ERRO = "#ff5a5f"

# identidade de jogador (Comparar): azul, magenta e oliva passam no validador de daltonismo em todos os pares
# sobre T1; nenhuma lê como o laranja reservado. A 4ª (violeta) entra com traço tracejado como codificação extra.
SERIES = ["#3987e5", "#d55181", "#8a9a2e", "#9085e9"]
TRACOS = ["solid", "solid", "solid", "dash"]

FONTE = "Barlow, 'Segoe UI', system-ui, sans-serif"
FONTE_COND = "'Barlow Condensed', 'Arial Narrow', sans-serif"
