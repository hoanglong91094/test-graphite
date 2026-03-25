import { useState, useEffect } from 'react'

const BASE = ''

export default function ActionItemsList() {
  const [items, setItems] = useState([])
  const [description, setDescription] = useState('')
  const [error, setError] = useState(null)

  useEffect(() => {
    loadItems()
  }, [])

  async function loadItems() {
    try {
      const res = await fetch(`${BASE}/action-items/`)
      if (!res.ok) throw new Error(await res.text())
      setItems(await res.json())
    } catch (e) {
      setError(e.message)
    }
  }

  async function createItem(e) {
    e.preventDefault()
    try {
      const res = await fetch(`${BASE}/action-items/`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ description }),
      })
      if (!res.ok) throw new Error(await res.text())
      setDescription('')
      await loadItems()
    } catch (e) {
      setError(e.message)
    }
  }

  async function completeItem(id) {
    try {
      const res = await fetch(`${BASE}/action-items/${id}/complete`, {
        method: 'PUT',
      })
      if (!res.ok) throw new Error(await res.text())
      await loadItems()
    } catch (e) {
      setError(e.message)
    }
  }

  return (
    <section>
      <h2>Action Items</h2>

      {error && <p style={{ color: 'red' }}>{error}</p>}

      <form onSubmit={createItem} aria-label="Create action item">
        <input
          value={description}
          onChange={(e) => setDescription(e.target.value)}
          placeholder="Description"
          required
        />
        <button type="submit">Add</button>
      </form>

      <ul>
        {items.map((item) => (
          <li key={item.id}>
            {item.description} [{item.completed ? 'done' : 'open'}]
            {!item.completed && (
              <button onClick={() => completeItem(item.id)}>Complete</button>
            )}
          </li>
        ))}
      </ul>
    </section>
  )
}
