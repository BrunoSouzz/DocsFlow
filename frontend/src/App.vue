<script setup lang="ts">
import { useDocumentStore } from './stores/documents'
import AppIcon from './components/AppIcon.vue'
import FileDropzone from './components/FileDropZone.vue'
import DocumentsTable from './components/documentsTable.vue'

const store = useDocumentStore()
</script>

<template>
  <div class="min-h-screen flex flex-col bg-surface-950 text-zinc-100">
    <!-- Cabeçalho Superior -->
    <header class="sticky top-0 z-20 border-b border-border-subtle bg-surface-950/85 backdrop-blur-md">
      <div class="mx-auto flex max-w-6xl items-center justify-between px-4 py-3.5 sm:px-6">
        <div class="flex items-center gap-3">
          <!-- Marca SVG inline -->
          <div
            class="flex h-9 w-9 items-center justify-center rounded-xl border border-purple-500/30 bg-purple-500/15 text-accent-glow shadow-inner"
          >
            <svg
              xmlns="http://www.w3.org/2000/svg"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              stroke-width="2"
              stroke-linecap="round"
              stroke-linejoin="round"
              class="h-5 w-5"
              aria-hidden="true"
            >
              <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" />
              <polyline points="14 2 14 8 20 8" />
              <path d="m9 15 2 2 4-4" />
            </svg>
          </div>

          <div>
            <div class="flex items-center gap-2">
              <span class="text-base font-bold tracking-tight text-white">DocFlow AI</span>
              <span
                class="rounded-full border border-purple-500/30 bg-purple-500/10 px-2 py-0.5 text-[10px] font-semibold tracking-wide text-purple-300 uppercase"
              >
                v1.0
              </span>
            </div>
            <p class="text-xs text-zinc-400">Triagem Fiscal & Extração Estruturada de PDFs</p>
          </div>
        </div>

        <div class="hidden items-center gap-2 text-xs text-zinc-400 sm:flex">
          <span class="h-2 w-2 rounded-full bg-emerald-400"></span>
          <span>FastAPI + Gemini Structured Output</span>
        </div>
      </div>
    </header>

    <!-- Área Principal -->
    <main class="mx-auto w-full max-w-6xl flex-1 space-y-8 px-4 py-8 sm:px-6">
      <!-- Título e Contexto -->
      <div class="space-y-1.5">
        <h1 class="text-2xl font-bold tracking-tight text-white sm:text-3xl">
          Extração inteligente de notas e recibos
        </h1>
        <p class="max-w-2xl text-sm text-zinc-400">
          Envie documentos em PDF para extrair automaticamente fornecedor, CNPJ, data de emissão,
          categoria e valor total com validação de confiança e exportação direta para Excel.
        </p>
      </div>

      <!-- Alerta Global de Erros da API -->
      <div
        v-if="store.erro"
        role="alert"
        class="flex items-start justify-between gap-3 rounded-xl border border-red-500/30 bg-red-500/10 px-4 py-3.5 text-sm text-red-200"
      >
        <div class="flex items-start gap-2.5">
          <AppIcon name="alert" class="mt-0.5 h-4 w-4 shrink-0 text-red-400" />
          <div>
            <p class="font-medium text-red-100">Não foi possível concluir a operação</p>
            <p class="mt-0.5 text-xs text-red-200/90">{{ store.erro }}</p>
          </div>
        </div>

        <button
          type="button"
          @click="store.limparErro()"
          class="rounded-md p-1 text-red-300/70 transition hover:bg-red-500/20 hover:text-red-100 cursor-pointer"
          aria-label="Fechar mensagem de erro"
        >
          <AppIcon name="x" class="h-4 w-4" />
        </button>
      </div>

      <!-- Zona de Upload / Live Demo -->
      <FileDropzone />

      <!-- Tabela Interativa de Resultados -->
      <DocumentsTable />
    </main>

    <!-- Rodapé Discreto -->
    <footer class="border-t border-border-subtle py-4 text-center text-xs text-zinc-500">
      DocFlow AI • Processamento assíncrono em lote com validação Pydantic & Exportação OpenPyXL
    </footer>
  </div>
</template>