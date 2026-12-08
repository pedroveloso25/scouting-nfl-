"""Fábricas de figuras Plotly. Recebem dados prontos e devolvem figuras; não consultam o banco.

Cada figura responde a uma pergunta do Diretor de Scouting (anotada no docstring). Paleta herdada da Etapa
II: azul = nota, laranja = destaque/jogador em foco, cinza = grupo de comparação ou "não testou". A ordem
categórica de 4 cores da comparação foi validada para daltonismo com o validador da skill de dataviz
(todos os pares, ΔE ≥ 9 sob deuteranopia; nenhum par abaixo de 15 em visão normal).
"""

import math

import plotly.graph_objects as go
from plotly.subplots import make_subplots

from pipeline.indicadores import INDICADORES

from .textos import NOTA_ALTA, RODADA_TARDIA, ausentes, divergentes

AZUL, LARANJA, BANDA, CINZA, CINZA_CLARO = "#2a78d6", "#eb6834", "#b7d3f6", "#a3a29c", "#d6d5d0"
GRADE, EIXO, TEXTO, TEXTO_2, TEXTO_3 = "#e3e2de", "#c9c8c3", "#0b0b0b", "#52514e", "#6f6e69"
SERIES = [AZUL, LARANJA, "#1baf7a", "#4a3aa7"]  # ordem fixa: a cor segue a posição na seleção
CURTO = {"altura": "Altura", "vertical": "Vertical", "speed_score": "Speed Score",
         "fatia_jardas": "Fatia das jardas", "breakout_idade": "Breakout", "idade_draft": "Idade no Draft"}
FONTE = "system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif"
CONFIG = {"displayModeBar": False}


def _base(fig: go.Figure, altura: int, margem: dict | None = None) -> go.Figure:
    fig.update_layout(
        height=altura, margin=margem or dict(l=8, r=16, t=8, b=8), paper_bgcolor="rgba(0,0,0,0)",
        separators=",.",  # padrão brasileiro: vírgula decimal, ponto de milhar
        plot_bgcolor="rgba(0,0,0,0)", font=dict(family=FONTE, size=13, color=TEXTO_2), showlegend=False,
        hoverlabel=dict(bgcolor="white", bordercolor=EIXO, font=dict(family=FONTE, color=TEXTO)),
    )
    fig.update_xaxes(gridcolor=GRADE, zeroline=False, linecolor=EIXO)
    fig.update_yaxes(gridcolor=GRADE, zeroline=False, linecolor=EIXO)
    return fig


def _fmt(x: float, casas: int = 0) -> str:
    return f"{x:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


