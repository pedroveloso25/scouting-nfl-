"""Cálculos caros e iguais para todos os visitantes, feitos uma vez e guardados em data/precalculo.json.

São dois: a validação do k-NN deixando um de fora (com bootstrap) e as posições do beeswarm do grupo de comparação.
No plano gratuito do Render (fração de CPU), calculá-los no boot deixava o servidor minutos sem responder, e o
health check derrubava a instância. Por isso o build do deploy roda `python -m app.precalculo` e a aplicação só
lê o arquivo. Localmente, se o arquivo faltar ou estiver velho, ele é gerado na primeira vez que for pedido.

O arquivo vale para um wr.json específico (hash do conteúdo) e para uma versão do cálculo: mudou qualquer um, ele
é refeito. Não é versionado (é derivado, como o filtro.duckdb).
"""

import hashlib
import json
import sys
from functools import lru_cache

from pipeline.banco import ARQ_JSON, RAIZ

ARQ = RAIZ / "data" / "precalculo.json"
VERSAO = 1  # suba ao mudar o algoritmo do k-NN ou do enxame


def _assinatura() -> str:
    return f"v{VERSAO}-{hashlib.sha1(ARQ_JSON.read_bytes()).hexdigest()[:16]}"


def gerar() -> dict:
    from . import dados, graficos, modelos  # import tardio: este módulo é lido pelos dois

    ref = dados.referencia().to_dicts()
    conteudo = {
        "assinatura": _assinatura(),
        "validacao_loo": modelos.calcular_validacao_loo(),
        "enxames": {k: list(graficos.calcular_enxame(k, ref)) for k in graficos.ESCALA},
    }
    ARQ.parent.mkdir(parents=True, exist_ok=True)
    tmp = ARQ.with_suffix(".tmp")
    tmp.write_text(json.dumps(conteudo, ensure_ascii=False), encoding="utf-8")
    tmp.replace(ARQ)
    return conteudo


@lru_cache
def carregar() -> dict:
    """O pré-cálculo válido para o wr.json atual, gerando-o se faltar ou estiver velho."""
    try:
        conteudo = json.loads(ARQ.read_text(encoding="utf-8"))
        if conteudo.get("assinatura") == _assinatura():
            return conteudo
    except (OSError, ValueError):
        pass
    return gerar()


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    c = gerar()
    print(f"Pré-cálculo gravado em {ARQ} ({c['assinatura']}): k-NN em {c['validacao_loo']['spearman']['n']} WRs, "
          f"{len(c['enxames'])} enxames")
