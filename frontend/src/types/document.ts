export type CategoriaDocumento =
  | 'Software'
  | 'Logística'
  | 'Insumos'
  | 'Serviços'
  | 'Outros'

export type NivelConfianca = 'Alta' | 'Revisar'

export interface DocumentoExtraido {
  arquivo_origem: string
  fornecedor: string
  cnpj: string
  data_emissao: string
  valor_total: number
  categoria: CategoriaDocumento
  confianca: NivelConfianca
}

export const CATEGORIAS_DISPONIVEIS: CategoriaDocumento[] = [
  'Software',
  'Logística',
  'Insumos',
  'Serviços',
  'Outros',
]