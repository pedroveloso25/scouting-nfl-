"""Falha de carregamento: a aplicação para com uma mensagem que diz o que fazer, nunca com um traceback cru."""

import pytest

from app import dados


@pytest.fixture
def isolado(tmp_path, monkeypatch):
    """Aponta o módulo para arquivos temporários e zera a conexão (e os caches) antes e depois."""
    monkeypatch.setattr(dados, "ARQ_JSON", tmp_path / "wr.json")
    monkeypatch.setattr(dados, "ARQ_DB", tmp_path / "filtro.duckdb")
    monkeypatch.setattr(dados, "_con", None)
    dados.meta.cache_clear()
    yield tmp_path
    dados.meta.cache_clear()


def test_sem_wr_json_explica_como_gerar(isolado):
    with pytest.raises(dados.DadosIndisponiveis, match="uv run python -m pipeline"):
        dados.meta()


def test_wr_json_corrompido_explica_como_restaurar(isolado):
    (isolado / "wr.json").write_text("{ isto não é json", encoding="utf-8")
    with pytest.raises(dados.DadosIndisponiveis, match="corrompido"):
        dados.meta()


def test_wr_json_em_formato_antigo_tambem_vira_mensagem(isolado):
    (isolado / "wr.json").write_text('{"meta": {}}', encoding="utf-8")
    with pytest.raises(dados.DadosIndisponiveis, match="formato antigo"):
        dados.meta()
