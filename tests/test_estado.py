"""URL <-> filtros: um link copiado tem de reabrir exatamente a mesma visão."""

from urllib.parse import parse_qs

import pytest

from app.estado import NIVEIS, PESO_BASE, FiltrosRanking, ler_ids, ler_ranking, query_ranking

ANOS = [2026, 2025, 2021, 2010]


def _ida_e_volta(f: FiltrosRanking) -> FiltrosRanking:
    q = {k: v[0] for k, v in parse_qs(query_ranking(f)[1:], keep_blank_values=True).items()}
    return ler_ranking(q, ANOS)


@pytest.mark.parametrize("f", [
    FiltrosRanking(ano=2026),
    FiltrosRanking(ano=2021, peso=40, niveis=("power",), rodada_min=1, rodada_max=3, min_ind=4),
    FiltrosRanking(ano=2010, peso=0, niveis=("g5", "fcs"), rodada_min=7, rodada_max=7),
    FiltrosRanking(ano=2025, niveis=()),  # nenhum nível marcado: recorte vazio, não "todos"
    FiltrosRanking(ano=2021, vista="cenarios"),
])
def test_url_reabre_a_mesma_visao(f):
    assert _ida_e_volta(f) == f


def test_sem_parametros_usa_padrao_sem_aviso():
    f = ler_ranking({}, ANOS)
    assert (f.ano, f.peso, f.niveis, f.min_ind) == (2026, PESO_BASE, tuple(NIVEIS), 0)
    assert f.avisos == ()


@pytest.mark.parametrize("query", [
    {"peso": "33"}, {"peso": "abc"}, {"ano": "1999"}, {"rodadas": "5-2"}, {"rodadas": "x"}, {"min_ind": "9"},
    {"niveis": "power,xyz"}, {"vista": "pizza"},
])
def test_parametro_invalido_nao_quebra_e_avisa(query):
    f = ler_ranking(query, ANOS)
    assert f.avisos  # o usuário fica sabendo que a visão não é a que o link pedia
    assert f.peso in (0, 10, 20, 30, 40, 50)


def test_mesma_visao_gera_a_mesma_url():
    a = ler_ranking({"ano": "2021", "niveis": "fcs,power"}, ANOS)
    b = ler_ranking({"ano": "2021", "niveis": "power,fcs"}, ANOS)
    assert query_ranking(a) == query_ranking(b)


def test_ids_da_comparacao_sem_repetidos_inexistentes_ou_excesso():
    avisos = []
    ids = ler_ids({"ids": "a,b,a,zz,c,d,e"}, {"a", "b", "c", "d", "e"}, avisos)
    assert ids == ["a", "b", "c", "d"] and len(avisos) == 2


def test_filtros_ativos_listam_o_que_afrouxar():
    f = FiltrosRanking(ano=2026, niveis=("fcs",), rodada_min=7, rodada_max=7, min_ind=6)
    assert set(f.ativos()) == {"nível da conferência", "rodadas", "mínimo de indicadores medidos"}
    assert FiltrosRanking(ano=2026).ativos() == {}
