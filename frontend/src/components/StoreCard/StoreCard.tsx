import { useState } from 'react'
import { getStoreTransactions } from '../../services/api'
import type { PaginatedTransactions, StoreSummary, TransactionFilters } from '../../types'
import { Pagination } from '../Pagination/Pagination'
import styles from './StoreCard.module.css'

const PAGE_SIZE = 25

const TRANSACTION_TYPES = [
  { code: 1, label: 'Débito' },
  { code: 2, label: 'Boleto' },
  { code: 3, label: 'Financiamento' },
  { code: 4, label: 'Crédito' },
  { code: 5, label: 'Recebimento Empréstimo' },
  { code: 6, label: 'Vendas' },
  { code: 7, label: 'Recebimento TED' },
  { code: 8, label: 'Recebimento DOC' },
  { code: 9, label: 'Aluguel' },
]

interface Props {
  store: StoreSummary
}

function formatCurrency(value: string): string {
  return new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' }).format(
    Number(value)
  )
}

export function StoreCard({ store }: Props) {
  const [expanded, setExpanded] = useState(false)
  const [page, setPage] = useState(1)
  const [data, setData] = useState<PaginatedTransactions | null>(null)
  const [loading, setLoading] = useState(false)
  const [filters, setFilters] = useState<TransactionFilters>({})
  const balance = Number(store.balance)

  async function handleToggle() {
    if (expanded) {
      setExpanded(false)
      return
    }
    setExpanded(true)
    if (!data) await fetchPage(1, {})
  }

  async function fetchPage(p: number, f: TransactionFilters) {
    setLoading(true)
    try {
      const result = await getStoreTransactions(store.store_name, p, PAGE_SIZE, f)
      setData(result)
      setPage(p)
    } finally {
      setLoading(false)
    }
  }

  function handleFilterChange(updated: TransactionFilters) {
    const next = { ...filters, ...updated }
    setFilters(next)
    fetchPage(1, next)
  }

  function handleClearFilters() {
    setFilters({})
    fetchPage(1, {})
  }

  const hasActiveFilters = !!(filters.nature || filters.type_code || filters.date_from || filters.date_to)

  return (
    <div className={styles.card}>
      <div className={styles.header}>
        <div>
          <h2 className={styles.name}>{store.store_name}</h2>
          <p className={styles.owner}>{store.store_owner}</p>
        </div>
        <div className={styles.balance}>
          <span className={balance >= 0 ? styles.positive : styles.negative}>
            {formatCurrency(store.balance)}
          </span>
          <button className={styles.toggle} onClick={handleToggle} aria-expanded={expanded}>
            {expanded ? 'Ocultar' : 'Ver transações'}
          </button>
        </div>
      </div>

      {expanded && (
        <>
          <div className={styles.filters}>
            <select
              value={filters.nature ?? ''}
              onChange={(e) => handleFilterChange({ nature: e.target.value as TransactionFilters['nature'] })}
              className={styles.filterSelect}
              aria-label="Natureza"
            >
              <option value="">Natureza</option>
              <option value="entrada">Entrada</option>
              <option value="saida">Saída</option>
            </select>

            <select
              value={filters.type_code ?? ''}
              onChange={(e) => handleFilterChange({ type_code: e.target.value ? Number(e.target.value) : '' })}
              className={styles.filterSelect}
            >
              <option value="">Tipo</option>
              {TRANSACTION_TYPES.map((t) => (
                <option key={t.code} value={t.code}>{t.label}</option>
              ))}
            </select>

            <input
              type="date"
              value={filters.date_from ?? ''}
              onChange={(e) => handleFilterChange({ date_from: e.target.value || undefined })}
              className={styles.filterDate}
              aria-label="Data inicial"
            />
            <input
              type="date"
              value={filters.date_to ?? ''}
              onChange={(e) => handleFilterChange({ date_to: e.target.value || undefined })}
              className={styles.filterDate}
              aria-label="Data final"
            />

            {hasActiveFilters && (
              <button className={styles.clearFilters} onClick={handleClearFilters}>
                Limpar filtros
              </button>
            )}
          </div>

          {loading && <p className={styles.loading}>Carregando...</p>}
          {data && !loading && (
            <>
              {data.total === 0 ? (
                <p className={styles.empty}>Nenhuma transação encontrada.</p>
              ) : (
                <table className={styles.table}>
                  <thead>
                    <tr>
                      <th>Tipo</th>
                      <th>Natureza</th>
                      <th>Data/Hora</th>
                      <th>Valor</th>
                    </tr>
                  </thead>
                  <tbody>
                    {data.items.map((t) => (
                      <tr key={t.id}>
                        <td>{t.type.description}</td>
                        <td>{t.type.nature}</td>
                        <td>{new Date(t.occurred_at).toLocaleString('pt-BR')}</td>
                        <td className={t.type.nature === 'entrada' ? styles.positive : styles.negative}>
                          {formatCurrency(t.amount)}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              )}
              <Pagination
                page={page}
                total={data.total}
                pageSize={PAGE_SIZE}
                onPageChange={(p) => fetchPage(p, filters)}
              />
            </>
          )}
        </>
      )}
    </div>
  )
}
