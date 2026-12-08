"""Rota /jogador/<id>: perfil individual. O id é "ano-pick" (ex.: 2024-4).

Parâmetros: ?peso=20&aba=comparaveis. A subaba também fica na URL, para um link reabrir a mesma visão.
"""

from dataclasses import replace
from urllib.parse import parse_qs

import dash
import polars as pl
from dash import Input, Output, State, callback, dcc, html, no_update

from pipeline.indicadores import INDICADORES

from .. import dados, graficos, modelos
from ..componentes import (
    ROTULOS_DROPDOWN,
    avisos, caixa_textos, carimbo, carregando, cartao_prospecto, controle_peso, estado_vazio, icone, mini_cartao,
    pista, regua, ROTULO_STATUS,
)
from ..estado import PESO_BASE, FiltrosRanking, ler_peso, ler_ranking, query_peso, query_ranking
from ..textos import NOME_GRUPO, ausentes, textos_perfil

dash.register_page(__name__, path_template="/jogador/<id>", name="Perfil", title="Perfil · Filtro de Promessas")

ABAS = {  # as chaves são o parâmetro ?aba= da URL e não mudam; os rótulos são curtos para caber numa linha
    "visao": "Visão geral",
    "distribuicoes": "Onde ele está",
    "trajetoria": "Trajetória",
    "comparaveis": "Comparáveis",
    "cenarios": "Cenários",
    "nfl": "Desfecho na NFL",
}
# O que o nome não diz sozinho (no teste de aceitação, Speed Score foi confundido com o tempo das 40 jardas)
DICA_INDICADOR = {"speed_score": "40 jardas ajustada pelo peso"}
JARDAS_MARCO = 2000  # marco de produção usado no resumo dos comparáveis


def _num(x: float) -> str:
    return f"{x:,.0f}".replace(",", ".")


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
    aba = query.get("aba") or "visao"
    if aba not in ABAS:
        avisos_url.append(f"O link pedia a aba “{aba}”, que não existe; abrimos a visão geral.")
        aba = "visao"
    if id not in dados.ids_existentes():
        return html.Div([
            estado_vazio(f"Não há jogador com o código “{id}” na base.",
                         ["O código é ano-pick (ex.: 2024-4). ",
                          dcc.Link("Voltar ao ranking", href="/" + query_peso(peso)), " ou escolha um jogador:"]),
            dcc.Dropdown(labels=ROTULOS_DROPDOWN,
                         id="jg-busca", options=dados.opcoes_jogadores(), placeholder="Buscar jogador pelo nome"),
        ])
    return html.Div([
        dcc.Store(id="jg-id", data=id),
        html.Div(className="barra-acoes", children=[
            dcc.Link([icone("seta-esquerda"), "Ranking"], id="jg-voltar", href="/", className="voltar"),
            dcc.Dropdown(labels=ROTULOS_DROPDOWN,
                         id="jg-busca", options=dados.opcoes_jogadores(), placeholder="Buscar outro jogador",
                         className="busca"),
            dcc.Link(["Comparar com outros", icone("seta-direita")], id="jg-comparar", href="/comparar",
                     className="botao"),
        ]),
        avisos(avisos_url),
        carregando(html.Div(id="jg-cabecalho")),
        controle_peso("jg-peso", peso),
        carregando(html.Div(id="jg-textos")),
        dcc.Tabs(id="jg-aba", value=aba, className="subabas", children=[
            dcc.Tab(label=rotulo, value=chave, className="subaba", selected_className="subaba-ativa")
            for chave, rotulo in ABAS.items()]),
        carregando(html.Div(id="jg-conteudo", className="conteudo-aba")),
    ])


