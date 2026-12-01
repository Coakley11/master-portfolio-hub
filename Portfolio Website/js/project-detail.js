const DATA_PATH = 'data/projects.json';
const P = window.Portfolio;
const esc = P.esc;

const STATUS_ORDER = ['live', 'dev', 'await', 'proto', 'planned'];

function list(items) {
  return `<ul>${(items || []).map(i => `<li>${i}</li>`).join('')}</ul>`;
}

function featureStatusHtml(groups) {
  if (!groups || !groups.length) return '';
  const sorted = groups.slice().sort((a, b) => STATUS_ORDER.indexOf(a.status) - STATUS_ORDER.indexOf(b.status));
  return `
    <div class="detail-block" id="features">
      <h3>Capabilities by verification status</h3>
      <p class="sidebar-note">Reviewed against the repository, branches and QA records on December 1, 2026.</p>
      ${sorted.map(g => `
        <div class="feature-status-group">
          <h4>${P.statusBadge(g.status, g.label)}${g.heading ? ` <span>${esc(g.heading)}</span>` : ''}</h4>
          ${list(g.items)}
        </div>`).join('')}
    </div>`;
}

function sectionsHtml(sections) {
  return (sections || []).map(sec => `
    <div class="detail-block"${sec.id ? ` id="${esc(sec.id)}"` : ''}>
      <h3>${esc(sec.title)}${sec.status ? ' ' + P.statusBadge(sec.status) : ''}</h3>
      ${sec.body ? `<p>${sec.body}</p>` : ''}
      ${sec.items ? list(sec.items) : ''}
    </div>`).join('');
}

function qaHtml(project) {
  if (!project.qaExamples || !project.qaExamples.length) return '';
  return `
    <div class="detail-block" id="qa">
      <h3>Quality assurance examples</h3>
      ${project.qaSummary ? `<p>${project.qaSummary}</p>` : ''}
      ${project.qaExamples.map(e => `<div class="qa-example"><b>${esc(e.title)}</b><span>${esc(e.text)}</span>${e.ref ? ` <span class="ref">${esc(e.ref)}</span>` : ''}</div>`).join('')}
      <a class="card-link" href="qa.html">QA approach across the suite →</a>
    </div>`;
}

function transferHtml(items) {
  if (!items || !items.length) return '';
  return `
    <div class="detail-block">
      <h3>Transferable skills shown by this project</h3>
      <ul class="transfer-list">${items.map(t => `<li><b>${esc(t.skill)}</b>${esc(t.text)}</li>`).join('')}</ul>
    </div>`;
}

