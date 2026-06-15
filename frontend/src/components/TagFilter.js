export function renderTagFilter(tags, activeTag, onChange) {
  const container = document.createElement('div');
  container.style.cssText = 'display:flex;flex-wrap:wrap;gap:6px;margin-bottom:16px';

  const allBtn = document.createElement('button');
  allBtn.className = `btn btn-${!activeTag ? 'primary' : 'ghost'}`;
  allBtn.style.cssText = 'padding:4px 12px;font-size:.8rem';
  allBtn.textContent = 'All';
  allBtn.addEventListener('click', () => onChange(null));
  container.appendChild(allBtn);

  tags.forEach(tag => {
    const btn = document.createElement('button');
    btn.className = `btn btn-${activeTag === tag ? 'primary' : 'ghost'}`;
    btn.style.cssText = 'padding:4px 12px;font-size:.8rem';
    btn.textContent = tag;
    btn.addEventListener('click', () => onChange(tag));
    container.appendChild(btn);
  });

  return container;
}
