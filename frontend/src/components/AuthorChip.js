export function renderAuthorChip(author) {
  const orcidLink = author.orcid
    ? `href="https://orcid.org/${author.orcid}" target="_blank" rel="noopener"`
    : '';
  const tag = orcidLink ? 'a' : 'span';
  return `<${tag} class="badge" ${orcidLink} style="cursor:${orcidLink ? 'pointer' : 'default'}">${author.name}${author.orcid ? ' ↗' : ''}</${tag}>`;
}
