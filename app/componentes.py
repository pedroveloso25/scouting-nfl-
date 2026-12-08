"""Pedaços de interface usados por mais de uma página."""

from dash import dcc, html

from . import imagens
from .estado import CENARIOS, PESOS
from .tema import CAMPO_CLARO, SERIES, TRACOS


# Como cada situação de indicador aparece na tela (perfil e comparação)
ROTULO_STATUS = {
    "medido": "medido", "pro_day_2021": "Pro Day (2021)", "nao_testou": "não testou",
    "sem_combine": "não testou (não foi ao Combine)", "altura_listada": "listada pela CFBD",
    "sem_dados_cfbd": "sem dado universitário", "ultimo_ano_anterior": "último ano anterior",
    "nao_atingiu": "não atingiu 20% das jardas", "sem_dado": "sem dado",
}


# Textos dos seletores do Dash (o padrão vem em inglês)
ROTULOS_DROPDOWN = {
    "select_all": "Selecionar todos", "deselect_all": "Limpar seleção", "selected_count": "{num_selected} selecionados",
    "search": "Buscar", "clear_search": "Limpar busca", "clear_selection": "Limpar seleção",
    "no_options_found": "Nada encontrado",
}


def controle_peso(id_: str, valor: int) -> html.Div:
    """A faixa de cenário: o controle que muda a nota em todas as telas. Rótulo com "Combine": no teste de
    aceitação, 2 de 3 participantes procuraram o peso do Combine e não o reconheceram em "perfil atlético"."""
    opcoes = [{"label": f"{p}%" + (f" · {CENARIOS[p]}" if p in CENARIOS else ""), "value": p} for p in PESOS]
    return html.Div(className="faixa-cenario", children=[
        html.Label("Cenário: peso do Combine na nota", htmlFor=id_),
        dcc.RadioItems(id=id_, options=opcoes, value=valor, className="segmentado", inline=True),
    ])


def caixa_textos(textos: dict, faixa: bool = False) -> html.Div:
    """Os três papéis do texto dinâmico. A ação sugerida vem primeiro e maior: é a conclusão que o Diretor
    procura; os destaques viram itens curtos; o recorte fecha como contexto. `faixa=True` deita os três lado a
    lado (perfil e comparação); sem ela, empilha (painel lateral do ranking)."""
    blocos = []
    if textos.get("agir"):
        blocos.append(html.Div(className="leitura-bloco leitura-agir", children=[
            html.Span("Ação sugerida", className="rotulo"),
            *[dcc.Markdown(f, className="texto-frase") for f in textos["agir"]]]))
    if textos.get("destacar"):
        blocos.append(html.Div(className="leitura-bloco leitura-destacar", children=[
            html.Span("O que se destaca", className="rotulo"),
            html.Ul([html.Li(dcc.Markdown(f, className="texto-frase")) for f in textos["destacar"]])]))
    if textos.get("descrever"):
        blocos.append(html.Div(className="leitura-bloco leitura-descrever", children=[
            html.Span("O recorte", className="rotulo"),
            *[dcc.Markdown(f, className="texto-frase") for f in textos["descrever"]]]))
    return html.Div(className="leitura leitura-faixa" if faixa else "leitura", children=blocos)


def icone(nome: str) -> html.Span:
    """Ícone de traço único (app/assets/icones/<nome>.svg), pintado na cor do texto por máscara CSS."""
    return html.Span(className=f"icone icone-{nome}", **{"aria-hidden": "true"})


def acao_curta(textos: dict) -> html.Div | None:
    """Só a ação sugerida, para ficar logo abaixo do título quando a leitura completa desce para depois da lista
    (celular e tablet)."""
    if not textos.get("agir"):
        return None
    return html.Div(className="leitura-bloco leitura-agir", children=[
        html.Span("Ação sugerida", className="rotulo"),
        *[dcc.Markdown(f, className="texto-frase") for f in textos["agir"]]])


def avisos(lista) -> html.Div | None:
    if not lista:
        return None
    return html.Div([html.Div(a, className="aviso", role="status") for a in lista])


def estado_vazio(titulo: str, sugestao: str | list) -> html.Div:
    return html.Div(className="vazio", role="status", children=[html.Strong(titulo), html.P(sugestao)])


def carregando(filho, id_: str | None = None) -> dcc.Loading:
    """Indicador visível enquanto o callback roda (exigência f: estado de carregamento)."""
    kw = {"id": id_} if id_ else {}
    return dcc.Loading(filho, type="circle", color=CAMPO_CLARO, delay_show=150, **kw)


def carimbo(texto: str, tipo: str = "") -> html.Span:
    """Estado carimbado no lugar do dado: nada some, o estado aparece onde o valor estaria."""
    return html.Span(texto, className=f"carimbo carimbo-{tipo}" if tipo else "carimbo")


def pista(valor: float | None, faixa: tuple[float | None, float | None] | None = None, mediana: bool = True,
          vazia: html.Span | None = None) -> html.Div:
    """A pista cronometrada: régua de 0 a 100 com marca a cada 10, faixa possível hachurada e a barra da nota
    partindo do zero. Sem valor, a pista fica vazia e carimbada."""
    filhos = []
    if faixa and faixa[0] is not None and faixa[1] is not None and faixa[1] - faixa[0] >= 1:
        filhos.append(html.Span(className="faixa", style={"left": f"{faixa[0]:.1f}%",
                                                         "width": f"{faixa[1] - faixa[0]:.1f}%"}))
    if mediana:
        filhos.append(html.Span(className="mediana"))
    if valor is not None:
        filhos.append(html.Span(className="barra", style={"width": f"{max(valor, 0.6):.1f}%"}))
    elif vazia is not None:
        filhos.append(html.Span(vazia, className="vazia"))
    rotulo = "sem dado" if valor is None else f"percentil {round(valor)}" + (
        f", faixa possível de {round(faixa[0])} a {round(faixa[1])}" if faixa and faixa[0] is not None
        and faixa[1] - faixa[0] >= 1 else "")
    return html.Div(filhos, className="pista", role="img", **{"aria-label": rotulo})


