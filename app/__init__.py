"""Filtro de Promessas — aplicação Dash (Etapa 3).

Limita as bibliotecas numéricas a uma thread ANTES de qualquer import delas (este arquivo roda primeiro).
Em hospedagem com cota de CPU (o plano gratuito do Render dá uma fração de um núcleo numa máquina com muitos),
Polars, DuckDB e o BLAS do NumPy abrem uma thread por núcleo da máquina; juntas, elas esgotam a cota em
milissegundos e o sistema pausa o processo inteiro, inclusive a thread que responde ao health check. Os dados
têm 3 MB: paralelismo não ajuda aqui. setdefault: quem quiser outro valor define a variável de ambiente.
"""

import os

for _var in ("POLARS_MAX_THREADS", "OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_var, "1")
