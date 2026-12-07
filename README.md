# Filtro de Promessas — scouting de WR para o NFL Draft

Projeto da disciplina Visualização de Dados (PSAE00218, UFPB). Ajuda um Diretor de Scouting a avaliar prospectos de Wide Receiver combinando perfil atlético (Combine) com produção universitária, sempre comparados a WRs draftados de 2010 a 2023, e mostra o quanto esse perfil se traduziu em produção nas 3 primeiras temporadas na NFL.

## Rodar a aplicação (Etapa 3, Dash)

Requer [uv](https://docs.astral.sh/uv/). Os dados processados já vêm no repositório (`web/data/wr.json`), sem precisar de chave.

```sh
uv sync
uv run python -m app          # abre em http://127.0.0.1:8050
```

Na primeira execução, a aplicação cria `data/filtro.duckdb` a partir do `wr.json` (alguns segundos). `PORTA=8060` muda a porta; `DEBUG=1` recarrega ao salvar.

Fotos e logos (opcional, ~6 MB, recomendado antes de apresentar): `uv run python -m pipeline.imagens` baixa tudo para `app/assets/img/`. Sem isso, a aplicação usa as URLs remotas; sem internet, mostra uma silhueta. As imagens são de terceiros (NFL.com, ESPN, CFBD) e não são versionadas.

### Rotas

| Rota | Conteúdo | Parâmetros |
| --- | --- | --- |
| `/` | Ranking de uma classe, com filtros, cenário, texto dinâmico e 3 visões | `?ano=2026&peso=20&niveis=power,g5&rodadas=1-3&min_ind=4&vista=cenarios` |
| `/jogador/<id>` | Perfil individual (`id` = ano-pick, ex.: `2024-4`), com 6 subabas | `?peso=20&aba=comparaveis` |
| `/comparar` | 2 a 4 WRs lado a lado | `?ids=2024-4,2024-9&peso=20` |
| `/validacao` | A nota acerta? Validação retrospectiva | `?peso=20` |
| `/metodologia` | Fontes, indicadores, regras do texto, limites | — |

A URL guarda o estado: um link copiado reabre a mesma visão. O protótipo estático da Etapa II continua em `web/index.html`.

### Sem uv

`requirements.txt` tem todas as versões fixadas (gerado com `uv export`). Com Python 3.12: `pip install -r requirements.txt` e `python -m app`.

### Publicar (Render, plano gratuito)

O `render.yaml` já descreve o serviço: instala pelo `requirements.txt` e sobe com `gunicorn app.wsgi:server`. No Render: **New → Blueprint**, escolha este repositório e confirme. O banco é criado no primeiro boot a partir do `wr.json`; as imagens vêm das URLs remotas. O plano gratuito hiberna após ~15 min sem acesso, e o primeiro acesso depois disso leva cerca de 1 minuto: abra o link antes de apresentar.

### Se algo falhar

- **Falta ou corrupção do `wr.json`:** a aplicação não sobe e diz como restaurar (`git checkout -- web/data/wr.json`) ou regenerar.
- **`data/filtro.duckdb` com problema:** apague o arquivo; ele é recriado na próxima subida.
- **Erro durante o uso:** aparece uma faixa vermelha no topo pedindo para recarregar, e o detalhe vai para o terminal.

## Teste de aceitação

Protocolo, tarefas com gabarito e ficha de registro em [`docs/teste-aceitacao.md`](docs/teste-aceitacao.md).

## Regenerar os dados

Requer [uv](https://docs.astral.sh/uv/) e Python 3.12.

```sh
uv sync
cp .env.example .env          # preencha CFBD_API_KEY (chave gratuita em collegefootballdata.com)
uv run python -m pipeline     # ~1 min; usa o cache de data/raw/ se existir
uv run python -m pipeline --atualizar   # baixa tudo de novo (nflverse + ~45 chamadas à CFBD)
uv run pytest                 # regras de dados, URL <-> filtros e regras do texto dinâmico
```

## Estrutura

```
pipeline/
  fontes.py       download e cache dos dados brutos (nflverse, CFBD)
  indicadores.py  fundamentação (origem, fonte, peso) + cálculo dos indicadores e percentis
  validacao.py    Spearman, Spearman parcial, resíduo sobre log(pick), bootstrap
  banco.py        wr.json -> data/filtro.duckdb (o banco que a aplicação consulta)
  imagens.py      fotos, logos e cores (ligados por gsis_id e ID da escola) e download local
  __main__.py     orquestra tudo e grava web/data/wr.json, wr.js e o banco
app/              a aplicação Dash (Etapa 3)
  dados.py        consultas parametrizadas ao DuckDB
  estado.py       URL <-> filtros e política de persistência entre rotas
  textos.py       regras do texto dinâmico (descrever, destacar, agir) e limiares
  graficos.py     figuras Plotly (cada uma com a pergunta que responde)
  modelos.py      comparáveis por k-NN e sua validação deixando um de fora
  imagens.py      foto/logo local quando existe, senão remota, senão silhueta
  wsgi.py         entrada para gunicorn (deploy)
  pages/          uma rota por arquivo
web/              protótipo estático da Etapa II
docs/memoria.md   memória da Etapa II
scripts/explorar.py  inspeção rápida dos dados brutos no terminal
tests/            testes das regras de dados
```

## O que é versionado

- **Não:** `data/raw/` (51 MB de snapshots do nflverse e respostas da CFBD). É regenerável, e a CFBD exige chave pessoal e tem cota mensal.
- **Sim:** `web/data/wr.json` e `wr.js` (~550 KB cada). Assim o HTML funciona direto de um clone ou do GitHub Pages, sem chave. O `wr.js` é o mesmo JSON numa variável global, porque o navegador bloqueia `fetch()` de arquivo local (`file://`). Custo: cada regeneração grava ~1 MB no histórico.
