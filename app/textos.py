"""Textos dinâmicos: regras explícitas que leem o estado dos filtros e devolvem frases (Tabela 3.3).

Cada função devolve {"descrever": [...], "destacar": [...], "agir": [...]}, com frases em Markdown.
As regras usam os limiares abaixo, que a página de Metodologia mostra ao usuário. Nada aqui importa Dash
nem o banco: as páginas entregam os dados prontos, e os testes (tests/test_textos.py) cobrem cada regra
e cada caso-limite (seleção vazia, amostra pequena, empate, dado ausente).

Vocabulário calibrado: a frase cita o número que a sustenta e evita rótulos definitivos. Nunca "elite",
"bust", "evitar", "vai dar certo"; sim "percentil", "diverge do Draft", "não está definida".
"""

from pipeline.banco import STATUS_AUSENTE
from pipeline.indicadores import INDICADORES

from .estado import PESO_BASE, RODADAS, FiltrosRanking, rotulo_cenario

LIMIAR_EMPATE = 3        # pontos de percentil: diferença menor que isso é "tecnicamente empatado"
AMOSTRA_MIN = 5          # jogadores no recorte para destacar líder e divergências
VIZINHOS_MIN = 10        # WRs de nota parecida para falar do desfecho do "perfil semelhante"
FAIXA_LARGA = 25         # amplitude da faixa (pontos) a partir da qual a posição "não está definida"
NOTA_ALTA, NOTA_BAIXA = 70, 30
RODADA_TARDIA = 3        # da 3ª rodada em diante, nota alta = divergência com o Draft
DIF_BLOCOS = 25          # diferença entre os blocos atlético e de produção para chamar o perfil de desigual
MIN_INDICADORES_PERFIL = 3
MIN_POR_BLOCO = 2        # indicadores medidos no bloco para comparar atlético × produção
AUSENCIA_RECORTE = 0.5   # fração do recorte sem algum teste atlético para avisar que a ordem depende disso
LIMIARES = {
    "Empate técnico": f"diferença de nota menor que {LIMIAR_EMPATE} pontos de percentil",
    "Amostra mínima no recorte": f"{AMOSTRA_MIN} jogadores para destacar líder e divergências",
    "Amostra mínima de perfis semelhantes": f"{VIZINHOS_MIN} WRs com nota a até 5 pontos",
    "Posição não definida": f"faixa por teste ausente maior que {FAIXA_LARGA} pontos",
    "Divergência com o Draft": f"nota ≥ {NOTA_ALTA} e escolha da {RODADA_TARDIA}ª rodada em diante, "
                               f"ou nota ≤ {NOTA_BAIXA} e escolha de 1ª rodada",
    "Perfil desigual": f"média dos percentis de um bloco {DIF_BLOCOS} pontos acima da do outro, com pelo "
                       f"menos {MIN_POR_BLOCO} indicadores medidos em cada bloco",
    "Ponto forte/fraco": f"só com pelo menos {MIN_INDICADORES_PERFIL} indicadores medidos",
}

NOME = {i["id"]: i["nome"] for i in INDICADORES}
NOME_GRUPO = {i["id"]: i["grupo"] for i in INDICADORES}
GRUPO_TXT = "WRs draftados de 2010 a 2023"


# ---------- utilidades ----------
def _p(x: float | None) -> str:
    return "—" if x is None else f"{round(x)}"


def _num(x: float) -> str:
    return f"{x:,.0f}".replace(",", ".")


def _lista(nomes: list[str]) -> str:
    return _e([f"**{n}**" for n in nomes])


def _plural(n: int, um: str, varios: str) -> str:
    return f"{n} {um if n == 1 else varios}"


def ausentes(j: dict) -> list[str]:
    return [i["id"] for i in INDICADORES if j[f"s_{i['id']}"] in STATUS_AUSENTE]


def _amplitude(j: dict) -> float:
    if j.get("faixa_min") is None or j.get("faixa_max") is None:
        return 0.0
    return j["faixa_max"] - j["faixa_min"]


