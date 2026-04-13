import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it, vi } from 'vitest'
import type { StoreSummary } from '../../types'
import { StoreCard } from './StoreCard'

vi.mock('../../services/api', () => ({
  getStoreTransactions: vi.fn(),
}))

import { getStoreTransactions } from '../../services/api'

const store: StoreSummary = {
  store_name: 'BAR DO JOÃO',
  store_owner: 'JOÃO MACEDO',
  balance: '102.00',
}

function makeTransaction(id: string, description = 'Débito') {
  return {
    id,
    type: { code: 1, description, nature: 'entrada' as const },
    occurred_at: '2019-03-01T18:34:53Z',
    amount: '142.00',
    cpf: '09620676017',
    card: '4753****3153',
    store_owner: 'JOÃO MACEDO',
    store_name: 'BAR DO JOÃO',
  }
}

const singlePage = { page: 1, page_size: 25, total: 1, items: [makeTransaction('1')] }
const multiPage = {
  page: 1,
  page_size: 25,
  total: 30,
  items: Array.from({ length: 25 }, (_, i) => makeTransaction(String(i + 1), `Tipo ${i + 1}`)),
}
const multiPageP2 = {
  page: 2,
  page_size: 25,
  total: 30,
  items: Array.from({ length: 5 }, (_, i) => makeTransaction(String(26 + i), `Tipo ${26 + i}`)),
}

describe('StoreCard', () => {
  it('displays store name and owner', () => {
    /**
     * Dado que um StoreSummary com nome e dono é fornecido,
     * quando StoreCard for renderizado,
     * então deve exibir o nome da loja e o nome do dono.
     */
    render(<StoreCard store={store} />)

    expect(screen.getByText('BAR DO JOÃO')).toBeInTheDocument()
    expect(screen.getByText('JOÃO MACEDO')).toBeInTheDocument()
  })

  it('fetches and shows transactions table when expanded', async () => {
    /**
     * Dado que o StoreCard está recolhido,
     * quando o usuário clicar em "Ver transações",
     * então deve buscar as transações via API e exibir a tabela com os dados.
     */
    vi.mocked(getStoreTransactions).mockResolvedValue(singlePage)

    render(<StoreCard store={store} />)
    await userEvent.click(screen.getByRole('button', { name: /ver transações/i }))

    await waitFor(() => expect(screen.getByRole('table')).toBeInTheDocument())
    expect(getStoreTransactions).toHaveBeenCalledWith('BAR DO JOÃO', 1, 25, {})
  })

  it('hides transactions table when collapsed', async () => {
    /**
     * Dado que o StoreCard está expandido com transações visíveis,
     * quando o usuário clicar em "Ocultar",
     * então a tabela de transações deve desaparecer.
     */
    vi.mocked(getStoreTransactions).mockResolvedValue(singlePage)

    render(<StoreCard store={store} />)
    await userEvent.click(screen.getByRole('button', { name: /ver transações/i }))
    await waitFor(() => expect(screen.getByRole('table')).toBeInTheDocument())

    await userEvent.click(screen.getByRole('button', { name: /ocultar/i }))

    expect(screen.queryByRole('table')).not.toBeInTheDocument()
  })

  it('re-fetches with filters when nature is changed', async () => {
    /**
     * Dado que o StoreCard está expandido com transações visíveis,
     * quando o usuário selecionar "Saída" no filtro de natureza,
     * então deve buscar novamente na página 1 com o filtro aplicado.
     */
    vi.mocked(getStoreTransactions)
      .mockResolvedValueOnce(singlePage)
      .mockResolvedValueOnce({ ...singlePage, total: 0, items: [] })

    render(<StoreCard store={store} />)
    await userEvent.click(screen.getByRole('button', { name: /ver transações/i }))
    await waitFor(() => expect(screen.getByRole('table')).toBeInTheDocument())

    await userEvent.selectOptions(screen.getByRole('combobox', { name: /natureza/i }), 'saida')

    await waitFor(() =>
      expect(getStoreTransactions).toHaveBeenCalledWith(
        'BAR DO JOÃO', 1, 25, expect.objectContaining({ nature: 'saida' })
      )
    )
  })

  it('paginates transactions fetching next page on demand', async () => {
    /**
     * Dado que a loja possui 30 transações (2 páginas de 25),
     * quando o usuário expandir e clicar em "Próxima",
     * então deve buscar a página 2 e exibir os registros corretos.
     */
    vi.mocked(getStoreTransactions)
      .mockResolvedValueOnce(multiPage)
      .mockResolvedValueOnce(multiPageP2)

    render(<StoreCard store={store} />)
    await userEvent.click(screen.getByRole('button', { name: /ver transações/i }))
    await waitFor(() => expect(screen.getByText('Tipo 1')).toBeInTheDocument())

    await userEvent.click(screen.getByRole('button', { name: /próxima/i }))
    await waitFor(() => expect(screen.getByText('Tipo 26')).toBeInTheDocument())

    expect(screen.queryByText('Tipo 1')).not.toBeInTheDocument()
    expect(getStoreTransactions).toHaveBeenCalledWith('BAR DO JOÃO', 2, 25, expect.any(Object))
  })
})
