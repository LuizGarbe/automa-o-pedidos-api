"""Ponto de entrada: roda todo o fluxo de automação.

Uso:
    python -m src.main                 # usa as APIs reais
    python -m src.main --offline       # usa os arquivos de exemplo (sem internet)
"""
import argparse
import logging
from datetime import datetime

from src import config
from src.api_cotacao import buscar_cotacoes
from src.processamento import (
    converter_para_brl,
    enriquecer_com_cep,
    ler_pedidos,
    resumo_por_uf,
    separar_validos_e_invalidos,
    validar_pedidos,
)
from src.relatorio import gerar_excel


def configurar_log():
    config.OUTPUT_DIR.mkdir(exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[
            logging.FileHandler(config.OUTPUT_DIR / "automacao.log", encoding="utf-8"),
            logging.StreamHandler(),
        ],
    )


def main():
    parser = argparse.ArgumentParser(description="Automação de relatório de pedidos")
    parser.add_argument("--entrada", default=str(config.DATA_DIR / "pedidos_exemplo.csv"))
    parser.add_argument("--offline", action="store_true", help="não usa as APIs da internet")
    args = parser.parse_args()

    configurar_log()
    log = logging.getLogger("main")
    log.info("Início da automação (offline=%s)", args.offline)

    # 1. ler e validar os pedidos
    pedidos = ler_pedidos(args.entrada)
    log.info("%d pedidos lidos de %s", len(pedidos), args.entrada)
    pedidos = validar_pedidos(pedidos)

    # 2. cotação das moedas (API)
    cotacoes, origem = buscar_cotacoes(offline=args.offline)
    log.info("Cotações (%s): %s", origem, cotacoes)
    pedidos = converter_para_brl(pedidos, cotacoes)

    # 3. cidade e UF a partir do CEP (API)
    pedidos = enriquecer_com_cep(pedidos, offline=args.offline)

    # 4. separar, resumir e gerar o relatório
    validos, invalidos = separar_validos_e_invalidos(pedidos)
    resumo = resumo_por_uf(validos)

    nome = f"relatorio_pedidos_{datetime.now():%Y%m%d_%H%M}.xlsx"
    caminho = config.OUTPUT_DIR / nome
    gerar_excel(validos, invalidos, resumo, caminho)

    log.info("%d pedidos válidos | %d com erro", len(validos), len(invalidos))
    log.info("Total vendido: R$ %.2f", validos["valor_brl"].sum())
    log.info("Relatório salvo em %s", caminho)


if __name__ == "__main__":
    main()
