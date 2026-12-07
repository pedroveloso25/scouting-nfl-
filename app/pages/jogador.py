"""Rota /jogador/<id>: perfil individual. O id é "ano-pick" (ex.: 2024-4). Parâmetro: ?peso=20"""

from dataclasses import replace
from urllib.parse import parse_qs

import dash
from dash import Input, Output, State, callback, dcc, html, no_update

from pipeline.indicadores import INDICADORES

from .. import dados, graficos
from ..componentes import avisos, caixa_textos, carregando, controle_peso
from ..estado import FiltrosRanking, ler_peso, ler_ranking, query_peso, query_ranking
from ..textos import NOME_GRUPO, ausentes, textos_perfil

dash.register_page(__name__, path_template="/jogador/<id>", name="Perfil", title="Perfil · Filtro de Promessas")

ROTULO_STATUS = {
    "medido": "medido", "pro_day_2021": "Pro Day (2021)", "nao_testou": "não testou",
    "sem_combine": "não testou (não foi ao Combine)", "altura_listada": "listada pela CFBD",
    "sem_dados_cfbd": "sem dado universitário", "ultimo_ano_anterior": "último ano anterior",
    "nao_atingiu": "não atingiu 20% das jardas", "sem_dado": "sem dado",
}


def _valor(ind: str, j: dict) -> str:
    v = j[f"v_{ind}"]
    if j[f"s_{ind}"] == "nao_atingiu":
        return "não atingiu"
    if v is None:
        return "—"
    if ind == "altura":
        return f"{int(v // 12)}'{round(v % 12)}\" ({v * 2.54:.0f} cm)"
    if ind == "fatia_jardas":
        return f"{v * 100:.1f}%".replace(".", ",")
    if ind == "speed_score":
        return f"{v:.1f}".replace(".", ",")
    if ind == "vertical":
        return f"{v:.1f} pol".replace(".", ",")
    return f"{v:.0f} anos"


def _situacao(ind: str, j: dict) -> str:
    s = j[f"s_{ind}"]
    if s == "medido" and ind == "breakout_idade":
        return f"breakout em {j['breakout_temporada']}"
    if s in ("medido", "ultimo_ano_anterior") and ind == "fatia_jardas":
        return f"temporada {j['fatia_temporada']}" + (" (último ano anterior)" if s != "medido" else "")
    return ROTULO_STATUS.get(s, s)


def layout(id=None, **query):
    avisos_url: list[str] = []
    peso = ler_peso(query, avisos_url)
    if id not in dados.ids_existentes():
        return html.Div(className="vazio", children=[
            html.Strong(f"Não há jogador com o código “{id}” na base."),
            html.P(["O código é ano-pick (ex.: 2024-4). ", dcc.Link("Voltar ao ranking", href="/" + query_peso(peso)),
                    " ou escolha um jogador na busca abaixo."]),
            dcc.Dropdown(id="jg-busca", options=dados.opcoes_jogadores(), placeholder="Buscar jogador pelo nome"),
        ])
    return html.Div([
        dcc.Store(id="jg-id", data=id),
        html.Div(className="barra-acoes", children=[
            dcc.Link("← Ranking", id="jg-voltar", href="/"),
            dcc.Dropdown(id="jg-busca", options=dados.opcoes_jogadores(), placeholder="Buscar outro jogador",
                         className="busca"),
            dcc.Link("Comparar com outros →", id="jg-comparar", href="/comparar", className="botao"),
        ]),
        avisos(avisos_url),
        html.Div(className="controles", children=[controle_peso("jg-peso", peso)]),
        carregando(html.Div(id="jg-conteudo")),
    ])


