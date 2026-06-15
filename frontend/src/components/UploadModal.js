import { api } from '../services/api.js';

export function openUploadModal(onSuccess) {
  const overlay = document.getElementById('modal-overlay');
  overlay.classList.remove('hidden');
  overlay.innerHTML = `
    <div class="modal">
      <div class="modal-header">
        <h2>Upload PDF</h2>
        <button class="modal-close" id="close-modal">✕</button>
      </div>
      <div class="drop-zone" id="drop-zone">
        <div class="icon" style="font-size:2rem;margin-bottom:8px">📄</div>
        <p>Drop a PDF here or <label for="file-input" style="color:var(--accent);cursor:pointer">browse</label></p>
        <input type="file" id="file-input" accept=".pdf" style="display:none">
      </div>
      <div id="upload-status" style="min-height:24px;font-size:.85rem;color:var(--text-secondary)"></div>
      <div id="upload-list"></div>
    </div>
  `;

  const close = () => { overlay.classList.add('hidden'); overlay.innerHTML = ''; };
  overlay.querySelector('#close-modal').addEventListener('click', close);

  const dropZone = overlay.querySelector('#drop-zone');
  const fileInput = overlay.querySelector('#file-input');

  fileInput.addEventListener('change', () => handleFiles([...fileInput.files], overlay, onSuccess));

  dropZone.addEventListener('dragover', e => { e.preventDefault(); dropZone.classList.add('drag-over'); });
  dropZone.addEventListener('dragleave', () => dropZone.classList.remove('drag-over'));
  dropZone.addEventListener('drop', e => {
    e.preventDefault();
    dropZone.classList.remove('drag-over');
    handleFiles([...e.dataTransfer.files].filter(f => f.type === 'application/pdf'), overlay, onSuccess);
  });

  dropZone.addEventListener('click', () => fileInput.click());
}

async function handleFiles(files, overlay, onSuccess) {
  const listEl = overlay.querySelector('#upload-list');
  const statusEl = overlay.querySelector('#upload-status');

  for (const file of files) {
    const row = document.createElement('div');
    row.style.cssText = 'display:flex;align-items:center;gap:8px;padding:8px 0;border-bottom:1px solid var(--border);font-size:.85rem';
    row.innerHTML = `<span style="flex:1">${file.name}</span><span class="badge">queuing…</span>`;
    listEl.appendChild(row);
    const badge = row.querySelector('.badge');

    try {
      await api.uploadPDF(file);
      badge.className = 'badge badge-green';
      badge.textContent = '✓ queued';
      onSuccess?.();
    } catch (err) {
      badge.style.background = '#3a1f1f';
      badge.style.color = 'var(--red)';
      badge.textContent = `✗ ${err.message}`;
    }
  }
}