function renderProject(project) {
  const title = project.displayName || project.name;
  document.getElementById('project-title').textContent = title;
  document.getElementById('project-tagline').innerHTML = project.oneLiner || '';
  const statusRow = document.getElementById('project-status');
  if (statusRow) {
    statusRow.innerHTML = `${P.statusBadge(project.statusKey, project.statusLabel)}${project.private ? '<span class="tech-tag">Private repository</span>' : ''}`;
  }
  document.title = `${title} — Daniel Cohen Portfolio`;
  const metaDesc = document.querySelector('meta[name="description"]');
  if (metaDesc) metaDesc.setAttribute('content', `${title}: ${(project.oneLiner || '').replace(/<[^>]+>/g, '')}`);

  const shots = project.screenshots || [];
  P.registerGallery(project.id, shots, title);
  const hero = shots.length ? P.shotFigure(shots[0], { galleryId: project.id, index: 0, title }) : '';
  const gallery = shots.length > 1
    ? `<div class="screenshot-gallery">${shots.slice(1).map((s, i) => P.shotFigure(s, { galleryId: project.id, index: i + 1, title })).join('')}</div>`
    : '';
  const shotNote = project.screenshotNote ? `<p class="engine-note">${project.screenshotNote}</p>` : '';

  const pf = project.analyticalFraming || {};
  const features = (project.keyFeatures || []).map(f => `<li>${f}</li>`).join('');

  document.getElementById('project-detail').innerHTML = `
    <div class="detail-layout">
      <div class="detail-main">
        ${hero}
        ${gallery}
        ${shotNote}
        <div class="detail-block">
          <h3>Overview</h3>
          <p>${project.executiveSummary}</p>
        </div>
        ${pf.myRole ? `
        <div class="detail-block">
          <h3>My role</h3>
          <p>${pf.myRole}</p>
          ${pf.keyDecisions && pf.keyDecisions.length ? `<h4 style="margin-top:0.75rem;">Key decisions</h4>${list(pf.keyDecisions)}` : ''}
        </div>` : ''}
        ${featureStatusHtml(project.featureStatus)}
        ${sectionsHtml(project.detailSections)}
        ${qaHtml(project)}
        ${transferHtml(project.transferable)}
        ${project.limitations && project.limitations.length ? `
        <div class="detail-block">
          <h3>Known limitations &amp; what this page does not claim</h3>
          ${list(project.limitations)}
        </div>` : ''}
      </div>
      <aside class="detail-sidebar" aria-label="Project facts">
        <h4>Status</h4>
        <div style="margin-bottom:0.6rem;">${P.statusBadge(project.statusKey, project.statusLabel)}</div>
        ${project.statusNote ? `<p class="sidebar-note">${project.statusNote}</p>` : ''}
        ${project.liveUrl || project.github ? `
        <h4>Links</h4>
        <div class="showcase-actions" style="margin-bottom:0.5rem;">
          ${project.liveUrl ? `<a href="${esc(project.liveUrl)}" class="btn btn-primary btn-sm" target="_blank" rel="noopener">${esc(project.liveLabel || 'Open app')}</a>` : ''}
          ${project.github ? `<a href="${esc(project.github)}" class="btn btn-outline btn-sm" target="_blank" rel="noopener">GitHub</a>` : ''}
        </div>` : ''}
        ${project.id === 'daniel-ai-data-quality-checker' ? '<p style="margin-bottom:1rem;"><a href="evaluation.html" class="btn btn-primary btn-sm">View the case studies</a></p>' : ''}
        ${project.liveUrlNote ? `<p class="sidebar-note">${esc(project.liveUrlNote)}</p>` : ''}
        ${project.private ? '<p class="sidebar-note">Source code is in a private repository; available to discuss on request.</p>' : ''}
        ${project.evidence && project.evidence.length ? `<h4>Verification evidence</h4><ul style="padding-left:1rem;margin-bottom:1rem;">${project.evidence.map(e => `<li style="font-size:0.82rem;color:var(--muted);margin-bottom:0.35rem;">${e}</li>`).join('')}</ul>` : ''}
        <h4>Technologies</h4>
        <div class="tech-tags" style="margin-bottom:1rem;">${(project.technologies || []).map(t => `<span class="tech-tag">${esc(t)}</span>`).join('')}</div>
        ${(project.capabilityTags || []).length ? `<h4>Capabilities demonstrated</h4><div class="tech-tags" style="margin-bottom:1rem;">${project.capabilityTags.map(t => `<span class="tech-tag tech-tag--cap">${esc(t)}</span>`).join('')}</div>` : ''}
        ${features ? `<h4>Highlights</h4><ul style="padding-left:1rem;">${features.replace(/<li>/g, '<li style="font-size:0.84rem;color:var(--muted);margin-bottom:0.35rem;">')}</ul>` : ''}
      </aside>
    </div>`;
}

async function init() {
  const params = new URLSearchParams(window.location.search);
  const id = params.get('id');
  const root = document.getElementById('project-detail');
  if (!id) {
    root.innerHTML = '<p>Project not specified. <a href="index.html#suite">Return to projects</a>.</p>';
    return;
  }
  try {
    const res = await fetch(DATA_PATH);
    const data = await res.json();
    const project = data.repos.find(p => p.id === id);
    if (!project) {
      root.innerHTML = '<p>Project not found. <a href="index.html#suite">Return to projects</a>.</p>';
      return;
    }
    renderProject(project);
    if (location.hash) {
      const target = document.getElementById(decodeURIComponent(location.hash.slice(1)));
      if (target) target.scrollIntoView();
    }
  } catch (err) {
    console.error(err);
    root.innerHTML = '<p>Failed to load project data.</p>';
  }
}

document.addEventListener('DOMContentLoaded', init);
