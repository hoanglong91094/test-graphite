import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import ActionItemsList from './ActionItemsList.jsx'

function mockFetchSequence(...responses) {
  global.fetch = vi.fn()
  responses.forEach((response) => {
    global.fetch.mockResolvedValueOnce({
      ok: true,
      json: async () => response,
      text: async () => JSON.stringify(response),
    })
  })
}

describe('ActionItemsList', () => {
  it('renders fetched action items', async () => {
    mockFetchSequence([{ id: 1, description: 'Ship it', completed: false }])

    render(<ActionItemsList />)

    expect(await screen.findByText(/Ship it/)).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Complete' })).toBeInTheDocument()
    expect(global.fetch).toHaveBeenCalledWith('/action-items/')
  })

  it('completes an item and refreshes list', async () => {
    const user = userEvent.setup()
    mockFetchSequence(
      [{ id: 1, description: 'Ship it', completed: false }],
      { id: 1, description: 'Ship it', completed: true },
      [{ id: 1, description: 'Ship it', completed: true }],
    )

    render(<ActionItemsList />)
    await screen.findByText(/Ship it/)
    await user.click(screen.getByRole('button', { name: 'Complete' }))

    await waitFor(() => {
      expect(global.fetch).toHaveBeenCalledWith('/action-items/1/complete', {
        method: 'PUT',
      })
    })
    expect(global.fetch).toHaveBeenCalledTimes(3)
  })
})
