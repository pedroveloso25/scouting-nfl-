"""Acesso aos dados: consultas parametrizadas ao DuckDB gerado pelo pipeline.

Toda consulta usa parâmetros (?), nunca texto do usuário colado no SQL. As páginas não escrevem SQL: pedem
DataFrames prontos a este módulo. Se o banco faltar, ele é reconstruído a partir do wr.json versionado; se
o wr.json também faltar, a aplicação para com uma mensagem dizendo como gerar os dados.
"""

import json
import threading
from functools import lru_cache

import duckdb
import polars as pl

from pipeline.banco import ARQ_DB, ARQ_JSON, NIVEIS, construir

from .estado import FiltrosRanking


class DadosIndisponiveis(RuntimeError):
    pass


_trava = threading.Lock()
_con: duckdb.DuckDBPyConnection | None = None


def _conexao() -> duckdb.DuckDBPyConnection:
    global _con
    with _trava:
        if _con is None:
            if not ARQ_JSON.exists():
                raise DadosIndisponiveis(
                    f"Não encontrei {ARQ_JSON.name}. Gere os dados com `uv run python -m pipeline` "
                    "(precisa de CFBD_API_KEY no .env) ou restaure web/data/wr.json do repositório.")
            try:
                if not ARQ_DB.exists() or ARQ_DB.stat().st_mtime < ARQ_JSON.stat().st_mtime:
                    construir(ARQ_JSON, ARQ_DB)
                # Uma thread: ver app/__init__.py (cota de CPU na hospedagem)
                _con = duckdb.connect(str(ARQ_DB), read_only=True, config={"threads": 1})
            except (json.JSONDecodeError, KeyError, TypeError) as erro:
                raise DadosIndisponiveis(
                    f"{ARQ_JSON.name} está corrompido ou num formato antigo ({type(erro).__name__}: {erro}). "
                    "Restaure-o do repositório (git checkout -- web/data/wr.json) ou gere de novo com "
                    "`uv run python -m pipeline`.") from erro
            except (duckdb.Error, OSError) as erro:
                raise DadosIndisponiveis(
                    f"Não consegui criar ou abrir {ARQ_DB} ({erro}). Apague o arquivo e suba a aplicação de novo; "
                    "ele é recriado a partir do wr.json.") from erro
        return _con


_INTEIROS = {"tinyint", "smallint", "integer", "bigint", "hugeint", "utinyint", "usmallint", "uinteger", "ubigint"}


def _tipo_polars(t) -> pl.DataType | None:
    """Tipo Polars equivalente ao do DuckDB; None deixa o Polars inferir (structs)."""
    if t.id in _INTEIROS:
        return pl.Int64
    if t.id in ("double", "float", "decimal"):
        return pl.Float64
    if t.id == "varchar":
        return pl.Utf8
    if t.id == "boolean":
        return pl.Boolean
    if t.id == "list":
        filho = _tipo_polars(t.child)
        return pl.List(filho) if filho is not None else None
    return None


def _sql(consulta: str, params: list | None = None) -> pl.DataFrame:
    """Resultado da consulta como DataFrame, montado a partir de linhas Python.

    Não usa `.pl()` (exportação Arrow do DuckDB para o Polars): no Render, essa chamada travava dentro do código
    nativo, sem erro (a pilha registrada pelo vigia de requisições lentas parava em `_relation.py ... in pl`);
    consultas de uma linha passavam. Não reproduzia localmente nem em container. Com no máximo alguns
    milhares de linhas, montar pelas linhas custa milissegundos e não depende de threads nativas.
    """
    # cursor() por consulta: a conexão do DuckDB não deve ser compartilhada entre threads do servidor
    rel = _conexao().cursor().sql(consulta, params=params or None)
    colunas, tipos = rel.columns, [_tipo_polars(t) for t in rel.types]
    linhas = rel.fetchall()
    df = pl.DataFrame(linhas, schema=colunas, orient="row", infer_schema_length=None)
    return df.with_columns(pl.col(c).cast(t) for c, t in zip(colunas, tipos) if t is not None and df[c].dtype != t)


# ---------- tabelas pequenas e estáveis: lidas uma vez ----------
@lru_cache
def meta() -> dict:
    return {k: json.loads(v) for k, v in _sql("SELECT chave, valor FROM meta").iter_rows()}


@lru_cache
def indicadores() -> list[dict]:
    return _sql("SELECT * FROM indicadores").to_dicts()


