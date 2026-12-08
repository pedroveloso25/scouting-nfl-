"""Rota /: ranking de uma classe do Draft, com filtros, cenário, texto dinâmico e três visões do recorte.

Parâmetros: ?ano=2026&peso=20&niveis=power,g5&rodadas=1-3&min_ind=4&vista=cenarios
"""

import dash
from dash import Input, Output, State, callback, dcc, html, no_update

from .. import dados, graficos, imagens
from ..componentes import avisos, caixa_textos, carregando, controle_peso, estado_vazio
from ..estado import (
    MAX_INDICADORES, NIVEIS, PESO_BASE, PESOS, RODADAS, VISTAS, FiltrosRanking, ler_ranking, query_peso, query_ranking,
)
from ..textos import NOTA_ALTA, RODADA_TARDIA, divergentes, textos_ranking

dash.register_page(__name__, path="/", name="Ranking", title="Ranking · Filtro de Promessas")


def layout(**query):
    f = ler_ranking(query, dados.anos())
    return html.Div([
        html.H2(id="rk-titulo"),
        html.P(className="lead", children=(
            "Percentil composto entre WRs draftados de 2010 a 2023 (o grupo de comparação). Percentil 70 quer dizer "
            "que a combinação de perfil atlético e produção universitária supera a de 70% desse grupo. É posição "
            "relativa, não previsão de carreira.")),
        avisos(f.avisos),
        html.Div(className="controles", children=[
            # Cenário primeiro: no teste de aceitação, quem procurou o peso do Combine olhou os filtros de cima
            # e não chegou ao controle, que ficava por último.
            controle_peso("rk-peso", f.peso),
            html.Div(className="controle", children=[
                html.Label("Classe do Draft", htmlFor="rk-ano"),
                dcc.Dropdown(id="rk-ano", options=dados.anos(), value=f.ano, clearable=False, searchable=False),
            ]),
            html.Div(className="controle", children=[
                html.Label("Nível da conferência universitária", htmlFor="rk-niveis"),
                dcc.Checklist(id="rk-niveis", options=[{"label": dados.rotulo_nivel(n), "value": n} for n in NIVEIS],
                              value=list(f.niveis), className="checklist"),
            ]),
            html.Div(className="controle controle-largo", children=[
                html.Label("Rodadas do Draft", htmlFor="rk-rodadas"),
                dcc.RangeSlider(id="rk-rodadas", min=RODADAS[0], max=RODADAS[1], step=1,
                                value=[f.rodada_min, f.rodada_max], marks={r: f"{r}ª" for r in range(1, 8)}),
            ]),
            html.Div(className="controle", children=[
                html.Label("Mínimo de indicadores medidos (de 6)", htmlFor="rk-min-ind"),
                dcc.Dropdown(id="rk-min-ind", options=[{"label": "qualquer" if k == 0 else f"{k} ou mais", "value": k}
                                                       for k in range(MAX_INDICADORES + 1)],
                             value=f.min_ind, clearable=False, searchable=False),
            ]),
        ]),
        html.Div(id="rk-avisos-classe"),
        carregando(html.Div(id="rk-textos")),
        dcc.Tabs(id="rk-vista", value=f.vista, className="subabas", children=[
            dcc.Tab(label=rotulo, value=chave, className="subaba", selected_className="subaba-ativa")
            for chave, rotulo in VISTAS.items()]),
        carregando(html.Div(id="rk-grafico", className="conteudo-aba")),
    ])


def _filtros(ano, niveis, rodadas, min_ind, peso, vista) -> FiltrosRanking:
    return FiltrosRanking(ano=ano, peso=peso, niveis=tuple(n for n in NIVEIS if n in (niveis or [])),
                          rodada_min=rodadas[0], rodada_max=rodadas[1], min_ind=min_ind, vista=vista)


def _legenda(itens):
    return html.Div(className="legenda", **{"aria-hidden": "true"},
                    children=[html.Span([html.I(className=c), t]) for c, t in itens])


def _barras(lista, tem_tardios):
    fig = graficos.barras_ranking(lista, [imagens.foto(j) for j in lista],
                                  [imagens.time(j["time_sigla"])["logo"] for j in lista])
    return html.Div([
        _legenda([("leg-nota", "percentil composto")]
                 + ([("leg-tardio", f"nota acima do Draft: percentil {NOTA_ALTA}+ e escolhido da "
                                    f"{RODADA_TARDIA}ª rodada em diante")] if tem_tardios else []) + [
                  ("leg-banda", "faixa possível se os testes não realizados tivessem qualquer resultado"),
                  ("leg-mediana", "mediana do grupo (50)")]),
        dcc.Graph(id="rk-barras", figure=fig, config=graficos.CONFIG, clear_on_unhover=True),
        html.P("Clique numa barra para abrir o perfil do jogador.", className="nota-rodape"),
    ])


