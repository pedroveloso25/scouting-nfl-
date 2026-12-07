import dash
from dash import dcc, html

dash.register_page(__name__, path="/404", title="Página não encontrada · Filtro de Promessas")

layout = html.Div(className="vazio", children=[
    html.Strong("Esta página não existe."),
    html.P(["As telas são Ranking, Perfil (/jogador/ano-pick), Comparar, Validação e Metodologia. ",
            dcc.Link("Ir para o ranking", href="/")]),
])
