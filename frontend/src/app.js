import { renderLibrary } from './views/Library.js';
import { renderGraph } from './views/Graph.js';
import { renderSearch } from './views/Search.js';
import { renderPaper } from './views/Paper.js';
import { api } from './services/api.js';

window.api = api;

const VIEWS = {
  library: renderLibrary,
  graph: renderGraph,
  search: renderSearch,
  paper: renderPaper,
};

let currentView = null;

async function navigate(view, params = {}) {
  const app = document.getElementById('app');
  const navLinks = document.querySelectorAll('.nav-links a');

  navLinks.forEach(a => a.classList.toggle('active', a.dataset.view === view));

  currentView = view;
  const renderer = VIEWS[view] || renderLibrary;
  await renderer(app, params);

  const url = new URL(window.location);
  url.searchParams.set('view', view);
  if (params.id) url.searchParams.set('id', params.id);
  else url.searchParams.delete('id');
  window.history.pushState({}, '', url);
}

window.navigate = navigate;

async function init() {
  const params = new URLSearchParams(window.location.search);
  const view = params.get('view') || 'library';
  const id = params.get('id');
  await navigate(view, id ? { id } : {});
}

window.addEventListener('popstate', () => {
  const params = new URLSearchParams(window.location.search);
  navigate(params.get('view') || 'library', params.get('id') ? { id: params.get('id') } : {});
});

init().catch(console.error);
