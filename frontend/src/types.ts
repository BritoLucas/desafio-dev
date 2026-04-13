export interface TransactionType {
  code: number
  description: string
  nature: 'entrada' | 'saida'
}

export interface Transaction {
  id: string
  type: TransactionType
  occurred_at: string
  amount: string
  cpf: string
  card: string
  store_owner: string
  store_name: string
}

export interface LineError {
  line: number
  content: string
  error: string
}

export interface UploadResponse {
  imported: number
  errors: LineError[]
  duplicates: LineError[]
  transactions: Transaction[]
}

export interface StoreSummary {
  store_name: string
  store_owner: string
  balance: string
}

export interface PaginatedStoreSummary {
  page: number
  page_size: number
  total: number
  items: StoreSummary[]
}

export interface PaginatedTransactions {
  page: number
  page_size: number
  total: number
  items: Transaction[]
}

export interface TransactionFilters {
  nature?: 'entrada' | 'saida' | ''
  type_code?: number | ''
  date_from?: string
  date_to?: string
}
