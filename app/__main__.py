"""Sobe a aplicação: uv run python -m app  (abre em http://127.0.0.1:8050)

Variáveis opcionais: PORTA (padrão 8050) e DEBUG=1 (recarrega ao salvar e mostra erros na tela).
"""

import os
import sys

from .dados import DadosIndisponiveis, meta


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")  # console do Windows (cp1252)
    try:
        meta()  # falha cedo, com mensagem útil, se os dados não estiverem lá
    except DadosIndisponiveis as erro:
        sys.exit(f"Erro ao carregar os dados: {erro}")
    from .servidor import app

    porta = int(os.environ.get("PORTA", "8050"))
    print(f"Filtro de Promessas em http://127.0.0.1:{porta}")
    app.run(debug=os.environ.get("DEBUG") == "1", port=porta)


if __name__ == "__main__":
    main()
