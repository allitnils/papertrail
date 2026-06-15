import { api } from '../services/api.js';
import { renderAuthorChip } from '../components/AuthorChip.js';

export async function renderPaper(container, params) {
  container.innerHTML = '<div class="loading-screen"><div class="spinner"></div></div>';

  let paper;
  try {
    paper = await api.getPaper(params.id);
  } catch (err) {
    container.innerHTML = `<div class="empty-state"><div class="icon">⚠</div><h3>${err.message}</h3></div>`;
    return;
  }

  const authors = paper.authors.map(a => renderAuthorChip(a)).join('');

  container.innerHTML = `
    <div class="paper-detail">
      <button class="btn btn-ghost" onclick="navigate('library')" style="margin-bottom:16px;padding:4px 8px;font-size:.85rem">
        ← Back to Library
      </button>

      <h1>${paper.title}</h1>

      <div class="paper-meta-row">
        ${authors}
        ${paper.year ? `<span class="badge">${paper.year}</span>` : ''}
        ${paper.venue ? `<span class="badge">${paper.venue}</span>` : ''}
        ${paper.doi ? `<span class="badge badge-accent">DOI: ${paper.doi}</span>` : ''}
        <span class="badge badge-green">${paper.citation_count} citations</span>
      </div>

      ${paper.abstract ? `
        <div class="paper-abstract-section">
          <h3>Abstract</h3>
          <p>${paper.abstract}</p>
        </div>
      ` : ''}

      <div class="paper-actions">
        ${paper.doi ? `<a class="btn btn-secondary" href="https://doi.org/${paper.doi}" target="_blank" rel="noopener">Open DOI ↗</a>` : ''}
        ${paper.url ? `<a class="btn btn-secondary" href="${paper.url}" target="_blank" rel="noopener">Full Text ↗</a>` : ''}
        <a class="btn btn-ghost" href="${api.exportObsidian(paper.id)}" download>↓ Obsidian</a>
        <a class="btn btn-ghost" href="${api.exportZotero(paper.id)}" download>↓ Zotero RDF</a>
        <button class="btn btn-ghost" id="btn-graph-view">🕸 Show in Graph</button>
      </div>

      <div style="margin-top:32px">
        <div class="tabs">
          <button class="tab-btn active" data-tab="citations">
            Citations (${paper.citation_count})
          </button>
          <button class="tab-btn" data-tab="references">
            References (${paper.reference_count})
          </button>
          <button class="tab-btn" data-tab="collections">
            Collections
          </button>
        </div>
        <div id="tab-content"></div>
      </div>
    </div>
  `;

  document.getElementById('btn-graph-view').addEventListener('click', () => {
    window.navigate('graph');
  });

  setupTabs(paper);
}

function setupTabs(paper) {
  const tabs = document.querySelectorAll('.tab-btn');
  const contentEl = document.getElementById('tab-content');

  const loadTab = async (tab) => {
    tabs.forEach(t => t.classList.toggle('active', t.dataset.tab === tab));

    if (tab === 'citations') {
      try {
        const neighborhood = await api.getNeighborhood(paper.id, 1);
        const cited_by = neighborhood.edges
          .filter(e => e.target === paper.id)
          .map(e => neighborhood.nodes.find(n => n.id === e.source))
          .filter(Boolean);

        contentEl.innerHTML = cited_by.length
          ? cited_by.map(n => `
              <div class="paper-card" onclick="navigate('paper', {id:'${n.id}'})">
                <div class="paper-card-title">${n.title}</div>
                <div class="paper-card-meta"><span>${n.year || '?'}</span></div>
              </div>`).join('')
          : '<div class="empty-state"><p>No citing papers found in library.</p></div>';
      } catch {
        contentEl.innerHTML = '<div class="empty-state"><p>Could not load citations.</p></div>';
      }
    } else if (tab === 'references') {
      try {
        const neighborhood = await api.getNeighborhood(paper.id, 1);
        const references = neighborhood.edges
          .filter(e => e.source === paper.id)
          .map(e => neighborhood.nodes.find(n => n.id === e.target))
          .filter(Boolean);

        contentEl.innerHTML = references.length
          ? references.map(n => `
              <div class="paper-card" onclick="navigate('paper', {id:'${n.id}'})">
                <div class="paper-card-title">${n.title}</div>
                <div class="paper-card-meta"><span>${n.year || '?'}</span></div>
              </div>`).join('')
          : '<div class="empty-state"><p>No referenced papers found in library.</p></div>';
      } catch {
        contentEl.innerHTML = '<div class="empty-state"><p>Could not load references.</p></div>';
      }
    } else if (tab === 'collections') {
      try {
        const cols = await api.listCollections();
        contentEl.innerHTML = cols.length ? `
          <p style="font-size:.85rem;color:var(--text-secondary);margin-bottom:12px">Add to a collection:</p>
          ${cols.map(c => `
            <div style="display:flex;align-items:center;gap:12px;padding:10px 0;border-bottom:1px solid var(--border)">
              <span style="width:12px;height:12px;border-radius:50%;background:${c.color};flex-shrink:0"></span>
              <span style="flex:1">${c.name}</span>
              <button class="btn btn-secondary" style="padding:4px 10px;font-size:.8rem"
                onclick="api.addToCollection('${c.id}', '${paper.id}').then(() => this.textContent = '✓ Added')">
                Add
              </button>
            </div>`).join('')}
        ` : '<div class="empty-state"><p>No collections yet. Create one from the toolbar.</p></div>';
      } catch {
        contentEl.innerHTML = '<div class="empty-state"><p>Could not load collections.</p></div>';
      }
    }
  };

  tabs.forEach(tab => tab.addEventListener('click', () => loadTab(tab.dataset.tab)));
  loadTab('citations');
}
