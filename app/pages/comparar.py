"""Rota /comparar: 2 a 4 WRs lado a lado. Parâmetros: ?ids=2024-4,2024-9&peso=20"""

import dash
from dash import Input, Output, State, callback, dcc, html

from pipeline.indicadores import INDICADORES

from .. import dados, graficos
from ..componentes import avisos, caixa_textos, carregando, controle_peso, mini_cartao
from ..estado import MAX_COMPARAR, ler_ids, ler_peso, query_peso
from ..textos import ausentes, textos_comparar

dash.register_page(__name__, path="/comparar", name="Comparar", title="Comparar · Filtro de Promessas")


def layout(**query):
    avisos_url: list[str] = []
    peso = ler_peso(query, avisos_url)
    ids = ler_ids(query, dados.ids_existentes(), avisos_url)
    return html.Div([
        html.H2("Comparar jogadores"),
        html.P("Mesmos indicadores e mesmo grupo de comparação para todos: percentis entre WRs draftados de 2010 "
               "a 2023.", className="lead"),
        avisos(avisos_url),
        html.Div(className="controles", children=[
            html.Div(className="controle controle-largo", children=[
                html.Label(f"Jogadores (até {MAX_COMPARAR})", htmlFor="cp-ids"),
                dcc.Dropdown(id="cp-ids", options=dados.opcoes_jogadores(), value=ids, multi=True,
                             placeholder="Digite um nome"),
            ]),
            controle_peso("cp-peso", peso),
        ]),
        carregando(html.Div(id="cp-conteudo")),
    ])


@callback(
    Output("cp-conteudo", "children"),
    Output("url-atual", "data", allow_duplicate=True), Output("estado-global", "data", allow_duplicate=True),
    Input("cp-ids", "value"), Input("cp-peso", "value"), State("estado-global", "data"),
    prevent_initial_call="initial_duplicate",
)
def atualizar(ids, peso, estado):
    ids = (ids or [])[:MAX_COMPARAR]
    js = dados.jogadores(ids, peso)
    textos = textos_comparar(js, peso=peso)
    conteudo = [caixa_textos(textos)]
    if len(js) >= 2:
        def celula(j, i):
            p = j[f"p_{i['id']}"]
            melhor = p is not None and p == max(x[f"p_{i['id']}"] or -1 for x in js)
            return html.Td("sem dado" if i["id"] in ausentes(j) else round(p),
                           className="num" + (" melhor" if melhor else "") + (" ausente" if p is None else ""))
        conteudo += [html.Div(className="grade-mini", children=[
            mini_cartao(j, f"/jogador/{j['id']}" + query_peso(peso), f"percentil {round(j['nota'])}",
                        cor=graficos.SERIES[k]) for k, j in enumerate(js)])]
        conteudo += [html.Div(className="perfil-grade", children=[
            html.Div(className="cartao", children=dcc.Graph(figure=graficos.radar(js), config=graficos.CONFIG)),
            html.Div(className="cartao tabela-rolagem", children=html.Table([
                html.Thead(html.Tr([html.Th("Percentil")] + [
                    html.Th(dcc.Link(j["nome"], href=f"/jogador/{j['id']}" + query_peso(peso)), className="num")
                    for j in js])),
                html.Tbody(
                    [html.Tr([html.Td("Nota composta", className="forte")] + [
                        html.Td(round(j["nota"]), className="num forte") for j in js])]
                    + [html.Tr([html.Td(i["nome"])] + [celula(j, i) for j in js]) for i in INDICADORES]
                    + [html.Tr([html.Td("Draft")] + [html.Td(f"{j['ano']}, pick {j['pick']}", className="num")
                                                     for j in js])]),
            ])),
        ])]
    estado = {**(estado or {}), "peso": peso}
    return conteudo, "/comparar" + query_peso(peso, ids=",".join(ids)), estado
