import { api } from '../services/api.js';
import { clusterColor, nodeRadius, createDragBehaviour, formatTitle } from '../services/graph.js';

export async function renderGraph(container) {
  container.innerHTML = `
    <div class="toolbar" style="margin-bottom:12px">
      <div class="toolbar-left">
        <h2 style="font-size:1.2rem;font-weight:700">Citation Graph</h2>
      </div>
      <div class="toolbar-right">
        <a class="btn btn-secondary" href="${api.exportGraphML()}" download="papertrail-graph.graphml">
          ↓ GraphML
        </a>
      </div>
    </div>
    <div id="graph-container">
      <div class="loading-screen"><div class="spinner"></div><p>Building graph…</p></div>
    </div>
  `;

  let graphData;
  try {
    graphData = await api.getGraph();
  } catch (err) {
    document.getElementById('graph-container').innerHTML =
      `<div class="empty-state"><div class="icon">⚠</div><h3>${err.message}</h3></div>`;
    return;
  }

  if (!graphData.nodes.length) {
    document.getElementById('graph-container').innerHTML = `
      <div class="empty-state">
        <div class="icon">🕸</div>
        <h3>No citation graph yet</h3>
        <p>Import papers with DOIs to build the citation network.</p>
      </div>`;
    return;
  }

  buildD3Graph(graphData);
}

function buildD3Graph({ nodes, edges }) {
  const container = document.getElementById('graph-container');
  container.innerHTML = `
    <svg id="graph-svg"></svg>
    <div class="graph-tooltip hidden" id="graph-tooltip"></div>
    <div class="graph-controls">
      <button class="btn btn-secondary" id="btn-zoom-in" title="Zoom in">+</button>
      <button class="btn btn-secondary" id="btn-zoom-out" title="Zoom out">−</button>
      <button class="btn btn-secondary" id="btn-zoom-reset" title="Reset">⌖</button>
    </div>
  `;

  const svg = d3.select('#graph-svg');
  const { width, height } = container.getBoundingClientRect();
  svg.attr('width', width).attr('height', height);

  const g = svg.append('g');

  const zoom = d3.zoom()
    .scaleExtent([0.1, 8])
    .on('zoom', e => g.attr('transform', e.transform));
  svg.call(zoom);

  document.getElementById('btn-zoom-in').addEventListener('click', () => svg.transition().call(zoom.scaleBy, 1.4));
  document.getElementById('btn-zoom-out').addEventListener('click', () => svg.transition().call(zoom.scaleBy, 0.7));
  document.getElementById('btn-zoom-reset').addEventListener('click', () => svg.transition().call(zoom.transform, d3.zoomIdentity));

  const nodeById = Object.fromEntries(nodes.map(n => [n.id, n]));

  const simulation = d3.forceSimulation(nodes)
    .force('link', d3.forceLink(edges).id(d => d.id).distance(60).strength(0.4))
    .force('charge', d3.forceManyBody().strength(-120))
    .force('center', d3.forceCenter(width / 2, height / 2))
    .force('collision', d3.forceCollide(d => nodeRadius(d.pagerank) + 4));

  const link = g.append('g')
    .selectAll('line')
    .data(edges)
    .join('line')
    .attr('stroke', '#30363d')
    .attr('stroke-width', 1)
    .attr('stroke-opacity', 0.6)
    .attr('marker-end', 'url(#arrow)');

  svg.append('defs').append('marker')
    .attr('id', 'arrow')
    .attr('viewBox', '0 -5 10 10')
    .attr('refX', 20)
    .attr('refY', 0)
    .attr('markerWidth', 6)
    .attr('markerHeight', 6)
    .attr('orient', 'auto')
    .append('path')
    .attr('d', 'M0,-5L10,0L0,5')
    .attr('fill', '#484f58');

  const tooltip = document.getElementById('graph-tooltip');

  const node = g.append('g')
    .selectAll('circle')
    .data(nodes)
    .join('circle')
    .attr('r', d => nodeRadius(d.pagerank))
    .attr('fill', d => clusterColor(d.cluster))
    .attr('fill-opacity', 0.85)
    .attr('stroke', '#0d1117')
    .attr('stroke-width', 1.5)
    .style('cursor', 'pointer')
    .call(createDragBehaviour(simulation))
    .on('mouseover', (event, d) => {
      tooltip.classList.remove('hidden');
      tooltip.innerHTML = `
        <strong>${formatTitle(d.title)}</strong>
        <span style="color:var(--text-secondary)">
          ${d.year || '?'} · ${d.citation_count} citations · PR: ${d.pagerank.toFixed(4)}
        </span>
      `;
    })
    .on('mousemove', (event) => {
      const rect = container.getBoundingClientRect();
      tooltip.style.left = (event.clientX - rect.left + 12) + 'px';
      tooltip.style.top = (event.clientY - rect.top - 10) + 'px';
    })
    .on('mouseout', () => tooltip.classList.add('hidden'))
    .on('click', (event, d) => {
      event.stopPropagation();
      window.navigate('paper', { id: d.id });
    });

  simulation.on('tick', () => {
    link
      .attr('x1', d => d.source.x)
      .attr('y1', d => d.source.y)
      .attr('x2', d => d.target.x)
      .attr('y2', d => d.target.y);
    node
      .attr('cx', d => d.x)
      .attr('cy', d => d.y);
  });
}
