<script setup lang="ts">
import { ref } from 'vue'
import { useDocumentStore } from '../stores/documents'
import {
  CATEGORIAS_DISPONIVEIS,
  type CategoriaDocumento,
  type DocumentoExtraido,
  type NivelConfianca,
} from '../types/document'
import AppIcon from './AppIcon.vue'

const store = useDocumentStore()

const indiceEditando = ref<number | null>(null)
const rascunhoEdicao = ref<DocumentoExtraido | null>(null)

const formatadorMoeda = new Intl.NumberFormat('pt-BR', {
  style: 'currency',
  currency: 'BRL',
})

function formatarValor(valor: number): string {
  return formatadorMoeda.format(Number(valor) || 0)
}

function classeBadgeCategoria(categoria: CategoriaDocumento): string {
  const estilos: Record<CategoriaDocumento, string> = {
    Software: 'border-purple-500/30 bg-purple-500/10 text-purple-300',
    Logística: 'border-sky-500/30 bg-sky-500/10 text-sky-300',
    Insumos: 'border-amber-500/30 bg-amber-500/10 text-amber-300',
    Serviços: 'border-indigo-500/30 bg-indigo-500/10 text-indigo-300',
    Outros: 'border-zinc-600/40 bg-zinc-800/60 text-zinc-300',
  }
  return estilos[categoria]
}

function iniciarEdicao(indice: number) {
  const docOriginal = store.documentos[indice]
  if (!docOriginal) return

  indiceEditando.value = indice
  rascunhoEdicao.value = {
    ...docOriginal,
    // Ao abrir revisão manual, sugere 'Alta' como padrão caso o usuário valide os dados
    confianca: docOriginal.confianca === 'Revisar' ? 'Alta' : docOriginal.confianca,
  }
}

function cancelarEdicao() {
  indiceEditando.value = null
  rascunhoEdicao.value = null
}

function salvarEdicao(indice: number) {
  if (!rascunhoEdicao.value) return

  store.atualizarDocumento(indice, {
    ...rascunhoEdicao.value,
    fornecedor: rascunhoEdicao.value.fornecedor.trim() || 'Fornecedor não informado',
    cnpj: rascunhoEdicao.value.cnpj.trim(),
    data_emissao: rascunhoEdicao.value.data_emissao.trim(),
    valor_total: Number(rascunhoEdicao.value.valor_total) || 0,
  })

  cancelarEdicao()
}

function removerLinha(indice: number) {
  if (indiceEditando.value === indice) {
    cancelarEdicao()
  }
  store.removerDocumento(indice)
}
</script>

