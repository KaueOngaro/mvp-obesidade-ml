"""Testes das rotas da API."""

import pytest

from app import create_app

PESSOA_EXEMPLO = {
    "Gender": "Male", "Age": 30, "Height": 1.75, "Weight": 95,
    "family_history_with_overweight": "yes", "FAVC": "yes", "FCVC": 2, "NCP": 3,
    "CAEC": "Sometimes", "SMOKE": "no", "CH2O": 2, "SCC": "no",
    "FAF": 1, "TUE": 1, "CALC": "Sometimes", "MTRANS": "Automobile",
}


@pytest.fixture(scope="module")
def cliente():
    return create_app().test_client()


def test_health(cliente):
    resposta = cliente.get("/api/health")
    assert resposta.status_code == 200
    assert resposta.get_json() == {"status": "ok"}


def test_info_do_modelo(cliente):
    resposta = cliente.get("/api/modelo")
    assert resposta.status_code == 200
    assert "acuracia_teste" in resposta.get_json()


def test_predicao_valida(cliente):
    resposta = cliente.post("/api/predicao", json=PESSOA_EXEMPLO)
    corpo = resposta.get_json()
    assert resposta.status_code == 200
    assert corpo["classe"] == "Obesity_Type_I"
    assert corpo["descricao"] == "Obesidade grau I"
    assert corpo["imc"] == 31.0


def test_predicao_rejeita_campo_ausente(cliente):
    dados = {k: v for k, v in PESSOA_EXEMPLO.items() if k != "Weight"}
    resposta = cliente.post("/api/predicao", json=dados)
    assert resposta.status_code == 400
    assert any("Weight" in erro for erro in resposta.get_json()["erros"])


def test_predicao_rejeita_valor_fora_do_intervalo(cliente):
    resposta = cliente.post("/api/predicao", json={**PESSOA_EXEMPLO, "Height": 10})
    assert resposta.status_code == 400


def test_predicao_rejeita_categoria_desconhecida(cliente):
    resposta = cliente.post("/api/predicao", json={**PESSOA_EXEMPLO, "MTRANS": "Teleporte"})
    assert resposta.status_code == 400


def test_predicao_rejeita_corpo_que_nao_e_json(cliente):
    resposta = cliente.post("/api/predicao", data="isto não é json")
    assert resposta.status_code == 400
