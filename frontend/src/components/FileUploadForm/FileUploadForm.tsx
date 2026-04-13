import { useState } from 'react'
import type { UploadResponse } from '../../types'
import styles from './FileUploadForm.module.css'

interface Props {
  onSuccess: (result: UploadResponse) => void
  onUpload: (file: File) => Promise<UploadResponse>
}

export function FileUploadForm({ onSuccess, onUpload }: Props) {
  const [error, setError] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)
  const [selectedFile, setSelectedFile] = useState<File | null>(null)

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    if (!selectedFile) return

    setError(null)
    setLoading(true)
    try {
      const result = await onUpload(selectedFile)
      onSuccess(result)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Erro ao importar arquivo')
    } finally {
      setLoading(false)
    }
  }

  return (
    <form onSubmit={handleSubmit} className={styles.form}>
      <label className={styles.label} htmlFor="cnab-file">
        Arquivo CNAB (.txt)
      </label>
      <input
        id="cnab-file"
        type="file"
        accept=".txt"
        className={styles.input}
        onChange={(e) => setSelectedFile(e.target.files?.[0] ?? null)}
      />
      {error && <p className={styles.error}>{error}</p>}
      <button type="submit" disabled={loading} className={styles.button}>
        {loading ? 'Importando...' : 'Importar'}
      </button>
    </form>
  )
}
