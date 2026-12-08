"""Busca a cotação de moedas em reais usando a AwesomeAPI."""
import json
import logging

import requests

from src import config

logger = logging.getLogger(__name__)


def carregar_cotacoes_offline():
    """Lê cotações salvas em arquivo (plano B quando a API falha)."""
    with open(config.ARQUIVO_COTACOES_OFFLINE, encoding="utf-8") as arquivo:
        return json.load(arquivo)


def buscar_cotacoes(moedas=("USD", "EUR"), offline=False):
    """Retorna (cotacoes, origem).

    cotacoes: dicionário como {"BRL": 1.0, "USD": 5.4, "EUR": 6.2}
    origem: "api" ou "offline", para registrar de onde veio o dado.
    """
    if offline:
        return carregar_cotacoes_offline(), "offline"

    pares = ",".join(f"{moeda}-BRL" for moeda in moedas)
    url = config.URL_COTACAO.format(pares=pares)

    try:
        resposta = requests.get(url, timeout=config.TIMEOUT)
        resposta.raise_for_status()  # gera erro se o status não for 200
        dados = resposta.json()

        cotacoes = {"BRL": 1.0}
        for moeda in moedas:
            # a API devolve chaves como "USDBRL"; "bid" é o preço de compra
            cotacoes[moeda] = float(dados[f"{moeda}BRL"]["bid"])
        return cotacoes, "api"

    except (requests.RequestException, ValueError, KeyError) as erro:
        logger.warning("Falha ao consultar cotações (%s). Usando dados offline.", erro)
        return carregar_cotacoes_offline(), "offline"
