"""Fotos dos jogadores, logos e cores dos times da NFL e das universidades.

Ligações sempre por ID: foto pelo gsis_id (nflverse load_players), universidade pelo collegeId da CFBD
(/teams), time da NFL pela sigla, traduzida do padrão do PFR para o do nflverse.

As URLs já saem redimensionadas: a foto original do nflverse tem ~3,5 MB, e a CDN da NFL entrega o mesmo
recorte de rosto em 160 px com ~7 KB. `uv run python -m pipeline.imagens` baixa tudo para app/assets/img/
(fora do git: são imagens de terceiros), e a aplicação usa a cópia local quando existe, para a demonstração
não depender de internet. Uso acadêmico, sem afiliação com a NFL, os times ou a ESPN.
"""

import re
import sys
import time
from pathlib import Path

import nflreadpy as nfl
import polars as pl
import requests

from . import fontes

DESTINO = fontes.RAIZ / "app" / "assets" / "img"
TRANSFORMACAO_FOTO = "f_jpg,q_auto,w_160,h_160,c_fill,g_face"
TAMANHO_LOGO = 96

# Siglas do PFR (load_draft_picks) -> nflverse (load_teams). As demais coincidem.
SIGLAS_PFR = {"GNB": "GB", "KAN": "KC", "LVR": "LV", "NOR": "NO", "NWE": "NE", "SDG": "SD", "SFO": "SF",
              "TAM": "TB", "RAI": "LV", "RAM": "LA", "PHO": "ARI"}


def sigla_nflverse(sigla_pfr: str | None) -> str | None:
    return SIGLAS_PFR.get(sigla_pfr, sigla_pfr)


def url_foto(headshot: str | None) -> str | None:
    """Troca a transformação da CDN (f_auto,q_auto = arquivo original) pelo recorte pequeno."""
    if not headshot:
        return None
    return re.sub(r"/image/(upload|private)/[^/]*/", rf"/image/\1/{TRANSFORMACAO_FOTO}/", headshot, count=1)


def fotos(atualizar: bool = False) -> pl.DataFrame:
    """gsis_id -> URL da foto redimensionada."""
    jogadores = fontes._parquet("players", lambda: nfl.load_players().select("gsis_id", "headshot"), atualizar)
    return (jogadores.filter(pl.col("gsis_id").is_not_null() & pl.col("headshot").is_not_null())
            .unique("gsis_id")
            .select("gsis_id", pl.col("headshot").map_elements(url_foto, return_dtype=pl.Utf8).alias("foto_url")))


def times_nfl(atualizar: bool = False) -> list[dict]:
    t = fontes._parquet("teams", nfl.load_teams, atualizar)
    return [{
        "sigla": r["team_abbr"], "nome": r["team_name"], "cor": r["team_color"], "cor2": r["team_color2"],
        # Logo da ESPN redimensionado pelo serviço deles (o original tem 500 px)
        "logo_url": f"https://a.espncdn.com/combiner/i?img={r['team_logo_espn'].split('espncdn.com')[1]}"
                    f"&w={TAMANHO_LOGO}&h={TAMANHO_LOGO}",
    } for r in t.iter_rows(named=True)]


def escolas(ids: set[int], atualizar: bool = False) -> list[dict]:
    """Universidades da CFBD (/teams), só as que aparecem na base."""
    saida = []
    for t in fontes.cfbd("/teams", atualizar):
        if t["id"] not in ids:
            continue
        logos = [u for u in (t.get("logos") or []) if f"/logos/{TAMANHO_LOGO}/" in u]
        saida.append({"id": t["id"], "escola": t["school"], "cor": t.get("color"),
                      "logo_url": logos[0] if logos else None})
    return saida


def caminho_local(tipo: str, chave) -> Path:
    """tipo: fotos (chave = gsis_id), nfl (sigla) ou cfb (id da escola)."""
    return DESTINO / tipo / f"{chave}.{'jpg' if tipo == 'fotos' else 'png'}"


def baixar_tudo(dados: dict) -> None:
    """Baixa o que falta. Educado com as CDNs: uma conexão, pausa curta, sem refazer o que já existe."""
    tarefas = [("fotos", j["gsis_id"], j["foto_url"]) for j in dados["jogadores"] if j.get("foto_url")]
    tarefas += [("nfl", t["sigla"], t["logo_url"]) for t in dados["times"]]
    tarefas += [("cfb", e["id"], e["logo_url"]) for e in dados["escolas"] if e.get("logo_url")]
    faltam = [(t, c, u) for t, c, u in tarefas if not caminho_local(t, c).exists()]
    print(f"{len(tarefas)} imagens, {len(faltam)} a baixar para {DESTINO}")
    falhas = 0
    with requests.Session() as s:
        for i, (tipo, chave, url) in enumerate(faltam, 1):
            destino = caminho_local(tipo, chave)
            destino.parent.mkdir(parents=True, exist_ok=True)
            try:
                r = s.get(url, timeout=30)
                r.raise_for_status()
                destino.write_bytes(r.content)
            except requests.RequestException as erro:
                falhas += 1
                print(f"  falhou {tipo}/{chave}: {erro}")
            if i % 50 == 0:
                print(f"  {i}/{len(faltam)}")
            time.sleep(0.05)
    print(f"Pronto ({falhas} falhas). A aplicação usa a URL remota quando a cópia local falta.")


if __name__ == "__main__":
    import json

    sys.stdout.reconfigure(encoding="utf-8")
    from .banco import ARQ_JSON

    baixar_tudo(json.loads(ARQ_JSON.read_text(encoding="utf-8")))
