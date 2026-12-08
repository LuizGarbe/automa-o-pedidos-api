"""Consulta de CEP usando a API ViaCEP."""
import json
import logging

import requests

from src import config

logger = logging.getLogger(__name__)

# guarda CEPs já consultados para não repetir requisições
_cache = {}


def limpar_cep(cep):
    """Deixa só os dígitos. Ex.: '01310-100' -> '01310100'."""
    return "".join(c for c in str(cep) if c.isdigit())


def cep_tem_formato_valido(cep):
    """Um CEP brasileiro tem 8 dígitos."""
    return len(limpar_cep(cep)) == 8


def _consultar_offline(cep):
    with open(config.ARQUIVO_CEPS_OFFLINE, encoding="utf-8") as arquivo:
        return json.load(arquivo).get(cep)


def consultar_cep(cep, offline=False):
    """Retorna {"cidade": ..., "uf": ...} ou None se não encontrar."""
    cep = limpar_cep(cep)
    if len(cep) != 8:
        return None

    if offline:
        return _consultar_offline(cep)

    if cep in _cache:
        return _cache[cep]

    try:
        resposta = requests.get(config.URL_CEP.format(cep=cep), timeout=config.TIMEOUT)
        resposta.raise_for_status()
        dados = resposta.json()
    except (requests.RequestException, ValueError) as erro:
        logger.warning("Erro ao consultar o CEP %s: %s", cep, erro)
        return None

    if dados.get("erro"):  # CEP com formato certo, mas que não existe
        resultado = None
    else:
        resultado = {"cidade": dados.get("localidade"), "uf": dados.get("uf")}

    _cache[cep] = resultado
    return resultado
