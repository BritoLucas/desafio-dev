import { useEffect, useRef, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { Pagination } from '../../components/Pagination/Pagination'
import { StoreCard } from '../../components/StoreCard/StoreCard'
import { getStores, logout } from '../../services/api'
import type { PaginatedStoreSummary } from '../../types'
import styles from './StoresPage.module.css'

export function StoresPage() {
  const [data, setData] = useState<PaginatedStoreSummary | null>(null)
  const [page, setPage] = useState(1)
  const [search, setSearch] = useState('')
  const [pendingSearch, setPendingSearch] = useState('')
  const [error, setError] = useState<string | null>(null)
  const navigate = useNavigate()
  const debounceRef = useRef<ReturnType<typeof setTimeout> | null>(null)

  useEffect(() => {
    setError(null)
    getStores(page, 10, search || undefined)
      .then(setData)
      .catch((err) => {
        if (
          err.message?.includes('401') ||
          err.message?.includes('Invalid') ||
          err.message?.includes('Missing')
        ) {
          logout()
          navigate('/login', { replace: true })
        } else {
          setError(err instanceof Error ? err.message : 'Erro ao carregar dados')
        }
      })
  }, [page, search, navigate])

  function handleSearchChange(value: string) {
    setPendingSearch(value)
    if (debounceRef.current) clearTimeout(debounceRef.current)
    debounceRef.current = setTimeout(() => {
      setSearch(value)
      setPage(1)
    }, 400)
  }

  function handleLogout() {
    logout()
    navigate('/login', { replace: true })
  }

  return (
    <div className={styles.container}>
      <header className={styles.header}>
        <h1>Saldo por Loja</h1>
        <div className={styles.actions}>
          <Link to="/upload" className={styles.link}>Importar CNAB</Link>
          <button onClick={handleLogout} className={styles.logout}>Sair</button>
        </div>
      </header>
      <div className={styles.toolbar}>
        <input
          type="search"
          placeholder="Buscar por nome da loja…"
          value={pendingSearch}
          onChange={(e) => handleSearchChange(e.target.value)}
          className={styles.search}
        />
        {data && <span className={styles.count}>{data.total} loja(s) encontrada(s)</span>}
      </div>
      {error && <p className={styles.error}>{error}</p>}
      {!data && !error && <p className={styles.loading}>Carregando...</p>}
      {data && (
        <>
          {data.items.map((store) => (
            <StoreCard key={store.store_name} store={store} />
          ))}
          <Pagination
            page={data.page}
            total={data.total}
            pageSize={data.page_size}
            onPageChange={setPage}
          />
        </>
      )}
    </div>
  )
}