@callback(
    Output("jg-conteudo", "children"), Output("jg-voltar", "href"), Output("jg-comparar", "href"),
    Output("url-atual", "data", allow_duplicate=True), Output("estado-global", "data", allow_duplicate=True),
    Input("jg-peso", "value"), State("jg-id", "data"), State("estado-global", "data"),
    prevent_initial_call="initial_duplicate",
)
def atualizar(peso, id_, estado):
    j = dados.jogador(id_, peso)
    m = dados.meta()
    ultimo = m["ultima_temporada_completa"] - m["janela_nfl_temporadas"] + 1
    textos = textos_perfil(j, peso=peso, jardas_vizinhos=dados.jardas_vizinhos_por_nota(j["nota"], peso, id_),
                           mediana_rodada=dados.mediana_jardas_rodada(j["rodada"]), ultimo_ano_com_desfecho=ultimo)
    falta = ausentes(j)
    amp = j["faixa_max"] - j["faixa_min"]

    conteudo = html.Div([
        html.H2(j["nome"]),
        html.P(className="lead", children=(
            f"Draft {j['ano']}, rodada {j['rodada']}, pick {j['pick']} ({j['time_nfl']}) · {j['universidade']}"
            + (f" · {j['conferencia']}" if j["conferencia"] else "")
            + (f" · ranking pré-Draft da CFBD: {j['ranking_pre_draft']}º" if j["ranking_pre_draft"] else ""))),
        avisos(j["avisos"]),
        caixa_textos(textos),
        html.Div(className="perfil-grade", children=[
            html.Div(className="cartao", children=[
                html.P("Percentis entre WRs draftados de 2010 a 2023", className="titulo-grafico"),
                html.P("Para fora = melhor em todos os eixos (idades invertidas). Pontilhado = mediana do grupo. "
                       "Eixo sem dado interrompe a linha.", className="nota-rodape"),
                dcc.Graph(figure=graficos.radar([j]), config={"displayModeBar": False}),
            ]),
            html.Div([
                html.Div(className="cartao", children=[
                    html.Div(f"Percentil composto com {peso}% de peso atlético", className="nota-rodape"),
                    html.Div(round(j["nota"]), className="destaque-numero"),
                    html.Div(className="nota-rodape", children=(
                        f"Faixa possível: {round(j['faixa_min'])} a {round(j['faixa_max'])}, conforme o resultado "
                        "dos testes não realizados." if amp >= 1 else
                        "Todos os indicadores usados nesta nota foram medidos." if not falta else
                        "Há indicadores sem dado, mas neste cenário eles não mudam a nota.")),
                ]),
                html.Div(className="cartao tabela-rolagem", children=html.Table([
                    html.Thead(html.Tr([html.Th("Indicador"), html.Th("Valor"), html.Th("Percentil", className="num"),
                                        html.Th("Situação")])),
                    html.Tbody([html.Tr([
                        html.Td([i["nome"], html.Br(), html.Span(
                            ("atlético" if NOME_GRUPO[i["id"]] == "atletico" else "produção") + " · "
                            + i["origem"].lower(), className="nota-rodape")]),
                        html.Td("sem dado" if i["id"] in falta else _valor(i["id"], j),
                                className="ausente" if i["id"] in falta else None),
                        html.Td("—" if j[f"p_{i['id']}"] is None else round(j[f"p_{i['id']}"]), className="num"),
                        html.Td(_situacao(i["id"], j)),
                    ]) for i in INDICADORES]),
                ])),
            ]),
        ]),
    ])

    # "Voltar" devolve ao recorte em que o usuário estava, se for da mesma classe; senão, à classe do jogador.
    # O peso é o atual: o cenário vale em todas as rotas.
    estado = dict(estado or {})
    anterior = ler_ranking({k: v[0] for k, v in parse_qs((estado.get("ranking") or "").lstrip("?"),
                                                           keep_blank_values=True).items()}, dados.anos())
    f = replace(anterior, peso=peso) if anterior.ano == j["ano"] else FiltrosRanking(ano=j["ano"], peso=peso)
    estado.update(peso=peso, ranking=query_ranking(f))
    return (conteudo, "/" + estado["ranking"], "/comparar" + query_peso(peso, ids=id_),
            f"/jogador/{id_}" + query_peso(peso), estado)


@callback(
    Output("navegar", "href", allow_duplicate=True),
    Input("jg-busca", "value"), State("estado-global", "data"),
    prevent_initial_call=True,
)
def trocar_jogador(id_, estado):
    if not id_:
        return no_update
    return f"/jogador/{id_}" + query_peso((estado or {}).get("peso", 20))
