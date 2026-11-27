import re
from datetime import datetime


def higienizar_documento(dados: dict) -> dict:
    #Remove tudo que não for dígito e aplica a máscara de CNPJ (14) ou CPF (11)
    numeros_doc = re.sub(r"\D", "", str(dados.get("cnpj", "")))

    if len(numeros_doc) == 14:
        dados["cnpj"] = (
            f"{numeros_doc[:2]}.{numeros_doc[2:5]}.{numeros_doc[5:8]}/"
            f"{numeros_doc[8:12]}-{numeros_doc[12:]}"
        )
    elif len(numeros_doc) == 11:
        dados["cnpj"] = (
            f"{numeros_doc[:3]}.{numeros_doc[3:6]}.{numeros_doc[6:9]}-{numeros_doc[9:]}"
        )
    else:
        dados["cnpj"] = numeros_doc if numeros_doc else "INVÁLIDO / INCOMPLETO"
        dados["confianca"] = "Revisar"

    #Normaliza separadores e valida se a data existe no calendário (DD/MM/AAAA)
    data_str = (
        str(dados.get("data_emissao", ""))
        .replace("-", "/")
        .replace(".", "/")
        .strip()
    )
    try:
        datetime.strptime(data_str, "%d/%m/%Y")
        dados["data_emissao"] = data_str
    except ValueError:
        dados["confianca"] = "Revisar"

    #Garante que o valor total seja um float positivo com 2 casas decimais
    try:
        valor = float(dados.get("valor_total", 0))
        dados["valor_total"] = round(valor, 2)
        if valor <= 0:
            dados["confianca"] = "Revisar"
    except (ValueError, TypeError):
        dados["valor_total"] = 0.0
        dados["confianca"] = "Revisar"

    #Remove quebras de linha e espaços duplicados no nome do fornecedor
    dados["fornecedor"] = " ".join(str(dados.get("fornecedor", "")).split()).strip()
    if not dados["fornecedor"]:
        dados["fornecedor"] = "NÃO IDENTIFICADO"
        dados["confianca"] = "Revisar"

    return dados