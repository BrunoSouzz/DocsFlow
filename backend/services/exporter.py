from io import BytesIO
from typing import List
import pandas as pd
from schemas import DocumentoExtraido


def gerar_planilha_excel(documentos: List[DocumentoExtraido]) -> BytesIO:
    #Converte os objetos Pydantic em dicionários com cabeçalhos legíveis
    registros = [
        {
            "Arquivo de Origem": doc.arquivo_origem,
            "Fornecedor": doc.fornecedor,
            "CNPJ / CPF": doc.cnpj,
            "Data de Emissão": doc.data_emissao,
            "Valor Total (R$)": doc.valor_total,
            "Categoria": doc.categoria,
            "Status": doc.confianca,
        }
        for doc in documentos
    ]

    #Cria a estrutura tabular (DataFrame) e o buffer em memória RAM
    df = pd.DataFrame(registros)
    buffer = BytesIO()

    #Escreve o DataFrame no buffer usando o motor OpenPyXL
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Documentos Extraídos")
        worksheet = writer.sheets["Documentos Extraídos"]

        #Ajusta a largura das colunas e aplica formatação monetária
        for col in worksheet.columns:
            letra_coluna = col[0].column_letter
            maior_tamanho = max(len(str(cell.value or "")) for cell in col)
            worksheet.column_dimensions[letra_coluna].width = maior_tamanho + 5

            #Formata as células da coluna de valor como moeda brasileira (mantendo como número)
            if col[0].value == "Valor Total (R$)":
                for cell in col[1:]:
                    cell.number_format = "R$ #,##0.00"

    #Rebobina o ponteiro do buffer para o início antes de devolver
    buffer.seek(0)
    return buffer