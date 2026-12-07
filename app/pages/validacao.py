"""Rota /validacao: a nota acerta? Comparação retrospectiva com a produção na NFL. Parâmetro: ?peso=20"""

import dash
from dash import Input, Output, State, callback, dcc, html

from .. import dados, graficos
from ..componentes import avisos, caixa_textos, carregando, controle_peso
from ..estado import PESOS, ler_peso, query_peso
from ..textos import textos_validacao

dash.register_page(__name__, path="/validacao", name="Validação", title="Validação · Filtro de Promessas")

LINHAS = [
    ("passados", "nota_x_desfecho", "Nota × produção"),
    ("passados", "pick_x_desfecho", "Pick real × produção (referência)"),
    ("passados", "parcial_nota_desfecho_dado_pick", "Nota × produção, descontado o pick (Spearman parcial)"),
    ("passados", "nota_x_residuo", "Nota × jardas acima do esperado pelo pick"),
    ("passados", "nota_x_pick", "Nota × pick real"),
    ("passados_primeira_metade", "parcial_nota_desfecho_dado_pick", "Descontado o pick, Drafts 2010–2016"),
    ("passados_segunda_metade", "parcial_nota_desfecho_dado_pick", "Descontado o pick, Drafts 2017–2023"),
    ("eficiencia", "nota_x_jardas_por_alvo", "Nota × jardas por alvo (só quem teve 50+ alvos)"),
    ("recentes", "nota_x_pick", "Nota × pick, classes 2024–2026"),
]


def _f(x: float) -> str:
    return f"{x:+.2f}".replace(".", ",")


def layout(**query):
    avisos_url: list[str] = []
    peso = ler_peso(query, avisos_url)
    return html.Div([
        html.H2("A nota acerta?"),
        html.P("Validação retrospectiva com os WRs draftados de 2010 a 2023: correlação de Spearman entre a nota e "
               "as jardas nas 3 primeiras temporadas, com intervalo de confiança de 95% por bootstrap.",
               className="lead"),
        avisos(avisos_url),
        html.Div(className="controles", children=[controle_peso("vl-peso", peso)]),
        carregando(html.Div(id="vl-conteudo")),
    ])


@callback(
    Output("vl-conteudo", "children"),
    Output("url-atual", "data", allow_duplicate=True), Output("estado-global", "data", allow_duplicate=True),
    Input("vl-peso", "value"), State("estado-global", "data"),
    prevent_initial_call="initial_duplicate",
)
def atualizar(peso, estado):
    df = dados.validacao(peso)
    m = {f"{r['recorte']}.{r['metrica']}": r for r in df.iter_rows(named=True)}
    sens = dados.validacao_todos_pesos("passados", "parcial_nota_desfecho_dado_pick")
    classes = dados.validacao_por_classe(peso).to_dicts()
    textos = textos_validacao(m, peso, dict(zip(sens["peso"], sens["valor"])), classes)
    meta = dados.meta()
    ultimo = meta["ultima_temporada_completa"] - meta["janela_nfl_temporadas"] + 1
    disc = dados.discrepancias(peso)
    cal_nota = dados.calibracao(peso, "nota").to_dicts()

    def tabela_disc(tipo):
        d = disc.filter(disc["tipo"] == tipo).head(5)
        return html.Table([
            html.Thead(html.Tr([html.Th("Jogador"), html.Th("Pick", className="num"), html.Th("Nota", className="num"),
                                html.Th("Jardas (3 anos)", className="num")])),
            html.Tbody([html.Tr([
                html.Td(dcc.Link(f"{r['nome']} ({r['ano']})", href=f"/jogador/{r['id']}" + query_peso(peso))),
                html.Td(r["pick"], className="num"), html.Td(round(r["nota"]), className="num"),
                html.Td(f"{r['jardas']:,}".replace(",", "."), className="num"),
            ]) for r in d.iter_rows(named=True)]),
        ])

    conteudo = html.Div([
        caixa_textos(textos),
        html.Div(className="perfil-grade", children=[
            html.Div(className="cartao tabela-rolagem", children=html.Table([
                html.Thead(html.Tr([html.Th("Comparação"), html.Th("Spearman", className="num"),
                                    html.Th("IC 95%", className="num"), html.Th("n", className="num")])),
                html.Tbody([html.Tr([
                    html.Td(rotulo), html.Td(_f(m[f"{r}.{k}"]["valor"]), className="num"),
                    html.Td(f"{_f(m[f'{r}.{k}']['ic_min'])} a {_f(m[f'{r}.{k}']['ic_max'])}", className="num"),
                    html.Td(m[f"{r}.{k}"]["n"], className="num"),
                ], className="forte" if k == "parcial_nota_desfecho_dado_pick" and r == "passados" else None)
                    for r, k, rotulo in LINHAS]),
            ])),
            html.Div(className="cartao", children=[
                html.P("Sensibilidade ao cenário", className="titulo-grafico"),
                html.P("Correlação além do pick para cada peso atlético; o ponto laranja é o cenário atual. Faixa = "
                       "IC 95%.", className="nota-rodape"),
                dcc.Graph(figure=graficos.sensibilidade_validacao(
                    PESOS, sens["valor"].to_list(), sens["ic_min"].to_list(), sens["ic_max"].to_list(), peso),
                    config=graficos.CONFIG),
            ]),
        ]),
        html.Div(className="cartao", children=[
            html.P("Quem tem nota alta produziu mais?", className="titulo-grafico"),
            html.P(f"Os {sum(r['n'] for r in cal_nota)} WRs de 2010–2023 divididos em 10 grupos iguais, pela nota (esquerda) e pelo pick real "
                   "(direita). Ponto = mediana de jardas nas 3 primeiras temporadas; barra clara = metade central "
                   "(25% a 75%). Se a nota ordenasse a produção tão bem quanto o Draft, os dois painéis teriam a mesma "
                   "escada.", className="nota-rodape"),
            dcc.Graph(figure=graficos.calibracao(cal_nota, dados.calibracao(peso, "pick").to_dicts()),
                      config=graficos.CONFIG),
        ]),
        html.Div(className="cartao", children=[
            html.P("O sinal é estável entre as classes?", className="titulo-grafico"),
            html.P("Spearman por classe do Draft, com intervalo de 95% (bootstrap). Cada classe tem cerca de 30 WRs, "
                   "por isso os intervalos são largos: olhe a tendência, não uma classe isolada.",
                   className="nota-rodape"),
            dcc.Graph(figure=graficos.por_classe(classes, ultimo), config=graficos.CONFIG),
        ]),
        html.H3("Maiores discrepâncias (nota × jardas acima do esperado pelo pick)"),
        html.Div(className="perfil-grade", children=[
            html.Div(className="cartao tabela-rolagem", children=[html.P("Nota acima da produção", className="titulo-grafico"),
                                                                  tabela_disc("nota_acima_da_producao")]),
            html.Div(className="cartao tabela-rolagem", children=[html.P("Produção acima da nota", className="titulo-grafico"),
                                                                  tabela_disc("producao_acima_da_nota")]),
        ]),
    ])
    return conteudo, "/validacao" + query_peso(peso), {**(estado or {}), "peso": peso}