# ---------- Ranking ----------
def barras_ranking(lista: list[dict], fotos: list[str], logos: list[str | None]) -> go.Figure:
    """Quem tem o melhor perfil na classe, e o quanto essa ordem depende dos testes não realizados?
    Nota (barra azul) sobre a faixa possível (banda clara); foto, nome e logo do time à esquerda.
    Barra laranja = nota alta e Draft tardio, a mesma regra da "Ação sugerida": no teste de aceitação, 2 de 3
    participantes não justificaram a escolha pela diferença entre nota e Draft, que só aparecia no texto."""
    n = len(lista)
    tardios = {j["id"] for j in divergentes(lista)[0]}
    ys = list(range(n))
    ids = [j["id"] for j in lista]
    hover = [
        f"<b>{j['nome']}</b><br>Pick {j['pick']} · {j['universidade']}<br>Percentil composto: {round(j['nota'])}"
        + (f"<br>Faixa possível: {round(j['faixa_min'])} a {round(j['faixa_max'])}"
           if j["faixa_max"] - j["faixa_min"] >= 1 else "")
        + (f"<br>Sem dado: {len(ausentes(j))} indicador(es)" if ausentes(j) else "")
        + "<br><i>clique para abrir o perfil</i>"
        for j in lista
    ]
    fig = go.Figure([
        go.Bar(y=ys, x=[j["faixa_max"] - j["faixa_min"] for j in lista], base=[j["faixa_min"] for j in lista],
               orientation="h", marker=dict(color=BANDA, cornerradius=4), width=0.62, hoverinfo="skip",
               customdata=ids),
        go.Bar(y=ys, x=[j["nota"] for j in lista], orientation="h",
               marker=dict(color=[LARANJA if j["id"] in tardios else AZUL for j in lista], cornerradius=4),
               width=0.34, text=[round(j["nota"]) for j in lista], textposition="outside", cliponaxis=False,
               textfont=dict(color=TEXTO, size=12), hovertext=hover, hoverinfo="text", customdata=ids),
    ])
    # Imagens e rótulos entram numa única atribuição: add_layout_image/add_annotation em laço revalidam a figura
    # inteira a cada item (custo quadrático) e, com 36 linhas, levavam ~2 s de CPU, o que travava o plano grátis.
    imagens, rotulos = [], []
    for i, j in enumerate(lista):
        imagens.append(dict(source=fotos[i], xref="paper", yref="y", x=0, y=i, sizex=0.06, sizey=0.86,
                            xanchor="left", yanchor="middle", sizing="contain", layer="above"))
        if logos[i]:
            imagens.append(dict(source=logos[i], xref="paper", yref="y", x=0.305, y=i, sizex=0.05, sizey=0.6,
                                xanchor="right", yanchor="middle", sizing="contain", layer="above"))
        rotulos.append(dict(xref="paper", yref="y", x=0.065, y=i, xanchor="left", align="left", showarrow=False,
                            text=f"<b>{i + 1}. {j['nome']}</b><br><span style='font-size:11px;color:{TEXTO_3}'>"
                                 f"pick {j['pick']} · {j['universidade']}"
                                 + (" · <b>nota acima do Draft</b>" if j["id"] in tardios else "") + "</span>",
                            font=dict(size=12.5, color=TEXTO)))
    fig.update_layout(barmode="overlay", bargap=0.15, images=imagens, annotations=rotulos,
                      shapes=[dict(type="line", xref="x", yref="paper", x0=50, x1=50, y0=0, y1=1,
                                   line=dict(color=TEXTO_3, width=1, dash="dot"))])
    fig.update_xaxes(domain=[0.32, 1], range=[0, 104], side="top", tickvals=[0, 25, 50, 75, 100], fixedrange=True)
    fig.update_yaxes(autorange="reversed", fixedrange=True, showticklabels=False, showgrid=False,
                     range=[n - 0.5, -0.5])
    return _base(fig, 50 + 40 * n)


def bump_cenarios(linhas: list[dict], pesos: list[int], peso_atual: int, top: int = 15) -> go.Figure:
    """Quem entra e quem sai do topo quando o peso do Combine muda? Posição no recorte em cada cenário.
    Azul = jogador que está no top 10 em algum cenário e fora dele em outro (a mesma regra do texto dinâmico);
    cinza = dentro ou fora do top 10 em todos. Mudar de posição sem cruzar o corte não muda a lista a estudar."""
    por_id: dict[str, dict] = {}
    for r in linhas:
        por_id.setdefault(r["id"], {"nome": r["nome"], "pos": {}})["pos"][r["peso"]] = r["posicao"]
    visiveis = {i: v for i, v in por_id.items() if min(v["pos"].values()) <= top}
    tracos, rotulos = [], []
    for destaque in (False, True):
        for v in visiveis.values():
            pos = [v["pos"].get(p) for p in pesos]
            validas = [p for p in pos if p is not None]
            muda = min(validas) <= 10 < max(validas)
            if muda != destaque:
                continue
            cor = AZUL if muda else CINZA_CLARO
            tracos.append(go.Scatter(
                x=pesos, y=pos, mode="lines+markers", line=dict(color=cor, width=2.5 if muda else 1.5),
                marker=dict(size=8 if muda else 6, color=cor, line=dict(color="white", width=1.5)),
                hovertemplate=f"<b>{v['nome']}</b><br>Peso atlético %{{x}}%: %{{y}}º no recorte<extra></extra>"))
            for x, anc in ((pesos[0], "right"), (pesos[-1], "left")):
                p = v["pos"].get(x)
                if p is not None and p <= top:
                    rotulos.append(dict(x=x, y=p, text=v["nome"], showarrow=False, xanchor=anc,
                                        xshift=-8 if anc == "right" else 8,
                                        font=dict(size=11, color=TEXTO if muda else TEXTO_3)))
    fig = go.Figure(tracos)
    fig.update_layout(annotations=rotulos)
    fig.add_vrect(x0=peso_atual - 3, x1=peso_atual + 3, fillcolor=GRADE, opacity=0.6, line_width=0, layer="below")
    fig.update_xaxes(tickvals=pesos, ticktext=[f"{p}%" for p in pesos], title="peso do perfil atlético na nota",
                     range=[pesos[0] - 1, pesos[-1] + 1], fixedrange=True, showgrid=False)
    if top > 10:
        fig.add_hline(y=10.5, line=dict(color=TEXTO_3, dash="dash", width=1), annotation_text="corte do top 10",
                      annotation_position="bottom left", annotation_font=dict(size=10, color=TEXTO_3))
    fig.update_yaxes(autorange=False, range=[top + 0.5, 0.5], showticklabels=False, fixedrange=True)
    return _base(fig, 120 + 30 * top, dict(l=150, r=150, t=8, b=8))


