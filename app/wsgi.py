"""Ponto de entrada para servidor de produção (gunicorn), usado no deploy:

    gunicorn app.wsgi:server --bind 0.0.0.0:$PORT --workers 1 --threads 8

Carrega os dados e o pré-cálculo antes de aceitar conexões: se os dados falharem, o processo para com a mensagem
de dados.py, em vez de subir uma aplicação que quebra no primeiro clique. Um worker só, com threads: o DuckDB abre uma conexão por
processo, e os dados (~3 MB) cabem com folga na memória do plano gratuito.
"""

from .dados import meta

meta()

from .precalculo import carregar  # noqa: E402
from .servidor import server  # noqa: E402

# Lê os cálculos caros feitos no build (app/precalculo.py). Se o arquivo faltar, gera aqui: mais lento, mas certo.
carregar()

# Carrega o Plotly inteiro agora, numa thread só, e não no primeiro clique (ver graficos.aquecer).
from .graficos import aquecer  # noqa: E402

aquecer()

__all__ = ["server"]