def _e(itens: list[str]) -> str:
    return itens[0] if len(itens) == 1 else ", ".join(itens[:-1]) + " e " + itens[-1]


def _testes_faltando(j: dict) -> str:
    return _e([NOME[k].lower() for k in ausentes(j)])


def _media_bloco(j: dict, grupo: str) -> float | None:
    """Média ponderada dos percentis medidos do bloco; None com menos de MIN_POR_BLOCO medidos, porque um
    indicador só não sustenta "perfil sustentado por atleticismo"."""
    vals = [(j[f"p_{i['id']}"], i["peso_no_grupo"]) for i in INDICADORES
            if i["grupo"] == grupo and j[f"p_{i['id']}"] is not None]
    if len(vals) < MIN_POR_BLOCO:
        return None
    return sum(v * w for v, w in vals) / sum(w for _, w in vals)


def _divergentes(lista: list[dict]) -> tuple[list[dict], list[dict]]:
    acima = [j for j in lista if j["nota"] >= NOTA_ALTA and j["rodada"] >= RODADA_TARDIA]
    abaixo = [j for j in lista if j["nota"] <= NOTA_BAIXA and j["rodada"] == 1]
    return acima, abaixo


# ---------- Ranking ----------
def descrever_recorte(f: FiltrosRanking, n: int, rotulos_nivel: dict[str, str]) -> str:
    partes = [f"classe de **{f.ano}**"]
    if not f.niveis:
        partes.append("nenhum nível de conferência marcado")
    elif len(f.niveis) < len(rotulos_nivel):
        partes.append("conferências " + " ou ".join(rotulos_nivel[k] for k in f.niveis))
    if (f.rodada_min, f.rodada_max) != RODADAS:
        partes.append(f"{f.rodada_min}ª rodada" if f.rodada_min == f.rodada_max
                      else f"rodadas {f.rodada_min} a {f.rodada_max}")
    if f.min_ind:
        partes.append(f"pelo menos {f.min_ind} de 6 indicadores medidos")
    return (f"Você está vendo **{_plural(n, 'WR', 'WRs')}** ({', '.join(partes)}) no cenário "
            f"**{rotulo_cenario(f.peso)}**: {f.peso}% perfil atlético e {100 - f.peso}% produção universitária. "
            f"As notas são percentis entre {GRUPO_TXT}.")


