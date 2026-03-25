import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import NotesList from './NotesList.jsx'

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

describe('NotesList', () => {
  it('loads and renders notes from API', async () => {
    mockFetchSequence([{ id: 1, title: 'First', content: 'Hello' }])

    render(<NotesList />)

    expect(await screen.findByText('First')).toBeInTheDocument()
    expect(screen.getByText(': Hello')).toBeInTheDocument()
    expect(global.fetch).toHaveBeenCalledWith('/notes/')
  })

  it('submits create form and reloads notes', async () => {
    const user = userEvent.setup()
    mockFetchSequence([], { id: 2, title: 'New note', content: 'Body' })

    render(<NotesList />)

    await user.type(screen.getByPlaceholderText('Title'), 'New note')
    await user.type(screen.getByPlaceholderText('Content'), 'Body')
    await user.click(screen.getByRole('button', { name: 'Add' }))

    await waitFor(() => {
      expect(global.fetch).toHaveBeenCalledWith('/notes/', expect.objectContaining({
        method: 'POST',
      }))
    })
    expect(global.fetch).toHaveBeenCalledTimes(3)
  })
})
