"""Leitura, validação e tratamento dos pedidos com pandas."""
import logging

import pandas as pd

from src import config
from src.api_cep import cep_tem_formato_valido, consultar_cep, limpar_cep

logger = logging.getLogger(__name__)

COLUNAS_OBRIGATORIAS = ["id_pedido", "cliente", "produto", "valor", "moeda", "cep", "data_pedido"]


def ler_pedidos(caminho):
    """Lê o CSV de pedidos. O CEP é lido como texto para não perder o zero à esquerda."""
    df = pd.read_csv(caminho, dtype={"cep": str})

    faltando = [c for c in COLUNAS_OBRIGATORIAS if c not in df.columns]
    if faltando:
        raise ValueError(f"Colunas faltando no CSV: {faltando}")

    df["moeda"] = df["moeda"].str.strip().str.upper()
    df["data_pedido"] = pd.to_datetime(df["data_pedido"], errors="coerce")
    return df


def validar_pedidos(df):
    """Adiciona a coluna 'erro' (vazia quando o pedido está ok)."""
    df = df.copy()
    df["erro"] = ""

    def marcar(condicao, mensagem):
        # acrescenta a mensagem nas linhas que atendem à condição
        df.loc[condicao, "erro"] = df.loc[condicao, "erro"] + mensagem + "; "

    marcar(df["cliente"].isna() | (df["cliente"].astype(str).str.strip() == ""), "cliente vazio")
    marcar(df["valor"].isna() | (df["valor"] <= 0), "valor inválido")
    marcar(~df["moeda"].isin(config.MOEDAS_ACEITAS), "moeda não suportada")
    marcar(~df["cep"].apply(cep_tem_formato_valido), "CEP com formato inválido")
    marcar(df["data_pedido"].isna(), "data inválida")

    df["erro"] = df["erro"].str.rstrip("; ")
    return df


def converter_para_brl(df, cotacoes):
    """Cria a coluna valor_brl multiplicando o valor pela cotação da moeda."""
    df = df.copy()
    df["valor_brl"] = (df["valor"] * df["moeda"].map(cotacoes)).round(2)
    return df


def enriquecer_com_cep(df, offline=False):
    """Descobre cidade e UF de cada pedido a partir do CEP."""
    df = df.copy()
    cidades, ufs = [], []

    for cep in df["cep"]:
        info = consultar_cep(limpar_cep(cep), offline=offline)
        cidades.append(info["cidade"] if info else None)
        ufs.append(info["uf"] if info else None)

    df["cidade"] = cidades
    df["uf"] = ufs
    # CEP com formato correto mas não encontrado também é um problema
    sem_endereco = df["uf"].isna() & (df["erro"] == "")
    df.loc[sem_endereco, "erro"] = "CEP não encontrado"
    return df


def separar_validos_e_invalidos(df):
    validos = df[df["erro"] == ""].copy()
    invalidos = df[df["erro"] != ""].copy()
    return validos, invalidos


def resumo_por_uf(validos):
    """Total vendido e quantidade de pedidos por estado."""
    resumo = (
        validos.groupby("uf")
        .agg(qtd_pedidos=("id_pedido", "count"), total_brl=("valor_brl", "sum"))
        .sort_values("total_brl", ascending=False)
        .reset_index()
    )
    resumo["ticket_medio_brl"] = (resumo["total_brl"] / resumo["qtd_pedidos"]).round(2)
    resumo["total_brl"] = resumo["total_brl"].round(2)
    return resumo
