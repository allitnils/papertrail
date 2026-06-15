import { api } from '../services/api.js';
import { renderPaperCard } from '../components/PaperCard.js';

export async function renderSearch(container) {
  container.innerHTML = `
    <div class="page-header">
      <h1>Semantic Search</h1>
      <p>Find papers by concept — not just keyword matching</p>
    </div>
    <div class="search-bar">
      <input id="search-input" type="text" placeholder="e.g. phenomenology of remote work and embodiment…" autofocus>
      <button class="btn btn-primary" id="btn-search">Search</button>
    </div>
    <div style="display:flex;gap:12px;margin-bottom:20px;flex-wrap:wrap">
      <input id="year-from" type="number" placeholder="Year from" style="width:120px">
      <input id="year-to" type="number" placeholder="Year to" style="width:120px">
    </div>
    <div id="search-results"></div>
  `;

  const doSearch = async () => {
    const q = document.getElementById('search-input').value.trim();
    if (!q) return;
    const resultsEl = document.getElementById('search-results');
    resultsEl.innerHTML = '<div class="loading-screen"><div class="spinner"></div><p>Searching…</p></div>';

    const yearFrom = document.getElementById('year-from').value || undefined;
    const yearTo = document.getElementById('year-to').value || undefined;

    try {
      const data = await api.search(q, { limit: 20, year_from: yearFrom, year_to: yearTo });
      if (!data.results.length) {
        resultsEl.innerHTML = `
          <div class="empty-state">
            <div class="icon">🔍</div>
            <h3>No results</h3>
            <p>Try a broader query or import more papers.</p>
          </div>`;
        return;
      }

      resultsEl.innerHTML = `
        <p style="font-size:.85rem;color:var(--text-secondary);margin-bottom:16px;font-family:var(--font-mono)">
          ${data.total} results for "${data.query}"
        </p>
        ${data.results.map((r, i) => `
          <div style="position:relative">
            ${renderPaperCard(r.paper)}
            <span class="badge badge-accent" style="position:absolute;top:16px;right:16px">
              ${(r.score * 100).toFixed(1)}%
            </span>
          </div>
        `).join('')}
      `;

      resultsEl.querySelectorAll('.paper-card').forEach((el, i) => {
        el.addEventListener('click', () => window.navigate('paper', { id: data.results[i].paper.id }));
      });
    } catch (err) {
      resultsEl.innerHTML = `<div class="empty-state"><div class="icon">⚠</div><h3>${err.message}</h3></div>`;
    }
  };

  document.getElementById('btn-search').addEventListener('click', doSearch);
  document.getElementById('search-input').addEventListener('keydown', e => {
    if (e.key === 'Enter') doSearch();
  });
}
