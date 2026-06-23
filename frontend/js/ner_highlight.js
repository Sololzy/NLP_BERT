/**
 * Highlight named entities in text.
 * Expects an array of entity objects from the API.
 */

function renderNERText(text, entities) {
  if (!entities || entities.length === 0) {
    return `<div class="ner-text-container">${escapeHtml(text)}</div>`;
  }

  // Sort entities by start index descending to avoid messing up indices when replacing
  const sortedEntities = [...entities].sort((a, b) => b.start - a.start);
  let html = text;

  sortedEntities.forEach(ent => {
    const before = html.substring(0, ent.start);
    const middle = html.substring(ent.start, ent.end);
    const after = html.substring(ent.end);

    const chipClass = `entity-${ent.label}`;
    const replacement = `<span class="entity-chip ${chipClass}" title="Score: ${(ent.score * 100).toFixed(1)}%">${escapeHtml(middle)}<span class="entity-label-tag">${ent.label}</span></span>`;
    
    html = before + replacement + after;
  });

  return `<div class="ner-text-container">${html}</div>`;
}

function renderNERResults(data, containerEl) {
  if (data.entities.length === 0) {
    containerEl.innerHTML = `
      <div class="empty-state" style="padding: 30px;">
        <div class="empty-icon">✅</div>
        <p>No named entities detected in the text.</p>
        <p style="font-size: 0.8rem; margin-top: 8px;">Model: ${data.model_used}</p>
      </div>
    `;
    return;
  }

  const countsHtml = Object.entries(data.entity_counts)
    .filter(([_, count]) => count > 0)
    .map(([label, count]) => {
      const cls = `entity-${label}`;
      const name = { 'PER': 'Persons', 'ORG': 'Organizations', 'LOC': 'Locations', 'MISC': 'Miscellaneous' }[label];
      return `<div class="ner-count-badge ${cls}">${count} ${name}</div>`;
    }).join('');

  containerEl.innerHTML = `
    <div style="margin-top: 24px;">
      <div style="display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 12px;">
        <h3>Recognized Entities</h3>
        <span style="font-size: 0.8rem; color: var(--text-muted)">Model: ${data.model_used}</span>
      </div>
      ${renderNERText(document.getElementById('ner-text') ? document.getElementById('ner-text').value : document.getElementById('tner-text').value, data.entities)}
      <div class="ner-counts">${countsHtml}</div>
    </div>
  `;
}

function escapeHtml(unsafe) {
  return unsafe
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#039;")
    .replace(/\n/g, "<br>");
}
