import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it, vi } from 'vitest'
import { Pagination } from './Pagination'

describe('Pagination', () => {
  it('renders nothing when only one page', () => {
    /**
     * Dado que o total de itens é menor que o page_size,
     * quando Pagination for renderizado,
     * então não deve exibir nenhum controle de paginação.
     */
    const { container } = render(
      <Pagination page={1} total={5} pageSize={10} onPageChange={vi.fn()} />
    )
    expect(container.firstChild).toBeNull()
  })

  it('disables previous button on first page', () => {
    /**
     * Dado que a página atual é a primeira,
     * quando Pagination for renderizado,
     * então o botão "Anterior" deve estar desabilitado.
     */
    render(<Pagination page={1} total={25} pageSize={10} onPageChange={vi.fn()} />)

    expect(screen.getByRole('button', { name: /anterior/i })).toBeDisabled()
  })

  it('calls onPageChange with next page when clicking next', async () => {
    /**
     * Dado que existe uma próxima página disponível,
     * quando o usuário clicar em "Próxima",
     * então onPageChange deve ser chamado com page + 1.
     */
    const onPageChange = vi.fn()
    render(<Pagination page={1} total={25} pageSize={10} onPageChange={onPageChange} />)

    await userEvent.click(screen.getByRole('button', { name: /próxima/i }))

    expect(onPageChange).toHaveBeenCalledWith(2)
  })

  it('disables next button on last page', () => {
    /**
     * Dado que a página atual é a última,
     * quando Pagination for renderizado,
     * então o botão "Próxima" deve estar desabilitado.
     */
    render(<Pagination page={3} total={25} pageSize={10} onPageChange={vi.fn()} />)

    expect(screen.getByRole('button', { name: /próxima/i })).toBeDisabled()
  })
})