# ---------- conteúdo de cada subaba ----------
def _atalho_comparaveis(j, peso):
    """Resumo dos comparáveis na Visão geral. No teste de aceitação, 2 de 3 participantes não acharam a subaba
    Comparáveis (a 4ª); o resumo responde a pergunta mais comum e o link leva à subaba."""
    viz = modelos.comparaveis(j)
    if len(viz) < 3:
        return None
    acima = sum(x["jardas"] >= JARDAS_MARCO for x in viz)
    return html.Div(className="atalho painel", children=[
        html.P([f"Dos {len(viz)} WRs de 2010–2023 com perfil mais parecido, ",
                html.Strong(f"{acima} de {len(viz)}"),
                f" passaram de {_num(JARDAS_MARCO)} jardas nas 3 primeiras temporadas na NFL."]),
        dcc.Link(["Ver quem são", icone("seta-direita")], href=f"/jogador/{j['id']}" + query_peso(peso, aba="comparaveis"),
                 className="botao"),
    ])


def _medicao(i: dict, j: dict) -> html.Div:
    """Um indicador como pista: nome e origem, valor bruto, percentil na pista e o número. Sem dado, a pista fica
    vazia e carimbada com o motivo (não testou, sem dado universitário...), em vez de sumir ou virar zero."""
    k = i["id"]
    p = j[f"p_{k}"]
    falta = k in ausentes(j)
    apoio = (("atlético" if NOME_GRUPO[k] == "atletico" else "produção") + " · "
             + (DICA_INDICADOR[k] + " · " if k in DICA_INDICADOR else "") + i["origem"].lower())
    situacao = _situacao(k, j)
    return html.Div(className="medicao", children=[
        html.Div(className="nome", children=[html.B(i["nome"]), html.Span(apoio)]),
        html.Div(className="valor", children=["—" if falta else _valor(k, j),
                                              html.Small(situacao) if situacao != "medido" and not falta
                                              else None]),
        pista(None if falta else p, mediana=True,
              vazia=carimbo(ROTULO_STATUS.get(j[f"s_{k}"], "sem dado"), "ausente") if falta else None),
        html.Span("—" if p is None else round(p), className="num"),
    ])


def _visao(j, peso):
    return html.Div([_atalho_comparaveis(j, peso), html.Div(className="perfil-grade", children=[
        html.Div(className="painel", children=[
            html.H2("Medições", className="titulo-grafico"),
            html.P("Percentil de cada indicador entre os WRs draftados de 2010 a 2023 (idades invertidas: mais novo "
                   "é melhor). Traço = mediana do grupo.", className="nota-rodape"),
            html.Div(className="medicoes", children=[
                html.Div(className="medicao medicao-regua", children=[html.Span(), html.Span(), regua(), html.Span()]),
                *[_medicao(i, j) for i in INDICADORES]]),
        ]),
        html.Div(className="painel painel-radar", children=[
            html.H2("Perfil em radar", className="titulo-grafico"),
            html.P("Para fora = melhor. Pontilhado = mediana do grupo. Eixo sem dado interrompe a linha.",
                   className="nota-rodape"),
            dcc.Graph(figure=graficos.radar([j]), config=graficos.CONFIG),
        ]),
    ])])


def _distribuicoes(j, peso):
    ref = dados.referencia().to_dicts()
    return html.Div(className="painel", children=[
        html.H2(f"{j['nome']} entre os {len(ref)} WRs draftados de 2010 a 2023", className="titulo-grafico"),
        html.P("Cada ponto é um WR do grupo de comparação, no valor medido; o losango verde é este jogador; "
               "o pontilhado é a mediana. Passe o mouse para ver quem é cada ponto. Valores repetidos (altura em "
               "polegadas, idade inteira) formam pilhas comprimidas na vertical.", className="nota-rodape"),
        dcc.Graph(figure=graficos.distribuicoes(j), config=graficos.CONFIG),
    ])


