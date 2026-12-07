"""Pedaços de interface usados por mais de uma página."""

from dash import dcc, html

from .estado import CENARIOS, PESOS


def controle_peso(id_: str, valor: int) -> html.Div:
    opcoes = [{"label": f"{p}%" + (f" · {CENARIOS[p]}" if p in CENARIOS else ""), "value": p} for p in PESOS]
    return html.Div(className="controle controle-peso", children=[
        html.Label("Cenário: peso do perfil atlético na nota", htmlFor=id_),
        dcc.RadioItems(id=id_, options=opcoes, value=valor, className="segmentado", inline=True),
    ])


def caixa_textos(textos: dict) -> html.Div:
    """Os três papéis do texto dinâmico, sempre na mesma ordem e com o mesmo rótulo."""
    blocos = [("descrever", "O recorte"), ("destacar", "O que se destaca"), ("agir", "Ação sugerida")]
    return html.Div(className="textos", children=[
        html.Div(className=f"texto texto-{chave}", children=[
            html.Span(rotulo, className="texto-rotulo"),
            *[dcc.Markdown(frase, className="texto-frase") for frase in textos[chave]],
        ])
        for chave, rotulo in blocos if textos.get(chave)
    ])


def avisos(lista) -> html.Div | None:
    if not lista:
        return None
    return html.Div([html.Div(a, className="aviso", role="status") for a in lista])


def estado_vazio(titulo: str, sugestao: str | list) -> html.Div:
    return html.Div(className="vazio", role="status", children=[html.Strong(titulo), html.P(sugestao)])


def carregando(filho, id_: str | None = None) -> dcc.Loading:
    """Indicador visível enquanto o callback roda (exigência f: estado de carregamento)."""
    kw = {"id": id_} if id_ else {}
    return dcc.Loading(filho, type="circle", color="#2a78d6", delay_show=150, **kw)
