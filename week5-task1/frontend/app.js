async function fetchJSON(url, options) {
  const res = await fetch(url, options);
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

// --- Notes search state ---
const notesState = { q: '', sort: 'created_desc', page: 1, pageSize: 10 };

async function loadNotes() {
  const { q, sort, page, pageSize } = notesState;
  const params = new URLSearchParams({
    page: String(page),
    page_size: String(pageSize),
    sort,
  });
  if (q.trim()) params.set('q', q.trim());

  const result = await fetchJSON(`/notes/search/?${params}`);
  const list = document.getElementById('notes');
  list.innerHTML = '';

  document.getElementById('notes-result-count').textContent =
    `${result.total} result${result.total !== 1 ? 's' : ''} found`;

  for (const n of result.items) {
    const li = document.createElement('li');
    li.textContent = `${n.title}: ${n.content}`;
    list.appendChild(li);
  }

  const totalPages = Math.max(1, Math.ceil(result.total / pageSize));
  document.getElementById('notes-page-info').textContent = `Page ${page} of ${totalPages}`;
  document.getElementById('notes-prev').disabled = page <= 1;
  document.getElementById('notes-next').disabled = page >= totalPages;
}

async function loadActions() {
  const list = document.getElementById('actions');
  list.innerHTML = '';
  const items = await fetchJSON('/action-items/');
  for (const a of items) {
    const li = document.createElement('li');
    li.textContent = `${a.description} [${a.completed ? 'done' : 'open'}]`;
    if (!a.completed) {
      const btn = document.createElement('button');
      btn.textContent = 'Complete';
      btn.onclick = async () => {
        await fetchJSON(`/action-items/${a.id}/complete`, { method: 'PUT' });
        loadActions();
      };
      li.appendChild(btn);
    }
    list.appendChild(li);
  }
}

window.addEventListener('DOMContentLoaded', () => {
  document.getElementById('note-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const title = document.getElementById('note-title').value;
    const content = document.getElementById('note-content').value;
    await fetchJSON('/notes/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ title, content }),
    });
    e.target.reset();
    notesState.page = 1;
    loadNotes();
  });

  // Search button
  document.getElementById('notes-search-btn').addEventListener('click', () => {
    notesState.q = document.getElementById('notes-search').value;
    notesState.sort = document.getElementById('notes-sort').value;
    notesState.page = 1;
    loadNotes();
  });

  // Search on Enter key
  document.getElementById('notes-search').addEventListener('keydown', (e) => {
    if (e.key === 'Enter') {
      notesState.q = e.target.value;
      notesState.sort = document.getElementById('notes-sort').value;
      notesState.page = 1;
      loadNotes();
    }
  });

  // Sort change
  document.getElementById('notes-sort').addEventListener('change', (e) => {
    notesState.sort = e.target.value;
    notesState.page = 1;
    loadNotes();
  });

  // Pagination
  document.getElementById('notes-prev').addEventListener('click', () => {
    if (notesState.page > 1) { notesState.page--; loadNotes(); }
  });
  document.getElementById('notes-next').addEventListener('click', () => {
    notesState.page++; loadNotes();
  });

  document.getElementById('action-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const description = document.getElementById('action-desc').value;
    await fetchJSON('/action-items/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ description }),
    });
    e.target.reset();
    loadActions();
  });

  loadNotes();
  loadActions();
});