def regua(marcas=(0, 25, 50, 75, 100)) -> html.Div:
    """Rótulos da escala 0–100 das pistas, alinhados à coluna da pista."""
    return html.Div(className="regua", **{"aria-hidden": "true"},
                    children=[html.Span(str(v), style={"left": f"{v}%"}) for v in marcas])


def pistas_comparadas(js: list[dict], indicadores: list[dict], ausentes, rotulo_status: dict) -> html.Div:
    """A ficha de medição lado a lado: para cada indicador, uma pista por jogador, na cor da série dele, com o
    número à direita; teste ausente fica carimbado na pista."""
    def linha(k, j, valor, falta_rotulo=None):
        return html.Div(className="cmp-linha", style={"--cor-serie": SERIES[k]}, children=[
            html.Span(className="amostra tracejada" if TRACOS[k] == "dash" else "amostra"),
            html.Span(j["nome"], className="cmp-jogador"),
            pista(valor, mediana=True, vazia=carimbo(falta_rotulo, "ausente") if falta_rotulo else None),
            html.Span("—" if valor is None else round(valor), className="num"),
        ])

    blocos = [html.Div(className="cmp-indicador", children=[
        html.Div(className="cmp-nome", children=[html.B("Nota composta"), regua()]),
        *[linha(k, j, j["nota"]) for k, j in enumerate(js)]])]
    for i in indicadores:
        blocos.append(html.Div(className="cmp-indicador", children=[
            html.Div(className="cmp-nome", children=[html.B(i["nome"])]),
            *[linha(k, j, j[f"p_{i['id']}"],
                    rotulo_status.get(j[f"s_{i['id']}"], "sem dado") if i["id"] in ausentes(j) else None)
              for k, j in enumerate(js)]]))
    return html.Div(className="comparacao-pistas", children=blocos)


def _logo(src: str | None, alt: str, classe: str = "logo") -> html.Img | None:
    return html.Img(src=src, alt=alt, className=classe, title=alt) if src else None


def cartao_prospecto(j: dict, peso: int) -> html.Div:
    """Cabeçalho do perfil: a ficha de medição. Foto sobre um campo na cor do time, nome em caixa alta, Draft e
    universidade, e a nota como numeral de placar com a pista da faixa logo abaixo. A cor do time é só campo e
    filete; o texto fica nas cores do sistema (legibilidade não depende do time)."""
    t = imagens.time(j["time_sigla"])
    e = imagens.escola(j["escola_id"], j["universidade"])
    amp = (j["faixa_max"] or 0) - (j["faixa_min"] or 0)
    return html.Div(className="cartao-prospecto", style={"--cor-time": t["cor"] or "#3d5d8c"}, children=[
        html.Img(src=imagens.foto(j), alt="", className="foto-grande"),
        html.Div(className="ident", children=[
            html.H1(j["nome"]),
            html.Div(className="ident-linha", children=[
                _logo(t["logo"], t["nome"]),
                html.Span([html.Strong(t["nome"]), f" · Draft {j['ano']}, rodada {j['rodada']}, pick {j['pick']}"]),
            ]),
            html.Div(className="ident-linha", children=[
                _logo(e["logo"], e["escola"]),
                html.Span([e["escola"]] + ([f" · {j['conferencia']}"] if j["conferencia"] else [])),
            ]),
            html.Div(f"Ranking pré-Draft da CFBD: {j['ranking_pre_draft']}º", className="ident-linha pequeno")
            if j["ranking_pre_draft"] else None,
        ]),
        html.Div(className="nota-cartao", children=[
            html.Span(f"Nota · {peso}% Combine", className="rotulo"),
            html.Div(round(j["nota"]), className="destaque-numero"),
            pista(j["nota"], (j["faixa_min"], j["faixa_max"])),
            html.Span(f"Supera {round(j['nota'])}% dos WRs draftados de 2010 a 2023; não é previsão de carreira.",
                      className="nota-faixa"),
            html.Span([html.Strong(f"Faixa possível: {round(j['faixa_min'])} a {round(j['faixa_max'])}"),
                       " (se os testes que ele não fez tivessem qualquer resultado)"] if amp >= 1
                      else "Todos os indicadores usados foram medidos.", className="nota-faixa"),
        ]),
    ])


def mini_cartao(j: dict, href: str, extra: list | str | None = None, cor: str | None = None,
                tracejada: bool = False) -> dcc.Link:
    """Foto + nome + time, clicável. Na comparação, a amostra de cor identifica a série do jogador nos gráficos."""
    t = imagens.time(j["time_sigla"])
    amostra = html.Span(className="amostra tracejada" if tracejada else "amostra") if cor else None
    return dcc.Link(href=href, className="mini-cartao", style={"--cor-serie": cor} if cor else None, children=[
        html.Img(src=imagens.foto(j), alt="", className="foto-mini"),
        html.Div([
            html.Strong([amostra, j["nome"]]),
            html.Div(className="ident-linha pequeno", children=[
                _logo(t["logo"], t["nome"], "logo-mini"), f"{j['ano']}, pick {j['pick']}"]),
            html.Div(extra, className="nota-rodape") if extra else None,
        ]),
    ])
