import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it, vi } from 'vitest'
import { FileUploadForm } from './FileUploadForm'

describe('FileUploadForm', () => {
  it('renders file input and submit button', () => {
    /**
     * Dado que o formulário de upload está renderizado,
     * quando a página for carregada,
     * então deve exibir um campo de arquivo e um botão de importação.
     */
    render(<FileUploadForm onUpload={vi.fn()} onSuccess={vi.fn()} />)

    expect(screen.getByLabelText(/arquivo cnab/i)).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /importar/i })).toBeInTheDocument()
  })

  it('calls onSuccess after successful upload', async () => {
    /**
     * Dado que o formulário está renderizado e o usuário seleciona um arquivo,
     * quando o formulário for submetido e o upload for bem-sucedido,
     * então deve chamar onSuccess com o resultado retornado pela API.
     */
    const mockResult = { imported: 3, errors: [], duplicates: [], transactions: [] }
    const onUpload = vi.fn().mockResolvedValue(mockResult)
    const onSuccess = vi.fn()

    render(<FileUploadForm onUpload={onUpload} onSuccess={onSuccess} />)

    const file = new File(['cnab content'], 'CNAB.txt', { type: 'text/plain' })
    await userEvent.upload(screen.getByLabelText(/arquivo cnab/i), file)
    await userEvent.click(screen.getByRole('button', { name: /importar/i }))

    await waitFor(() => expect(onSuccess).toHaveBeenCalledWith(mockResult))
  })

  it('shows error message when upload fails', async () => {
    /**
     * Dado que o formulário está renderizado e o upload falha com erro,
     * quando o formulário for submetido,
     * então deve exibir a mensagem de erro retornada.
     */
    const onUpload = vi.fn().mockRejectedValue(new Error('Arquivo inválido'))
    render(<FileUploadForm onUpload={onUpload} onSuccess={vi.fn()} />)

    const file = new File(['bad content'], 'bad.txt', { type: 'text/plain' })
    await userEvent.upload(screen.getByLabelText(/arquivo cnab/i), file)
    await userEvent.click(screen.getByRole('button', { name: /importar/i }))

    await waitFor(() =>
      expect(screen.getByText('Arquivo inválido')).toBeInTheDocument()
    )
  })
})