def slope_nota_pick(lista: list[dict]) -> go.Figure:
    """A nota concorda com o Draft? Ordem no Draft (esquerda) × ordem pela nota (direita) no mesmo recorte.
    Laranja: a nota põe o jogador bem acima de onde o Draft pôs; azul: bem abaixo; cinza: perto."""
    n = len(lista)
    por_pick = sorted(lista, key=lambda j: j["pick"])
    pos_pick = {j["id"]: i + 1 for i, j in enumerate(por_pick)}
    pos_nota = {j["id"]: i + 1 for i, j in enumerate(lista)}  # lista já vem ordenada pela nota
    limiar = max(3, round(n / 5))
    tracos, rotulos = [], []
    grupos = {"cinza": [], "acima": [], "abaixo": []}
    for j in lista:
        dif = pos_pick[j["id"]] - pos_nota[j["id"]]
        grupos["acima" if dif >= limiar else "abaixo" if dif <= -limiar else "cinza"].append((j, dif))
    for grupo, cor, larg in (("cinza", CINZA_CLARO, 1.2), ("abaixo", AZUL, 2.2), ("acima", LARANJA, 2.2)):
        for j, dif in grupos[grupo]:
            tracos.append(go.Scatter(
                x=[0, 1], y=[pos_pick[j["id"]], pos_nota[j["id"]]], mode="lines+markers",
                line=dict(color=cor, width=larg), marker=dict(size=7, color=cor),
                hovertemplate=f"<b>{j['nome']}</b><br>{pos_pick[j['id']]}º no Draft do recorte (pick {j['pick']})"
                              f"<br>{pos_nota[j['id']]}º pela nota (percentil {round(j['nota'])})<extra></extra>"))
            cor_txt = TEXTO if grupo != "cinza" else TEXTO_3
            rotulos.append(dict(x=0, y=pos_pick[j["id"]], text=f"{j['nome']} ({j['pick']})", xanchor="right",
                                xshift=-8, showarrow=False, font=dict(size=11, color=cor_txt)))
            rotulos.append(dict(x=1, y=pos_nota[j["id"]], text=f"{j['nome']} ({round(j['nota'])})", xanchor="left",
                                xshift=8, showarrow=False, font=dict(size=11, color=cor_txt)))
    fig = go.Figure(tracos)
    fig.update_layout(annotations=rotulos)
    fig.update_xaxes(range=[-0.02, 1.02], tickvals=[0, 1], ticktext=["Ordem no Draft (pick)", "Ordem pela nota"],
                     side="top", fixedrange=True, showgrid=False)
    fig.update_yaxes(range=[n + 0.6, 0.4], showticklabels=False, showgrid=False, fixedrange=True)
    return _base(fig, 60 + 22 * n, dict(l=170, r=170, t=30, b=8))


# ---------- Perfil ----------
def radar(js: list[dict]) -> go.Figure:
    """Onde o jogador está, eixo a eixo, no grupo de comparação? Eixo sem dado interrompe a linha em vez de
    cair no centro: o vazio não pode parecer valor baixo."""
    so_um = len(js) == 1
    eixos = [CURTO[i["id"]] + (" (sem dado)" if so_um and i["id"] in ausentes(js[0]) else "") for i in INDICADORES]
    fechado = eixos + eixos[:1]
    fig = go.Figure(go.Scatterpolar(r=[50] * len(fechado), theta=fechado, mode="lines", hoverinfo="skip",
                                    line=dict(color=TEXTO_3, dash="dot", width=1), name="mediana do grupo"))
    for k, j in enumerate(js):
        r = [j[f"p_{i['id']}"] for i in INDICADORES]
        cor = SERIES[k % len(SERIES)]
        fig.add_trace(go.Scatterpolar(
            r=r + r[:1], theta=fechado, mode="lines+markers", connectgaps=False, name=j["nome"],
            line=dict(color=cor, width=2.5), marker=dict(size=8, color=cor, line=dict(color="white", width=1.5)),
            fill="toself" if so_um and all(v is not None for v in r) else None, fillcolor="rgba(42,120,214,0.15)",
            hovertemplate=f"<b>{j['nome']}</b><br>%{{theta}}: percentil %{{r:.0f}}<extra></extra>"))
    fig.update_layout(polar=dict(
        bgcolor="rgba(0,0,0,0)",
        radialaxis=dict(range=[0, 100], tickvals=[25, 50, 75, 100], gridcolor=GRADE, linecolor=EIXO,
                        tickfont=dict(size=10), angle=90, tickangle=90),
        angularaxis=dict(gridcolor=GRADE, linecolor=EIXO, rotation=90, direction="clockwise")))
    fig = _base(fig, 400 if so_um else 440, dict(l=70, r=70, t=30, b=30 if so_um else 70))
    fig.update_layout(showlegend=not so_um, legend=dict(orientation="h", y=-0.12, x=0.5, xanchor="center"))
    return fig


