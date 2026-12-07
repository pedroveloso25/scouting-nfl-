"""Ponto de entrada para servidor de produção (gunicorn), usado no deploy:

    gunicorn app.wsgi:server --bind 0.0.0.0:$PORT --workers 1 --threads 4

Carrega os dados antes de aceitar conexões: se falharem, o processo para com a mensagem de dados.py, em vez de
subir uma aplicação que quebra no primeiro clique. Um worker só, com threads: o DuckDB abre uma conexão por
processo, e os dados (~3 MB) cabem com folga na memória do plano gratuito.
"""

from .dados import meta

meta()

from .servidor import server  # noqa: E402  (depois de garantir os dados)

__all__ = ["server"]