@lru_cache
def anos() -> list[int]:
    return _sql("SELECT DISTINCT ano FROM jogadores ORDER BY ano DESC")["ano"].to_list()


@lru_cache
def ids_existentes() -> frozenset[str]:
    return frozenset(_sql("SELECT id FROM jogadores")["id"].to_list())


@lru_cache
def opcoes_jogadores() -> list[dict]:
    df = _sql("SELECT id, nome, ano, pick FROM jogadores ORDER BY ano DESC, pick")
    return [{"label": f"{r['nome']} ({r['ano']}, pick {r['pick']})", "value": r["id"]} for r in df.iter_rows(named=True)]


@lru_cache
def opcoes_por_classe() -> dict[int, list[dict]]:
    """Opções do seletor de jogadores agrupadas por classe, em ordem de pick, com a universidade (Comparar)."""
    df = _sql("SELECT id, nome, ano, pick, universidade FROM jogadores ORDER BY ano DESC, pick")
    por_ano: dict[int, list[dict]] = {}
    for r in df.iter_rows(named=True):
        por_ano.setdefault(r["ano"], []).append(
            {"label": f"{r['nome']} · pick {r['pick']} · {r['universidade']} ({r['ano']})", "value": r["id"]})
    return por_ano


def rotulo_nivel(chave: str) -> str:
    return NIVEIS[chave][0]


def janela_referencia() -> tuple[int, int]:
    return tuple(meta()["janela_referencia"])


# ---------- consultas que dependem do estado da interface ----------
_FILTRO_RANKING = """
    FROM jogadores j JOIN notas n USING (id)
    WHERE n.peso = $peso AND j.ano = $ano AND n.nota IS NOT NULL
      AND j.rodada BETWEEN $rmin AND $rmax
      AND j.n_medidos >= $min_ind
      AND list_contains($niveis, j.nivel)
"""


def _params(f: FiltrosRanking, peso: int | None = None) -> dict:
    return {"peso": f.peso if peso is None else peso, "ano": f.ano, "rmin": f.rodada_min, "rmax": f.rodada_max,
            "min_ind": f.min_ind, "niveis": list(f.niveis)}


def ranking(f: FiltrosRanking, peso: int | None = None) -> pl.DataFrame:
    """Jogadores do recorte com nota e faixa no peso pedido (padrão: o do filtro), da maior nota para a menor."""
    return _sql(f"SELECT j.*, n.nota, n.faixa_min, n.faixa_max {_FILTRO_RANKING} ORDER BY n.nota DESC, j.pick",
                _params(f, peso))


def contar(f: FiltrosRanking) -> int:
    return _sql(f"SELECT count(*) AS n {_FILTRO_RANKING}", _params(f))["n"][0]


def jogador(id_: str, peso: int) -> dict | None:
    df = _sql("""SELECT j.*, n.nota, n.faixa_min, n.faixa_max FROM jogadores j JOIN notas n USING (id)
                 WHERE j.id = ? AND n.peso = ?""", [id_, peso])
    return df.row(0, named=True) if df.height else None


def jogadores(ids: list[str], peso: int) -> list[dict]:
    if not ids:
        return []
    df = _sql("""SELECT j.*, n.nota, n.faixa_min, n.faixa_max FROM jogadores j JOIN notas n USING (id)
                 WHERE list_contains(?, j.id) AND n.peso = ?""", [ids, peso])
    por_id = {r["id"]: r for r in df.iter_rows(named=True)}
    return [por_id[i] for i in ids if i in por_id]


def notas_por_peso(id_: str) -> pl.DataFrame:
    return _sql("SELECT peso, nota, faixa_min, faixa_max FROM notas WHERE id = ? ORDER BY peso", [id_])


def jardas_vizinhos_por_nota(nota: float, peso: int, excluir: str, raio: float = 5) -> list[float]:
    """Desfecho (jardas em 3 temporadas) dos WRs do grupo de comparação com nota a até `raio` pontos."""
    ini, fim = janela_referencia()
    return _sql("""SELECT j.jardas FROM jogadores j JOIN notas n USING (id)
                   WHERE n.peso = ? AND j.ano BETWEEN ? AND ? AND j.tem_desfecho AND j.id <> ?
                     AND abs(n.nota - ?) <= ?""", [peso, ini, fim, excluir, nota, raio])["jardas"].to_list()


