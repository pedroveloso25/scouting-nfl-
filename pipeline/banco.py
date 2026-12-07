"""wr.json -> data/filtro.duckdb: o banco que a aplicação Dash consulta.

O wr.json continua sendo a saída canônica do pipeline (versionado, legível, diffável). O DuckDB é derivado
dele e não é versionado: a aplicação o reconstrói sozinha se ele faltar ou estiver mais velho que o JSON.
Assim um clone limpo sobe com um comando, sem chave da CFBD e sem binário no histórico do git.

Uso avulso: uv run python -m pipeline.banco
"""

import json
from pathlib import Path

import duckdb
import polars as pl

RAIZ = Path(__file__).resolve().parents[1]
ARQ_JSON = RAIZ / "web" / "data" / "wr.json"
ARQ_DB = RAIZ / "data" / "filtro.duckdb"

# Nível da conferência no último ano universitário. Big East entra como Power porque era conferência BCS
# até 2013, quando os WRs dela foram draftados; Pac-10 é a Pac-12 antes de 2011.
NIVEIS = {
    "power": ("Power (P5/BCS)", {"SEC", "Big Ten", "ACC", "Big 12", "Pac-12", "Pac-10", "Big East"}),
    "g5": ("Grupo dos 5 e independentes", {"American Athletic", "Mountain West", "Conference USA", "Mid-American",
                                           "Sun Belt", "Western Athletic", "FBS Independents"}),
    "fcs": ("FCS, Divisão II ou sem dado", None),  # o resto, inclusive conferência nula
}
STATUS_AUSENTE = {"nao_testou", "sem_combine", "sem_dados_cfbd", "sem_dado"}


def nivel(conferencia: str | None) -> str:
    for chave, (_, confs) in NIVEIS.items():
        if confs and conferencia in confs:
            return chave
    return "fcs"


def _tabelas(d: dict) -> dict[str, pl.DataFrame]:
    ids_ind = [i["id"] for i in d["indicadores"]]
    pesos = [round(p * 100) for p in d["meta"]["pesos_atleticos"]]

    linhas, notas = [], []
    for j in d["jogadores"]:
        des = j["desfecho"] or {}
        linha = {
            "id": j["id"], "gsis_id": j["gsis_id"], "foto_url": j["foto_url"], "time_sigla": j["time_sigla"],
            "escola_id": j["escola_id"], "trajetoria": j["trajetoria"] or None,
            "jardas_temporada": des.get("jardas_temporada"), "nome": j["nome"], "ano": j["ano"], "rodada": j["rodada"],
            "pick": j["pick"], "time_nfl": j["time_nfl"], "universidade": j["universidade"],
            "conferencia": j["conferencia"], "nivel": nivel(j["conferencia"]),
            "ranking_pre_draft": j["ranking_pre_draft"], "breakout_temporada": j["breakout_temporada"],
            "fatia_temporada": j["fatia_temporada"], "sem_gsis": j["sem_gsis"],
            "n_medidos": sum(j["status"][k] not in STATUS_AUSENTE for k in ids_ind),
            "tem_desfecho": j["desfecho"] is not None,
            **{c: des.get(c) for c in ("jardas", "alvos", "recepcoes", "tds", "jogos", "jardas_por_alvo")},
            "avisos": j["avisos"],
        }
        for k in ids_ind:
            linha[f"v_{k}"] = j["valores"][k]
            linha[f"s_{k}"] = j["status"][k]
            linha[f"p_{k}"] = j["pct"][k]
        linhas.append(linha)
        for p, n, (lo, hi) in zip(pesos, j["nota"], j["faixa"]):
            notas.append({"id": j["id"], "peso": p, "nota": n, "faixa_min": lo, "faixa_max": hi})

    metricas, discrepancias, por_classe = [], [], []
    for v in d["validacao"]:
        p = round(v["peso_atletico"] * 100)
        for c in v["por_classe"]:
            por_classe += [{"peso": p, "ano": c["ano"], "metrica": m, "valor": c[m]["valor"], "ic_min": c[m]["ic95"][0],
                            "ic_max": c[m]["ic95"][1], "n": c[m]["n"]} for m in c if m != "ano"]
        recortes = {f"{r}.{m}": v[r][m] for r in ("passados", "passados_primeira_metade", "passados_segunda_metade")
                    for m in v[r]}
        recortes["eficiencia.nota_x_jardas_por_alvo"] = v["eficiencia_nota_x_jardas_por_alvo"]
        recortes["recentes.nota_x_pick"] = v["recentes_nota_x_pick"]
        for nome, m in recortes.items():
            recorte, metrica = nome.split(".")
            metricas.append({"peso": p, "recorte": recorte, "metrica": metrica, "valor": m["valor"],
                             "ic_min": m["ic95"][0], "ic_max": m["ic95"][1], "n": m["n"]})
        for tipo, ids in v["discrepancias"].items():
            discrepancias += [{"peso": p, "tipo": tipo, "ordem": i, "id": x} for i, x in enumerate(ids)]

    return {
        "jogadores": pl.DataFrame(linhas, infer_schema_length=None),
        "notas": pl.DataFrame(notas),
        "indicadores": pl.DataFrame(d["indicadores"]),
        "descartados": pl.DataFrame(d["descartados"]),
        "cobertura": pl.DataFrame(d["cobertura"]),
        "nao_testou": pl.DataFrame(d["nao_testou"]),
        "validacao": pl.DataFrame(metricas),
        "validacao_classe": pl.DataFrame(por_classe),
        "times": pl.DataFrame(d["times"]),
        "escolas": pl.DataFrame(d["escolas"], schema={"id": pl.Int64, "escola": pl.Utf8, "cor": pl.Utf8,
                                                       "logo_url": pl.Utf8}),
        "discrepancias": pl.DataFrame(discrepancias),
        "meta": pl.DataFrame([{"chave": k, "valor": json.dumps(v, ensure_ascii=False)}
                              for k, v in {**d["meta"], "benchmark_ranking_pre_draft":
                                           d["benchmark_ranking_pre_draft"]}.items()]),
    }


def construir(origem: Path = ARQ_JSON, destino: Path = ARQ_DB) -> Path:
    """Grava num arquivo temporário e só então troca: quem estiver lendo nunca vê um banco pela metade."""
    d = json.loads(origem.read_text(encoding="utf-8"))
    destino.parent.mkdir(parents=True, exist_ok=True)
    tmp = destino.with_suffix(".tmp.duckdb")
    tmp.unlink(missing_ok=True)
    with duckdb.connect(str(tmp)) as con:
        for nome, df in _tabelas(d).items():
            con.register("df", df.to_arrow())
            con.execute(f"CREATE TABLE {nome} AS SELECT * FROM df")
            con.unregister("df")
        con.execute("CREATE INDEX idx_notas ON notas (peso, id)")
    tmp.replace(destino)
    return destino


if __name__ == "__main__":
    print(f"Banco gravado em {construir()}")