def _enxame(xs: list[float], diametro: float) -> list[float]:
    """Deslocamento vertical de cada ponto num beeswarm: em ordem de x, cada ponto ocupa a menor altura livre.
    Unidades: as mesmas de x (já normalizadas para a largura do painel)."""
    ordem = sorted(range(len(xs)), key=lambda i: xs[i])
    colocados: list[tuple[float, float]] = []
    ys = [0.0] * len(xs)
    for i in ordem:
        x = xs[i]
        vizinhos = [(px, py) for px, py in colocados if abs(px - x) < diametro]
        k = 0
        while True:
            y = (k + 1) // 2 * diametro * (1 if k % 2 else -1)
            if all((px - x) ** 2 + (py - y) ** 2 >= diametro ** 2 for px, py in vizinhos):
                break
            k += 1
        ys[i] = y
        colocados.append((x, y))
        colocados = [(px, py) for px, py in colocados if px > x - diametro]
    return ys


ESCALA = {  # valor bruto -> exibição
    "altura": (1, "altura (pol)", "{:.1f}"), "vertical": (1, "salto vertical (pol)", "{:.1f}"),
    "speed_score": (1, "speed score", "{:.1f}"), "fatia_jardas": (100, "fatia das jardas do time (%)", "{:.1f}"),
    "breakout_idade": (1, "idade de breakout (anos) · menor = melhor", "{:.0f}"),
    "idade_draft": (1, "idade no Draft (anos) · menor = melhor", "{:.0f}"),
}


