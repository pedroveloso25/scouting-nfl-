"""Endereço de cada imagem: a cópia local (app/assets/img, baixada por `python -m pipeline.imagens`) quando
existe, senão a URL remota já redimensionada, senão uma silhueta neutra. Assim a aplicação funciona sem as
imagens baixadas, e a demonstração não depende de internet quando elas estão lá.
"""

from functools import lru_cache

from pipeline.imagens import caminho_local

from . import dados

SILHUETA = "/assets/silhueta.svg"


@lru_cache(maxsize=4096)
def _local(tipo: str, chave) -> str | None:
    return f"/assets/img/{tipo}/{caminho_local(tipo, chave).name}" if caminho_local(tipo, chave).exists() else None


def foto(j: dict) -> str:
    if j.get("gsis_id"):
        return _local("fotos", j["gsis_id"]) or j.get("foto_url") or SILHUETA
    return SILHUETA


def time(sigla: str | None) -> dict:
    """Nome, cores e logo do time da NFL que draftou o jogador."""
    t = dados.times().get(sigla) or {"sigla": sigla, "nome": sigla or "—", "cor": "#3d5d8c", "cor2": None,
                                      "logo_url": None}
    return {**t, "logo": (_local("nfl", sigla) or t["logo_url"]) if sigla else None}


def escola(escola_id: int | None, nome: str) -> dict:
    e = dados.escolas().get(escola_id) or {"escola": nome, "cor": None, "logo_url": None}
    return {**e, "logo": (_local("cfb", escola_id) or e["logo_url"]) if escola_id else None}
