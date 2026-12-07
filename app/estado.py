"""Estado da interface <-> query string. A URL é a fonte da verdade.

Cada página lê os parâmetros da URL ao abrir (ler_*) e, a cada mudança de controle, a aplicação reescreve a
URL com para_query(). Por isso um link copiado reabre exatamente a mesma visão.

Parâmetro inválido nunca derruba a página: volta ao padrão e gera um aviso visível, para o usuário saber
que a visão não é a que o link pedia.

Política de persistência ao trocar de rota (documentada no relatório, Tabela de filtros):
- peso atlético (o cenário): vale em todas as rotas;
- classe, nível da conferência, rodadas e mínimo de indicadores: são do Ranking; ficam guardados na sessão
  e voltam quando o usuário retorna ao Ranking pelo menu;
- jogadores em comparação: só na rota /comparar.
Este módulo não importa Dash nem o banco, para ser testável isolado.
"""

from dataclasses import dataclass, field, replace
from urllib.parse import urlencode

PESOS = [0, 10, 20, 30, 40, 50]  # % do perfil atlético na nota
PESO_BASE = 20
CENARIOS = {0: "Só produção", 20: "Base", 40: "Atlético"}
NIVEIS = ["power", "g5", "fcs"]
RODADAS = (1, 7)
MAX_INDICADORES = 6
MAX_COMPARAR = 4
VISTAS = {"barras": "Ranking", "cenarios": "Quem muda com o cenário", "draft": "Nota × Draft"}


def rotulo_cenario(peso: int) -> str:
    return CENARIOS.get(peso, "Personalizado")


@dataclass(frozen=True)
class FiltrosRanking:
    ano: int
    peso: int = PESO_BASE
    niveis: tuple[str, ...] = tuple(NIVEIS)  # nenhum marcado é um recorte vazio legítimo, não "todos"
    rodada_min: int = RODADAS[0]
    rodada_max: int = RODADAS[1]
    min_ind: int = 0
    vista: str = "barras"  # como o recorte é desenhado; não filtra nada
    avisos: tuple[str, ...] = field(default=(), compare=False)

    def ativos(self) -> dict[str, "FiltrosRanking"]:
        """Cada filtro além da classe -> a mesma consulta sem ele. Serve ao estado vazio ("o que afrouxar")."""
        alt = {}
        if self.niveis != tuple(NIVEIS):
            alt["nível da conferência"] = replace(self, niveis=tuple(NIVEIS))
        if (self.rodada_min, self.rodada_max) != RODADAS:
            alt["rodadas"] = replace(self, rodada_min=RODADAS[0], rodada_max=RODADAS[1])
        if self.min_ind:
            alt["mínimo de indicadores medidos"] = replace(self, min_ind=0)
        return alt


def _int(valor, padrao: int, validos, nome: str, avisos: list[str]) -> int:
    if valor in (None, ""):
        return padrao
    try:
        v = int(valor)
    except (TypeError, ValueError):
        v = None
    if v not in validos:
        avisos.append(f"O link pedia {nome} = “{valor}”, que não existe; usamos {padrao}.")
        return padrao
    return v


def ler_peso(query: dict, avisos: list[str]) -> int:
    return _int(query.get("peso"), PESO_BASE, PESOS, "peso atlético", avisos)


def ler_ranking(query: dict, anos: list[int]) -> FiltrosRanking:
    avisos: list[str] = []
    ano = _int(query.get("ano"), max(anos), anos, "classe", avisos)
    peso = ler_peso(query, avisos)

    # Sem o parâmetro = todos; "niveis=" vazio = nenhum (o usuário desmarcou tudo)
    niveis = tuple(NIVEIS)
    if "niveis" in query:
        pedidos = [n for n in str(query["niveis"] or "").split(",") if n]
        niveis = tuple(n for n in NIVEIS if n in pedidos)  # ordem canônica: mesma visão -> mesma URL
        if len(niveis) != len(set(pedidos)):
            avisos.append("Algum nível de conferência do link não existe e foi ignorado.")

    rmin, rmax = RODADAS
    if query.get("rodadas"):
        try:
            a, b = (int(x) for x in str(query["rodadas"]).split("-"))
            if not RODADAS[0] <= a <= b <= RODADAS[1]:
                raise ValueError
            rmin, rmax = a, b
        except ValueError:
            avisos.append(f"O link pedia rodadas = “{query['rodadas']}”; usamos todas (1 a 7).")

    min_ind = _int(query.get("min_ind"), 0, range(MAX_INDICADORES + 1), "mínimo de indicadores", avisos)
    vista = query.get("vista") or "barras"
    if vista not in VISTAS:
        avisos.append(f"O link pedia a visão “{vista}”, que não existe; mostramos o ranking.")
        vista = "barras"
    return FiltrosRanking(ano, peso, niveis, rmin, rmax, min_ind, vista, tuple(avisos))


def query_ranking(f: FiltrosRanking) -> str:
    """Só grava o que difere do padrão (exceto classe e peso, sempre explícitos): URLs curtas e estáveis."""
    q = {"ano": f.ano, "peso": f.peso}
    if f.niveis != tuple(NIVEIS):
        q["niveis"] = ",".join(f.niveis)
    if (f.rodada_min, f.rodada_max) != RODADAS:
        q["rodadas"] = f"{f.rodada_min}-{f.rodada_max}"
    if f.min_ind:
        q["min_ind"] = f.min_ind
    if f.vista != "barras":
        q["vista"] = f.vista
    return "?" + urlencode(q, safe=",")


def ler_ids(query: dict, existentes: set[str], avisos: list[str]) -> list[str]:
    pedidos = [x for x in str(query.get("ids") or "").split(",") if x]
    ids = list(dict.fromkeys(x for x in pedidos if x in existentes))  # sem repetidos, na ordem do link
    if len(ids) < len(set(pedidos)):
        avisos.append("Algum jogador do link não existe na base e foi ignorado.")
    if len(ids) > MAX_COMPARAR:
        avisos.append(f"A comparação aceita até {MAX_COMPARAR} jogadores; usamos os {MAX_COMPARAR} primeiros.")
        ids = ids[:MAX_COMPARAR]
    return ids


def query_peso(peso: int, **extra) -> str:
    q = {k: v for k, v in extra.items() if v not in (None, "", [], ())}
    return "?" + urlencode({**q, "peso": peso}, safe=",")
