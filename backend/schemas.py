from pydantic import BaseModel, Field
from typing import Literal, List


class DocumentoExtraido(BaseModel):
    arquivo_origem: str = Field(
        default="",
        description="Nome do arquivo PDF processado"
    )
    fornecedor: str = Field(
        description="Nome ou Razão Social do emissor do documento"
    )
    cnpj: str = Field(
        description="CNPJ ou CPF do emissor (apenas dígitos ou formatado)"
    )
    data_emissao: str = Field(
        description="Data de emissão no formato DD/MM/AAAA"
    )
    valor_total: float = Field(
        description="Valor total numérico do documento em reais"
    )
    categoria: Literal["Serviços", "Insumos", "Logística", "Software", "Outros"] = Field(
        description="Categoria mais adequada para a despesa"
    )
    confianca: Literal["Alta", "Revisar"] = Field(
        description="Marque 'Revisar' se algum campo estiver ilegível, ambíguo ou ausente"
    )


class ExportRequest(BaseModel):
    documentos: List[DocumentoExtraido]