const BASE = '/api';

async function request(method, path, body, params) {
  let url = BASE + path;
  if (params) {
    const qs = new URLSearchParams(Object.entries(params).filter(([, v]) => v != null));
    if (qs.toString()) url += '?' + qs.toString();
  }
  const opts = {
    method,
    headers: { 'Content-Type': 'application/json' },
  };
  if (body && !(body instanceof FormData)) {
    opts.body = JSON.stringify(body);
  } else if (body instanceof FormData) {
    delete opts.headers['Content-Type'];
    opts.body = body;
  }
  const res = await fetch(url, opts);
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || `HTTP ${res.status}`);
  }
  if (res.status === 204) return null;
  return res.json();
}

export const api = {
  // Papers
  listPapers: (params) => request('GET', '/papers', null, params),
  getPaper: (id) => request('GET', `/papers/${id}`),
  createPaper: (data) => request('POST', '/papers', data),
  updatePaper: (id, data) => request('PATCH', `/papers/${id}`, data),
  deletePaper: (id) => request('DELETE', `/papers/${id}`),
  importDOI: (doi) => request('POST', '/papers/import-doi', { doi }),
  uploadPDF: (file) => {
    const fd = new FormData();
    fd.append('file', file);
    return request('POST', '/papers/upload', fd);
  },

  // Search
  search: (q, params) => request('GET', '/search', null, { q, ...params }),

  // Graph
  getGraph: () => request('GET', '/graph'),
  getNeighborhood: (id, depth = 2) => request('GET', `/graph/${id}/neighborhood`, null, { depth }),
  addCitation: (citing_id, cited_id) => request('POST', '/graph/citations', { citing_id, cited_id }),

  // Collections
  listCollections: () => request('GET', '/collections'),
  createCollection: (data) => request('POST', '/collections', data),
  addToCollection: (colId, paperId) => request('POST', `/collections/${colId}/papers/${paperId}`),
  removeFromCollection: (colId, paperId) => request('DELETE', `/collections/${colId}/papers/${paperId}`),
  deleteCollection: (id) => request('DELETE', `/collections/${id}`),

  // Export
  exportObsidian: (id) => `${BASE}/export/obsidian/${id}`,
  exportZotero: (id) => `${BASE}/export/zotero/${id}`,
  exportGraphML: () => `${BASE}/export/graphml`,
};
