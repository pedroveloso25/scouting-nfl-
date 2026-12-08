"""Rota /: ranking de uma classe do Draft, com filtros, cenário, texto dinâmico e três visões do recorte.

Parâmetros: ?ano=2026&peso=20&niveis=power,g5&rodadas=1-3&min_ind=4&vista=cenarios
"""

import dash
from dash import Input, Output, callback, dcc, html

from .. import dados, graficos, imagens
from ..componentes import (
    ROTULOS_DROPDOWN,
    acao_curta, avisos, caixa_textos, carimbo, carregando, controle_peso, estado_vazio, pista,
)
from ..estado import (
    MAX_INDICADORES, NIVEIS, PESO_BASE, PESOS, RODADAS, VISTAS, FiltrosRanking, ler_ranking, query_peso, query_ranking,
)
from ..textos import NOTA_ALTA, RODADA_TARDIA, ausentes, divergentes, textos_ranking

dash.register_page(__name__, path="/", name="Ranking", title="Ranking · Filtro de Promessas")


def layout(**query):
    f = ler_ranking(query, dados.anos())
    return html.Div([
        controle_peso("rk-peso", f.peso),
        html.Div(className="ranking-grade", children=[
            html.Details(open=True, className="dobra-filtros", children=[
             html.Summary("Filtros do recorte"),
             html.Div(className="painel-filtros", children=[
                html.Div(className="controle", children=[
                    html.Label("Classe do Draft", htmlFor="rk-ano"),
                    dcc.Dropdown(labels=ROTULOS_DROPDOWN,
                                 id="rk-ano", options=dados.anos(), value=f.ano, clearable=False, searchable=False),
                ]),
                html.Div(className="controle", children=[
                    html.Span("Nível da conferência", className="rotulo"),
                    dcc.Checklist(id="rk-niveis", options=[{"label": dados.rotulo_nivel(n), "value": n} for n in NIVEIS],
                                  value=list(f.niveis), className="checklist"),
                ]),
                html.Div(className="controle", children=[
                    html.Span("Rodadas do Draft", className="rotulo"),
                    dcc.RangeSlider(id="rk-rodadas", min=RODADAS[0], max=RODADAS[1], step=1,
                                    value=[f.rodada_min, f.rodada_max], marks={r: f"{r}ª" for r in range(1, 8)}),
                ]),
                html.Div(className="controle", children=[
                    html.Label("Mínimo de indicadores (de 6)", htmlFor="rk-min-ind"),
                    dcc.Dropdown(labels=ROTULOS_DROPDOWN,
                                 id="rk-min-ind", options=[{"label": "qualquer" if k == 0 else f"{k} ou mais", "value": k}
                                                           for k in range(MAX_INDICADORES + 1)],
                                 value=f.min_ind, clearable=False, searchable=False),
                ]),
             ]),
            ]),
            html.Section(className="ranking-centro", children=[
                html.H1(id="rk-titulo"),
                html.Div(id="rk-acao-curta", className="acao-celular"),
                html.P(className="lead", children=(
                    "Nota = percentil composto entre os WRs draftados de 2010 a 2023: 70 supera 70% desse grupo em "
                    "perfil atlético e produção universitária. É posição relativa, não previsão de carreira.")),
                avisos(f.avisos),
                html.Div(id="rk-avisos-classe"),
                dcc.Tabs(id="rk-vista", value=f.vista, className="subabas", children=[
                    dcc.Tab(label=rotulo, value=chave, className="subaba", selected_className="subaba-ativa")
                    for chave, rotulo in VISTAS.items()]),
                carregando(html.Div(id="rk-grafico", className="conteudo-aba")),
            ]),
            html.Aside(className="painel-leitura", id="leitura", **{"aria-label": "Leitura do recorte"},
                       children=carregando(html.Div(id="rk-textos"))),
        ]),
    ])


def _filtros(ano, niveis, rodadas, min_ind, peso, vista) -> FiltrosRanking:
    return FiltrosRanking(ano=ano, peso=peso, niveis=tuple(n for n in NIVEIS if n in (niveis or [])),
                          rodada_min=rodadas[0], rodada_max=rodadas[1], min_ind=min_ind, vista=vista)


def _legenda(itens):
    return html.Div(className="legenda", children=[html.Span([html.I(className=c), t]) for c, t in itens])


