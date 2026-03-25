import { useState, useEffect } from 'react'

// Use relative URLs — works when served by FastAPI or proxied by Vite dev server
const BASE = ''

export default function NotesList() {
  const [notes, setNotes] = useState([])
  const [title, setTitle] = useState('')
  const [content, setContent] = useState('')
  const [editId, setEditId] = useState(null)
  const [editTitle, setEditTitle] = useState('')
  const [editContent, setEditContent] = useState('')
  const [error, setError] = useState(null)

  useEffect(() => {
    loadNotes()
  }, [])

  async function loadNotes() {
    try {
      const res = await fetch(`${BASE}/notes/`)
      if (!res.ok) throw new Error(await res.text())
      setNotes(await res.json())
    } catch (e) {
      setError(e.message)
    }
  }

  async function createNote(e) {
    e.preventDefault()
    try {
      const res = await fetch(`${BASE}/notes/`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ title, content }),
      })
      if (!res.ok) throw new Error(await res.text())
      setTitle('')
      setContent('')
      await loadNotes()
    } catch (e) {
      setError(e.message)
    }
  }

  function startEdit(note) {
    setEditId(note.id)
    setEditTitle(note.title)
    setEditContent(note.content)
  }

  function cancelEdit() {
    setEditId(null)
  }

  async function saveEdit(id) {
    try {
      const res = await fetch(`${BASE}/notes/${id}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ title: editTitle, content: editContent }),
      })
      if (!res.ok) throw new Error(await res.text())
      setEditId(null)
      await loadNotes()
    } catch (e) {
      setError(e.message)
    }
  }

  async function deleteNote(id) {
    try {
      const res = await fetch(`${BASE}/notes/${id}`, { method: 'DELETE' })
      if (!res.ok) throw new Error(await res.text())
      await loadNotes()
    } catch (e) {
      setError(e.message)
    }
  }

  return (
    <section>
      <h2>Notes</h2>

      {error && <p style={{ color: 'red' }}>{error}</p>}

      <form onSubmit={createNote} aria-label="Create note">
        <input
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          placeholder="Title"
          required
        />
        <input
          value={content}
          onChange={(e) => setContent(e.target.value)}
          placeholder="Content"
          required
        />
        <button type="submit">Add</button>
      </form>

      <ul>
        {notes.map((note) => (
          <li key={note.id}>
            {editId === note.id ? (
              <>
                <input
                  value={editTitle}
                  onChange={(e) => setEditTitle(e.target.value)}
                  aria-label="Edit title"
                />
                <input
                  value={editContent}
                  onChange={(e) => setEditContent(e.target.value)}
                  aria-label="Edit content"
                />
                <button onClick={() => saveEdit(note.id)}>Save</button>
                <button onClick={cancelEdit}>Cancel</button>
              </>
            ) : (
              <>
                <strong>{note.title}</strong>: {note.content}
                <button onClick={() => startEdit(note)}>Edit</button>
                <button onClick={() => deleteNote(note.id)}>Delete</button>
              </>
            )}
          </li>
        ))}
      </ul>
    </section>
  )
}
