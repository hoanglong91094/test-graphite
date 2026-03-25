async function fetchJSON(url, options) {
  const res = await fetch(url, options);
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

// --- Notes search/pagination state ---
let currentPage = 1;
const PAGE_SIZE = 10;
let currentQuery = '';
let currentSort = 'created_desc';

async function loadNotes(page) {
  if (page !== undefined) currentPage = page;
  const list = document.getElementById('notes');
  list.innerHTML = '';

  const params = new URLSearchParams({
    page: currentPage,
    page_size: PAGE_SIZE,
    sort: currentSort,
  });
  if (currentQuery) params.set('q', currentQuery);

  const result = await fetchJSON(`/notes/search?${params}`);

  // Update result count
  document.getElementById('search-result-count').textContent =
    `${result.total} note(s) found`;

  for (const n of result.items) {
    const li = document.createElement('li');
    li.textContent = `${n.title}: ${n.content}`;
    list.appendChild(li);
  }

  // Update pagination controls
  const totalPages = Math.max(1, Math.ceil(result.total / PAGE_SIZE));
  document.getElementById('page-info').textContent =
    `Page ${currentPage} of ${totalPages}`;
  document.getElementById('prev-page').disabled = currentPage <= 1;
  document.getElementById('next-page').disabled = currentPage >= totalPages;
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
    loadNotes(1);
  });

  // Search controls
  document.getElementById('search-btn').addEventListener('click', () => {
    currentQuery = document.getElementById('search-query').value.trim();
    currentSort = document.getElementById('search-sort').value;
    loadNotes(1);
  });

  document.getElementById('search-query').addEventListener('keydown', (e) => {
    if (e.key === 'Enter') {
      currentQuery = e.target.value.trim();
      currentSort = document.getElementById('search-sort').value;
      loadNotes(1);
    }
  });

  document.getElementById('clear-btn').addEventListener('click', () => {
    document.getElementById('search-query').value = '';
    currentQuery = '';
    currentSort = 'created_desc';
    document.getElementById('search-sort').value = 'created_desc';
    loadNotes(1);
  });

  // Pagination controls
  document.getElementById('prev-page').addEventListener('click', () => {
    if (currentPage > 1) loadNotes(currentPage - 1);
  });

  document.getElementById('next-page').addEventListener('click', () => {
    loadNotes(currentPage + 1);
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

  loadNotes(1);
  loadActions();
});
