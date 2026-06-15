import { api } from '../services/api.js';
import { renderPaperCard } from '../components/PaperCard.js';
import { openUploadModal } from '../components/UploadModal.js';

let state = { page: 1, total: 0, q: '', papers: [] };

export async function renderLibrary(container) {
  container.innerHTML = `
    <div class="page-header">
      <h1>Library</h1>
      <p>Your personal paper collection</p>
    </div>
    <div class="toolbar">
      <div class="toolbar-left">
        <div class="search-bar" style="margin:0">
          <input id="lib-search" type="text" placeholder="Filter by title…" value="${state.q}">
        </div>
      </div>
      <div class="toolbar-right">
        <button class="btn btn-secondary" id="btn-import-doi">+ DOI Import</button>
        <button class="btn btn-primary" id="btn-upload">↑ Upload PDF</button>
      </div>
    </div>
    <div id="paper-list"></div>
    <div class="pagination" id="pagination"></div>
  `;

  document.getElementById('lib-search').addEventListener('input', debounce(e => {
    state.q = e.target.value;
    state.page = 1;
    loadPapers(container);
  }, 300));

  document.getElementById('btn-upload').addEventListener('click', () => openUploadModal(() => loadPapers(container)));
  document.getElementById('btn-import-doi').addEventListener('click', () => showDOIDialog(container));

  await loadPapers(container);
}

async function loadPapers(container) {
  const listEl = document.getElementById('paper-list');
  listEl.innerHTML = '<div class="loading-screen"><div class="spinner"></div></div>';
  try {
    const data = await api.listPapers({ page: state.page, size: 20, q: state.q || undefined });
    state.papers = data.items;
    state.total = data.total;

    if (!data.items.length) {
      listEl.innerHTML = `
        <div class="empty-state">
          <div class="icon">📄</div>
          <h3>No papers yet</h3>
          <p>Import a DOI or upload a PDF to get started.</p>
        </div>`;
      return;
    }

    listEl.innerHTML = data.items.map(p => renderPaperCard(p)).join('');
    listEl.querySelectorAll('.paper-card').forEach((el, i) => {
      el.addEventListener('click', () => {
        window.navigate('paper', { id: data.items[i].id });
      });
    });

    renderPagination(data.total, container);
  } catch (err) {
    listEl.innerHTML = `<div class="empty-state"><div class="icon">⚠</div><h3>${err.message}</h3></div>`;
  }
}

function renderPagination(total, container) {
  const totalPages = Math.ceil(total / 20);
  const el = document.getElementById('pagination');
  if (totalPages <= 1) { el.innerHTML = ''; return; }

  el.innerHTML = `
    <button class="btn btn-secondary" ${state.page === 1 ? 'disabled' : ''} id="pg-prev">← Prev</button>
    <span>Page ${state.page} of ${totalPages} · ${total} papers</span>
    <button class="btn btn-secondary" ${state.page >= totalPages ? 'disabled' : ''} id="pg-next">Next →</button>
  `;

  el.querySelector('#pg-prev')?.addEventListener('click', () => { state.page--; loadPapers(container); });
  el.querySelector('#pg-next')?.addEventListener('click', () => { state.page++; loadPapers(container); });
}

function showDOIDialog(container) {
  const overlay = document.getElementById('modal-overlay');
  overlay.classList.remove('hidden');
  overlay.innerHTML = `
    <div class="modal">
      <div class="modal-header">
        <h2>Import by DOI</h2>
        <button class="modal-close" id="close-modal">✕</button>
      </div>
      <div class="form-group">
        <label>DOI (e.g. 10.1038/nature12373)</label>
        <input id="doi-input" type="text" placeholder="10.xxxx/xxxxx">
      </div>
      <div id="doi-status" style="min-height:24px;font-size:.85rem;color:var(--text-secondary)"></div>
      <div style="display:flex;gap:8px;margin-top:16px">
        <button class="btn btn-primary" id="doi-submit">Import</button>
        <button class="btn btn-ghost" id="doi-cancel">Cancel</button>
      </div>
    </div>
  `;

  const close = () => { overlay.classList.add('hidden'); overlay.innerHTML = ''; };
  overlay.querySelector('#close-modal').addEventListener('click', close);
  overlay.querySelector('#doi-cancel').addEventListener('click', close);
  overlay.querySelector('#doi-submit').addEventListener('click', async () => {
    const doi = overlay.querySelector('#doi-input').value.trim();
    if (!doi) return;
    const statusEl = overlay.querySelector('#doi-status');
    statusEl.textContent = 'Queuing import…';
    try {
      await api.importDOI(doi);
      statusEl.style.color = 'var(--green)';
      statusEl.textContent = '✓ Import queued — paper will appear shortly.';
      setTimeout(() => { close(); loadPapers(container); }, 1500);
    } catch (err) {
      statusEl.style.color = 'var(--red)';
      statusEl.textContent = `Error: ${err.message}`;
    }
  });
}

function debounce(fn, ms) {
  let t;
  return (...args) => { clearTimeout(t); t = setTimeout(() => fn(...args), ms); };
}
