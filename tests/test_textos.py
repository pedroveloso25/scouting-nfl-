"""Regras do texto dinâmico (Tabela 3.3): cada regra e cada caso-limite com jogadores sintéticos."""

from app.estado import FiltrosRanking
from app.textos import (
    AMOSTRA_MIN, FAIXA_LARGA, LIMIAR_EMPATE, VIZINHOS_MIN, textos_comparar, textos_perfil, textos_ranking,
)
from pipeline.indicadores import IDS

ROTULOS = {"power": "Power", "g5": "G5", "fcs": "FCS"}


def jog(id_="2026-1", nota=50.0, rodada=2, pick=40, faixa=None, pcts=None, ausente=(), **extra):
    pcts = pcts or {k: 50.0 for k in IDS}
    j = {"id": id_, "nome": f"Jogador {id_}", "nota": nota, "rodada": rodada, "pick": pick, "ano": 2026,
         "faixa_min": (faixa or (nota, nota))[0], "faixa_max": (faixa or (nota, nota))[1],
         "time_nfl": "XXX", "universidade": "U", "conferencia": "SEC", "tem_desfecho": False,
         "breakout_temporada": 2024, "fatia_temporada": 2025}
    for k in IDS:
        j[f"p_{k}"] = None if k in ausente else pcts.get(k, 50.0)
        j[f"s_{k}"] = "nao_testou" if k in ausente else "medido"
    return {**j, **extra}


def ranking(lista, f=None, **kw):
    f = f or FiltrosRanking(ano=2026)
    padrao = dict(rotulos_nivel=ROTULOS, n_sem_filtro={}, lista_base=lista, ultimo_ano_com_desfecho=2023)
    return textos_ranking(lista, f, **{**padrao, **kw})


def tudo(t):
    return " ".join(sum(t.values(), []))


def classe(notas, **kw):
    return [jog(f"2026-{i}", nota=n, pick=10 * i + 1, **kw) for i, n in enumerate(notas)]


# ---------- descrever ----------
def test_descreve_o_recorte_com_os_filtros_ativos():
    f = FiltrosRanking(ano=2021, peso=40, niveis=("power",), rodada_min=1, rodada_max=3, min_ind=4)
    t = ranking(classe([90, 80, 70, 60, 50]), f)
    d = t["descrever"][0]
    assert all(x in d for x in ["5 WRs", "2021", "Power", "rodadas 1 a 3", "4 de 6", "Atlético", "40%"])


def test_texto_muda_com_o_cenario():
    lista = classe([90, 80, 70, 60, 50])
    assert tudo(ranking(lista, FiltrosRanking(ano=2026, peso=0))) != tudo(ranking(lista, FiltrosRanking(ano=2026)))


# ---------- casos-limite ----------
def test_selecao_vazia_sugere_o_filtro_que_mais_libera():
    t = ranking([], n_sem_filtro={"rodadas": 3, "nível da conferência": 12})
    assert "Nenhum WR" in t["descrever"][0]
    assert "nível da conferência" in t["agir"][0] and "12" in t["agir"][0]
    assert t["destacar"] == []


def test_selecao_vazia_sem_filtro_que_resolva():
    t = ranking([], n_sem_filtro={"rodadas": 0})
    assert "filtros padrão" in t["agir"][0]


def test_amostra_pequena_nao_aponta_lider():
    t = ranking(classe([90, 20, 10][: AMOSTRA_MIN - 2]))
    assert "não apontamos líder" in tudo(t)
    assert "maior nota" not in tudo(t)


def test_empate_tecnico_no_topo():
    t = ranking(classe([80, 80 - (LIMIAR_EMPATE - 1), 60, 50, 40]))
    assert "tecnicamente empatados" in tudo(t)
    assert "maior nota" not in tudo(t)


def test_sem_empate_aponta_lider_com_a_diferenca():
    t = ranking(classe([90, 80, 70, 60, 50]))
    assert "maior nota" in tudo(t) and "10 pontos" in tudo(t)


def test_dado_ausente_com_faixa_larga_deixa_posicao_indefinida():
    lista = classe([90, 80, 70, 60, 50])
    lista[0] = jog("2026-0", nota=90, faixa=(90 - FAIXA_LARGA - 5, 95), ausente=("vertical",))
    t = ranking(lista)
    assert "não está definida" in tudo(t) and "salto vertical" in tudo(t)
    assert any("Pro Day" in a for a in t["agir"])


def test_dado_ausente_com_faixa_estreita_nao_vira_alerta():
    lista = classe([90, 80, 70, 60, 50])
    lista[0] = jog("2026-0", nota=90, faixa=(88, 92), ausente=("vertical",))
    assert "não está definida" not in tudo(ranking(lista))


# ---------- destacar e agir ----------
def test_divergencia_com_o_draft_recomenda_revisao_de_video():
    lista = classe([90, 80, 60, 50, 40])
    lista[1] = jog("2026-9", nota=80, rodada=4, pick=120)
    t = ranking(lista)
    assert "diverge do Draft" in tudo(t)
    assert "revisão de vídeo" in t["agir"][0] and "Jogador 2026-9" in t["agir"][0]


def test_sem_divergencia_diz_que_nao_ha_motivo_para_mudar():
    t = ranking(classe([90, 80, 70, 60, 50]))
    assert "mesma história" in t["agir"][0]


