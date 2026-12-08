"""Aplicação Dash: layout global, menu com estado e sincronização da URL.

Como a URL acompanha o estado sem recarregar a página:
1. o callback principal de cada página grava em `url-atual` o caminho + query que descrevem a visão;
2. um callback no navegador (clientside) troca a URL com history.replaceState.
replaceState não dispara a navegação do Dash, então a página não é redesenhada a cada clique (o que tiraria
o foco do controle). Quando alguém cola o link em outra aba, o Dash entrega a query ao layout(**kwargs) da
página, que monta os controles a partir dela.

`estado-global` guarda o peso (vale em todas as rotas) e a última query do Ranking, para o menu "Ranking"
devolver o usuário ao recorte em que ele estava.
"""

import faulthandler
import sys
import threading
import traceback
from pathlib import Path

import dash
from dash import Dash, Input, Output, clientside_callback, dcc, html, set_props
from flask import g, request

from .estado import PESO_BASE, query_peso, rotulo_cenario

PASTA = Path(__file__).parent


def _erro_em_callback(erro: Exception) -> None:
    """Falha num callback não pode deixar a tela parada sem aviso: mostra uma faixa e registra no log."""
    traceback.print_exception(erro, file=sys.stderr)
    set_props("erro-global", {"children": html.Div(className="aviso aviso-erro", role="alert", children=[
        html.Strong("Algo deu errado ao atualizar esta visão. "),
        "O que está na tela pode não corresponder aos filtros. Recarregue a página; se persistir, ",
        dcc.Link("volte aos filtros padrão", href="/"), ".",
    ])})


app = Dash(
    "app", use_pages=True, pages_folder=str(PASTA / "pages"), assets_folder=str(PASTA / "assets"),
    title="Filtro de Promessas", suppress_callback_exceptions=True, on_error=_erro_em_callback,
)
server = app.server  # para servidores WSGI (gunicorn) no deploy
# Idioma declarado: leitores de tela e hifenização em português
app.index_string = app.index_string.replace("<html>", '<html lang="pt-BR">', 1)


LIMITE_LENTA_S = 20


@server.before_request
def _vigiar_requisicao():
    """Se uma requisição passar de LIMITE_LENTA_S, escreve no log a pilha de todas as threads: mostra a linha onde
    cada uma está parada. Foi como diagnosticamos callbacks que travavam só na hospedagem."""
    t = threading.Timer(LIMITE_LENTA_S, _requisicao_lenta, args=(request.method, request.path))
    t.daemon = True
    t.start()
    g.vigia = t


@server.teardown_request
def _fim_da_requisicao(_erro=None):
    t = g.pop("vigia", None)
    if t is not None:
        t.cancel()


def _requisicao_lenta(metodo: str, caminho: str) -> None:
    print(f"[lenta] {metodo} {caminho} passou de {LIMITE_LENTA_S} s; pilha de todas as threads:", file=sys.stderr,
          flush=True)
    faulthandler.dump_traceback(file=sys.stderr, all_threads=True)


@server.route("/saude")
def saude():
    """Health check do Render: responde sem passar pelo Dash nem pelo banco, para uma página lenta não derrubar a
    instância (o Render a reinicia se o health check demorar mais de 5 s)."""
    return "ok", 200, {"Content-Type": "text/plain; charset=utf-8", "Cache-Control": "no-store"}

MENU = [("nav-ranking", "Ranking", "/"), ("nav-comparar", "Comparar", "/comparar"),
        ("nav-validacao", "Validação", "/validacao"), ("nav-metodologia", "Metodologia", "/metodologia")]

app.layout = html.Div([
    dcc.Store(id="estado-global", storage_type="session", data={"peso": PESO_BASE, "ranking": None}),
    dcc.Store(id="url-atual"),
    dcc.Location(id="navegar", refresh="callback-nav"),
    html.Header(className="topo", children=html.Div(className="topo-inner", children=[
        html.Div(className="marca", children=[
            dcc.Link(["Filtro ", html.Span("de"), " Promessas"], href="/", className="titulo", id="nav-titulo",
                     title="Wide Receivers no NFL Draft, comparados aos WRs draftados de 2010 a 2023"),
        ]),
        html.Nav(className="abas", **{"aria-label": "Principal"},
                 children=[dcc.Link(rotulo, href=href, id=i) for i, rotulo, href in MENU]),
        html.Div(id="chip-cenario", className="topo-cenario", role="status"),
    ])),
    html.Main([html.Div(id="erro-global"), dash.page_container]),
    html.Footer(className="rodape", children=(
        "Projeto da disciplina Visualização de Dados (PSAE00218, UFPB). Dados: nflverse e College Football Data. "
        "Segunda opinião baseada em dados: não substitui vídeo, exames e entrevistas.")),
])


@app.callback(
    [Output(i, "href") for i, _, _ in MENU] + [Output("nav-titulo", "href"), Output("chip-cenario", "children")],
    Input("estado-global", "data"),
)
def menu(estado):
    estado = estado or {}
    peso = estado.get("peso", PESO_BASE)
    ranking = estado.get("ranking") or query_peso(peso)
    hrefs = ["/" + ranking, "/comparar" + query_peso(peso), "/validacao" + query_peso(peso), "/metodologia"]
    chip = [html.Span("Cenário"), html.Strong(f"{rotulo_cenario(peso)} · {peso}%")]
    return hrefs + [hrefs[0], chip]


@app.callback([Output(i, "className") for i, _, _ in MENU], Input("_pages_location", "pathname"))
def menu_ativo(caminho):
    """A aba do menu da página aberta fica marcada (o perfil de jogador pertence ao Ranking)."""
    caminho = caminho or "/"
    ativo = next((i for i, _, href in MENU[1:] if caminho.startswith(href)), MENU[0][0])
    return ["ativo" if i == ativo else "" for i, _, _ in MENU]


clientside_callback(
    """
    function(alvo) {
        // Só troca a URL se o alvo for da página aberta: um callback atrasado da página anterior não pode
        // reescrever o endereço depois que o usuário já navegou.
        if (!alvo) return window.dash_clientside.no_update;
        const caminho = alvo.split("?")[0];
        if (caminho === window.location.pathname && alvo !== window.location.pathname + window.location.search) {
            window.history.replaceState(window.history.state, "", alvo);
        }
        return window.dash_clientside.no_update;
    }
    """,
    Output("url-atual", "id"),
    Input("url-atual", "data"),
)
