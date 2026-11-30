import { beforeEach, describe, expect, it, vi } from 'vitest'
import { createPinia, setActivePinia } from 'pinia'
import { useDocumentStore } from '../documents'
import * as api from '@/services/api'
import type { DocumentoExtraido } from '@/types/document'

vi.mock('@/services/api', () => ({
  listarExemplos: vi.fn(),
  baixarExemploComoFile: vi.fn(),
  extrairDocumentos: vi.fn(),
  exportarPlanilhaExcel: vi.fn(),
}))

const mockDocumentos: DocumentoExtraido[] = [
  {
    arquivo_origem: 'nota_ti.pdf',
    fornecedor: 'CLOUDCORE INFRAESTRUTURA LTDA',
    cnpj: '42.891.305/0001-74',
    data_emissao: '14/11/2026',
    valor_total: 1850.0,
    categoria: 'Software',
    confianca: 'Alta',
  },
  {
    arquivo_origem: 'recibo_insumos.pdf',
    fornecedor: 'Distribuidora Papel Ltda',
    cnpj: '094412200001',
    data_emissao: '22/11/2026',
    valor_total: 489.9,
    categoria: 'Insumos',
    confianca: 'Revisar',
  },
]

describe('useDocumentStore', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    vi.clearAllMocks()
  })

  it('deve iniciar com a lista vazia e indicadores zerados', () => {
    const store = useDocumentStore()

    expect(store.temDocumentos).toBe(false)
    expect(store.totalDocumentos).toBe(0)
    expect(store.valorTotalGeral).toBe(0)
    expect(store.quantidadeParaRevisar).toBe(0)
    expect(store.erro).toBeNull()
  })

  it('deve processar arquivos e calcular totalizadores e pendências corretamente', async () => {
    vi.mocked(api.extrairDocumentos).mockResolvedValueOnce(mockDocumentos)

    const store = useDocumentStore()
    const arquivoFake = new File(['conteudo'], 'teste.pdf', { type: 'application/pdf' })

    await store.processarArquivos([arquivoFake])

    expect(store.carregando).toBe(false)
    expect(store.totalDocumentos).toBe(2)
    expect(store.valorTotalGeral).toBeCloseTo(2339.9, 2)
    expect(store.quantidadeParaRevisar).toBe(1)
  })

  it('deve atualizar um documento editado e recalcular pendências de revisão', async () => {
    vi.mocked(api.extrairDocumentos).mockResolvedValueOnce([...mockDocumentos])

    const store = useDocumentStore()
    const arquivoFake = new File(['conteudo'], 'teste.pdf', { type: 'application/pdf' })
    await store.processarArquivos([arquivoFake])

    expect(store.quantidadeParaRevisar).toBe(1)

    const docAtualizado: DocumentoExtraido = {
      ...mockDocumentos[1]!,
      cnpj: '09.441.220/0001-55',
      confianca: 'Alta',
    }

    store.atualizarDocumento(1, docAtualizado)

    expect(store.documentos[1]?.cnpj).toBe('09.441.220/0001-55')
    expect(store.quantidadeParaRevisar).toBe(0)
  })

  it('deve capturar mensagens de erro da API e encerrar o estado de loading', async () => {
    vi.mocked(api.extrairDocumentos).mockRejectedValueOnce(
      new Error('Serviço de IA temporariamente indisponível (503).'),
    )

    const store = useDocumentStore()
    const arquivoFake = new File(['conteudo'], 'teste.pdf', { type: 'application/pdf' })

    await store.processarArquivos([arquivoFake])

    expect(store.carregando).toBe(false)
    expect(store.temDocumentos).toBe(false)
    expect(store.erro).toBe('Serviço de IA temporariamente indisponível (503).')
  })

  it('deve remover linhas individuais e limpar toda a lista', async () => {
    vi.mocked(api.extrairDocumentos).mockResolvedValueOnce([...mockDocumentos])

    const store = useDocumentStore()
    const arquivoFake = new File(['conteudo'], 'teste.pdf', { type: 'application/pdf' })
    await store.processarArquivos([arquivoFake])

    store.removerDocumento(0)
    expect(store.totalDocumentos).toBe(1)
    expect(store.valorTotalGeral).toBeCloseTo(489.9, 2)

    store.limparDocumentos()
    expect(store.temDocumentos).toBe(false)
    expect(store.valorTotalGeral).toBe(0)
  })
})