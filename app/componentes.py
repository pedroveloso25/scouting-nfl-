"""Pedaços de interface usados por mais de uma página."""

from dash import dcc, html

from . import imagens
from .estado import CENARIOS, PESOS


def controle_peso(id_: str, valor: int) -> html.Div:
    opcoes = [{"label": f"{p}%" + (f" · {CENARIOS[p]}" if p in CENARIOS else ""), "value": p} for p in PESOS]
    # Rótulo com "Combine": no teste de aceitação, 2 de 3 participantes procuraram o peso do Combine e não o
    # reconheceram em "peso do perfil atlético".
    return html.Div(className="controle controle-peso", children=[
        html.Label("Cenário: peso do Combine (perfil atlético) na nota", htmlFor=id_),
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


def _logo(src: str | None, alt: str, classe: str = "logo") -> html.Img | None:
    return html.Img(src=src, alt=alt, className=classe, title=alt) if src else None


def cartao_prospecto(j: dict, peso: int) -> html.Div:
    """Cabeçalho do perfil: foto, time da NFL, universidade, Draft e a nota em destaque. A cor do time entra só
    como faixa de acento; o texto continua nas cores neutras (legibilidade não depende do time)."""
    t = imagens.time(j["time_sigla"])
    e = imagens.escola(j["escola_id"], j["universidade"])
    amp = (j["faixa_max"] or 0) - (j["faixa_min"] or 0)
    return html.Div(className="cartao-prospecto", style={"--cor-time": t["cor"] or "#52514e"}, children=[
        html.Img(src=imagens.foto(j), alt="", className="foto-grande"),
        html.Div(className="ident", children=[
            html.H2(j["nome"]),
            html.Div(className="ident-linha", children=[
                _logo(t["logo"], t["nome"]),
                html.Span([html.Strong(t["nome"]), f" · Draft {j['ano']}, rodada {j['rodada']}, pick {j['pick']}"]),
            ]),
            html.Div(className="ident-linha", children=[
                _logo(e["logo"], e["escola"]),
                html.Span([e["escola"]] + ([f" · {j['conferencia']}"] if j["conferencia"] else [])),
            ]),
            html.Div(f"Ranking pré-Draft da CFBD: {j['ranking_pre_draft']}º", className="nota-rodape")
            if j["ranking_pre_draft"] else None,
        ]),
        html.Div(className="nota-cartao", children=[
            html.Span(f"Percentil composto ({peso}% atlético)", className="nota-rodape"),
            html.Div(round(j["nota"]), className="destaque-numero"),
            html.Span(f"supera {round(j['nota'])}% dos WRs draftados de 2010 a 2023; não é previsão de carreira",
                      className="nota-rodape"),
            html.Span([html.Strong(f"Faixa possível: {round(j['faixa_min'])} a {round(j['faixa_max'])}"),
                       " (se os testes que ele não fez tivessem qualquer resultado)"] if amp >= 1
                      else "todos os indicadores usados medidos", className="nota-faixa"),
        ]),
    ])


def mini_cartao(j: dict, href: str, extra: list | str | None = None, cor: str | None = None) -> dcc.Link:
    """Foto + nome + time, clicável. Usado nos comparáveis e na comparação."""
    t = imagens.time(j["time_sigla"])
    return dcc.Link(href=href, className="mini-cartao", style={"--cor-serie": cor} if cor else None, children=[
        html.Img(src=imagens.foto(j), alt="", className="foto-mini"),
        html.Div([
            html.Strong(j["nome"]),
            html.Div(className="ident-linha pequeno", children=[
                _logo(t["logo"], t["nome"], "logo-mini"), f"{j['ano']}, pick {j['pick']}"]),
            html.Div(extra, className="nota-rodape") if extra else None,
        ]),
    ])
