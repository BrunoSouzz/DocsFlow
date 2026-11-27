import asyncio
import os
from pathlib import Path
from typing import List

from dotenv import load_dotenv
from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse
from google.genai.errors import APIError
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

from schemas import DocumentoExtraido, ExportRequest
from services.ai_extractor import extrair_dados_com_ia
from services.exporter import gerar_planilha_excel
from services.pdf_reader import extrair_texto_pdf
from services.sanitizer import higienizar_documento

load_dotenv()

limiter = Limiter(key_func=get_remote_address)

app = FastAPI(
    title="DocFlow AI API",
    description="API de triagem inteligente e extração estruturada de documentos PDF",
    version="1.0.0",
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

origens_permitidas = [
    origem.strip()
    for origem in os.getenv("ALLOWED_ORIGINS", "http://localhost:5173").split(",")
    if origem.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origens_permitidas,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

SAMPLES_DIR = Path("samples")
SAMPLES_DIR.mkdir(exist_ok=True)
TAMANHO_MAXIMO_BYTES = 5 * 1024 * 1024  # 5 MB por arquivo


async def _processar_unico_pdf(conteudo_bytes: bytes, nome: str) -> DocumentoExtraido:
    texto_bruto = extrair_texto_pdf(conteudo_bytes, nome)
    dados_ia = await extrair_dados_com_ia(texto_bruto, nome)
    dados_limpos = higienizar_documento(dados_ia)
    return DocumentoExtraido(**dados_limpos)


@app.get("/api/health")
def health_check():
    return {"status": "online", "service": "DocFlow AI"}


@app.get("/api/samples", response_model=List[str])
def listar_exemplos():
    return sorted(
        arquivo.name for arquivo in SAMPLES_DIR.glob("*.pdf") if arquivo.is_file()
    )


@app.get("/api/samples/{filename}")
def baixar_exemplo(filename: str):
    if Path(filename).name != filename or not filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Nome de arquivo inválido.")

    caminho_arquivo = SAMPLES_DIR / filename
    if not caminho_arquivo.is_file():
        raise HTTPException(status_code=404, detail="Arquivo de exemplo não encontrado.")

    return FileResponse(
        path=caminho_arquivo,
        media_type="application/pdf",
        filename=filename,
    )


@app.post("/api/extract", response_model=List[DocumentoExtraido])
@limiter.limit("10/minute")
async def extrair_documentos(
    request: Request,
    files: List[UploadFile] = File(...),
):
    if not files:
        raise HTTPException(status_code=400, detail="Nenhum arquivo enviado.")

    if len(files) > 5:
        raise HTTPException(
            status_code=400,
            detail="Envie no máximo 5 documentos PDF por lote.",
        )

    tarefas = []

    for arquivo in files:
        nome = arquivo.filename or "documento.pdf"

        if not nome.lower().endswith(".pdf"):
            raise HTTPException(
                status_code=400,
                detail=f"O arquivo '{nome}' não é um PDF válido.",
            )

        conteudo_bytes = await arquivo.read()

        if len(conteudo_bytes) > TAMANHO_MAXIMO_BYTES:
            raise HTTPException(
                status_code=413,
                detail=f"O arquivo '{nome}' excede o limite máximo de 5 MB.",
            )

        tarefas.append(_processar_unico_pdf(conteudo_bytes, nome))

    try:
        resultados = await asyncio.gather(*tarefas)
        return list(resultados)
    except ValueError as err:
        raise HTTPException(status_code=400, detail=str(err))
    except APIError as err:
        status = err.code if err.code in (429, 503) else 502
        raise HTTPException(
            status_code=status,
            detail=f"Serviço de IA temporariamente indisponível ({err.code}). Tente novamente em instantes.",
        )
    except RuntimeError as err:
        raise HTTPException(status_code=500, detail=str(err))
    except Exception as err:
        raise HTTPException(
            status_code=500,
            detail=f"Erro inesperado ao processar documentos: {str(err)}",
        )


@app.post("/api/export")
def exportar_excel(payload: ExportRequest):
    if not payload.documentos:
        raise HTTPException(
            status_code=400,
            detail="A lista de documentos para exportação está vazia.",
        )

    buffer_excel = gerar_planilha_excel(payload.documentos)

    headers = {
        "Content-Disposition": 'attachment; filename="docflow_relatorio.xlsx"'
    }

    return StreamingResponse(
        buffer_excel,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers=headers,
    )