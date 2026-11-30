<script setup lang="ts">
import { computed, ref } from 'vue'
import { useDocumentStore } from '../stores/documents'
import AppIcon from './AppIcon.vue'

const MAX_ARQUIVOS = 5
const MAX_TAMANHO_MB = 5
const MAX_TAMANHO_BYTES = MAX_TAMANHO_MB * 1024 * 1024

const store = useDocumentStore()

const inputArquivoRef = ref<HTMLInputElement | null>(null)
const arrastandoSobre = ref(false)
const erroValidacaoLocal = ref<string | null>(null)

const ocupado = computed(() => store.carregando || store.carregandoDemo)

function abrirSeletorArquivos() {
  if (ocupado.value) return
  erroValidacaoLocal.value = null
  inputArquivoRef.value?.click()
}

function validarEEnviar(listaArquivos: FileList | File[]) {
  erroValidacaoLocal.value = null
  store.limparErro()

  const arquivos = Array.from(listaArquivos)
  if (arquivos.length === 0) return

  if (arquivos.length > MAX_ARQUIVOS) {
    erroValidacaoLocal.value = `Selecione no máximo ${MAX_ARQUIVOS} arquivos PDF por vez.`
    return
  }

  for (const arquivo of arquivos) {
    const ehPdf =
      arquivo.type === 'application/pdf' || arquivo.name.toLowerCase().endsWith('.pdf')

    if (!ehPdf) {
      erroValidacaoLocal.value = `O arquivo "${arquivo.name}" não é um PDF válido.`
      return
    }

    if (arquivo.size > MAX_TAMANHO_BYTES) {
      erroValidacaoLocal.value = `O arquivo "${arquivo.name}" ultrapassa o limite de ${MAX_TAMANHO_MB} MB.`
      return
    }
  }

  store.processarArquivos(arquivos)
}

function aoSelecionarNoInput(event: Event) {
  const target = event.target as HTMLInputElement
  if (target.files) {
    validarEEnviar(target.files)
    // Limpa o input para permitir reenviar o mesmo arquivo se o usuário limpar a tabela
    target.value = ''
  }
}

function aoEntrarArrastando() {
  if (!ocupado.value) {
    arrastandoSobre.value = true
  }
}

function aoSairArrastando(event: DragEvent) {
  const container = event.currentTarget as HTMLElement | null
  const destino = event.relatedTarget as Node | null
  // Evita que a borda pisque quando o cursor passa sobre textos ou ícones internos
  if (!container?.contains(destino)) {
    arrastandoSobre.value = false
  }
}

function aoSoltarArquivos(event: DragEvent) {
  arrastandoSobre.value = false
  if (ocupado.value) return

  if (event.dataTransfer?.files) {
    validarEEnviar(event.dataTransfer.files)
  }
}

function aoAcionarDemonstracao() {
  if (ocupado.value) return
  erroValidacaoLocal.value = null
  store.carregarDemonstracao()
}
</script>

<template>
  <section class="space-y-3">
    <div
      role="button"
      tabindex="0"
      :aria-disabled="ocupado"
      @click="abrirSeletorArquivos"
      @keydown.enter.prevent="abrirSeletorArquivos"
      @keydown.space.prevent="abrirSeletorArquivos"
      @dragenter.prevent="aoEntrarArrastando"
      @dragover.prevent="aoEntrarArrastando"
      @dragleave.prevent="aoSairArrastando"
      @drop.prevent="aoSoltarArquivos"
      class="group relative flex flex-col items-center justify-center rounded-2xl border-2 border-dashed px-6 py-10 text-center transition-all duration-200 select-none"
      :class="[
        ocupado
          ? 'cursor-not-allowed border-border-subtle bg-surface-900/50 opacity-75'
          : arrastandoSobre
            ? 'cursor-copy border-accent-primary bg-purple-500/10 shadow-lg shadow-purple-500/10'
            : 'cursor-pointer border-border-subtle bg-surface-900 hover:border-purple-500/60 hover:bg-surface-850',
      ]"
    >
      <input
        ref="inputArquivoRef"
        type="file"
        accept=".pdf,application/pdf"
        multiple
        class="hidden"
        @change="aoSelecionarNoInput"
      />

      <!-- Estado de Processamento -->
      <template v-if="ocupado">
        <div
          class="mb-4 flex h-12 w-12 items-center justify-center rounded-xl border border-purple-500/30 bg-purple-500/15 text-accent-glow"
        >
          <AppIcon name="spinner" class="h-6 w-6 animate-spin" />
        </div>
        <h2 class="text-base font-semibold text-zinc-100">
          {{
            store.carregandoDemo
              ? 'Carregando e analisando PDFs de demonstração...'
              : 'Extraindo dados estruturados com IA...'
          }}
        </h2>
        <p class="mt-1 max-w-md text-sm text-zinc-400">
          Lendo texto dos PDFs, validando CNPJs e classificando categorias em paralelo.
        </p>
      </template>

      <!-- Estado Padrão / Pronto para Upload -->
      <template v-else>
        <div
          class="mb-4 flex h-12 w-12 items-center justify-center rounded-xl border border-border-subtle bg-surface-850 text-zinc-300 transition-colors group-hover:border-purple-500/40 group-hover:text-accent-glow"
        >
          <AppIcon name="upload" class="h-6 w-6" />
        </div>

        <h2 class="text-base font-semibold text-zinc-100">
          Arraste suas notas fiscais ou recibos em PDF aqui
        </h2>
        <p class="mt-1 text-sm text-zinc-400">
          ou <span class="font-medium text-accent-glow underline-offset-4 group-hover:underline">clique para selecionar</span> no computador
        </p>
        <p class="mt-2 text-xs text-zinc-500">
          Máximo de {{ MAX_ARQUIVOS }} arquivos PDF por lote • Até {{ MAX_TAMANHO_MB }} MB por arquivo
        </p>

        <!-- Botão de Live Demo isolado do clique do container -->
        <div class="mt-6 flex items-center gap-3" @click.stop>
          <span class="text-xs text-zinc-500">Sem PDFs agora?</span>
          <button
            type="button"
            @click="aoAcionarDemonstracao"
            class="inline-flex items-center gap-2 rounded-lg border border-purple-500/30 bg-purple-500/10 px-3.5 py-1.5 text-xs font-medium text-purple-300 transition hover:border-purple-400/50 hover:bg-purple-500/20 hover:text-white cursor-pointer"
          >
            <AppIcon name="sparkles" class="h-3.5 w-3.5 text-accent-glow" />
            Testar com 3 PDFs de Exemplo
          </button>
        </div>
      </template>
    </div>

    <!-- Alerta de Validação Local -->
    <div
      v-if="erroValidacaoLocal"
      role="alert"
      class="flex items-center justify-between gap-3 rounded-xl border border-amber-500/30 bg-amber-500/10 px-4 py-3 text-sm text-amber-200"
    >
      <div class="flex items-center gap-2.5">
        <AppIcon name="alert" class="h-4 w-4 shrink-0 text-amber-400" />
        <span>{{ erroValidacaoLocal }}</span>
      </div>
      <button
        type="button"
        @click="erroValidacaoLocal = null"
        class="rounded-md p-1 text-amber-300/70 hover:bg-amber-500/20 hover:text-amber-200 cursor-pointer"
        aria-label="Fechar aviso"
      >
        <AppIcon name="x" class="h-4 w-4" />
      </button>
    </div>
  </section>
</template>