def _trajetoria(j, peso):
    if not j["trajetoria"]:
        return estado_vazio("Sem temporadas universitárias na CFBD para este jogador.",
                            "Acontece com escolas fora da cobertura da CFBD (Divisão II, junior college). Por isso a "
                            "fatia das jardas e a idade de breakout ficam sem dado, e a nota usa o resto.")
    limiar = dados.meta()["limiar_breakout"]
    t = j["trajetoria"]
    resumo = (f"Breakout em {j['breakout_temporada']}, sua {next(n for n, s in enumerate(t, 1) if s['temporada'] == j['breakout_temporada'])}ª "
              f"temporada com estatística." if j["breakout_temporada"] else
              f"Nenhuma temporada com {round(limiar * 100)}% das jardas do time: a idade de breakout entra com a pior "
              "posição.")
    return html.Div(className="painel", children=[
        html.H2("Fatia das jardas aéreas do time, por temporada universitária", className="titulo-grafico"),
        html.P(f"Barra clara = temporada acima do limiar de breakout; escura = abaixo. {resumo} A nota usa a última temporada "
               "antes do Draft.", className="nota-rodape"),
        dcc.Graph(figure=graficos.trajetoria(j, limiar), config=graficos.CONFIG),
    ])


def _comparaveis(j, peso):
    viz = modelos.comparaveis(j)
    if len(viz) < 3:
        return estado_vazio("Poucos indicadores medidos para achar comparáveis.",
                            f"O modelo exige pelo menos {modelos.MIN_EIXOS} indicadores medidos em comum; "
                            f"{j['nome']} tem {j['n_medidos']}.")
    v = modelos.validacao_loo()
    nota = dados.validacao(PESO_BASE).filter(
        (pl.col("recorte") == "passados") & (pl.col("metrica") == "parcial_nota_desfecho_dado_pick")).row(0, named=True)
    ref = dados.referencia()
    mediana_grupo = float(ref.filter(ref["tem_desfecho"])["jardas"].median())
    jardas = sorted(x["jardas"] for x in viz)
    acima = sum(x >= JARDAS_MARCO for x in jardas)
    f = lambda m: f"{m['valor']:+.2f} (IC 95%: {m['ic95'][0]:+.2f} a {m['ic95'][1]:+.2f})".replace(".", ",")
    return html.Div([
        html.Div(className="painel", children=[
            html.H2(f"Os {len(viz)} WRs de 2010–2023 com perfil mais parecido, indicador a indicador",
                   className="titulo-grafico"),
            html.P(f"Vizinhos mais próximos (k-NN) nos 6 percentis, comparando só os indicadores medidos nos dois. "
                   f"Do mais ao menos parecido. {acima} de {len(viz)} passaram de {_num(JARDAS_MARCO)} jardas em 3 temporadas.",
                   className="nota-rodape"),
            dcc.Graph(figure=graficos.comparaveis(viz, j, mediana_grupo), config=graficos.CONFIG),
            html.Div(className="grade-mini", children=[
                mini_cartao(x, f"/jogador/{x['id']}" + query_peso(peso),
                            f"{_num(x['jardas'])} jardas · diferença média {x['distancia']:.0f} pts")
                for x in viz]),
        ]),
        html.Div(className="aviso", children=[
            html.Strong("Como ler: "),
            "é semelhança, não previsão. Testado deixando cada WR de 2010–2023 de fora e prevendo-o pela mediana dos "
            f"seus 10 vizinhos, o modelo tem correlação {f(v['spearman'])} com a produção real e, descontado o pick, "
            f"{f(v['parcial_pick'])}, em {v['parcial_pick']['n']} WRs. A nota composta (cenário base) tem "
            f"{f({'valor': nota['valor'], 'ic95': [nota['ic_min'], nota['ic_max']]})} descontado o pick: os intervalos "
            "se sobrepõem, então os comparáveis informam pelo menos tanto quanto a nota, e nenhum dos dois substitui "
            "o Draft.",
        ]),
    ])


def _cenarios(j, peso):
    notas = dados.notas_por_peso(j["id"]).to_dicts()
    validas = [r["nota"] for r in notas if r["nota"] is not None]
    variacao = max(validas) - min(validas) if validas else 0
    return html.Div(className="painel", children=[
        html.H2("Nota em cada cenário de peso atlético", className="titulo-grafico"),
        html.P(f"Entre 0% e 50% de peso atlético, a nota de {j['nome']} varia {variacao:.0f} pontos de percentil. "
               "Faixa clara = o que a nota seria se os testes não realizados tivessem qualquer resultado; ponto "
               "losango verde = cenário atual.", className="nota-rodape"),
        dcc.Graph(figure=graficos.cenarios_jogador(notas, peso), config=graficos.CONFIG),
    ])


