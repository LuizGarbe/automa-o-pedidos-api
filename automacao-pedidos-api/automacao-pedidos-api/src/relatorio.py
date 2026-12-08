"""Geração do relatório em Excel."""
import pandas as pd
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter


def _formatar_aba(aba):
    """Cabeçalho em negrito com fundo cinza e colunas com largura ajustada."""
    for celula in aba[1]:
        celula.font = Font(bold=True)
        celula.fill = PatternFill("solid", start_color="D9D9D9")

    for coluna in aba.columns:
        maior = max(len(str(c.value)) if c.value is not None else 0 for c in coluna)
        aba.column_dimensions[get_column_letter(coluna[0].column)].width = min(maior + 3, 45)

    aba.freeze_panes = "A2"


def gerar_excel(validos, invalidos, resumo_uf, caminho):
    """Cria um .xlsx com três abas: pedidos válidos, resumo por UF e pedidos com erro."""
    with pd.ExcelWriter(caminho, engine="openpyxl") as escritor:
        validos.to_excel(escritor, sheet_name="Pedidos válidos", index=False)
        resumo_uf.to_excel(escritor, sheet_name="Resumo por UF", index=False)
        invalidos.to_excel(escritor, sheet_name="Pedidos com erro", index=False)

        for aba in escritor.book.worksheets:
            _formatar_aba(aba)
    return caminho
