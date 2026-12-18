"""Validação dos dados de entrada enviados para predição.

Os intervalos numéricos correspondem ao domínio dos dados de treino: valores fora
deles são rejeitados, porque o modelo não sabe se comportar bem nessas regiões.
"""

CAMPOS_NUMERICOS = {
    "Age": (14, 61),
    "Height": (1.45, 1.98),
    "Weight": (39, 173),
    "FCVC": (1, 3),
    "NCP": (1, 4),
    "CH2O": (1, 3),
    "FAF": (0, 3),
    "TUE": (0, 2),
}

FREQUENCIAS = ("no", "Sometimes", "Frequently", "Always")
SIM_NAO = ("yes", "no")

CAMPOS_CATEGORICOS = {
    "Gender": ("Female", "Male"),
    "family_history_with_overweight": SIM_NAO,
    "FAVC": SIM_NAO,
    "CAEC": FREQUENCIAS,
    "SMOKE": SIM_NAO,
    "SCC": SIM_NAO,
    "CALC": FREQUENCIAS,
    "MTRANS": ("Public_Transportation", "Walking", "Automobile", "Motorbike", "Bike"),
}


class ErroValidacao(ValueError):
    """Entrada inválida. Guarda a lista de problemas encontrados."""

    def __init__(self, erros: list[str]):
        super().__init__("; ".join(erros))
        self.erros = erros


def validar_entrada(dados: dict) -> dict:
    """Confere campos obrigatórios, tipos e intervalos.

    Retorna um novo dicionário só com os campos esperados (numéricos já convertidos
    para float). Levanta ErroValidacao listando todos os problemas de uma vez.
    """
    if not isinstance(dados, dict):
        raise ErroValidacao(["O corpo da requisição deve ser um objeto JSON."])

    erros = []
    entrada = {}

    for campo, (minimo, maximo) in CAMPOS_NUMERICOS.items():
        valor = dados.get(campo)
        if valor is None:
            erros.append(f"Campo obrigatório ausente: {campo}.")
            continue
        # bool é subclasse de int em Python, então é recusado explicitamente
        if isinstance(valor, bool) or not isinstance(valor, (int, float)):
            erros.append(f"{campo} deve ser numérico.")
            continue
        if not minimo <= valor <= maximo:
            erros.append(f"{campo} deve estar entre {minimo} e {maximo}.")
            continue
        entrada[campo] = float(valor)

    for campo, opcoes in CAMPOS_CATEGORICOS.items():
        valor = dados.get(campo)
        if valor is None:
            erros.append(f"Campo obrigatório ausente: {campo}.")
        elif valor not in opcoes:
            erros.append(f"{campo} deve ser um de: {', '.join(opcoes)}.")
        else:
            entrada[campo] = valor

    if erros:
        raise ErroValidacao(erros)
    return entrada
