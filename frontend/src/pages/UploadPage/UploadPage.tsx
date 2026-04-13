import { useState } from 'react'
import { Link } from 'react-router-dom'
import { FileUploadForm } from '../../components/FileUploadForm/FileUploadForm'
import { uploadCnab } from '../../services/api'
import type { UploadResponse } from '../../types'
import styles from './UploadPage.module.css'

export function UploadPage() {
  const [result, setResult] = useState<UploadResponse | null>(null)

  return (
    <div className={styles.container}>
      <header className={styles.header}>
        <h1>Importar CNAB</h1>
        <Link to="/stores" className={styles.link}>Ver lojas →</Link>
      </header>
      <div className={styles.card}>
        <FileUploadForm onUpload={uploadCnab} onSuccess={setResult} />
        {result && (
          <>
            <div className={styles.success}>
              <p><strong>{result.imported}</strong> transações importadas com sucesso.</p>
              <Link to="/stores" className={styles.storesLink}>Ver saldo por loja →</Link>
            </div>
            {result.duplicates.length > 0 && (
              <div className={styles.duplicates}>
                <p className={styles.errorsTitle}>
                  {result.duplicates.length} linha{result.duplicates.length > 1 ? 's' : ''} já importada{result.duplicates.length > 1 ? 's' : ''} (ignorada{result.duplicates.length > 1 ? 's' : ''}):
                </p>
                <ul className={styles.errorList}>
                  {result.duplicates.map((e) => (
                    <li key={e.line} className={styles.errorItem}>
                      <span className={styles.errorLine}>Linha {e.line}</span>
                      <code className={styles.errorContent}>{e.content}</code>
                    </li>
                  ))}
                </ul>
              </div>
            )}
            {result.errors.length > 0 && (
              <div className={styles.errors}>
                <p className={styles.errorsTitle}>
                  {result.errors.length} linha{result.errors.length > 1 ? 's' : ''} com erro:
                </p>
                <ul className={styles.errorList}>
                  {result.errors.map((e) => (
                    <li key={e.line} className={styles.errorItem}>
                      <span className={styles.errorLine}>Linha {e.line}</span>
                      <span className={styles.errorMsg}>{e.error}</span>
                      <code className={styles.errorContent}>{e.content}</code>
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </>
        )}
      </div>
    </div>
  )
}
