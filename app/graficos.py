"""Fábricas de figuras Plotly. Recebem dados prontos e devolvem figuras; não consultam o banco.

Paleta herdada da Etapa II: azul = nota, laranja = destaque, cinza = não testou. Os 4 primeiros tons da
série categórica servem à comparação de até 4 jogadores.
"""

import plotly.graph_objects as go

from pipeline.indicadores import INDICADORES

from .textos import ausentes

AZUL, LARANJA, BANDA, CINZA = "#2a78d6", "#eb6834", "#b7d3f6", "#a3a29c"
GRADE, EIXO, TEXTO, TEXTO_2 = "#e3e2de", "#c9c8c3", "#0b0b0b", "#52514e"
SERIES = [AZUL, LARANJA, "#1d9a6c", "#8b5cf6"]
CURTO = {"altura": "Altura", "vertical": "Vertical", "speed_score": "Speed Score",
         "fatia_jardas": "Fatia das jardas", "breakout_idade": "Breakout", "idade_draft": "Idade no Draft"}
FONTE = "system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif"


def _base(fig: go.Figure, altura: int) -> go.Figure:
    fig.update_layout(
        height=altura, margin=dict(l=8, r=16, t=8, b=8), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FONTE, size=13, color=TEXTO_2), showlegend=False,
        hoverlabel=dict(bgcolor="white", font=dict(family=FONTE, color=TEXTO)),
    )
    return fig


def barras_ranking(lista: list[dict]) -> go.Figure:
    """Nota (barra azul) sobre a faixa possível por teste ausente (banda clara), com a mediana do grupo em 50."""
    rotulos = [f"{i + 1}. {j['nome']} · pick {j['pick']}" for i, j in enumerate(lista)]
    hover = [
        f"<b>{j['nome']}</b><br>Pick {j['pick']} · {j['universidade']}<br>Percentil composto: {round(j['nota'])}"
        + (f"<br>Faixa possível: {round(j['faixa_min'])} a {round(j['faixa_max'])}"
           if j["faixa_max"] - j["faixa_min"] >= 1 else "")
        + (f"<br>Sem dado: {len(ausentes(j))} indicador(es)" if ausentes(j) else "")
        + "<br><i>clique para abrir o perfil</i>"
        for j in lista
    ]
    ids = [j["id"] for j in lista]
    fig = go.Figure([
        go.Bar(y=rotulos, x=[j["faixa_max"] - j["faixa_min"] for j in lista], base=[j["faixa_min"] for j in lista],
               orientation="h", marker_color=BANDA, width=0.8, hoverinfo="skip", customdata=ids),
        go.Bar(y=rotulos, x=[j["nota"] for j in lista], orientation="h", marker_color=AZUL, width=0.45,
               text=[round(j["nota"]) for j in lista], textposition="outside", cliponaxis=False,
               hovertext=hover, hoverinfo="text", customdata=ids),
    ])
    fig.add_vline(x=50, line=dict(color=TEXTO_2, width=1, dash="dot"))
    fig.update_layout(barmode="overlay", bargap=0.15)
    fig.update_xaxes(range=[0, 104], gridcolor=GRADE, zeroline=False, side="top", tickvals=[0, 25, 50, 75, 100],
                     fixedrange=True)
    fig.update_yaxes(autorange="reversed", fixedrange=True, ticks="", ticklabelstandoff=6)
    return _base(fig, 60 + 30 * len(lista))


def radar(js: list[dict]) -> go.Figure:
    """Percentis nos 6 eixos (para fora = melhor). Eixo sem dado quebra a linha em vez de cair no centro:
    o vazio não pode parecer valor baixo. Com 1 jogador, o eixo sem dado ganha o rótulo "sem dado"."""
    so_um = len(js) == 1
    eixos = [CURTO[i["id"]] + (" (sem dado)" if so_um and i["id"] in ausentes(js[0]) else "") for i in INDICADORES]
    fechado = eixos + eixos[:1]
    fig = go.Figure(go.Scatterpolar(r=[50] * len(fechado), theta=fechado, mode="lines", hoverinfo="skip",
                                    line=dict(color=TEXTO_2, dash="dot", width=1)))
    for k, j in enumerate(js):
        r = [j[f"p_{i['id']}"] for i in INDICADORES]
        completo = all(v is not None for v in r)
        cor = SERIES[k % len(SERIES)]
        fig.add_trace(go.Scatterpolar(
            r=r + r[:1], theta=fechado, mode="lines+markers", connectgaps=False, name=j["nome"],
            line=dict(color=cor, width=2.5), marker=dict(size=8, color=cor),
            fill="toself" if completo and so_um else None, fillcolor="rgba(42,120,214,0.15)",
            hovertemplate=f"<b>{j['nome']}</b><br>%{{theta}}: percentil %{{r:.0f}}<extra></extra>"))
    fig.update_layout(polar=dict(
        bgcolor="rgba(0,0,0,0)",
        radialaxis=dict(range=[0, 100], tickvals=[25, 50, 75, 100], gridcolor=GRADE, linecolor=EIXO,
                        tickfont=dict(size=10), angle=90, tickangle=90),
        angularaxis=dict(gridcolor=GRADE, linecolor=EIXO, rotation=90, direction="clockwise")),
        showlegend=not so_um, legend=dict(orientation="h", y=-0.12))
    fig = _base(fig, 400)
    fig.update_layout(margin=dict(l=70, r=70, t=30, b=30 if so_um else 60), showlegend=not so_um)
    return fig


def sensibilidade_validacao(pesos: list[int], valores: list[float], ic_min: list[float], ic_max: list[float],
                            atual: int) -> go.Figure:
    """Spearman parcial (nota × produção, descontado o pick) para cada peso atlético, com IC de 95%."""
    fig = go.Figure([
        go.Scatter(x=pesos + pesos[::-1], y=ic_max + ic_min[::-1], mode="lines", fill="toself",
                   fillcolor="rgba(42,120,214,0.15)", line=dict(width=0), hoverinfo="skip"),
        go.Scatter(x=pesos, y=valores, mode="lines+markers", line=dict(color=AZUL, width=2.5),
                   marker=dict(size=[13 if p == atual else 7 for p in pesos],
                               color=[LARANJA if p == atual else AZUL for p in pesos]),
                   customdata=list(zip(ic_min, ic_max)),
                   hovertemplate="Peso atlético %{x}%<br>Spearman parcial %{y:+.2f}"
                                 "<br>IC 95%: %{customdata[0]:+.2f} a %{customdata[1]:+.2f}<extra></extra>"),
    ])
    fig.add_hline(y=0, line=dict(color=TEXTO_2, width=1))
    fig.update_xaxes(title="peso do perfil atlético na nota (%)", tickvals=pesos, gridcolor=GRADE, fixedrange=True)
    fig.update_yaxes(title="nota × produção, descontado o pick", gridcolor=GRADE, zeroline=False, fixedrange=True)
    fig = _base(fig, 300)
    fig.update_layout(margin=dict(l=8, r=16, t=8, b=8))
    return fig