def _linha(pos: int, j: dict, peso: int, tardio: bool) -> dcc.Link:
    """Uma pista do ranking: posição, foto, nome, Draft e escola, logo do time, pista 0–100 e a nota. A linha
    inteira é um link para o perfil (teclado e leitor de tela incluídos)."""
    t = imagens.time(j["time_sigla"])
    falta = len(ausentes(j))
    dica = (f"{j['nome']}: percentil {round(j['nota'])}"
            + (f", faixa possível de {round(j['faixa_min'])} a {round(j['faixa_max'])}"
               if j["faixa_max"] - j["faixa_min"] >= 1 else "")
            + (f"; {falta} de 6 indicadores sem dado" if falta else "") + ". Abrir o perfil.")
    return dcc.Link(href=f"/jogador/{j['id']}{query_peso(peso)}", title=dica,
                    className="pista-linha divergente" if tardio else "pista-linha", children=[
        html.Span(pos, className="pos"),
        html.Img(src=imagens.foto(j), alt="", className="foto"),
        html.Span(className="ident", children=[
            html.B(j["nome"]),
            html.Span([f"Pick {j['pick']} · {j['universidade']} ",
                       carimbo("Nota > Draft", "draft") if tardio else None]),
        ]),
        html.Img(src=t["logo"], alt=t["nome"], title=t["nome"], className="logo") if t["logo"] else html.Span(),
        pista(j["nota"], (j["faixa_min"], j["faixa_max"])),
        html.Span(round(j["nota"]), className="nota"),
    ])


def _barras(lista, peso):
    tardios = {j["id"] for j in divergentes(lista)[0]}
    itens = [("leg-nota", "nota (percentil composto)"),
             ("leg-faixa", "faixa possível se os testes não realizados tivessem qualquer resultado"),
             ("leg-mediana", "mediana do grupo (50)")]
    return html.Div([
        _legenda(itens),
        html.P(["Carimbo ", carimbo("Nota > Draft", "draft"),
                f" = percentil {NOTA_ALTA}+ e escolhido da {RODADA_TARDIA}ª rodada em diante. "
                "Clique num jogador para abrir o perfil."], className="nota-rodape") if tardios else
        html.P("Clique num jogador para abrir o perfil.", className="nota-rodape"),
        html.Div(className="pistas", children=[
            html.Div(className="pistas-escala", **{"aria-hidden": "true"}, children=[
                html.Div(className="regua", children=[html.Span(str(v), style={"left": f"{v}%"})
                                                      for v in range(0, 101, 10)])]),
            *[_linha(i + 1, j, peso, j["id"] in tardios) for i, j in enumerate(lista)],
        ]),
    ])


def _cenarios(f):
    linhas = dados.notas_cenarios(f).to_dicts()
    posicao, contagem = {}, {}
    for r in linhas:  # já vem ordenado por peso e nota: a posição é a ordem de chegada em cada peso
        contagem[r["peso"]] = contagem.get(r["peso"], 0) + 1
        r["posicao"] = contagem[r["peso"]]
    top = min(15, max(contagem.values()))
    return html.Div([
        html.P(f"Posição de cada jogador no recorte em cada cenário, de 0% a 50% de peso do Combine (top {top}). "
               "Em destaque = entra ou sai do top 10 conforme o cenário; apagado = fica do mesmo lado do corte em todos. "
               "A coluna clara marca o cenário atual. Uma decisão que depende de um jogador em destaque depende da "
               "hipótese sobre o Combine.", className="nota-rodape"),
        dcc.Graph(figure=graficos.bump_cenarios(linhas, PESOS, f.peso, top), config=graficos.CONFIG),
    ])


def _draft(lista):
    return html.Div([
        html.P(graficos.LEGENDA_SLOPE + " Entre parênteses: pick (esquerda) e percentil da nota (direita).",
               className="nota-rodape"),
        dcc.Graph(figure=graficos.slope_nota_pick(lista), config=graficos.CONFIG),
    ])


@callback(
    Output("rk-titulo", "children"), Output("rk-acao-curta", "children"), Output("rk-avisos-classe", "children"),
    Output("rk-textos", "children"),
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
        grafico = _barras(lista, peso)

    q = query_ranking(f)
    return (f"Classe de {ano}", acao_curta(textos), avisos(avisos_classe), caixa_textos(textos), grafico,
            "/" + q, {"peso": peso, "ranking": q})
