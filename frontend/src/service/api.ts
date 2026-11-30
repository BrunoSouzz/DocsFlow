import type { DocumentoExtraido } from '@/types/document'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

async function tratarErroHttp(response: Response): Promise<never> {
  let mensagem = `Erro na comunicação com o servidor (Status ${response.status})`

  try {
    const erroJson = await response.json()
    if (typeof erroJson?.detail === 'string') {
      mensagem = erroJson.detail
    } else if (Array.isArray(erroJson?.detail)) {
      mensagem = erroJson.detail.map((item: { msg: string }) => item.msg).join(', ')
    }
  } catch {
    // Mantém a mensagem padrão caso o corpo não seja JSON
  }

  throw new Error(mensagem)
}

export async function listarExemplos(): Promise<string[]> {
  const response = await fetch(`${API_BASE_URL}/api/samples`)
  if (!response.ok) {
    await tratarErroHttp(response)
  }
  return response.json()
}

export async function baixarExemploComoFile(filename: string): Promise<File> {
  const response = await fetch(`${API_BASE_URL}/api/samples/${encodeURIComponent(filename)}`)
  if (!response.ok) {
    await tratarErroHttp(response)
  }

  const blob = await response.blob()
  return new File([blob], filename, { type: 'application/pdf' })
}

export async function extrairDocumentos(arquivos: File[]): Promise<DocumentoExtraido[]> {
  const formData = new FormData()
  for (const arquivo of arquivos) {
    formData.append('files', arquivo)
  }

  const response = await fetch(`${API_BASE_URL}/api/extract`, {
    method: 'POST',
    body: formData,
  })

  if (!response.ok) {
    await tratarErroHttp(response)
  }

  return response.json()
}

export async function exportarPlanilhaExcel(documentos: DocumentoExtraido[]): Promise<void> {
  const response = await fetch(`${API_BASE_URL}/api/export`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ documentos }),
  })

  if (!response.ok) {
    await tratarErroHttp(response)
  }

  const blob = await response.blob()
  const urlTemporaria = URL.createObjectURL(blob)

  const linkDownload = document.createElement('a')
  linkDownload.href = urlTemporaria
  linkDownload.download = 'docflow_relatorio.xlsx'
  document.body.appendChild(linkDownload)
  linkDownload.click()

  document.body.removeChild(linkDownload)
  URL.revokeObjectURL(urlTemporaria)
}