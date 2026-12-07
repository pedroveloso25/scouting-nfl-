"""Comparáveis históricos: k vizinhos mais próximos (k-NN) nos 6 percentis.

Pergunta que responde (segunda metade da pergunta de decisão): "WRs com perfil parecido, indicador a
indicador, quanto produziram nas 3 primeiras temporadas?".

Distância: raiz da média dos quadrados das diferenças de percentil, só nos eixos medidos nos dois jogadores
(teste ausente não é imputado). Fica em "pontos de percentil": distância 10 = em média 10 pontos de diferença
por indicador. Exige MIN_EIXOS em comum, para dois jogadores com 2 indicadores parecidos não parecerem gêmeos.

Interpretação declarada: é semelhança, não previsão. A validação deixando um de fora (`validacao_loo`) mede o
quanto a mediana dos vizinhos ordena a produção real, para a tela poder dizer o quanto confiar nisso.
"""

from functools import lru_cache

import numpy as np

from pipeline.indicadores import IDS
from pipeline.validacao import com_intervalo, spearman, spearman_parcial

from . import dados

K = 10
MIN_EIXOS = 4


def _matriz(linhas: list[dict]) -> np.ndarray:
    return np.array([[np.nan if r[f"p_{k}"] is None else r[f"p_{k}"] for k in IDS] for r in linhas], dtype=float)


def distancias(alvo: np.ndarray, ref: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Distância RMS em pontos de percentil e número de eixos em comum, do alvo para cada linha de ref."""
    comum = ~np.isnan(ref) & ~np.isnan(alvo)
    dif2 = np.where(comum, (ref - alvo) ** 2, 0.0)
    n = comum.sum(axis=1)
    with np.errstate(invalid="ignore", divide="ignore"):
        d = np.sqrt(dif2.sum(axis=1) / n)
    d[n < MIN_EIXOS] = np.inf
    return d, n


@lru_cache
def _referencia() -> tuple[list[dict], np.ndarray]:
    ref = [r for r in dados.referencia().iter_rows(named=True) if r["tem_desfecho"]]
    return ref, _matriz(ref)


def comparaveis(j: dict, k: int = K) -> list[dict]:
    """Os k WRs do grupo 2010–2023 (com desfecho) mais parecidos com j, do mais ao menos parecido."""
    ref, m = _referencia()
    d, n = distancias(_matriz([j])[0], m)
    for i, r in enumerate(ref):
        if r["id"] == j["id"]:
            d[i] = np.inf  # o próprio jogador não é comparável de si mesmo
    ordem = [i for i in np.argsort(d, kind="stable")[:k] if np.isfinite(d[i])]
    return [{**ref[i], "distancia": float(d[i]), "eixos_comuns": int(n[i])} for i in ordem]


def validacao_loo() -> dict:
    """Resultado guardado em data/precalculo.json (gerado no build do deploy; ver app/precalculo.py)."""
    from .precalculo import carregar

    return carregar()["validacao_loo"]


def calcular_validacao_loo() -> dict:
    """Para cada WR do grupo: mediana das jardas dos k vizinhos (sem ele) × jardas reais.

    Reporta o Spearman bruto e o parcial descontando o pick, os mesmos números da tela de Validação para a
    nota, e assim a comparação é direta.
    """
    ref, m = _referencia()
    previsto, real, pick = [], [], []
    for i, r in enumerate(ref):
        d, _ = distancias(m[i], m)
        d[i] = np.inf
        viz = [x for x in np.argsort(d, kind="stable")[:K] if np.isfinite(d[x])]
        if len(viz) < K:
            continue
        previsto.append(np.median([ref[x]["jardas"] for x in viz]))
        real.append(r["jardas"])
        pick.append(r["pick"])
    p, y, pk = (np.array(v, dtype=float) for v in (previsto, real, pick))
    # Mesmo bootstrap da tela de Validação (1.000 reamostras, semente fixa). Os vizinhos não são recalculados
    # dentro de cada reamostra, então o intervalo é um pouco otimista; a Metodologia declara isso.
    return {"spearman": com_intervalo(spearman, p, y),
            "parcial_pick": com_intervalo(lambda a, b, c: spearman_parcial(a, b, -np.log(c)), p, y, pk)}