def calcular_enxame(k: str, ref: list[dict]) -> tuple[list, list, list, float, float, float]:
    """Posições do enxame do grupo de comparação para um indicador: (x, y, [nome, ano], mínimo, máximo, mediana).
    Não dependem do jogador em foco. O cálculo é quadrático (~4 s de CPU para os 6 painéis), por isso roda no
    build do deploy e fica em data/precalculo.json (app/precalculo.py)."""
    mult = ESCALA[k][0]
    pts = [(r[f"v_{k}"] * mult, r) for r in ref if r[f"v_{k}"] is not None and math.isfinite(r[f"v_{k}"])]
    xs = [x for x, _ in pts]
    lo, hi = min(xs), max(xs)
    ys = _enxame([(x - lo) / ((hi - lo) or 1) for x in xs], 0.012)
    teto = max(abs(y) for y in ys) or 1
    return xs, [y / teto for y in ys], [[r["nome"], r["ano"]] for _, r in pts], lo, hi, sorted(xs)[len(xs) // 2]


def _enxame_referencia(k: str):
    from .precalculo import carregar

    return carregar()["enxames"][k]


def distribuicoes(j: dict) -> go.Figure:
    """O que os percentis querem dizer em valores reais? Seis enxames (beeswarm) em múltiplos pequenos: cada
    ponto cinza é um WR do grupo 2010–2023; o losango laranja é o jogador em foco."""
    fig = make_subplots(rows=3, cols=2, vertical_spacing=0.16, horizontal_spacing=0.08,
                        subplot_titles=[ESCALA[i["id"]][1] for i in INDICADORES])
    for n_ind, ind in enumerate(INDICADORES):
        k = ind["id"]
        lin, col = n_ind // 2 + 1, n_ind % 2 + 1
        mult, _, fmt = ESCALA[k]
        # ys já vêm comprimidos para caber no painel (valores discretos formam pilhas altas)
        xs, ys, quem, lo, hi, mediana = _enxame_referencia(k)
        fig.add_trace(go.Scatter(
            x=xs, y=ys, mode="markers", marker=dict(size=4.5, color=CINZA, opacity=0.55),
            customdata=quem,
            hovertemplate="%{customdata[0]} (%{customdata[1]}): %{x:" + fmt[2:-1] + "}<extra></extra>"),
            row=lin, col=col)
        fig.add_vline(x=mediana, line=dict(color=TEXTO_3, dash="dot", width=1), row=lin, col=col)
        v = j[f"v_{k}"]
        if v is not None and math.isfinite(v):
            fig.add_trace(go.Scatter(
                x=[v * mult], y=[0], mode="markers+text", text=[fmt.format(v * mult).replace(".", ",")],
                textposition="top center", textfont=dict(color=TEXTO, size=12),
                marker=dict(symbol="diamond", size=15, color=LARANJA, line=dict(color="white", width=2)),
                hovertemplate=f"<b>{j['nome']}</b>: %{{x:{fmt[2:-1]}}} · percentil {round(j[f'p_{k}'])}<extra></extra>"),
                row=lin, col=col)
        else:
            rotulo = ("não atingiu 20% em nenhuma temporada" if j[f"s_{k}"] == "nao_atingiu"
                      else "sem dado (não testou)" if k in ("vertical", "speed_score", "altura") else "sem dado")
            fig.add_annotation(x=(lo + hi) / 2, y=0, text=f"<i>{j['nome']}: {rotulo}</i>", showarrow=False,
                               bgcolor="rgba(252,252,251,0.9)", font=dict(color=TEXTO_2, size=12), row=lin, col=col)
        fig.update_yaxes(visible=False, range=[-1.35, 1.35], fixedrange=True, row=lin, col=col)
        fig.update_xaxes(fixedrange=True, showgrid=False, row=lin, col=col)
    for a in fig.layout.annotations[:6]:
        a.update(font=dict(size=12, color=TEXTO_2))
    return _base(fig, 620, dict(l=8, r=8, t=28, b=8))


def trajetoria(j: dict, limiar: float) -> go.Figure:
    """Quando ele passou a dominar o ataque? Fatia das jardas do time em cada temporada universitária,
    com o limiar de breakout. A última barra é a que entra na nota."""
    t = j["trajetoria"]
    rotulos = [f"{s['temporada']}<br><span style='font-size:11px'>{s['time']}</span>" for s in t]
    fatias = [(s["fatia"] or 0) * 100 for s in t]
    cores = [AZUL if f >= limiar * 100 else BANDA for f in fatias]
    fig = go.Figure(go.Bar(
        x=rotulos, y=fatias, marker=dict(color=cores, cornerradius=4), width=0.55,
        text=[f"{_fmt(f, 1)}%" for f in fatias], textposition="outside", cliponaxis=False,
        textfont=dict(color=TEXTO, size=12),
        customdata=[[_fmt(s["jardas"] or 0), _fmt(s["jardas_time"] or 0)] for s in t],
        hovertemplate="%{x}<br>%{customdata[0]} de %{customdata[1]} jardas do time<extra></extra>"))
    fig.add_hline(y=limiar * 100, line=dict(color=TEXTO_2, dash="dash", width=1),
                  annotation_text=f"limiar de breakout ({round(limiar * 100)}%)", annotation_position="top left",
                  annotation_font=dict(size=11, color=TEXTO_2))
    if j.get("breakout_temporada"):
        i = next((n for n, s in enumerate(t) if s["temporada"] == j["breakout_temporada"]), None)
        if i is not None:
            fig.add_annotation(x=rotulos[i], y=fatias[i], text="breakout", yshift=34, showarrow=False,
                               font=dict(size=11, color=AZUL))
    fig.add_annotation(x=rotulos[-1], y=0, text="entra na nota", yshift=-4, yanchor="top", showarrow=False,
                       font=dict(size=10, color=TEXTO_3))
    fig.update_yaxes(title="% das jardas aéreas do time", range=[0, max(fatias + [limiar * 100]) * 1.3],
                     fixedrange=True)
    fig.update_xaxes(fixedrange=True, showgrid=False)
    return _base(fig, 340, dict(l=8, r=16, t=16, b=8))


def comparaveis(vizinhos: list[dict], j: dict, mediana_grupo: float) -> go.Figure:
    """Jogadores com perfil parecido, quanto produziram? Jardas nas 3 primeiras temporadas dos 10 vizinhos
    (do mais ao menos parecido), com a mediana deles e a do grupo inteiro como referência."""
    nomes = [f"{v['nome']} ({v['ano']})" for v in vizinhos]
    jardas = [v["jardas"] for v in vizinhos]
    med = sorted(jardas)[len(jardas) // 2] if len(jardas) % 2 else sum(sorted(jardas)[len(jardas) // 2 - 1:
                                                                                         len(jardas) // 2 + 1]) / 2
    fig = go.Figure()
    fig.add_vline(x=mediana_grupo, line=dict(color=TEXTO_3, dash="dot", width=1),
                  annotation_text=f"mediana do grupo: {_fmt(mediana_grupo)}", annotation_position="bottom right",
                  annotation_font=dict(size=11, color=TEXTO_3))
    fig.add_vline(x=med, line=dict(color=AZUL, dash="dash", width=1.5),
                  annotation_text=f"mediana dos vizinhos: {_fmt(med)}", annotation_position="top right",
                  annotation_font=dict(size=11, color=AZUL))
    fig.add_trace(go.Scatter(
        x=jardas, y=nomes, mode="markers", marker=dict(size=11, color=AZUL, line=dict(color="white", width=1.5)),
        customdata=[[round(v["distancia"], 1), v["eixos_comuns"], v["pick"]] for v in vizinhos],
        hovertemplate="<b>%{y}</b><br>%{x:,.0f} jardas em 3 temporadas<br>pick %{customdata[2]}"
                      "<br>diferença média de %{customdata[0]} pontos de percentil em %{customdata[1]} indicadores"
                      "<extra></extra>"))
    if j.get("tem_desfecho"):
        fig.add_trace(go.Scatter(
            x=[j["jardas"]], y=[f"▶ {j['nome']} (real)"], mode="markers",
            marker=dict(symbol="diamond", size=14, color=LARANJA, line=dict(color="white", width=2)),
            hovertemplate=f"<b>{j['nome']}</b>: %{{x:,.0f}} jardas (o que de fato aconteceu)<extra></extra>"))
    fig.update_yaxes(autorange="reversed", fixedrange=True, showgrid=False)
    fig.update_xaxes(title="jardas nas 3 primeiras temporadas (temporada regular)", rangemode="tozero",
                     fixedrange=True)
    return _base(fig, 90 + 30 * (len(vizinhos) + (1 if j.get("tem_desfecho") else 0)), dict(l=8, r=24, t=24, b=8))


def cenarios_jogador(notas: list[dict], peso_atual: int) -> go.Figure:
    """A posição dele depende da hipótese sobre o Combine? Nota em cada cenário, com a faixa por teste ausente."""
    pesos = [r["peso"] for r in notas]
    fig = go.Figure([
        go.Scatter(x=pesos + pesos[::-1], y=[r["faixa_max"] for r in notas] + [r["faixa_min"] for r in notas][::-1],
                   mode="lines", fill="toself", fillcolor="rgba(183,211,246,0.55)", line=dict(width=0),
                   hoverinfo="skip"),
        go.Scatter(x=pesos, y=[r["nota"] for r in notas], mode="lines+markers", line=dict(color=AZUL, width=2.5),
                   marker=dict(size=[14 if p == peso_atual else 8 for p in pesos],
                               color=[LARANJA if p == peso_atual else AZUL for p in pesos],
                               line=dict(color="white", width=1.5)),
                   customdata=[[r["faixa_min"], r["faixa_max"]] for r in notas],
                   hovertemplate="Peso atlético %{x}%<br>Percentil %{y:.0f}"
                                 "<br>Faixa: %{customdata[0]:.0f} a %{customdata[1]:.0f}<extra></extra>"),
    ])
    fig.add_hline(y=50, line=dict(color=TEXTO_3, dash="dot", width=1))
    fig.update_xaxes(tickvals=pesos, ticktext=[f"{p}%" for p in pesos], title="peso do perfil atlético na nota",
                     fixedrange=True)
    fig.update_yaxes(range=[0, 100], title="percentil composto", fixedrange=True)
    return _base(fig, 320)


def desfecho_temporadas(j: dict, medianas: list[float | None]) -> go.Figure:
    """O que aconteceu na NFL, temporada a temporada, perto do esperado para a rodada dele?"""
    x = ["1ª temporada", "2ª temporada", "3ª temporada"]
    fig = go.Figure([
        go.Bar(x=x, y=j["jardas_temporada"], marker=dict(color=AZUL, cornerradius=4), width=0.5,
               text=[_fmt(v) for v in j["jardas_temporada"]], textposition="outside", cliponaxis=False,
               textfont=dict(color=TEXTO), hovertemplate="%{x}: %{y:,.0f} jardas<extra></extra>"),
        go.Scatter(x=x, y=medianas, mode="markers", marker=dict(symbol="line-ew", size=40, color=TEXTO_2,
                                                               line=dict(width=3, color=TEXTO_2)),
                   hovertemplate=f"Mediana dos WRs de {j['rodada']}ª rodada (2010–2023): %{{y:,.0f}}<extra></extra>"),
    ])
    topo = max(list(j["jardas_temporada"]) + [m or 0 for m in medianas]) or 100
    fig.update_yaxes(title="jardas na temporada regular", range=[0, topo * 1.2], fixedrange=True)
    fig.update_xaxes(fixedrange=True, showgrid=False)
    return _base(fig, 320)


# ---------- Validação ----------
def calibracao(nota: list[dict], pick: list[dict]) -> go.Figure:
    """Quem tem nota alta produziu mais? Jardas em 3 temporadas por decil (1 = melhores), pela nota e pelo
    pick, no mesmo eixo: ponto = mediana, traço = metade central (25% a 75%)."""
    fig = make_subplots(rows=1, cols=2, shared_yaxes=True, horizontal_spacing=0.05,
                        subplot_titles=["por decil da nota", "por decil do pick real (referência)"])
    for col, linhas in ((1, nota), (2, pick)):
        dec = [r["decil"] for r in linhas]
        for r in linhas:
            fig.add_trace(go.Scatter(x=[r["decil"]] * 2, y=[r["q1"], r["q3"]], mode="lines",
                                     line=dict(color=BANDA, width=6), hoverinfo="skip"), row=1, col=col)
        fig.add_trace(go.Scatter(
            x=dec, y=[r["mediana"] for r in linhas], mode="markers",
            marker=dict(size=10, color=AZUL if col == 1 else TEXTO_2, line=dict(color="white", width=1.5)),
            customdata=[[r["q1"], r["q3"], r["n"], round(r["acima_2000"] * 100)] for r in linhas],
            hovertemplate="Decil %{x}<br>Mediana: %{y:,.0f} jardas<br>Metade central: %{customdata[0]:,.0f} a "
                          "%{customdata[1]:,.0f}<br>%{customdata[3]}% passaram de 2.000 · n = %{customdata[2]}"
                          "<extra></extra>"), row=1, col=col)
        fig.update_xaxes(tickvals=list(range(1, 11)), title="decil (1 = melhores)", fixedrange=True, showgrid=False,
                         row=1, col=col)
    fig.update_yaxes(title="jardas em 3 temporadas", rangemode="tozero", fixedrange=True, row=1, col=1)
    fig.update_yaxes(fixedrange=True, row=1, col=2)
    for a in fig.layout.annotations:
        a.update(font=dict(size=12, color=TEXTO_2))
    return _base(fig, 340, dict(l=8, r=16, t=28, b=8))


def por_classe(linhas: list[dict], ultimo_com_desfecho: int) -> go.Figure:
    """O sinal da nota é estável entre as classes? Múltiplos pequenos: Spearman por classe do Draft, com IC de
    95%. Esquerda: nota × produção (e o pick como referência); direita: nota × pick, até a classe mais recente."""
    fig = make_subplots(rows=1, cols=2, shared_yaxes=True, horizontal_spacing=0.05,
                        subplot_titles=["Correlação com a produção (classes com 3 temporadas)",
                                        "Nota × pick real (todas as classes)"])

    def serie(metrica, col, cor, nome, deslocamento, simbolo="circle"):
        rs = [r for r in linhas if r["metrica"] == metrica]
        fig.add_trace(go.Scatter(
            x=[r["ano"] + deslocamento for r in rs], y=[r["valor"] for r in rs], mode="markers", name=nome,
            marker=dict(size=8, color=cor, symbol=simbolo, line=dict(color="white", width=1)),
            error_y=dict(type="data", symmetric=False, array=[r["ic_max"] - r["valor"] for r in rs],
                         arrayminus=[r["valor"] - r["ic_min"] for r in rs], color=cor, thickness=1.2, width=0),
            customdata=[[r["ano"], r["ic_min"], r["ic_max"], r["n"]] for r in rs],
            hovertemplate=f"{nome}<br>Classe %{{customdata[0]}}: %{{y:+.2f}}<br>IC 95%: %{{customdata[1]:+.2f}} a "
                          "%{customdata[2]:+.2f} · n = %{customdata[3]}<extra></extra>",
            showlegend=col == 1), row=1, col=col)

    serie("pick_x_desfecho", 1, CINZA, "pick × produção (referência)", 0.18, "square")
    serie("nota_x_desfecho", 1, AZUL, "nota × produção", -0.18)
    serie("nota_x_pick", 2, AZUL, "nota × pick", 0)
    for col in (1, 2):
        fig.add_hline(y=0, line=dict(color=TEXTO_2, width=1), row=1, col=col)
        fig.update_xaxes(dtick=2, fixedrange=True, showgrid=False, row=1, col=col)
    fig.update_yaxes(range=[-0.6, 1], title="Spearman", fixedrange=True, row=1, col=1)
    fig.update_yaxes(fixedrange=True, row=1, col=2)
    for a in fig.layout.annotations:
        a.update(font=dict(size=12, color=TEXTO_2))
    fig = _base(fig, 360, dict(l=8, r=16, t=28, b=8))
    fig.update_layout(showlegend=True, legend=dict(orientation="h", y=-0.15, x=0))
    return fig


def sensibilidade_validacao(pesos: list[int], valores: list[float], ic_min: list[float], ic_max: list[float],
                            atual: int) -> go.Figure:
    """Quanto peso dar ao Combine? Spearman parcial (nota × produção, descontado o pick) por peso, com IC 95%."""
    fig = go.Figure([
        go.Scatter(x=pesos + pesos[::-1], y=ic_max + ic_min[::-1], mode="lines", fill="toself",
                   fillcolor="rgba(42,120,214,0.15)", line=dict(width=0), hoverinfo="skip"),
        go.Scatter(x=pesos, y=valores, mode="lines+markers", line=dict(color=AZUL, width=2.5),
                   marker=dict(size=[14 if p == atual else 8 for p in pesos],
                               color=[LARANJA if p == atual else AZUL for p in pesos],
                               line=dict(color="white", width=1.5)),
                   customdata=list(zip(ic_min, ic_max)),
                   hovertemplate="Peso atlético %{x}%<br>Spearman parcial %{y:+.2f}"
                                 "<br>IC 95%: %{customdata[0]:+.2f} a %{customdata[1]:+.2f}<extra></extra>"),
    ])
    fig.add_hline(y=0, line=dict(color=TEXTO_2, width=1))
    fig.update_xaxes(title="peso do perfil atlético na nota (%)", tickvals=pesos, fixedrange=True)
    fig.update_yaxes(title="nota × produção, descontado o pick", fixedrange=True)
    return _base(fig, 300)


def aquecer() -> None:
    """Cria e serializa uma figura de cada tipo usado, uma vez, no boot (app/wsgi.py). O Plotly carrega seus
    módulos de traço e de layout no primeiro uso: com pouca CPU isso levava de 4 a 8 s no primeiro clique, e
    fazê-lo numa thread só evita que várias requisições disputem esse carregamento ao mesmo tempo."""
    import plotly.io as pio

    fig = make_subplots(rows=1, cols=2)
    fig.add_trace(go.Bar(x=[1], y=[1], orientation="h", marker=dict(cornerradius=4)), row=1, col=1)
    fig.add_trace(go.Scatter(x=[1], y=[1], mode="lines+markers+text", error_y=dict(array=[0.1])), row=1, col=2)
    fig.add_vline(x=1, row=1, col=1)
    fig.add_hline(y=1, annotation_text="a")
    fig.add_vrect(x0=0, x1=1)
    fig.update_layout(images=[dict(source="/assets/silhueta.svg", x=0, y=0)], annotations=[dict(text="a")],
                      shapes=[dict(type="line", x0=0, x1=1, y0=0, y1=1)])
    polar = go.Figure(go.Scatterpolar(r=[1, 2], theta=["a", "b"], fill="toself"))
    polar.update_layout(polar=dict(radialaxis=dict(range=[0, 1])))
    for f in (_base(fig, 100), _base(polar, 100)):
        pio.to_json(f)


# referências usadas pelas páginas para explicar as cores
LEGENDA_SLOPE = (f"Laranja: a nota coloca o jogador bem acima de onde o Draft o colocou; azul: bem abaixo. "
                 f"Divergências com nota ≥ {NOTA_ALTA} e pick da {RODADA_TARDIA}ª rodada em diante são as que o texto "
                 "aponta.")
