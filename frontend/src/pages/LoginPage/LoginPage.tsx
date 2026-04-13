import { useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { getLoginUrl, isAuthenticated } from '../../services/api'
import styles from './LoginPage.module.css'

export function LoginPage() {
  const navigate = useNavigate()

  useEffect(() => {
    if (isAuthenticated()) navigate('/stores', { replace: true })
  }, [navigate])

  return (
    <div className={styles.container}>
      <div className={styles.card}>
        <h1 className={styles.title}>CNAB Importer</h1>
        <p className={styles.subtitle}>Importe e visualize transações financeiras</p>
        <a href={getLoginUrl()} className={styles.button}>
          Entrar com GitHub
        </a>
      </div>
    </div>
  )
}
