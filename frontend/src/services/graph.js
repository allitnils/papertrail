/**
 * D3 force graph helpers — colour scales, node sizing, drag behaviour.
 */

const CLUSTER_COLORS = [
  '#58a6ff', '#3fb950', '#bc8cff', '#d29922',
  '#f85149', '#39d353', '#ff7b72', '#ffa657',
];

export function clusterColor(clusterId) {
  return CLUSTER_COLORS[clusterId % CLUSTER_COLORS.length];
}

export function nodeRadius(pagerank, baseMin = 5, baseMax = 24) {
  const pr = Math.max(0, Math.min(1, pagerank * 500));
  return baseMin + (baseMax - baseMin) * Math.sqrt(pr);
}

export function createDragBehaviour(simulation) {
  return d3.drag()
    .on('start', (event, d) => {
      if (!event.active) simulation.alphaTarget(0.3).restart();
      d.fx = d.x;
      d.fy = d.y;
    })
    .on('drag', (event, d) => {
      d.fx = event.x;
      d.fy = event.y;
    })
    .on('end', (event, d) => {
      if (!event.active) simulation.alphaTarget(0);
      d.fx = null;
      d.fy = null;
    });
}

export function formatTitle(title, maxLen = 60) {
  if (!title) return 'Untitled';
  return title.length > maxLen ? title.slice(0, maxLen) + '…' : title;
}