def textos_ranking(lista: list[dict], f: FiltrosRanking, *, rotulos_nivel: dict[str, str],
                   n_sem_filtro: dict[str, int], lista_base: list[dict], ultimo_ano_com_desfecho: int) -> dict:
    """`lista`: recorte ordenado pela nota (dicts com nome, nota, faixa_min/max, rodada, pick, s_*).
    `n_sem_filtro`: quantos jogadores apareceriam tirando cada filtro ativo (para o estado vazio).
    `lista_base`: o mesmo recorte no peso base, para dizer o que o cenário mudou."""
    n = len(lista)
    out = {"descrever": [descrever_recorte(f, n, rotulos_nivel)], "destacar": [], "agir": []}

    # Caso-limite: seleção vazia
    if n == 0:
        out["descrever"] = ["**Nenhum WR atende a esta combinação de filtros** "
                            f"(classe de {f.ano}, cenário {rotulo_cenario(f.peso)})."]
        if n_sem_filtro and max(n_sem_filtro.values()) > 0:
            filtro, m = max(n_sem_filtro.items(), key=lambda kv: kv[1])
            out["agir"].append(f"Afrouxe o filtro de **{filtro}**: sem ele, "
                               f"{_plural(m, 'jogador aparece', 'jogadores aparecem')}.")
        else:
            out["agir"].append("Nenhum filtro sozinho explica o vazio: volte aos filtros padrão ou troque a classe.")
        return out

    if f.ano <= ultimo_ano_com_desfecho:
        out["descrever"].append("Esta classe já tem 3 temporadas na NFL: no perfil de cada jogador dá para "
                                "conferir o que a nota indicava com o que ele produziu.")

    # Caso-limite: amostra pequena
    if n < AMOSTRA_MIN:
        out["destacar"].append(f"Com só {_plural(n, 'jogador', 'jogadores')} no recorte, não apontamos líder nem "
                               "divergências: a diferença entre eles cabe na incerteza dos indicadores. Cada nota "
                               f"continua válida contra o grupo de {GRUPO_TXT}.")
        out["agir"].append("Abra o perfil de cada um ou amplie o recorte (mais rodadas ou conferências) "
                           "para comparar.")
        return out

    # Líder ou empate
    topo = lista[0]
    empatados = [j for j in lista[1:4] if topo["nota"] - j["nota"] < LIMIAR_EMPATE]
    if empatados:
        grupo = [topo] + empatados
        out["destacar"].append(
            f"{_lista([j['nome'] for j in grupo])} estão **tecnicamente empatados** no topo (percentis "
            f"{_e([_p(j['nota']) for j in grupo])}): diferença menor que {LIMIAR_EMPATE} pontos.")
    else:
        out["destacar"].append(f"**{topo['nome']}** tem a maior nota do recorte (percentil {_p(topo['nota'])}), "
                               f"{_p(topo['nota'] - lista[1]['nota'])} pontos acima de {lista[1]['nome']}.")

    # Caso-limite: dado ausente
    indefinidos = [j for j in lista[:5] if _amplitude(j) > FAIXA_LARGA]
    for j in indefinidos[:2]:
        out["destacar"].append(f"A posição de **{j['nome']}** não está definida: sem {_testes_faltando(j)}, a nota "
                               f"pode ir de {_p(j['faixa_min'])} a {_p(j['faixa_max'])}.")
    sem_atletico = sum(any(NOME_GRUPO[k] == "atletico" for k in ausentes(j)) for j in lista) / n
    if f.peso > 0 and sem_atletico >= AUSENCIA_RECORTE:
        out["destacar"].append(f"Falta ao menos um teste atlético para {round(sem_atletico * 100)}% do recorte; "
                               f"com {f.peso}% de peso atlético, a ordem depende de dados incompletos.")

    acima, abaixo = _divergentes(lista)
    if acima:
        nomes = [f"{j['nome']} (percentil {_p(j['nota'])}, pick {j['pick']})" for j in acima[:3]]
        um = len(acima) == 1
        out["destacar"].append(f"{_plural(len(acima), 'WR tem', 'WRs têm')} nota no percentil {NOTA_ALTA}+ mas "
                               f"{'saiu' if um else 'saíram'} da {RODADA_TARDIA}ª rodada em diante: {_lista(nomes)}. "
                               "A nota diverge do Draft.")
    if abaixo:
        nomes = [f"{j['nome']} (percentil {_p(j['nota'])})" for j in abaixo[:2]]
        out["destacar"].append(f"Na direção oposta, {_lista(nomes)} {'saiu' if len(abaixo) == 1 else 'saíram'} na "
                               f"1ª rodada com nota até o percentil {NOTA_BAIXA}.")

    # Efeito do cenário
    if f.peso != PESO_BASE and lista_base:
        if n > 10:
            base = {j["id"] for j in lista_base[:10]}
            entram = [j["nome"] for j in lista[:10] if j["id"] not in base]
            out["destacar"].append(
                f"No cenário {rotulo_cenario(f.peso)}, " + (
                    f"{_plural(len(entram), 'jogador entra', 'jogadores entram')} no top 10 em relação à base: "
                    f"{_lista(entram)}." if entram else "o top 10 do recorte é o mesmo da base."))
        elif lista_base[0]["id"] != topo["id"]:
            out["destacar"].append(f"No cenário {rotulo_cenario(f.peso)}, o líder muda: na base era "
                                   f"{lista_base[0]['nome']}.")

    # Agir. Classe com desfecho: a decisão já foi tomada; a ação útil é calibrar a confiança na nota.
    if f.ano <= ultimo_ano_com_desfecho:
        alvos = [j["nome"] for j in acima[:3] + abaixo[:2]]
        out["agir"].append(
            f"Classe com desfecho conhecido: abra o perfil de {_lista(alvos)} e confira se a divergência entre nota e "
            "Draft se confirmou na NFL. É assim que se calibra o quanto confiar na nota nas classes atuais."
            if alvos else "Classe com desfecho conhecido e sem divergência relevante entre nota e Draft: compare a "
            "ordem com a produção real na tela Validação.")
        return out
    if acima:
        out["agir"].append(f"Priorize a revisão de vídeo de {_lista([j['nome'] for j in acima[:3]])}: o perfil "
                           "nos dados é melhor que a posição no Draft. Antes de concluir, verifique o que o mercado "
                           "viu e a nota não vê (lesão, esquema, nível da competição).")
    if indefinidos:
        out["agir"].append(f"Obtenha os números de Pro Day de {_lista([j['nome'] for j in indefinidos[:2]])} "
                           "antes de compará-los com os demais.")
    if abaixo:
        out["agir"].append(f"Para {_lista([j['nome'] for j in abaixo[:2]])}, confirme no vídeo o que justificou a "
                           "1ª rodada: estes indicadores não medem rota, mãos nem separação.")
    if empatados and not out["agir"]:
        out["agir"].append(f"Para desempatar {_lista([topo['nome'], empatados[0]['nome']])}, compare os dois lado "
                           "a lado: a nota sozinha não os separa.")
    if not out["agir"]:
        out["agir"].append("Neste recorte, nota e Draft contam a mesma história: os dados não dão motivo para "
                           "mudar a ordem de estudo. Use o perfil de cada jogador para os detalhes.")
    return out



