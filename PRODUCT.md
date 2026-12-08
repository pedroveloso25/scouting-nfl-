# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

- **Persona (usuário do produto):** Diretor de College Scouting de uma franquia da NFL (persona fictícia da Etapa 1, "Tony Beane"), com letramento em dados médio. Decide quais Wide Receivers priorizar para vídeo e visita, quais recebem crosscheck e a ordem do Top 10 de WRs do Big Board, antes das reuniões de fevereiro (montagem do board) e abril (ajuste).
- **Banca (usuário real agora):** o professor da disciplina e a turma, na demonstração ao vivo e na arguição da Etapa 3. A aplicação precisa funcionar para os dois ao mesmo tempo.
- No teste de aceitação (07/12/2026), torcedores casuais se perderam em percentil, cenário e subabas; quem acompanha o Draft de perto concluiu tudo.

## Product Purpose

"Filtro de Promessas": uma segunda opinião baseada em dados ao lado do Draft. Compara cada WR com os WRs draftados de 2010 a 2023 em perfil atlético (Combine) e produção universitária ajustada à oportunidade, mostra quanto esse tipo de perfil produziu nas 3 primeiras temporadas na NFL e recomenda, em texto, quem estudar primeiro. Não diz quem draftar.

Sucesso: o Diretor identifica sozinho, em poucos minutos, quem merece revisão de vídeo e por quê; a banca vê rotas com parâmetro, cenário alternativo e texto dinâmico mudando.

## Positioning

A recomendação é gerada por regras explícitas e testadas que leem o estado dos filtros, com limiares declarados e linguagem calibrada; cada afirmação cita o número que a sustenta, mostra a incerteza (faixa por teste ausente) e é validada contra o Draft real, que continua acertando mais que a nota.

## Operating Context

- Aplicação Dash multipágina; a URL guarda todo o estado (link copiado reabre a mesma visão).
- Rotas: `/` (ranking), `/jogador/<id>` (perfil em 6 subabas), `/comparar`, `/validacao`, `/metodologia`.
- Demo ao vivo projetada em sala de aula: contraste, tamanho de texto e legibilidade à distância pesam.
- Publicada no Render (plano gratuito, hiberna; primeiro acesso leva 30–60 s) e roda local com `uv run python -m app`.
- Relatório (PDF com capturas de tela) e vídeo de até 2 minutos acompanham a entrega e precisam refletir o visual final.

## Capabilities and Constraints

- Cenário: peso do Combine na nota, 0% a 50% (Base 20%, Só produção 0%, Atlético 40%), vale em todas as telas.
- Filtros do ranking: classe do Draft, nível da conferência, rodadas, mínimo de indicadores medidos.
- Textos dinâmicos em três papéis fixos: "O recorte", "O que se destaca", "Ação sugerida" (`app/textos.py`).
- Teste não realizado nunca é imputado: aparece como "não testou" e a nota mostra a faixa possível.
- Imagens de terceiros (fotos NFL.com, logos ESPN e CFBD) só como informação junto aos jogadores; o app não pode parecer produto oficial da NFL nem usar marca da liga como identidade.
- Regras de negócio, dados, rotas e parâmetros de URL não mudam num redesign.
- Idioma: português do Brasil; números no formato brasileiro.

## Brand Commitments

- Nome: "Filtro de Promessas".
- Vocabulário proibido: "elite", "bust", "evitar", "vai dar certo". Usar "percentil", "diverge do Draft", "não está definida".
- Projeto acadêmico (UFPB, PSAE00218), sem afiliação com NFL, times, ESPN ou CFBD.

## Evidence on Hand

- Dados reais de 547 WRs draftados de 2010 a 2026 (`web/data/wr.json`), validação retrospectiva, fotos e logos baixados por `python -m pipeline.imagens`.
- Teste de aceitação com 3 participantes (`docs/resultados-teste-aceitacao.md`).
- Não há depoimentos, clientes nem métricas de uso real; não inventar.

## Product Principles

1. Recomendar o que estudar, nunca quem draftar.
2. Toda frase de destaque cita o número que a sustenta; abaixo do limiar, não afirmar.
3. Mostrar a incerteza e o dado ausente em vez de escondê-los.
4. O Draft é a referência a bater, e a interface diz isso.
5. Um link deve reabrir exatamente a mesma visão.

## Accessibility & Inclusion

- Legível em projetor (contraste alto, texto grande o bastante para leitura à distância).
- Identidade de série nunca só por cor (paleta categórica validada para daltonismo).