def mediana_jardas_rodada(rodada: int) -> tuple[float | None, int]:
    ini, fim = janela_referencia()
    r = _sql("""SELECT median(jardas) AS m, count(*) AS n FROM jogadores
                WHERE rodada = ? AND ano BETWEEN ? AND ? AND tem_desfecho""", [rodada, ini, fim]).row(0)
    return r[0], r[1]


def validacao(peso: int) -> pl.DataFrame:
    return _sql("SELECT * FROM validacao WHERE peso = ?", [peso])


def validacao_todos_pesos(recorte: str, metrica: str) -> pl.DataFrame:
    return _sql("SELECT * FROM validacao WHERE recorte = ? AND metrica = ? ORDER BY peso", [recorte, metrica])


def discrepancias(peso: int) -> pl.DataFrame:
    return _sql("""SELECT d.tipo, d.ordem, j.id, j.nome, j.ano, j.pick, j.jardas, n.nota
                   FROM discrepancias d JOIN jogadores j USING (id) JOIN notas n ON n.id = d.id AND n.peso = d.peso
                   WHERE d.peso = ? ORDER BY d.tipo, d.ordem""", [peso])


@lru_cache
def tabela(nome: str) -> pl.DataFrame:
    if nome not in {"descartados", "cobertura", "nao_testou"}:
        raise ValueError(nome)  # nome de tabela não pode ser parâmetro; por isso a lista fechada
    return _sql(f"SELECT * FROM {nome}")


# ---------- Fase 2: imagens, distribuições, cenários, calibração ----------
@lru_cache
def times() -> dict[str, dict]:
    return {r["sigla"]: r for r in _sql("SELECT * FROM times").iter_rows(named=True)}


@lru_cache
def escolas() -> dict[int, dict]:
    return {r["id"]: r for r in _sql("SELECT * FROM escolas").iter_rows(named=True)}


@lru_cache
def referencia() -> pl.DataFrame:
    """Grupo de comparação (WRs 2010–2023) com valores brutos, percentis e desfecho. Base das distribuições
    do perfil e dos comparáveis; é fixo, então fica em memória."""
    ini, fim = janela_referencia()
    return _sql("SELECT * FROM jogadores WHERE ano BETWEEN ? AND ? ORDER BY ano, pick", [ini, fim])


def notas_cenarios(f: FiltrosRanking) -> pl.DataFrame:
    """Nota de cada jogador do recorte em todos os pesos (para o bump chart dos cenários)."""
    return _sql(f"""WITH recorte AS (SELECT j.id {_FILTRO_RANKING})
                    SELECT j.id, j.nome, j.pick, t.peso, t.nota
                    FROM recorte JOIN jogadores j USING (id) JOIN notas t USING (id)
                    WHERE t.nota IS NOT NULL ORDER BY t.peso, t.nota DESC""", _params(f))


def mediana_jardas_por_temporada(rodada: int) -> list[float | None]:
    """Mediana de jardas na 1ª, 2ª e 3ª temporada dos WRs do grupo draftados na mesma rodada."""
    ini, fim = janela_referencia()
    r = _sql("""SELECT median(jardas_temporada[1]), median(jardas_temporada[2]), median(jardas_temporada[3])
                FROM jogadores WHERE rodada = ? AND ano BETWEEN ? AND ? AND tem_desfecho""", [rodada, ini, fim])
    return list(r.row(0))


def calibracao(peso: int, por: str) -> pl.DataFrame:
    """Jardas em 3 temporadas por decil da nota ou do pick (1 = melhor). `por` vem de lista fechada."""
    ordem = {"nota": "n.nota DESC", "pick": "j.pick ASC"}[por]
    ini, fim = janela_referencia()
    return _sql(f"""
        WITH d AS (
            SELECT ntile(10) OVER (ORDER BY {ordem}) AS decil, j.jardas
            FROM jogadores j JOIN notas n USING (id)
            WHERE n.peso = ? AND j.ano BETWEEN ? AND ? AND j.tem_desfecho AND n.nota IS NOT NULL)
        SELECT decil, count(*) AS n, quantile_cont(jardas, 0.25) AS q1, median(jardas) AS mediana,
               quantile_cont(jardas, 0.75) AS q3, avg((jardas >= 2000)::INT) AS acima_2000
        FROM d GROUP BY decil ORDER BY decil""", [peso, ini, fim])


def validacao_por_classe(peso: int) -> pl.DataFrame:
    return _sql("SELECT * FROM validacao_classe WHERE peso = ? ORDER BY ano", [peso])
