"""Testes de desempenho do modelo: o portão de qualidade antes de qualquer implantação.

Os testes avaliam o modelo no conjunto de teste (holdout) exportado pelo notebook,
dados que o modelo nunca viu no treino. Se um novo modelo não atingir os limites
abaixo, os testes falham e ele não deve substituir o modelo atual.

Para testar um modelo candidato sem substituir o atual:
    MODEL_PATH=caminho/do/candidato.pkl pytest
"""

import pandas as pd
import pytest
from sklearn.metrics import accuracy_score, f1_score, recall_score

from ml.modelo import DESCRICOES, PASTA_MODELO, carregar_modelo

# Requisitos de desempenho
ACURACIA_MINIMA = 0.93
F1_MACRO_MINIMO = 0.93
RECALL_MINIMO_POR_CLASSE = 0.85

CLASSE_ALVO = "NObeyesdad"


@pytest.fixture(scope="module")
def modelo():
    return carregar_modelo()


@pytest.fixture(scope="module")
def dados_teste():
    golden = pd.read_csv(PASTA_MODELO / "golden_test.csv")
    return golden.drop(columns=CLASSE_ALVO), golden[CLASSE_ALVO]


@pytest.fixture(scope="module")
def previsoes(modelo, dados_teste):
    X_teste, _ = dados_teste
    return modelo.predict(X_teste)


def test_acuracia_minima(dados_teste, previsoes):
    _, y_teste = dados_teste
    acuracia = accuracy_score(y_teste, previsoes)
    assert acuracia >= ACURACIA_MINIMA, (
        f"Acurácia {acuracia:.3f} abaixo do mínimo exigido ({ACURACIA_MINIMA})"
    )


def test_f1_macro_minimo(dados_teste, previsoes):
    """F1 macro dá o mesmo peso a todas as classes: um modelo que ignora uma classe é reprovado."""
    _, y_teste = dados_teste
    f1 = f1_score(y_teste, previsoes, average="macro")
    assert f1 >= F1_MACRO_MINIMO, f"F1 macro {f1:.3f} abaixo do mínimo exigido ({F1_MACRO_MINIMO})"


@pytest.mark.parametrize("classe", list(DESCRICOES))
def test_recall_minimo_por_classe(dados_teste, previsoes, classe):
    """Cada nível precisa ser reconhecido na maioria dos casos, não só a média geral."""
    _, y_teste = dados_teste
    recall = recall_score(y_teste == classe, previsoes == classe)
    assert recall >= RECALL_MINIMO_POR_CLASSE, (
        f"Recall de {classe} = {recall:.3f}, abaixo do mínimo ({RECALL_MINIMO_POR_CLASSE})"
    )


def test_modelo_conhece_todas_as_classes(modelo):
    assert set(modelo.classes_) == set(DESCRICOES)