def _nfl(j, peso):
    m = dados.meta()
    if not j["tem_desfecho"]:
        ultimo = m["ultima_temporada_completa"] - m["janela_nfl_temporadas"] + 1
        msg = ("Ainda sem 3 temporadas completas na NFL (classes depois de "
               f"{ultimo})." if j["ano"] > ultimo else "Sem identificador na base da NFL: desfecho indisponível.")
        return estado_vazio("Desfecho na NFL indisponível.", msg)
    medianas = dados.mediana_jardas_por_temporada(j["rodada"])
    return html.Div(className="painel", children=[
        html.H2("Jardas recebidas na temporada regular, nas 3 primeiras temporadas", className="titulo-grafico"),
        html.P(f"Total: {_num(j['jardas'])} jardas em {j['jogos']} jogos ({_num(j['alvos'])} alvos). Traço verde = "
               f"mediana dos WRs de {j['rodada']}ª rodada draftados de 2010 a 2023 na mesma temporada da carreira.",
               className="nota-rodape"),
        dcc.Graph(figure=graficos.desfecho_temporadas(j, medianas), config=graficos.CONFIG),
    ])


CONTEUDO = {"visao": _visao, "distribuicoes": _distribuicoes, "trajetoria": _trajetoria,
            "comparaveis": _comparaveis, "cenarios": _cenarios, "nfl": _nfl}


@callback(
    Output("jg-cabecalho", "children"), Output("jg-textos", "children"), Output("jg-conteudo", "children"),
    Output("jg-voltar", "href"),
    Output("jg-comparar", "href"),
    Output("url-atual", "data", allow_duplicate=True), Output("estado-global", "data", allow_duplicate=True),
    Input("jg-peso", "value"), Input("jg-aba", "value"), State("jg-id", "data"), State("estado-global", "data"),
    prevent_initial_call="initial_duplicate",
)
def atualizar(peso, aba, id_, estado):
    j = dados.jogador(id_, peso)
    m = dados.meta()
    ultimo = m["ultima_temporada_completa"] - m["janela_nfl_temporadas"] + 1
    textos = textos_perfil(j, peso=peso, jardas_vizinhos=dados.jardas_vizinhos_por_nota(j["nota"], peso, id_),
                           mediana_rodada=dados.mediana_jardas_rodada(j["rodada"]), ultimo_ano_com_desfecho=ultimo)
    cabecalho = html.Div([cartao_prospecto(j, peso), avisos(j["avisos"])])

    # "Voltar" devolve ao recorte em que o usuário estava, se for da mesma classe; senão, à classe do jogador.
    # O peso é o atual: o cenário vale em todas as rotas.
    estado = dict(estado or {})
    anterior = ler_ranking({k: v[0] for k, v in parse_qs((estado.get("ranking") or "").lstrip("?"),
                                                           keep_blank_values=True).items()}, dados.anos())
    f = replace(anterior, peso=peso) if anterior.ano == j["ano"] else FiltrosRanking(ano=j["ano"], peso=peso)
    estado.update(peso=peso, ranking=query_ranking(f))
    url = f"/jogador/{id_}" + query_peso(peso, aba=None if aba == "visao" else aba)
    return (cabecalho, caixa_textos(textos, faixa=True), CONTEUDO[aba](j, peso), "/" + estado["ranking"], "/comparar" + query_peso(peso, ids=id_),
            url, estado)


@callback(
    Output("navegar", "href", allow_duplicate=True),
    Input("jg-busca", "value"), State("estado-global", "data"),
    prevent_initial_call=True,
)
def trocar_jogador(id_, estado):
    if not id_:
        return no_update
    return f"/jogador/{id_}" + query_peso((estado or {}).get("peso", 20))
