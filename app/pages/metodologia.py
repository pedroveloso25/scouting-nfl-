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
    return html.Div(className="painel tabela-rolagem", children=html.Table([
        html.Thead(html.Tr([html.Th(c) for c in cabecalho])),
        html.Tbody([html.Tr([html.Td(c) for c in linha]) for linha in linhas]),
    ]))


def layout(**_):
    m = dados.meta()
    ind = dados.indicadores()
    return html.Div(className="metodologia", children=[
        html.H1("Metodologia"),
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
             "ele pelo menu ou pelo link “Ranking” do perfil", "No perfil e na comparação, um filtro de grupo não teria efeito"],
            ["Jogadores em comparação", "Só na tela Comparar", "Seleção explícita do usuário"],
            ["Tudo acima", "Fica na URL: um link copiado reabre a mesma visão", "Permite compartilhar a análise"],
        ]),

        html.H3("Gráficos e a pergunta que cada um responde"),
        _tabela(["Tela", "Gráfico", "Pergunta do Diretor", "Por que esta forma"], [
            ["Ranking", "Pistas de 0 a 100 com faixa", "Quem tem o melhor perfil na classe, e o quanto a ordem depende "
             "dos testes não realizados?", "Comparar magnitudes numa lista ordenada, todas partindo do zero na mesma "
             "régua; a faixa hachurada mostra a incerteza sem esconder a nota, e o carimbo marca a nota acima do Draft"],
            ["Ranking", "Bump chart dos cenários", "Quem entra e quem sai do topo quando o peso do Combine muda?",
             "Mostra a mudança de posição entre os 6 cenários de uma vez, em vez de 6 rankings lado a lado"],
            ["Ranking", "Slope chart nota × Draft", "Onde a nota discorda do mercado?",
             "Duas ordens do mesmo grupo; linhas que cruzam muito são as divergências"],
            ["Perfil", "Medições em pista", "Quanto vale cada indicador, e qual não foi medido?",
             "A mesma régua de 0 a 100 do ranking, uma por indicador, com o valor bruto ao lado; teste ausente fica "
             "carimbado na pista em vez de virar zero"],
            ["Perfil", "Radar de percentis", "Onde ele está, eixo a eixo?", "Seis medidas na mesma escala (percentil); "
             "eixo sem dado interrompe a linha"],
            ["Perfil", "Beeswarm em múltiplos pequenos", "O que o percentil quer dizer em valores reais (segundos, "
             "polegadas, %)?", "Mostra o jogador sobre a distribuição inteira, com cada WR do grupo identificável"],
            ["Perfil", "Barras da trajetória", "Quando ele passou a dominar o ataque?",
             "Temporadas discretas; o limiar de breakout como linha de referência"],
            ["Perfil", "Pontos dos comparáveis", "Jogadores parecidos, quanto produziram?",
             "Dispersão grande: mostrar cada vizinho evita que uma média esconda a variação"],
            ["Perfil", "Linha por cenário", "A posição dele depende da hipótese sobre o Combine?",
             "Seis cenários ordenados; a faixa mostra a incerteza por teste ausente"],
            ["Validação", "Calibração por decil", "Quem tem nota alta produziu mais, comparado ao pick?",
             "Dois painéis no mesmo eixo; mediana e metade central em vez de uma nuvem de 442 pontos"],
            ["Validação", "Múltiplos pequenos por classe", "O sinal é estável no tempo?",
             "Um ponto com IC por classe; mostra que classes isoladas são amostras pequenas"],
        ]),

        html.H3("Comparáveis históricos (k vizinhos mais próximos)"),
        html.P("Para cada jogador, os 10 WRs de 2010–2023 com os percentis mais parecidos. A distância é a raiz da média "
               "dos quadrados das diferenças de percentil, só nos indicadores medidos nos dois (teste ausente não é "
               "imputado), e exige ao menos 4 indicadores em comum. Validação: cada WR do grupo é deixado de fora e "
               "“previsto” pela mediana das jardas dos seus 10 vizinhos; a correlação com a produção real aparece na aba "
               "Comparáveis. Limites: o intervalo de confiança não refaz a busca de vizinhos a cada reamostra (é um pouco "
               "otimista), e os WRs com menos de 4 indicadores ficam fora dessa validação. É semelhança, não previsão."),

        html.H3("Imagens"),
        html.P("Fotos dos jogadores: NFL.com, via nflverse (load_players), ligadas pelo gsis_id. Logos e cores dos times "
               "da NFL: ESPN, via nflverse (load_teams). Logos das universidades: College Football Data API (/teams), "
               "ligados pelo ID da escola. Uso acadêmico e não comercial, sem afiliação com a NFL, os times, a ESPN ou a "
               "CFBD. As imagens não são versionadas no repositório; `python -m pipeline.imagens` as baixa."),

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
