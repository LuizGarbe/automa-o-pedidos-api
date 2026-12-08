"""Configurações gerais do projeto (caminhos, URLs das APIs e moedas aceitas)."""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"

# APIs públicas e gratuitas (não precisam de chave)
URL_COTACAO = "https://economia.awesomeapi.com.br/json/last/{pares}"
URL_CEP = "https://viacep.com.br/ws/{cep}/json/"

TIMEOUT = 10  # segundos de espera por resposta das APIs

MOEDAS_ACEITAS = ["BRL", "USD", "EUR"]

# Arquivos usados no modo offline (quando não há internet ou a API cai)
ARQUIVO_COTACOES_OFFLINE = DATA_DIR / "cotacoes_exemplo.json"
ARQUIVO_CEPS_OFFLINE = DATA_DIR / "ceps_exemplo.json"
