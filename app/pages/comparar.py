"""Rota /comparar: 2 a 4 WRs lado a lado. Parâmetros: ?ids=2024-4,2024-9&peso=20"""

import dash
from dash import Input, Output, State, callback, clientside_callback, dcc, html

from pipeline.indicadores import INDICADORES

from .. import dados, graficos
from ..componentes import (
    ROTULO_STATUS, avisos, caixa_textos, carregando, controle_peso, icone, mini_cartao, pistas_comparadas,
)
from ..estado import MAX_COMPARAR, ler_ids, ler_peso, query_peso, rotulo_cenario
from ..textos import ausentes, textos_comparar

dash.register_page(__name__, path="/comparar", name="Comparar", title="Comparar · Filtro de Promessas")


def layout(**query):
    avisos_url: list[str] = []
    peso = ler_peso(query, avisos_url)
    ids = ler_ids(query, dados.ids_existentes(), avisos_url)
    return html.Div([
        html.H1("Comparar jogadores"),
        html.P("Mesmos indicadores e mesmo grupo de comparação para todos: percentis entre WRs draftados de 2010 "
               "a 2023.", className="lead"),
        avisos(avisos_url),
        controle_peso("cp-peso", peso),
        html.Div(className="controle seletor-jogadores", children=[
            html.Label(f"Jogadores (até {MAX_COMPARAR})", htmlFor="cp-ids"),
            dcc.Dropdown(id="cp-ids", options=dados.opcoes_jogadores(), value=ids, multi=True,
                         placeholder="Digite um nome para adicionar um jogador"),
        ]),
        # No teste de aceitação, 2 de 3 participantes não montaram o link pedido: dependia de copiar a barra de
        # endereço e de lembrar do cenário. O botão copia o endereço atual e o resumo diz o que o link vai abrir.
        html.Div(className="copiar-link", children=[
            html.Button([icone("copiar"), "Copiar link desta comparação"], id="cp-copiar", className="botao",
                        n_clicks=0),
            html.Span(id="cp-link-resumo", className="nota-rodape"),
            html.Span(id="cp-copiar-status", className="nota-rodape", role="status"),
        ]),
        carregando(html.Div(id="cp-conteudo")),
    ])


@callback(
    Output("cp-conteudo", "children"), Output("cp-link-resumo", "children"),
    Output("cp-copiar-status", "children", allow_duplicate=True),  # "Copiado." deixa de valer se a visão muda
    Output("url-atual", "data", allow_duplicate=True), Output("estado-global", "data", allow_duplicate=True),
    Input("cp-ids", "value"), Input("cp-peso", "value"), State("estado-global", "data"),
    prevent_initial_call="initial_duplicate",
)
def atualizar(ids, peso, estado):
    ids = (ids or [])[:MAX_COMPARAR]
    js = dados.jogadores(ids, peso)
    textos = textos_comparar(js, peso=peso)
    conteudo = [caixa_textos(textos, faixa=True)]
    if len(js) >= 2:
        def celula(j, i):
            p = j[f"p_{i['id']}"]
            melhor = p is not None and p == max(x[f"p_{i['id']}"] or -1 for x in js)
            return html.Td("sem dado" if i["id"] in ausentes(j) else round(p),
                           className="num" + (" melhor" if melhor else "") + (" ausente" if p is None else ""))
        conteudo += [html.Div(className="grade-mini", children=[
            mini_cartao(j, f"/jogador/{j['id']}" + query_peso(peso), f"percentil {round(j['nota'])}",
                        cor=graficos.SERIES[k], tracejada=graficos.TRACOS[k] == "dash")
            for k, j in enumerate(js)])]
        conteudo += [html.Div(className="painel", children=[
            html.H2("Medições lado a lado", className="titulo-grafico"),
            html.P("Percentil de cada indicador entre os WRs draftados de 2010 a 2023, na mesma régua de 0 a 100. "
                   "Traço = mediana do grupo; carimbo = teste não realizado.", className="nota-rodape"),
            pistas_comparadas(js, INDICADORES, ausentes, ROTULO_STATUS),
        ])]
        conteudo += [html.Div(className="perfil-grade", children=[
            html.Div(className="painel painel-radar", children=dcc.Graph(figure=graficos.radar(js),
                                                                        config=graficos.CONFIG)),
            html.Div(className="painel tabela-rolagem comparar-tabela", children=html.Table([
                html.Thead(html.Tr([html.Th("Percentil")] + [
                    html.Th([html.Span(className="amostra-th", style={"background": graficos.SERIES[k]}),
                             dcc.Link(j["nome"], href=f"/jogador/{j['id']}" + query_peso(peso))], className="num")
                    for k, j in enumerate(js)])),
                html.Tbody(
                    [html.Tr([html.Td("Nota composta", className="forte")] + [
                        html.Td(round(j["nota"]), className="num forte") for j in js])]
                    + [html.Tr([html.Td(i["nome"])] + [celula(j, i) for j in js]) for i in INDICADORES]
                    + [html.Tr([html.Td("Draft")] + [html.Td(f"{j['ano']}, pick {j['pick']}", className="num")
                                                     for j in js])]),
            ])),
        ])]
    estado = {**(estado or {}), "peso": peso}
    nomes = [j["nome"] for j in js]
    resumo = (f"O link abre {', '.join(nomes[:-1])} e {nomes[-1]} no cenário {rotulo_cenario(peso)} ({peso}% "
              "atlético)." if len(js) >= 2 else "Adicione pelo menos 2 jogadores para comparar.")
    return conteudo, resumo, "", "/comparar" + query_peso(peso, ids=",".join(ids)), estado


clientside_callback(
    """
    function(n) {
        if (!n) return window.dash_clientside.no_update;
        const url = window.location.href;
        if (!navigator.clipboard) return "Copie este endereço: " + url;
        return navigator.clipboard.writeText(url).then(
            () => "Copiado.",
            () => "Não consegui copiar; copie este endereço: " + url);
    }
    """,
    Output("cp-copiar-status", "children"),
    Input("cp-copiar", "n_clicks"),
    prevent_initial_call=True,
)