<template>
  <section v-if="store.temDocumentos" class="space-y-5">
    <!-- Cards de Resumo (KPIs) -->
    <div class="grid grid-cols-1 gap-4 sm:grid-cols-3">
      <div class="rounded-xl border border-border-subtle bg-surface-900 p-4">
        <p class="text-xs font-medium tracking-wider text-zinc-400 uppercase">
          Documentos Processados
        </p>
        <p class="mt-1.5 text-2xl font-semibold text-zinc-100">
          {{ store.totalDocumentos }}
        </p>
      </div>

      <div class="rounded-xl border border-border-subtle bg-surface-900 p-4">
        <p class="text-xs font-medium tracking-wider text-zinc-400 uppercase">
          Valor Total Consolidado
        </p>
        <p class="mt-1.5 text-2xl font-semibold text-emerald-400">
          {{ formatarValor(store.valorTotalGeral) }}
        </p>
      </div>

      <div
        class="rounded-xl border p-4 transition-colors"
        :class="
          store.quantidadeParaRevisar > 0
            ? 'border-amber-500/40 bg-amber-500/5'
            : 'border-border-subtle bg-surface-900'
        "
      >
        <p class="text-xs font-medium tracking-wider text-zinc-400 uppercase">
          Pendentes de Revisão
        </p>
        <div class="mt-1.5 flex items-center gap-2">
          <p
            class="text-2xl font-semibold"
            :class="store.quantidadeParaRevisar > 0 ? 'text-amber-300' : 'text-zinc-100'"
          >
            {{ store.quantidadeParaRevisar }}
          </p>
          <span
            v-if="store.quantidadeParaRevisar > 0"
            class="rounded-full bg-amber-500/15 px-2 py-0.5 text-xs font-medium text-amber-300"
          >
            Atenção
          </span>
        </div>
      </div>
    </div>

    <!-- Barra de Ações da Tabela -->
    <div
      class="flex flex-col justify-between gap-3 rounded-t-2xl border border-b-0 border-border-subtle bg-surface-900 px-5 py-4 sm:flex-row sm:items-center"
    >
      <div>
        <h3 class="text-base font-semibold text-zinc-100">Documentos Extraídos</h3>
        <p class="text-xs text-zinc-400">
          Revise os campos sinalizados e clique no ícone de lápis se precisar corrigir algum dado.
        </p>
      </div>

      <div class="flex flex-wrap items-center gap-2.5">
        <button
          type="button"
          @click="store.limparDocumentos()"
          :disabled="store.exportando"
          class="inline-flex items-center gap-1.5 rounded-lg border border-border-subtle bg-surface-850 px-3 py-2 text-xs font-medium text-zinc-300 transition hover:border-red-500/40 hover:bg-red-500/10 hover:text-red-300 disabled:opacity-50 cursor-pointer"
        >
          <AppIcon name="trash" class="h-3.5 w-3.5" />
          Limpar Lista
        </button>

        <button
          type="button"
          @click="store.exportarExcel()"
          :disabled="store.exportando || indiceEditando !== null"
          :title="
            indiceEditando !== null
              ? 'Salve ou cancele a edição da linha antes de exportar'
              : 'Baixar planilha formatada em Excel'
          "
          class="inline-flex items-center gap-2 rounded-lg bg-accent-primary px-4 py-2 text-xs font-semibold text-white shadow-sm shadow-purple-500/20 transition hover:bg-purple-500 disabled:cursor-not-allowed disabled:opacity-50 cursor-pointer"
        >
          <AppIcon
            :name="store.exportando ? 'spinner' : 'download'"
            class="h-4 w-4"
            :class="{ 'animate-spin': store.exportando }"
          />
          {{ store.exportando ? 'Gerando Excel...' : 'Exportar Planilha (.xlsx)' }}
        </button>
      </div>
    </div>

    <!-- Tabela Responsiva -->
    <div class="-mt-5 overflow-x-auto rounded-b-2xl border border-border-subtle bg-surface-900">
      <table class="w-full border-collapse text-left text-sm">
        <thead>
          <tr
            class="border-b border-border-subtle bg-surface-850/70 text-xs font-medium tracking-wider text-zinc-400 uppercase"
          >
            <th class="px-4 py-3.5">Arquivo</th>
            <th class="px-4 py-3.5">Fornecedor / Emissor</th>
            <th class="px-4 py-3.5">CNPJ</th>
            <th class="px-4 py-3.5">Emissão</th>
            <th class="px-4 py-3.5">Categoria</th>
            <th class="px-4 py-3.5 text-right">Valor Total</th>
            <th class="px-4 py-3.5 text-center">Confiança</th>
            <th class="px-4 py-3.5 text-right">Ações</th>
          </tr>
        </thead>

        <tbody class="divide-y divide-border-subtle">
          <tr
            v-for="(doc, indice) in store.documentos"
            :key="`${doc.arquivo_origem}-${indice}`"
            class="transition-colors"
            :class="
              doc.confianca === 'Revisar' && indiceEditando !== indice
                ? 'bg-amber-500/40 hover:bg-amber-500/8'
                : 'hover:bg-surface-850/60'
            "
          >
            <!-- MODO EDIÇÃO INLINE -->
            <template v-if="indiceEditando === indice && rascunhoEdicao">
              <td class="px-4 py-3 font-mono text-xs text-zinc-400">
                {{ doc.arquivo_origem }}
              </td>

              <td class="px-4 py-2.5">
                <input
                  v-model="rascunhoEdicao.fornecedor"
                  type="text"
                  class="w-full min-w-45 rounded-md border border-purple-500/50 bg-surface-950 px-2.5 py-1.5 text-xs text-zinc-100 focus:border-accent-primary focus:outline-none"
                />
              </td>

              <td class="px-4 py-2.5">
                <input
                  v-model="rascunhoEdicao.cnpj"
                  type="text"
                  class="w-36 rounded-md border border-purple-500/50 bg-surface-950 px-2.5 py-1.5 font-mono text-xs text-zinc-100 focus:border-accent-primary focus:outline-none"
                />
              </td>

              <td class="px-4 py-2.5">
                <input
                  v-model="rascunhoEdicao.data_emissao"
                  type="text"
                  placeholder="DD/MM/AAAA"
                  class="w-28 rounded-md border border-purple-500/50 bg-surface-950 px-2.5 py-1.5 text-xs text-zinc-100 focus:border-accent-primary focus:outline-none"
                />
              </td>

              <td class="px-4 py-2.5">
                <select
                  v-model="rascunhoEdicao.categoria"
                  class="rounded-md border border-purple-500/50 bg-surface-950 px-2.5 py-1.5 text-xs text-zinc-100 focus:border-accent-primary focus:outline-none"
                >
                  <option
                    v-for="cat in CATEGORIAS_DISPONIVEIS"
                    :key="cat"
                    :value="cat"
                  >
                    {{ cat }}
                  </option>
                </select>
              </td>

              <td class="px-4 py-2.5 text-right">
                <input
                  v-model.number="rascunhoEdicao.valor_total"
                  type="number"
                  step="0.01"
                  min="0"
                  class="w-28 rounded-md border border-purple-500/50 bg-surface-950 px-2.5 py-1.5 text-right font-mono text-xs text-zinc-100 focus:border-accent-primary focus:outline-none"
                />
              </td>

              <td class="px-4 py-2.5 text-center">
                <select
                  v-model="rascunhoEdicao.confianca"
                  class="rounded-md border border-purple-500/50 bg-surface-950 px-2 py-1.5 text-xs text-zinc-100 focus:border-accent-primary focus:outline-none"
                >
                  <option value="Alta">Alta</option>
                  <option value="Revisar">Revisar</option>
                </select>
              </td>

              <td class="px-4 py-2.5 text-right">
                <div class="inline-flex items-center justify-end gap-1.5">
                  <button
                    type="button"
                    @click="salvarEdicao(indice)"
                    title="Salvar alterações"
                    class="rounded-md bg-emerald-500/20 p-1.5 text-emerald-300 transition hover:bg-emerald-500/30 cursor-pointer"
                  >
                    <AppIcon name="check" class="h-4 w-4" />
                  </button>
                  <button
                    type="button"
                    @click="cancelarEdicao"
                    title="Cancelar edição"
                    class="rounded-md bg-zinc-700/40 p-1.5 text-zinc-300 transition hover:bg-zinc-700 cursor-pointer"
                  >
                    <AppIcon name="x" class="h-4 w-4" />
                  </button>
                </div>
              </td>
            </template>

            <!-- MODO VISUALIZAÇÃO -->
            <template v-else>
              <td class="px-4 py-3.5">
                <div class="flex items-center gap-2">
                  <AppIcon name="file" class="h-4 w-4 shrink-0 text-zinc-500" />
                  <span
                    class="max-w-40 truncate font-mono text-xs text-zinc-300"
                    :title="doc.arquivo_origem"
                  >
                    {{ doc.arquivo_origem }}
                  </span>
                </div>
              </td>

              <td class="px-4 py-3.5 font-medium text-zinc-100">
                {{ doc.fornecedor }}
              </td>

              <td class="px-4 py-3.5 font-mono text-xs text-zinc-300">
                {{ doc.cnpj || '—' }}
              </td>

              <td class="px-4 py-3.5 text-xs text-zinc-300">
                {{ doc.data_emissao || '—' }}
              </td>

              <td class="px-4 py-3.5">
                <span
                  class="inline-flex items-center rounded-md border px-2 py-0.5 text-xs font-medium"
                  :class="classeBadgeCategoria(doc.categoria)"
                >
                  {{ doc.categoria }}
                </span>
              </td>

              <td class="px-4 py-3.5 text-right font-mono text-xs font-semibold text-zinc-100">
                {{ formatarValor(doc.valor_total) }}
              </td>

              <td class="px-4 py-3.5 text-center">
                <span
                  v-if="doc.confianca === 'Alta'"
                  class="inline-flex items-center gap-1 rounded-full border border-emerald-500/30 bg-emerald-500/10 px-2.5 py-0.5 text-xs font-medium text-emerald-300"
                >
                  <AppIcon name="check" class="h-3 w-3" />
                  Alta
                </span>
                <span
                  v-else
                  class="inline-flex items-center gap-1 rounded-full border border-amber-500/40 bg-amber-500/15 px-2.5 py-0.5 text-xs font-medium text-amber-300"
                >
                  <AppIcon name="alert" class="h-3 w-3" />
                  Revisar
                </span>
              </td>

              <td class="px-4 py-3.5 text-right">
                <div class="inline-flex items-center justify-end gap-1">
                  <button
                    type="button"
                    @click="iniciarEdicao(indice)"
                    title="Editar dados da linha"
                    class="rounded-md p-1.5 text-zinc-400 transition hover:bg-surface-850 hover:text-accent-glow cursor-pointer"
                  >
                    <AppIcon name="pencil" class="h-4 w-4" />
                  </button>
                  <button
                    type="button"
                    @click="removerLinha(indice)"
                    title="Remover documento"
                    class="rounded-md p-1.5 text-zinc-400 transition hover:bg-red-500/10 hover:text-red-400 cursor-pointer"
                  >
                    <AppIcon name="trash" class="h-4 w-4" />
                  </button>
                </div>
              </td>
            </template>
          </tr>
        </tbody>
      </table>
    </div>
  </section>
</template>