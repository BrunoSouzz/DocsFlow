import { computed, ref } from 'vue'
import { defineStore } from 'pinia'
import type { DocumentoExtraido } from '@/types/document'
import {
  baixarExemploComoFile,
  exportarPlanilhaExcel,
  extrairDocumentos,
  listarExemplos,
} from '@/service/api'

export const useDocumentStore = defineStore('documents', () => {
  // Estado reativo
  const documentos = ref<DocumentoExtraido[]>([])
  const carregando = ref(false)
  const carregandoDemo = ref(false)
  const exportando = ref(false)
  const erro = ref<string | null>(null)

  // Getters calculados automaticamente
  const temDocumentos = computed(() => documentos.value.length > 0)

  const totalDocumentos = computed(() => documentos.value.length)

  const valorTotalGeral = computed(() =>
    documentos.value.reduce((acumulador, doc) => acumulador + (Number(doc.valor_total) || 0), 0),
  )

  const quantidadeParaRevisar = computed(
    () => documentos.value.filter((doc) => doc.confianca === 'Revisar').length,
  )

  // Ações (Actions)
  function limparErro() {
    erro.value = null
  }

  async function processarArquivos(arquivos: File[]) {
    if (arquivos.length === 0) return

    carregando.value = true
    erro.value = null

    try {
      const novosDocumentos = await extrairDocumentos(arquivos)
      documentos.value.push(...novosDocumentos)
    } catch (err) {
      erro.value = err instanceof Error ? err.message : 'Falha inesperada ao processar os PDFs.'
    } finally {
      carregando.value = false
    }
  }

  async function carregarDemonstracao() {
    carregandoDemo.value = true
    erro.value = null

    try {
      const nomesExemplos = await listarExemplos()
      if (nomesExemplos.length === 0) {
        throw new Error('Nenhum arquivo de exemplo disponível no servidor.')
      }

      // Baixa os 3 PDFs de exemplo em paralelo e converte para File
      const arquivosExemplo = await Promise.all(
        nomesExemplos.map((nome) => baixarExemploComoFile(nome)),
      )

      const novosDocumentos = await extrairDocumentos(arquivosExemplo)
      documentos.value.push(...novosDocumentos)
    } catch (err) {
      erro.value =
        err instanceof Error ? err.message : 'Não foi possível carregar os documentos de exemplo.'
    } finally {
      carregandoDemo.value = false
    }
  }

  function atualizarDocumento(indice: number, documentoAtualizado: DocumentoExtraido) {
    if (indice >= 0 && indice < documentos.value.length) {
      documentos.value[indice] = { ...documentoAtualizado }
    }
  }

  function removerDocumento(indice: number) {
    documentos.value.splice(indice, 1)
  }

  function limparDocumentos() {
    documentos.value = []
    erro.value = null
  }

  async function exportarExcel() {
    if (!temDocumentos.value) return

    exportando.value = true
    erro.value = null

    try {
      await exportarPlanilhaExcel(documentos.value)
    } catch (err) {
      erro.value = err instanceof Error ? err.message : 'Erro ao gerar a planilha Excel.'
    } finally {
      exportando.value = false
    }
  }

  return {
    documentos,
    carregando,
    carregandoDemo,
    exportando,
    erro,
    temDocumentos,
    totalDocumentos,
    valorTotalGeral,
    quantidadeParaRevisar,
    limparErro,
    processarArquivos,
    carregarDemonstracao,
    atualizarDocumento,
    removerDocumento,
    limparDocumentos,
    exportarExcel,
  }
})