def test_cenario_diz_quem_entra_no_top10():
    base = classe(list(range(95, 35, -5)))  # 12 jogadores
    novo = base[:9] + [base[11]] + [base[9], base[10]]  # o último sobe para o top 10
    t = ranking(novo, FiltrosRanking(ano=2026, peso=40), lista_base=base)
    assert "entra no top 10" in tudo(t) and base[11]["nome"] in tudo(t)


# ---------- perfil ----------
def perfil(j, vizinhos=None, **kw):
    padrao = dict(peso=20, jardas_vizinhos=vizinhos if vizinhos is not None else [500.0] * 20,
                  mediana_rodada=(1000.0, 50), ultimo_ano_com_desfecho=2023)
    return textos_perfil(j, **{**padrao, **kw})


def test_perfil_amostra_pequena_de_vizinhos():
    t = perfil(jog(), vizinhos=[100.0] * (VIZINHOS_MIN - 1))
    assert "amostra pequena" in tudo(t)


def test_perfil_poucos_indicadores_nao_aponta_forte_nem_fraco():
    t = perfil(jog(ausente=("altura", "vertical", "speed_score", "fatia_jardas")))
    assert "não apontamos ponto forte" in tudo(t)


def test_perfil_um_indicador_no_bloco_nao_sustenta_perfil_desigual():
    pcts = {"altura": 95, "vertical": None, "speed_score": None, "fatia_jardas": 40, "breakout_idade": 40,
            "idade_draft": 40}
    t = perfil(jog(pcts=pcts, ausente=("vertical", "speed_score")))
    assert "sustentado por atleticismo" not in tudo(t)


def test_perfil_desigual_com_blocos_completos():
    pcts = {"altura": 90, "vertical": 90, "speed_score": 90, "fatia_jardas": 30, "breakout_idade": 30,
            "idade_draft": 30}
    assert "sustentado por atleticismo" in tudo(perfil(jog(pcts=pcts)))


def test_perfil_empate_entre_pontos_fortes_cita_os_dois():
    pcts = {k: 40.0 for k in IDS} | {"altura": 90.0, "vertical": 90.0 - (LIMIAR_EMPATE - 1)}
    t = perfil(jog(pcts=pcts))
    assert "**Altura** e **Salto vertical**" in tudo(t)


def test_perfil_classe_recente_sem_desfecho():
    assert "Ainda sem 3 temporadas" in tudo(perfil(jog()))


def test_perfil_primeira_rodada_com_nota_baixa():
    t = perfil(jog(nota=20, rodada=1, pick=8))
    assert any("O mercado viu algo" in a for a in t["agir"])


# ---------- comparar ----------
def test_comparar_pede_dois_jogadores():
    assert "2 a 4" in textos_comparar([jog()], peso=20)["descrever"][0]


def test_comparar_conta_indicadores_so_com_dado_nos_dois():
    a = jog("a", nota=80, pcts={k: 80.0 for k in IDS})
    b = jog("b", nota=60, pcts={k: 60.0 for k in IDS}, ausente=("vertical",))
    t = tudo(textos_comparar([a, b], peso=20))
    assert "Nos 5 indicadores" in t and "1 indicador fica fora" in t


# ---------- classes com desfecho conhecido ----------
def test_ranking_de_classe_antiga_nao_recomenda_revisao_de_video():
    lista = classe([90, 80, 60, 50, 40])
    lista[1] = jog("2026-9", nota=80, rodada=4, pick=120)
    t = ranking(lista, FiltrosRanking(ano=2015), ultimo_ano_com_desfecho=2023)
    assert "revisão de vídeo" not in tudo(t)
    assert "calibra" in t["agir"][0] and "Jogador 2026-9" in t["agir"][0]


def test_perfil_antigo_nota_alta_que_nao_se_confirmou():
    j = jog(nota=85, rodada=1, tem_desfecho=True, jardas=300, jogos=40, ano=2015)
    t = perfil(j, mediana_rodada=(2000.0, 60))
    assert len(t["agir"]) == 1 and "não se confirmou" in t["agir"][0]


def test_perfil_antigo_nota_baixa_que_produziu():
    j = jog(nota=10, rodada=5, tem_desfecho=True, jardas=3000, jogos=47, ano=2016)
    assert "nota baixa não se confirmou" in perfil(j, mediana_rodada=(200.0, 60))["agir"][0]


def test_perfil_antigo_com_rodada_de_amostra_pequena_nao_calibra():
    j = jog(nota=85, rodada=1, tem_desfecho=True, jardas=300, jogos=40, ano=2015)
    assert "Em retrospecto" not in tudo(perfil(j, mediana_rodada=(2000.0, VIZINHOS_MIN - 1)))


def test_validacao_avisa_que_classe_isolada_e_amostra_pequena():
    from app.textos import textos_validacao
    met = lambda v, lo, hi, n=442: {"valor": v, "ic_min": lo, "ic_max": hi, "n": n}
    m = {"passados.parcial_nota_desfecho_dado_pick": met(0.15, 0.07, 0.24),
         "passados.pick_x_desfecho": met(0.63, 0.58, 0.68), "passados.nota_x_desfecho": met(0.36, 0.27, 0.44),
         "passados_segunda_metade.parcial_nota_desfecho_dado_pick": met(0.11, -0.01, 0.23)}
    classes = [{"metrica": "nota_x_desfecho", "ic_min": lo, "n": 32} for lo in (0.1, -0.2, -0.3)]
    t = tudo(textos_validacao(m, 20, {0: 0.17, 20: 0.15}, classes))
    assert "1 de 3 classes" in t and "pequenas demais" in t
    assert "pode estar enfraquecendo" in t
