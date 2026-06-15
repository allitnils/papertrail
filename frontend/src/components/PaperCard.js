export function renderPaperCard(paper) {
  const authors = (paper.authors || []).slice(0, 3).map(a => a.name).join(', ');
  const moreAuthors = (paper.authors || []).length > 3 ? ` +${paper.authors.length - 3}` : '';
  const abstract = paper.abstract
    ? `<div class="paper-card-abstract">${paper.abstract}</div>`
    : '';

  return `
    <div class="paper-card" data-id="${paper.id}">
      <div class="paper-card-title">${paper.title}</div>
      <div class="paper-card-meta">
        ${authors ? `<span>${authors}${moreAuthors}</span>` : ''}
        ${paper.year ? `<span>${paper.year}</span>` : ''}
        ${paper.venue ? `<span>${paper.venue}</span>` : ''}
        ${paper.doi ? `<span class="badge badge-accent" style="font-size:.7rem">DOI</span>` : ''}
        ${paper.citation_count ? `<span>${paper.citation_count} citations</span>` : ''}
      </div>
      ${abstract}
    </div>
  `;
}