# ---------- Perfil ----------
def textos_perfil(j: dict, *, peso: int, jardas_vizinhos: list[float], mediana_rodada: tuple[float | None, int],
                  ultimo_ano_com_desfecho: int) -> dict:
    conf = f", {j['conferencia']}" if j.get("conferencia") else ""
    out = {"descrever": [
        f"**{j['nome']}**: WR draftado em {j['ano']} (rodada {j['rodada']}, pick {j['pick']}, {j['time_nfl']}), "
        f"vindo de {j['universidade']}{conf}. No cenário **{rotulo_cenario(peso)}** ({peso}% atlético), a nota "
        f"está no percentil **{_p(j['nota'])}** entre {GRUPO_TXT}."], "destacar": [], "agir": []}

    medidos = {i["id"]: j[f"p_{i['id']}"] for i in INDICADORES if j[f"p_{i['id']}"] is not None}
    if len(medidos) < MIN_INDICADORES_PERFIL:
        out["destacar"].append(f"Só {len(medidos)} de 6 indicadores têm dado: não apontamos ponto forte nem fraco.")
    else:
        alto, baixo = max(medidos.values()), min(medidos.values())
        if alto - baixo < 15:
            out["destacar"].append(f"Perfil equilibrado: todos os indicadores medidos ficam entre os percentis "
                                   f"{_p(baixo)} e {_p(alto)}.")
        else:
            fortes = [NOME[k] for k, v in medidos.items() if alto - v < LIMIAR_EMPATE]
            fracos = [NOME[k] for k, v in medidos.items() if v - baixo < LIMIAR_EMPATE]
            out["destacar"].append(f"Ponto mais forte: {_lista(fortes)} (percentil {_p(alto)}). "
                                   f"Mais fraco: {_lista(fracos)} (percentil {_p(baixo)}).")
    if j["s_breakout_idade"] == "nao_atingiu":
        out["destacar"].append("Nenhuma temporada universitária com 20% das jardas do time: a idade de breakout "
                               "entra com a pior posição (é resultado, não dado faltante).")

    falta = ausentes(j)
    amp = _amplitude(j)
    if falta:
        trecho = (f"a nota pode ir de {_p(j['faixa_min'])} a {_p(j['faixa_max'])}" if amp >= 1
                  else "neste cenário isso não muda a nota")
        extra = " Com essa amplitude, a posição dele no ranking **não está definida**." if amp > FAIXA_LARGA else ""
        out["destacar"].append(f"Sem dado: {_testes_faltando(j)}; {trecho}.{extra}")

    nv = len(jardas_vizinhos)
    if nv < VIZINHOS_MIN:
        out["destacar"].append(f"Só {nv} WRs do grupo têm nota a até 5 pontos desta: amostra pequena demais para "
                               "dizer como esse perfil produziu na NFL.")
    else:
        v = sorted(jardas_vizinhos)
        q = lambda p: v[min(len(v) - 1, int(p * (len(v) - 1) + 0.5))]
        acima = sum(x >= 2000 for x in v) / nv
        out["destacar"].append(
            f"Entre os {nv} WRs do grupo com nota parecida (±5 pontos), a mediana foi de {_num(q(0.5))} jardas "
            f"nas 3 primeiras temporadas, e {round(acima * 100)}% passaram de 2.000. A variação é grande: metade "
            f"ficou entre {_num(q(0.25))} e {_num(q(0.75))}.")

    if j.get("tem_desfecho"):
        med, n_rod = mediana_rodada
        frase = f"Na NFL, produziu **{_num(j['jardas'])} jardas** nas 3 primeiras temporadas ({j['jogos']} jogos)"
        if med is not None and n_rod >= VIZINHOS_MIN:
            frase += f"; a mediana dos WRs de {j['rodada']}ª rodada do grupo é {_num(med)}"
        out["destacar"].append(frase + ".")
    elif j["ano"] > ultimo_ano_com_desfecho:
        out["destacar"].append("Ainda sem 3 temporadas completas na NFL: não há desfecho para comparar.")
    else:
        out["destacar"].append("Sem identificador na base da NFL: desfecho indisponível.")

    # Agir. Com desfecho conhecido, a pergunta muda de "o que fazer" para "a nota acertou aqui?".
    med, n_rod = mediana_rodada
    if j.get("tem_desfecho") and med is not None and n_rod >= VIZINHOS_MIN:
        lado = "acima" if j["jardas"] >= med else "abaixo"
        if j["nota"] >= NOTA_ALTA and lado == "abaixo":
            frase = ("Em retrospecto, a nota alta não se confirmou: ele ficou abaixo da mediana da rodada. Vale "
                     "entender o que a nota não viu (lesão, contexto, papel no ataque) antes de confiar em perfis "
                     "parecidos.")
        elif j["nota"] <= NOTA_BAIXA and lado == "acima":
            frase = ("Em retrospecto, a nota baixa não se confirmou: ele produziu acima da mediana da rodada. É um "
                     "lembrete de que a nota é segunda opinião: o que ela não mede pesou aqui.")
        elif NOTA_BAIXA < j["nota"] < NOTA_ALTA:
            frase = (f"A nota era intermediária e ele produziu {lado} da mediana da rodada: caso sem sinal forte "
                     "para calibrar a confiança na nota.")
        else:
            frase = (f"Em retrospecto, nota e desfecho são coerentes (nota {'alta' if j['nota'] >= NOTA_ALTA else 'baixa'}"
                     f", produção {lado} da mediana da rodada): serve de referência para perfis parecidos nas "
                     "classes atuais.")
        out["agir"].append(frase)
        return out
    if amp > FAIXA_LARGA:
        out["agir"].append(f"Antes de usar esta nota, obtenha os números de Pro Day de {_testes_faltando(j)}.")
    if j["nota"] >= NOTA_ALTA and j["rodada"] >= RODADA_TARDIA:
        out["agir"].append("O perfil nos dados é melhor que a posição no Draft: vale revisão de vídeo para "
                           "entender a divergência (lesão, esquema, nível da competição).")
    elif j["nota"] <= NOTA_BAIXA and j["rodada"] == 1:
        out["agir"].append("O mercado viu algo que estes indicadores não medem: confirme no vídeo rota, mãos e "
                           "separação antes de se apoiar no pick.")
    atl, prod = _media_bloco(j, "atletico"), _media_bloco(j, "producao")
    if atl is not None and prod is not None:
        if prod - atl >= DIF_BLOCOS:
            out["agir"].append(f"Perfil sustentado por produção (média {_p(prod)}) mais que por atleticismo "
                               f"(média {_p(atl)}): confirme em vídeo a separação contra cobertura.")
        elif atl - prod >= DIF_BLOCOS:
            out["agir"].append(f"Perfil sustentado por atleticismo (média {_p(atl)}) mais que por produção "
                               f"(média {_p(prod)}): investigue o contexto universitário (quarterback, esquema, "
                               "concorrência por alvos) antes de projetar.")
    if not out["agir"]:
        out["agir"].append("Nota e Draft estão alinhados: os dados não dão motivo para mudar a prioridade de "
                           "estudo deste jogador.")
    return out


