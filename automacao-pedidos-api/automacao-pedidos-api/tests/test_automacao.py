"""Testes básicos. As chamadas de API são simuladas (mock), então não precisam de internet.

Rodar com:  pytest
"""
from unittest.mock import MagicMock, patch

import pandas as pd
import requests

from src import api_cep
from src.api_cep import cep_tem_formato_valido, consultar_cep, limpar_cep
from src.api_cotacao import buscar_cotacoes
from src.processamento import converter_para_brl, resumo_por_uf, validar_pedidos


def montar_df():
    return pd.DataFrame(
        {
            "id_pedido": [1, 2, 3, 4],
            "cliente": ["Ana", "Bruno", "", "Diego"],
            "produto": ["A", "B", "C", "D"],
            "valor": [100.0, -5.0, 50.0, 10.0],
            "moeda": ["BRL", "USD", "BRL", "GBP"],
            "cep": ["01310-100", "20040020", "1234", "80010000"],
            "data_pedido": pd.to_datetime(["2026-11-01"] * 4),
        }
    )


def test_limpar_cep():
    assert limpar_cep("01310-100") == "01310100"


def test_formato_do_cep():
    assert cep_tem_formato_valido("01310-100")
    assert not cep_tem_formato_valido("1234")


def test_validacao_marca_erros():
    df = validar_pedidos(montar_df())
    assert df.loc[0, "erro"] == ""
    assert "valor inválido" in df.loc[1, "erro"]
    assert "cliente vazio" in df.loc[2, "erro"]
    assert "CEP com formato inválido" in df.loc[2, "erro"]
    assert "moeda não suportada" in df.loc[3, "erro"]


def test_conversao_para_brl():
    df = montar_df().iloc[:2]
    df = converter_para_brl(df, {"BRL": 1.0, "USD": 5.0})
    assert df.loc[0, "valor_brl"] == 100.0
    assert df.loc[1, "valor_brl"] == -25.0


def test_resumo_por_uf():
    validos = pd.DataFrame(
        {"id_pedido": [1, 2, 3], "uf": ["SP", "SP", "RJ"], "valor_brl": [100.0, 50.0, 30.0]}
    )
    resumo = resumo_por_uf(validos)
    assert resumo.loc[0, "uf"] == "SP"
    assert resumo.loc[0, "total_brl"] == 150.0
    assert resumo.loc[0, "ticket_medio_brl"] == 75.0


@patch("src.api_cotacao.requests.get")
def test_cotacao_via_api(mock_get):
    resposta = MagicMock()
    resposta.json.return_value = {"USDBRL": {"bid": "5.10"}, "EURBRL": {"bid": "6.00"}}
    mock_get.return_value = resposta

    cotacoes, origem = buscar_cotacoes()
    assert origem == "api"
    assert cotacoes == {"BRL": 1.0, "USD": 5.10, "EUR": 6.00}


@patch("src.api_cotacao.requests.get", side_effect=requests.ConnectionError("sem internet"))
def test_cotacao_usa_offline_quando_api_falha(_mock_get):
    cotacoes, origem = buscar_cotacoes()
    assert origem == "offline"
    assert "USD" in cotacoes


@patch("src.api_cep.requests.get")
def test_consulta_cep_valido(mock_get):
    api_cep._cache.clear()
    resposta = MagicMock()
    resposta.json.return_value = {"localidade": "São Paulo", "uf": "SP"}
    mock_get.return_value = resposta

    assert consultar_cep("01310-100") == {"cidade": "São Paulo", "uf": "SP"}


@patch("src.api_cep.requests.get")
def test_consulta_cep_inexistente(mock_get):
    api_cep._cache.clear()
    resposta = MagicMock()
    resposta.json.return_value = {"erro": True}
    mock_get.return_value = resposta

    assert consultar_cep("99999-999") is None
