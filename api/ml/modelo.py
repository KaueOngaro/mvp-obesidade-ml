"""Carga do modelo de machine learning e predição."""

import json
import os
from pathlib import Path

import joblib
import pandas as pd

PASTA_MODELO = Path(__file__).resolve().parent.parent / "ml_model"
CAMINHO_MODELO_PADRAO = PASTA_MODELO / "obesity_pipeline.pkl"
CAMINHO_INFO = PASTA_MODELO / "model_info.json"

DESCRICOES = {
    "Insufficient_Weight": "Abaixo do peso",
    "Normal_Weight": "Peso normal",
    "Overweight_Level_I": "Sobrepeso nível I",
    "Overweight_Level_II": "Sobrepeso nível II",
    "Obesity_Type_I": "Obesidade grau I",
    "Obesity_Type_II": "Obesidade grau II",
    "Obesity_Type_III": "Obesidade grau III",
}


def caminho_modelo() -> Path:
    """Caminho do arquivo do modelo.

    Pode ser trocado pela variável de ambiente MODEL_PATH, o que permite rodar os
    testes contra um modelo candidato antes de substituí-lo.
    """
    return Path(os.environ.get("MODEL_PATH", CAMINHO_MODELO_PADRAO))


def carregar_modelo(caminho: Path | None = None):
    """Carrega o pipeline exportado pelo notebook (pré-processamento + classificador).

    Atenção: joblib/pickle executa código ao carregar. Só carregue arquivos de origem confiável.
    """
    return joblib.load(caminho or caminho_modelo())


def carregar_info() -> dict:
    """Metadados do modelo gerados pelo notebook (algoritmo, métricas, versões)."""
    with open(CAMINHO_INFO, encoding="utf-8") as arquivo:
        return json.load(arquivo)


def calcular_imc(peso: float, altura: float) -> float:
    return round(peso / altura ** 2, 1)


def prever(modelo, entrada: dict) -> dict:
    """Classifica uma pessoa. `entrada` já deve ter passado por validar_entrada."""
    classe = modelo.predict(pd.DataFrame([entrada]))[0]
    return {
        "classe": classe,
        "descricao": DESCRICOES.get(classe, classe),
        "imc": calcular_imc(entrada["Weight"], entrada["Height"]),
    }