# ---------- Comparar ----------
def textos_comparar(js: list[dict], *, peso: int) -> dict:
    if len(js) < 2:
        return {"descrever": ["Escolha de 2 a 4 jogadores para comparar."], "destacar": [], "agir": [
            "Use a busca acima ou o botão “Comparar” no perfil de um jogador."]}
    out = {"descrever": [f"Comparando {_lista([j['nome'] for j in js])} no cenário **{rotulo_cenario(peso)}** "
                         f"({peso}% atlético). Percentis entre {GRUPO_TXT}."], "destacar": [], "agir": []}
    ordem = sorted(js, key=lambda j: -j["nota"])
    a, b = ordem[0], ordem[1]
    if a["nota"] - b["nota"] < LIMIAR_EMPATE:
        out["destacar"].append(f"{_lista([a['nome'], b['nome']])} estão tecnicamente empatados na nota "
                               f"({_p(a['nota'])} e {_p(b['nota'])}).")
    else:
        out["destacar"].append(f"**{a['nome']}** tem a maior nota (percentil {_p(a['nota'])}), "
                               f"{_p(a['nota'] - b['nota'])} pontos acima de {b['nome']}.")

    if len(js) == 2:
        comuns = [i["id"] for i in INDICADORES if a[f"p_{i['id']}"] is not None and b[f"p_{i['id']}"] is not None]
        if not comuns:
            out["destacar"].append("Os dois não têm nenhum indicador medido em comum.")
        else:
            dif = {k: a[f"p_{k}"] - b[f"p_{k}"] for k in comuns}
            vence_a = sum(d >= LIMIAR_EMPATE for d in dif.values())
            vence_b = sum(d <= -LIMIAR_EMPATE for d in dif.values())
            maior = max(dif, key=lambda k: abs(dif[k]))
            quem = a if dif[maior] > 0 else b
            out["destacar"].append(
                f"Nos {len(comuns)} indicadores medidos nos dois, {a['nome']} fica à frente em {vence_a}, "
                f"{b['nome']} em {vence_b} e {len(comuns) - vence_a - vence_b} ficam empatados. A maior diferença "
                f"é em {NOME[maior].lower()} ({_p(abs(dif[maior]))} pontos, a favor de {quem['nome']}).")
            if len(comuns) < 6:
                fora = 6 - len(comuns)
                out["destacar"].append(f"{_plural(fora, 'indicador fica', 'indicadores ficam')} fora da comparação "
                                       "por falta de dado em pelo menos um dos dois.")
    else:
        for i in INDICADORES:
            vals = [(j[f"p_{i['id']}"], j["nome"]) for j in js if j[f"p_{i['id']}"] is not None]
            if len(vals) >= 2:
                v, nome = max(vals)
                if v - sorted(vals)[-2][0] >= 15:
                    out["destacar"].append(f"Em {i['nome'].lower()}, {nome} se destaca (percentil {_p(v)}).")

    incompletos = [j for j in js if _amplitude(j) > FAIXA_LARGA]
    if incompletos:
        out["agir"].append(f"A ordem depende de testes ausentes de {_lista([j['nome'] for j in incompletos])}: "
                           "obtenha os números de Pro Day antes de decidir entre eles.")
    elif a["nota"] - b["nota"] < LIMIAR_EMPATE:
        out["agir"].append("A nota não separa os dois primeiros: a decisão fica com o vídeo e as entrevistas.")
    else:
        out["agir"].append(f"Pelos dados, {a['nome']} tem o perfil mais forte nesta comparação; use o vídeo para "
                           "confirmar se a vantagem aparece em campo.")
    return out


