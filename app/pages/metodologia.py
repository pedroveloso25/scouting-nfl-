"""Rota /metodologia: fontes, definições dos indicadores, regras do texto dinâmico e limites declarados.

As tabelas vêm do banco (a mesma fundamentação que o pipeline usa) e de textos.LIMIARES (os mesmos números
que as regras usam): não há cópia manual que possa divergir do código.
"""

import dash
from dash import dcc, html

from .. import dados
from ..textos import LIMIARES

dash.register_page(__name__, path="/metodologia", name="Metodologia", title="Metodologia · Filtro de Promessas")


def _tabela(cabecalho: list[str], linhas: list[list]) -> html.Div:
    return html.Div(className="cartao tabela-rolagem", children=html.Table([
        html.Thead(html.Tr([html.Th(c) for c in cabecalho])),
        html.Tbody([html.Tr([html.Td(c) for c in linha]) for linha in linhas]),
    ]))


def layout(**_):
    m = dados.meta()
    ind = dados.indicadores()
    return html.Div(className="metodologia", children=[
        html.H2("Metodologia"),
        html.P(className="lead", children=(
            "Para quem: o Diretor de Scouting Universitário de uma franquia da NFL, que decide em quais Wide "
            "Receivers investir escolhas do Draft. O produto é uma segunda opinião baseada em dados, ao lado do "
            "trabalho de vídeo: ajuda a priorizar quem estudar a fundo e quem reavaliar quando a nota diverge do "
            "Draft. Ele não diz quem draftar.")),

        html.H3("Fontes"),
        html.Ul([html.Li(f) for f in m["fontes"]] + [html.Li(f"Dados gerados em {m['gerado_em']}.")]),

        html.H3("Indicadores"),
        html.P("Cada indicador vira percentil entre os WRs draftados de 2010 a 2023. Nas idades, menor é melhor, e o "
               "percentil é invertido. A nota composta é a média ponderada dos percentis disponíveis em cada bloco "
               "(atlético e produção), misturada pelo peso atlético do cenário e convertida de novo em percentil."),
        _tabela(["Indicador", "Bloco", "Origem", "Fonte", "Peso no bloco", "Justificativa"],
                [[i["nome"], "atlético" if i["grupo"] == "atletico" else "produção", i["origem"], i["fonte"],
                  f"{i['peso_no_grupo']:.0%}", i["justificativa_peso"]] for i in ind]),
        html.H4("Ficaram de fora"),
        _tabela(["Indicador", "Motivo"], dados.tabela("descartados").rows()),

        html.H3("Regras do texto dinâmico"),
        html.P("Os textos “O recorte”, “O que se destaca” e “Ação sugerida” são gerados por regras explícitas "
               "(app/textos.py), com estes limiares. Abaixo deles a aplicação não afirma nada."),
        _tabela(["Regra", "Limiar"], [[k, v] for k, v in LIMIARES.items()]),

        html.H3("O que persiste ao trocar de tela"),
        _tabela(["Filtro", "Comportamento", "Por quê"], [
            ["Peso atlético (cenário)", "Vale em todas as telas e aparece no topo", "É a hipótese de trabalho: trocar "
             "de tela não pode mudar a nota sem aviso"],
            ["Classe, nível da conferência, rodadas, mínimo de indicadores", "São do Ranking; voltam ao retornar a "
             "ele pelo menu ou pelo link “← Ranking”", "No perfil e na comparação, um filtro de grupo não teria efeito"],
            ["Jogadores em comparação", "Só na tela Comparar", "Seleção explícita do usuário"],
            ["Tudo acima", "Fica na URL: um link copiado reabre a mesma visão", "Permite compartilhar a análise"],
        ]),

        html.H3("Limites"),
        html.Ul([
            html.Li("A nota não vê lesões, entrevistas, vídeo, esquema, quarterback, força das defesas nem contexto do time."),
            html.Li("Pesos declarados, não estimados. A validação mostra que mais peso atlético piora a nota."),
            html.Li("Teste não realizado não é imputado: a nota usa o que foi medido e mostra a faixa possível. Quem "
                    "pula o teste não é aleatório (foi draftado mais tarde e produziu menos, em mediana)."),
            html.Li("2021 não teve Combine presencial: os testes desse ano são, provavelmente, de Pro Day."),
            html.Li("A idade de breakout é aproximada (idade inteira) e perde temporadas fora da CFBD (Divisão II, "
                    "junior college)."),
            html.Li("A fatia das jardas não ajusta pela força da conferência."),
            html.Li(f"Desfecho: jardas na temporada regular nas {m['janela_nfl_temporadas']} primeiras temporadas, "
                    "0 para quem não jogou. A janela mistura temporadas de 16 e 17 jogos."),
            html.Li("A ferramenta não avalia quem não foi draftado."),
        ]),
    ])
