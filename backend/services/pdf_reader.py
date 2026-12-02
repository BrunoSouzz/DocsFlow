import pymupdf  # PyMuPDF


def extrair_texto_pdf(conteudo_bytes: bytes, nome_arquivo: str) -> str:
    try:
        doc = pymupdf.open(stream=conteudo_bytes, filetype="pdf")
    except Exception as e:
        raise ValueError(f"Não foi possível abrir o PDF '{nome_arquivo}': {str(e)}")

    texto_paginas = []
    for pagina in doc:
        texto_paginas.append(pagina.get_text("text"))

    doc.close()
    texto_completo = "\n".join(texto_paginas).strip()

    if not texto_completo:
        raise ValueError(
            f"O arquivo '{nome_arquivo}' não contém texto legível (pode ser uma imagem escaneada)."
        )

    return texto_completo