def _cenarios(f):
    linhas = dados.notas_cenarios(f).to_dicts()
    posicao, contagem = {}, {}
    for r in linhas:  # já vem ordenado por peso e nota: a posição é a ordem de chegada em cada peso
        contagem[r["peso"]] = contagem.get(r["peso"], 0) + 1
        r["posicao"] = contagem[r["peso"]]
    top = min(15, max(contagem.values()))
    return html.Div([
        html.P(f"Posição de cada jogador no recorte em cada cenário, de 0% a 50% de peso atlético (top {top}). Azul = "
               "entra ou sai do top 10 conforme o cenário; cinza = fica do mesmo lado do corte em todos. A faixa cinza "
               "marca o cenário atual. Uma decisão que depende de um jogador azul depende da hipótese sobre o Combine.",
               className="nota-rodape"),
        dcc.Graph(figure=graficos.bump_cenarios(linhas, PESOS, f.peso, top), config=graficos.CONFIG),
    ])


def _draft(lista):
    return html.Div([
        html.P(graficos.LEGENDA_SLOPE + " Entre parênteses: pick (esquerda) e percentil da nota (direita).",
               className="nota-rodape"),
        dcc.Graph(figure=graficos.slope_nota_pick(lista), config=graficos.CONFIG),
    ])


@callback(
    Output("rk-titulo", "children"), Output("rk-avisos-classe", "children"), Output("rk-textos", "children"),
    Output("rk-grafico", "children"),
    Output("url-atual", "data", allow_duplicate=True), Output("estado-global", "data", allow_duplicate=True),
    Input("rk-ano", "value"), Input("rk-niveis", "value"), Input("rk-rodadas", "value"), Input("rk-min-ind", "value"),
    Input("rk-peso", "value"), Input("rk-vista", "value"),
    prevent_initial_call="initial_duplicate",
)
def atualizar(ano, niveis, rodadas, min_ind, peso, vista):
    f = _filtros(ano, niveis, rodadas, min_ind, peso, vista)
    lista = dados.ranking(f).to_dicts()
    m = dados.meta()
    ultimo = m["ultima_temporada_completa"] - m["janela_nfl_temporadas"] + 1

    # Para o estado vazio: quantos apareceriam tirando um filtro por vez
    n_sem = {nome: dados.contar(alt) for nome, alt in f.ativos().items()} if not lista else {}
    base = dados.ranking(f, PESO_BASE).to_dicts() if peso != PESO_BASE else lista
    textos = textos_ranking(lista, f, rotulos_nivel={n: dados.rotulo_nivel(n) for n in NIVEIS},
                            n_sem_filtro=n_sem, lista_base=base, ultimo_ano_com_desfecho=ultimo)

    avisos_classe = []
    if ano == 2021:
        avisos_classe.append("2021 não teve Combine presencial. Os testes desta classe vêm, provavelmente, de Pro "
                             "Days, que costumam registrar tempos mais rápidos; compare com cautela.")
    if ano > ultimo:
        avisos_classe.append("Classe sem 3 temporadas completas na NFL: dá para comparar a nota com o pick real, "
                             "mas ainda não com a produção.")

    if not lista:
        grafico = estado_vazio("Nenhum registro atende a esta combinação de filtros.",
                               textos["agir"][0].replace("**", ""))
    elif vista == "cenarios":
        grafico = _cenarios(f)
    elif vista == "draft":
        grafico = _draft(lista)
    else:
        grafico = _barras(lista, bool(divergentes(lista)[0]))

    q = query_ranking(f)
    return (f"Ranking da classe de {ano}", avisos(avisos_classe), caixa_textos(textos), grafico,
            "/" + q, {"peso": peso, "ranking": q})


@callback(
    Output("navegar", "href", allow_duplicate=True),
    Input("rk-barras", "clickData"), State("rk-peso", "value"),
    prevent_initial_call=True,
)
def abrir_perfil(click, peso):
    if not click:
        return no_update
    return f"/jogador/{click['points'][0]['customdata']}{query_peso(peso)}"
