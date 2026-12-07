"""Ponto de entrada para servidor de produção (gunicorn), usado no deploy:

    gunicorn app.wsgi:server --bind 0.0.0.0:$PORT --workers 1 --threads 4

Carrega os dados e faz os cálculos caros antes de aceitar conexões: se os dados falharem, o processo para com a
mensagem de dados.py, em vez de subir uma aplicação que quebra no primeiro clique. Um worker só, com threads: o DuckDB abre uma conexão por
processo, e os dados (~3 MB) cabem com folga na memória do plano gratuito.
"""

from .dados import meta, referencia

meta()

from . import graficos, modelos  # noqa: E402  (depois de garantir os dados)
from .servidor import server  # noqa: E402

# Aquecimento: o que é caro e igual para todos os visitantes é calculado aqui, no boot, e não no primeiro clique.
# No plano gratuito do Render (fração de CPU), a validação do k-NN (~4 s de CPU local) e as posições do beeswarm
# (~4 s) viravam minutos de espera para quem abrisse essas abas primeiro.
modelos.validacao_loo()
_ref = referencia().to_dicts()
for _k in graficos.ESCALA:
    graficos._enxame_referencia(_k, _ref)

__all__ = ["server"]
