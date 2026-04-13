import type { PaginatedStoreSummary, PaginatedTransactions, TransactionFilters, UploadResponse } from '../types'

const BASE_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:8000'

function getAuthHeaders(): HeadersInit {
  const token = localStorage.getItem('token')
  return token ? { Authorization: `Bearer ${token}` } : {}
}

export function getLoginUrl(): string {
  return `${BASE_URL}/api/v1/auth/github/login`
}

export async function uploadCnab(file: File): Promise<UploadResponse> {
  const form = new FormData()
  form.append('file', file)
  const res = await fetch(`${BASE_URL}/api/v1/cnab/upload`, {
    method: 'POST',
    headers: getAuthHeaders(),
    body: form,
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: 'Upload failed' }))
    throw new Error(err.detail ?? 'Upload failed')
  }
  return res.json()
}

export async function getStores(
  page: number,
  pageSize = 10,
  search?: string
): Promise<PaginatedStoreSummary> {
  const params = new URLSearchParams({ page: String(page), page_size: String(pageSize) })
  if (search) params.set('search', search)
  const res = await fetch(`${BASE_URL}/api/v1/stores?${params}`, { headers: getAuthHeaders() })
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: 'Request failed' }))
    throw new Error(err.detail ?? 'Request failed')
  }
  return res.json()
}

export async function getStoreTransactions(
  storeName: string,
  page: number,
  pageSize = 25,
  filters: TransactionFilters = {}
): Promise<PaginatedTransactions> {
  const params = new URLSearchParams({ page: String(page), page_size: String(pageSize) })
  if (filters.nature) params.set('nature', filters.nature)
  if (filters.type_code) params.set('type_code', String(filters.type_code))
  if (filters.date_from) params.set('date_from', filters.date_from)
  if (filters.date_to) params.set('date_to', filters.date_to)
  const res = await fetch(
    `${BASE_URL}/api/v1/stores/${encodeURIComponent(storeName)}/transactions?${params}`,
    { headers: getAuthHeaders() }
  )
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: 'Request failed' }))
    throw new Error(err.detail ?? 'Request failed')
  }
  return res.json()
}

export function isAuthenticated(): boolean {
  return !!localStorage.getItem('token')
}

export function logout(): void {
  localStorage.removeItem('token')
}