# ---------- Validação ----------
def textos_validacao(m: dict, peso: int, parcial_por_peso: dict[int, float],
                     por_classe: list[dict] | None = None) -> dict:
    """`m`: métricas do peso atual, por nome ("passados.parcial_nota_desfecho_dado_pick" -> {valor, ic_min, ...})."""
    parcial = m["passados.parcial_nota_desfecho_dado_pick"]
    pick = m["passados.pick_x_desfecho"]
    nota = m["passados.nota_x_desfecho"]
    seg = m["passados_segunda_metade.parcial_nota_desfecho_dado_pick"]
    f = lambda x: f"{x:+.2f}".replace(".", ",")
    out = {"descrever": [
        f"Validação no cenário **{rotulo_cenario(peso)}** ({peso}% atlético) com {nota['n']} WRs draftados de "
        "2010 a 2023. Desfecho: jardas na temporada regular nas 3 primeiras temporadas (0 para quem não jogou)."],
        "destacar": [], "agir": []}
    out["destacar"].append(f"O pick real ordena a produção melhor que a nota (Spearman {f(pick['valor'])} contra "
                           f"{f(nota['valor'])}), como esperado: o mercado vê vídeo e exames, e pick alto joga mais.")
    inclui_zero = parcial["ic_min"] <= 0 <= parcial["ic_max"]
    out["destacar"].append(
        f"Descontado o pick, a nota mantém correlação de {f(parcial['valor'])} com a produção "
        f"(IC 95%: {f(parcial['ic_min'])} a {f(parcial['ic_max'])}): " +
        ("o intervalo inclui zero, então não dá para afirmar sinal além do pick neste cenário." if inclui_zero
         else "sinal pequeno, mas o intervalo não inclui zero."))
    if seg["ic_min"] <= 0 <= seg["ic_max"]:
        out["destacar"].append(f"Nos Drafts de 2017 a 2023 o sinal cai para {f(seg['valor'])} e o intervalo "
                               "inclui zero: ele pode estar enfraquecendo.")
    classes = [r for r in (por_classe or []) if r["metrica"] == "nota_x_desfecho"]
    if classes:
        positivas = sum(r["ic_min"] > 0 for r in classes)
        n_medio = round(sum(r["n"] for r in classes) / len(classes))
        out["destacar"].append(
            f"Classe a classe (cerca de {n_medio} WRs cada), o intervalo da nota × produção fica acima de zero em "
            f"{positivas} de {len(classes)} classes. Amostras desse tamanho são pequenas demais para julgar a nota "
            "por uma classe só: o sinal aparece no conjunto.")
    melhor = max(parcial_por_peso, key=parcial_por_peso.get)
    if melhor != peso and parcial_por_peso[melhor] - parcial_por_peso[peso] >= 0.02:
        out["agir"].append(f"Com {melhor}% de peso atlético a validação é um pouco melhor "
                           f"({f(parcial_por_peso[melhor])}). Use a nota como segunda opinião ao lado do Draft, "
                           "com mais peso na produção que no Combine.")
    else:
        out["agir"].append("Use a nota como segunda opinião ao lado do Draft, não como substituta: o ganho além "
                           "do pick é pequeno.")
    return out
