# Teste de aceitação — Filtro de Promessas (Etapa 3)

Item (g) do roteiro: submeter a aplicação a pelo menos uma pessoa que represente a persona, com tarefas concretas
cumpridas **sem ajuda**, registrar se concluiu, o tempo, onde travou e o que foi corrigido, e retomar os critérios
de sucesso da Etapa 1. A versão anterior relatou que "o olhar foi para o radar", o que não mostra se o produto
funciona. Este protocolo mede tarefas.

## 1. Quem testar

A persona é um Diretor de Scouting Universitário de uma franquia da NFL. Ninguém da equipe tem acesso a um, então
usamos o mais próximo possível e **declaramos isso no relatório**:

| Prioridade | Perfil | Por que serve |
| --- | --- | --- |
| 1 | Quem acompanha o NFL Draft de perto (assiste ao Draft, lê mock drafts, joga dynasty/fantasy) | Conhece picks, rodadas, Combine e a decisão de "em quem apostar" |
| 2 | Estudante ou analista de dados esportivos | Lê percentis e correlações, mas não conhece o domínio a fundo |
| 3 | Torcedor casual | Só para detectar problemas de interface; não conta para os critérios de sucesso |

Meta: **3 pessoas**, pelo menos 1 do perfil 1. Ninguém da equipe e ninguém que já tenha visto o app.

## 2. Preparação (antes de cada sessão)

1. `uv run python -m pipeline.imagens` (se ainda não rodou) e `uv run python -m app`.
2. Abrir `http://127.0.0.1:8050/` numa janela anônima (sem estado de sessões anteriores).
3. Cronômetro e esta ficha impressa ou aberta. Gravar a tela, se a pessoa permitir (serve de material para o vídeo).
4. Combinar com a pessoa: "Vou te pedir algumas tarefas. Pense em voz alta. Não posso ajudar: se travar, diga
   'desisto' e a gente segue. Estamos testando o aplicativo, não você."

## 3. Roteiro de quem conduz

- Ler a tarefa **exatamente** como está escrita. Não apontar abas nem botões.
- Disparar o cronômetro ao terminar de ler; parar quando a pessoa der a resposta final.
- Limite de **4 minutos** por tarefa. Passou disso: "não concluiu", anotar onde estava e seguir.
- Anotar onde a pessoa hesitou mais de ~10 segundos, mesmo que tenha concluído.
- Ajuda só no fim, depois de todas as tarefas.

## 4. Tarefas e gabarito

Gabaritos calculados com a própria aplicação (dados de 07/12/2026, cenário Base, 20% atlético). Se os dados forem
regenerados, confira de novo antes do teste.

| # | Tarefa (ler em voz alta) | Gabarito | Conta como concluída se… | O que testa |
| --- | --- | --- | --- | --- |
| T1 | "Na classe de 2026, quais **três** WRs você colocaria como prioridade de revisão de vídeo, e por quê?" | **Ted Hurst** (pick 84), **Chris Bell** (pick 94), **Chris Brazzell II** (pick 83): nota no percentil 70+ e escolhidos da 3ª rodada em diante | Nomeia os 3 **e** justifica pela diferença entre nota e Draft | Texto dinâmico "Ação sugerida"; tarefa central da persona |
| T2 | "Abra o perfil de Marvin Harrison Jr. Quais testes ele não fez, e entre quanto e quanto a nota dele poderia ficar?" | Salto vertical e speed score (40 jardas); faixa de **64 a 89** | Os 2 testes e a faixa (±2) | Busca, cartão do prospecto, "não testou" |
| T3 | "Se a gente desse **mais peso ao Combine**, quais jogadores entrariam no top 10 da classe de 2026?" | Com 40%: **Elijah Sarratt, Reggie Virgil e Anthony Smith** | Muda o cenário para Atlético (40%) e cita os 3 | Parâmetro de cenário + texto que muda |
| T4 | "Jogadores com perfil parecido com o de Ja'Marr Chase: quantos deles passaram de 2.000 jardas nas 3 primeiras temporadas?" | **2 de 10** (Odell Beckham Jr. e Justin Jefferson) | Número certo | Subaba Comparáveis (k-NN) |
| T5 | "Mande para um colega (cole aqui no bloco de notas) um link que abra direto a comparação entre Ja'Marr Chase e Justin Jefferson **no cenário Atlético**." | URL de `/comparar` com os dois ids e `peso=40` | Colado numa aba nova, abre exatamente essa visão | Rotas e URL com estado |
| T6 | "Mostre só os WRs da 1ª rodada de 2019 vindos de conferências FCS/Divisão II. O que o aplicativo te diz?" | Ninguém atende; o app sugere afrouxar o nível da conferência | Entende que o recorte está vazio **e** o que afrouxar | Estado vazio informativo |
| T7 | "A nota deste aplicativo acerta mais ou menos que a ordem do Draft? Onde você viu isso?" | **Menos**: pick × produção +0,63 contra nota × produção +0,36 (tela Validação) | Responde "menos" e aponta a Validação | Honestidade sobre o limite |

**Perguntas finais** (depois das tarefas, escala de 1 a 5):

1. "Quanto você confiaria na ação sugerida pelo aplicativo para decidir quem estudar primeiro?"
2. "O que te faria confiar mais?" (aberta)
3. "Você usaria isto ao lado do seu trabalho de vídeo? O que falta?" (aberta)

## 5. Ficha de registro (uma por pessoa)

**Participante:** ______ · **Perfil (1/2/3):** __ · **Data:** __/__/____ · **Conduziu:** ______ · **Gravou?** sim/não

| # | Concluiu? (sim / parcial / não) | Tempo (mm:ss) | Onde travou ou hesitou | Comentário da pessoa |
| --- | --- | --- | --- | --- |
| T1 | | | | |
| T2 | | | | |
| T3 | | | | |
| T4 | | | | |
| T5 | | | | |
| T6 | | | | |
| T7 | | | | |

Confiança na ação sugerida (1–5): __ · O que aumentaria a confiança: ______ · Usaria? O que falta: ______

## 6. Consolidação (vai para o relatório)

Resultados das sessões e correções feitas: [resultados-teste-aceitacao.md](resultados-teste-aceitacao.md).

| # | Concluíram (de N) | Tempo mediano | Principal ponto de travamento | Correção feita | Arquivo / commit |
| --- | --- | --- | --- | --- | --- |
| T1 | | | | | |
| T2 | | | | | |
| T3 | | | | | |
| T4 | | | | | |
| T5 | | | | | |
| T6 | | | | | |
| T7 | | | | | |

Regra para corrigir: o que travou **2 ou mais pessoas** é corrigido antes da entrega. O que travou só 1 pessoa é
registrado e discutido. O roteiro pede o registro do que foi corrigido, não um novo teste: as correções ficam
declaradas como não verificadas com usuários.

## 7. Critérios de sucesso da Etapa 1

Textualmente, do slide 12 da apresentação da Etapa 1 ("Sucesso e Etapa 2"):

1. "Top 10 preliminar em uma sessão de até 10 minutos."
2. "Produto aberto antes das reuniões de fevereiro e abril."
3. "Todo WR do Top 10 com dois indicadores registrados."

A avaliação de cada um está em [resultados-teste-aceitacao.md](resultados-teste-aceitacao.md), seção "Critérios
de sucesso da Etapa 1".

Vocabulário para o relatório: "3 de 3 participantes concluíram T1 em menos de 2 minutos" é evidência; "os usuários
gostaram" não é. Se um critério não for atingido, dizer isso e o que faltaria; a rubrica pontua a honestidade
(Discussão crítica, 0,75).
