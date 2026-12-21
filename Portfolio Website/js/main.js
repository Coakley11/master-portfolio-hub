const DATA_PATH = 'data/projects.json';
const P = window.Portfolio;
const esc = P.esc;

async function loadData() {
  const res = await fetch(DATA_PATH);
  if (!res.ok) throw new Error('Failed to load portfolio data');
  return res.json();
}

function techTags(technologies) {
  return (technologies || []).map(t => `<span class="tech-tag">${esc(t)}</span>`).join('');
}

function capabilityTags(tags) {
  return (tags || []).map(t => `<span class="tech-tag tech-tag--cap">${esc(t)}</span>`).join('');
}

function repoById(data, id) {
  return (data.repos || []).find(r => r.id === id);
}

function heroShotFor(project, opts) {
  const shots = project.screenshots || [];
  if (!shots.length) return '';
  const title = project.displayName || project.name;
  P.registerGallery(project.id, shots, title);
  return P.shotFigure(shots[0], Object.assign({ galleryId: project.id, index: 0, title }, opts || {}));
}

function appLogo(project) {
  return project.logo ? `<img class="app-logo" src="${esc(project.logo)}" alt="" width="30" height="30" loading="lazy">` : '';
}

function liveAppButton(project, small) {
  const sm = small === false ? '' : ' btn-sm';
  if (project.liveUrl) {
    const note = project.liveUrlNote ? ` title="${esc(project.liveUrlNote)}"` : '';
    return `<a href="${esc(project.liveUrl)}" class="btn btn-primary${sm}" target="_blank" rel="noopener"${note}>${esc(project.liveLabel || 'Open app')}</a>`;
  }
  return '';
}

function githubButton(project) {
  if (!project.github) return '';
  return `<a href="${esc(project.github)}" class="btn btn-outline btn-sm" target="_blank" rel="noopener">GitHub</a>`;
}

/* ---------------------------------------------------------------- Hero */
function renderHero(data) {
  const pos = data.positioning;
  if (!pos) return;
  const headline = document.getElementById('site-headline');
  if (headline) headline.innerHTML = pos.headlineParts.map(esc).join('<span class="sep"> · </span>');
  const banner = document.getElementById('availability-banner');
  if (banner) {
    banner.innerHTML = `<span class="dot" aria-hidden="true"></span><strong>${esc(pos.availability.headline)}</strong><span>${esc(pos.availability.detail)}</span>`;
  }
  const summary = document.getElementById('summary-text');
  if (summary) summary.innerHTML = pos.summary.slice(0, 2).map(p => `<p>${p}</p>`).join('');
  const chips = document.getElementById('credential-strip');
  if (chips) chips.innerHTML = pos.credentials.map(c => `<span class="credential-chip"><b>${esc(c.label)}</b> ${esc(c.detail)}</span>`).join('');
  const cta = document.getElementById('hero-cta');
  if (cta) {
    const site = data.site;
    cta.innerHTML = `
      <a href="${esc(site.resumePdf)}" class="btn btn-primary" download>Résumé (PDF)</a>
      <a href="evaluation.html" class="btn btn-secondary">AI Evaluation &amp; Data Quality Case Studies</a>
      <a href="qa.html" class="btn btn-ghost">QA &amp; Verification</a>
      <a href="contact.html" class="btn btn-ghost">Contact</a>`;
  }
}

function renderRoleClusters(data) {
  const container = document.getElementById('role-clusters');
  const pos = data.positioning;
  if (!container || !pos) return;
  const desc = document.getElementById('roles-desc');
  if (desc) desc.textContent = pos.rolesIntro;
  container.innerHTML = pos.roleClusters.map((c, i) => `
    <article class="card role-cluster${i === 0 ? ' role-cluster--primary' : ''}">
      <span class="eyebrow">${esc(c.eyebrow)}</span>
      <h3>${esc(c.title)}</h3>
      <ul class="role-list">${c.roles.map(r => `<li>${esc(r)}</li>`).join('')}</ul>
      <p>${c.fit}</p>
      <p class="role-evidence"><strong>Evidence:</strong> ${c.evidence}</p>
    </article>`).join('');
}

function renderRecruiterQuickScan(data) {
  const container = document.getElementById('recruiter-quick-scan');
  if (!container || !data.recruiterQuickScan) return;
  container.innerHTML = data.recruiterQuickScan.map(item => `
    <article class="quick-scan-card">
      <h3>${esc(item.question)}</h3>
      <p>${item.answer}</p>
    </article>`).join('');
}

/* ------------------------------------------------------- DQC spotlight */
function renderDqSpotlight(data) {
  const container = document.getElementById('dq-spotlight');
  const dq = repoById(data, 'daniel-ai-data-quality-checker');
  if (!container || !dq) return;
  const sp = dq.spotlight;
  container.innerHTML = `
    <article class="spotlight">
      <div>
        <div class="badges">${P.statusBadge(dq.statusKey, dq.statusLabel)}<span class="tech-tag">Private repository</span></div>
        <h3>${appLogo(dq)} ${esc(dq.displayName)}</h3>
        <p>${dq.oneLiner}</p>
        <ul>${sp.points.map(p => `<li>${p}</li>`).join('')}</ul>
        <div class="showcase-actions">
          <a href="evaluation.html#case-a" class="btn btn-primary btn-sm">Case Study A: Spreadsheet data quality</a>
          <a href="evaluation.html#case-b" class="btn btn-secondary btn-sm">Case Study B: AI response evaluation</a>
          <a href="project.html?id=${esc(dq.id)}" class="btn btn-ghost btn-sm">Project details</a>
        </div>
      </div>
      <div>
        <div class="kpi-row">${sp.kpis.map(k => `<div class="kpi"><b>${esc(k.value)}</b><span>${esc(k.label)}</span></div>`).join('')}</div>
        <div class="table-wrap">
          <table class="data-table">
            <caption>${esc(sp.table.caption)}</caption>
            <thead><tr>${sp.table.head.map(h => `<th scope="col">${esc(h)}</th>`).join('')}</tr></thead>
            <tbody>${sp.table.rows.map(r => `<tr>${r.map((c, i) => `<td>${i === 0 ? `<span class="val">${esc(c)}</span>` : c}</td>`).join('')}</tr>`).join('')}</tbody>
          </table>
        </div>
      </div>
    </article>`;
}

/* ------------------------------------------------------------------ QA */
function renderQaHome(data) {
  const qa = data.qa;
  if (!qa) return;
  const proc = document.getElementById('qa-process');
  if (proc) proc.innerHTML = qa.process.map(s => `<li><b>${esc(s.title)}</b>${esc(s.text)}</li>`).join('');
  const hl = document.getElementById('qa-highlights');
  if (hl) {
    hl.innerHTML = qa.projects.map(p => `
      <article class="card">
        <span class="eyebrow">${esc(p.project)}</span>
        <h3>${esc(p.focus)}</h3>
        ${p.examples.slice(0, 2).map(e => `<div class="qa-example"><b>${esc(e.title)}</b><span>${esc(e.text)}</span></div>`).join('')}
        <a class="card-link" href="qa.html#${esc(p.anchor)}">More ${esc(p.project)} QA examples →</a>
      </article>`).join('');
  }
}

/* --------------------------------------------------------------- Suite */
function suiteCard(project, compact) {
  const title = project.displayName || project.name;
  const features = (project.keyFeatures || []).slice(0, compact ? 3 : 5).map(f => `<li>${f}</li>`).join('');
  return `
    <article class="suite-card${compact ? ' suite-card--compact' : ''}" id="card-${esc(project.id)}">
      ${heroShotFor(project, { short: true })}
      <div class="suite-body">
        <h3>${appLogo(project)}${esc(title)}</h3>
        <div class="detail-status-row">${P.statusBadge(project.statusKey, project.statusLabel)}${project.private ? '<span class="tech-tag">Private repository</span>' : ''}</div>
        <p>${project.oneLiner}</p>
        ${features ? `<ul class="feature-list">${features}</ul>` : ''}
        ${!compact && project.transferNote ? `<p><strong>Transferable skills:</strong> ${project.transferNote}</p>` : ''}
        <div class="showcase-actions">
          <a href="project.html?id=${esc(project.id)}" class="btn btn-secondary btn-sm">Details &amp; screenshots</a>
          ${liveAppButton(project)}
          ${githubButton(project)}
        </div>
      </div>
    </article>`;
}

function renderSuite(data) {
  const main = document.getElementById('suite-projects');
  const sup = document.getElementById('suite-supporting');
  const legend = document.getElementById('status-legend');
  if (legend) legend.innerHTML = P.statusLegend();
  const order = data.suiteOrder || {};
  if (main) main.innerHTML = (order.primary || []).map(id => repoById(data, id)).filter(Boolean).map(p => suiteCard(p, false)).join('');
  if (sup) sup.innerHTML = (order.supporting || []).map(id => repoById(data, id)).filter(Boolean).map(p => suiteCard(p, true)).join('');
}

/* ------------------------------------------------------------- Founder */
function renderFounder(data) {
  const f = data.founder;
  if (!f) return;
  const intro = document.getElementById('founder-intro');
  if (intro) intro.innerHTML = f.intro;
  const roles = document.getElementById('founder-roles');
  if (roles) {
    roles.innerHTML = f.areas.map(a => `
      <article class="card">
        <h3>${esc(a.title)}</h3>
        <ul>${a.items.map(i => `<li>${i}</li>`).join('')}</ul>
      </article>`).join('');
  }
  const note = document.getElementById('founder-note');
  if (note) note.innerHTML = f.note;
}

/* -------------------------------------------------------------- Skills */
function renderSkillsDashboard(data) {
  const container = document.getElementById('skills-dashboard');
  if (!container || !data.capabilityGroups) return;
  container.innerHTML = data.capabilityGroups.map(group => `
    <div class="capability-group">
      <h3 class="capability-group-title">${esc(group.name)}</h3>
      <div class="tech-tags">${capabilityTags(group.skills)}</div>
    </div>`).join('');
}

function renderEducation(data) {
  const list = document.getElementById('education-list');
  if (!list || !data.resume) return;
  const edu = data.resume.education.map(e => `<li><b>${esc(e.degree)}</b><span>${esc(e.school)} · ${esc(e.detail)}</span></li>`);
  const cred = data.resume.credentials.map(c => `<li><b>${esc(c.split(' — ')[0])}</b><span>${esc(c.split(' — ').slice(1).join(' — '))}</span></li>`);
  const teach = data.positioning && data.positioning.teachingLine
    ? [`<li><b>Teaching &amp; assessment</b><span>${esc(data.positioning.teachingLine)}</span></li>`] : [];
  list.innerHTML = edu.concat(cred, teach).join('');
}

/* ------------------------------------------------------------ CTA band */
function renderCtaSection(data) {
  const btns = document.getElementById('cta-buttons');
  const contact = document.getElementById('cta-contact');
  const avail = document.getElementById('cta-availability');
  const site = data.site;
  if (avail && data.positioning) avail.textContent = `${data.positioning.availability.headline}. ${data.positioning.availability.detail}`;
  if (btns) btns.innerHTML = businessButtons(site);
  if (contact) {
    contact.innerHTML = `
      <span><a href="mailto:${esc(site.email)}">${esc(site.email)}</a></span>
      ${site.linkedin ? `<span><a href="${esc(site.linkedin)}" target="_blank" rel="noopener">LinkedIn</a></span>` : ''}
      <span><a href="${esc(site.github)}" target="_blank" rel="noopener">GitHub</a></span>`;
  }
}

/* ===================================================== Secondary pages */
function projectCard(project) {
  const title = project.displayName || project.name;
  return `
    <article class="project-card" id="${esc(project.id)}">
      ${heroShotFor(project, { short: true })}
      <h3>${esc(title)}</h3>
      <div class="detail-status-row">${P.statusBadge(project.statusKey, project.statusLabel)}</div>
      <p class="desc">${project.executiveSummary}</p>
      ${project.recruiterTakeaway ? `<div class="takeaway"><strong>Why it matters:</strong> ${project.recruiterTakeaway}</div>` : ''}
      ${project.capabilityTags?.length ? `<div class="capability-tags">${capabilityTags(project.capabilityTags)}</div>` : ''}
      <div class="tech-tags">${techTags(project.technologies)}</div>
      <div class="card-links">
        <a href="project.html?id=${esc(project.id)}">Details</a>
        ${project.github ? `<a href="${esc(project.github)}" target="_blank" rel="noopener">GitHub</a>` : ''}
      </div>
    </article>`;
}

function renderProjectsByCategory(data, categoryId, containerId) {
  const container = document.getElementById(containerId);
  if (!container) return;
  const projects = data.repos
    .filter(p => p.category === categoryId || p.secondaryCategories?.includes(categoryId))
    .sort((a, b) => a.tier - b.tier);
  container.innerHTML = `<div class="card-grid">${projects.map(projectCard).join('')}</div>`;
}

const SQL_EXCEL_GALLERY_ID = 'sql-excel-gallery';
const SQL_EXCEL_SCREENSHOTS = [
  { id: 'ai-evaluator-analytics', src: 'assets/screenshots/SQL-Excel/sql-excel-ai-evaluator-dashboard.png', title: 'AI Evaluator Dashboard' },
  { id: 'ai-evaluator-sql', src: 'assets/screenshots/SQL-Excel/sql-excel-ai-evaluator-sql.png', title: 'AI Evaluator SQL Practice' },
  { id: 'investment-app-analysis', src: 'assets/screenshots/SQL-Excel/sql-excel-investment-workbook-dashboard.png', title: 'Investment Workbook Dashboard' },
  { id: 'investment-pivot', src: 'assets/screenshots/SQL-Excel/sql-excel-investment-pivot-practice.png', title: 'Investment Pivot Practice' },
  { id: 'quant-analytics', src: 'assets/screenshots/SQL-Excel/sql-excel-quant-claims.png', title: 'Quant Claims Analytics' },
  { id: 'real-world-data', src: 'assets/screenshots/SQL-Excel/sql-excel-real-world-credit-risk.png', title: 'Real World Credit Risk' }
];

function sqlWorkbookScreenshot(wb) {
  const index = SQL_EXCEL_SCREENSHOTS.findIndex(s => s.id === wb.id);
  if (index < 0) return '';
  P.registerGallery(SQL_EXCEL_GALLERY_ID, SQL_EXCEL_SCREENSHOTS, 'SQL & Excel');
  return P.shotFigure(SQL_EXCEL_SCREENSHOTS[index], { galleryId: SQL_EXCEL_GALLERY_ID, index, title: wb.name });
}

function renderSqlWorkbooks(data) {
  const container = document.getElementById('sql-workbooks');
  if (!container) return;
  container.innerHTML = `<div class="card-grid">${data.sqlExcelWorkbooks.map(wb => `
    <article class="project-card">
      ${sqlWorkbookScreenshot(wb)}
      <h3>${esc(wb.name)}</h3>
      <div class="status">${wb.domains.map(esc).join(' · ')}</div>
      <p class="desc">${wb.executiveSummary}</p>
      <div class="takeaway">${wb.recruiterTakeaway}</div>
      <div class="tech-tags">
        ${wb.sqlQueryCount ? `<span class="tech-tag">${wb.sqlQueryCount} SQL queries</span>` : ''}
        ${wb.pivotExerciseCount ? `<span class="tech-tag">${wb.pivotExerciseCount} pivot exercises</span>` : ''}
        ${wb.sheets.map(s => `<span class="tech-tag">${esc(s)}</span>`).join('')}
      </div>
    </article>`).join('')}</div>`;
}

function renderResumeBullets(data) {
  const container = document.getElementById('resume-bullets');
  if (!container || document.getElementById('resume-overview')) return;
  const all = [...data.repos, ...data.sqlExcelWorkbooks.filter(w => w.id !== 'actuarial-analytics')];
  container.innerHTML = all.map(item => `
    <div class="content-block">
      <h3>${esc(item.displayName || item.name)}</h3>
      <ul>
        <li>${item.executiveSummary}</li>
        <li><strong>Skills:</strong> ${(item.skills || item.technologies || []).map(esc).join(', ')}</li>
      </ul>
    </div>`).join('');
}

const MAIL_NOTE = 'Please do not email patient, client or other confidential records. Describe the work first; a safe way to share a sample is agreed before anything is sent.';
function mailto(email, subject) {
  return `mailto:${email}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent('Company:\nWork to be done:\nVolume and how often:\nCurrent format (Excel, CSV, PDF, scans):\n')}`;
}
function businessButtons(site) {
  return ['Request a Paid Pilot', 'Request a Quote', 'Request a Demonstration', 'Outsource a Project', 'Discuss a Recurring Service Arrangement']
    .map((t, i) => `<a class="btn ${i ? 'btn-secondary' : 'btn-primary'}" href="${esc(mailto(site.email, t))}">${t}</a>`).join('');
}

function renderContactPage(data) {
  const grid = document.getElementById('contact-grid');
  if (!grid) return;
  const site = data.site;
  const pos = data.positioning || {};
  const publicRepos = data.repos.filter(p => p.github && !p.private);
  const repoLinks = publicRepos.map(p => `<li>
      <a href="${esc(p.github)}" target="_blank" rel="noopener">${esc(p.displayName || p.name)}</a>
      ${p.readme ? `<span class="repo-link-meta"><a href="${esc(p.readme)}" target="_blank" rel="noopener">README</a></span>` : ''}
    </li>`).join('');
  const roles = (pos.roleClusters || []).map(c => c.title).join(' · ');
  const avail = pos.availability ? `${pos.availability.headline}. ${pos.availability.detail}` : site.availability;
  grid.innerHTML = `
    <div class="contact-card contact-card--primary">
      <h3>Business services</h3>
      <p>Tell us what comes in, what should come out, and how often.</p>
      <div class="cta-buttons cta-buttons--wrap" style="margin-top:0.75rem;">${businessButtons(site)}</div>
      <p class="contact-note">Or write to <a href="mailto:${esc(site.email)}">${esc(site.email)}</a>. ${MAIL_NOTE}</p>
    </div>
    <div class="contact-card">
      <h3>Résumé</h3>
      <p><a href="${esc(site.resumePdf)}" class="btn btn-secondary btn-sm" download>Résumé (PDF)</a></p>
      <p style="margin-top:0.5rem;"><a href="${esc(site.resumeView || 'resume-preview.html')}">View online</a> · <a href="${esc(site.resumeHub || 'resume.html')}">Résumé hub</a></p>
    </div>
    ${site.linkedin ? `<div class="contact-card"><h3>LinkedIn</h3><p><a href="${esc(site.linkedin)}" target="_blank" rel="noopener">View LinkedIn profile</a></p></div>` : ''}
    <div class="contact-card">
      <h3>Individual roles</h3>
      <p>${esc(roles)}</p>
      <p style="margin-top:0.5rem;">${esc(avail)} <a href="career-profile.html#availability">Details</a></p>
    </div>
    <div class="contact-card contact-card--github">
      <h3>GitHub</h3>
      <p><a href="${esc(site.github)}" target="_blank" rel="noopener">${esc(site.github.replace('https://', ''))}</a></p>
      <p>Public Daniel AI Suite repositories (development branches). The Data Quality Checker and Robotics Lab repositories are private.</p>
      <ul class="repo-link-list">${repoLinks}</ul>
    </div>`;
}

function renderLinkedIn(data) {
  const container = document.getElementById('linkedin-posts');
  if (!container) return;
  container.innerHTML = data.repos.filter(p => p.tier === 1).map(p => `
    <div class="content-block">
      <h3>${esc(p.displayName || p.name)}</h3>
      <p style="color:var(--muted);margin-bottom:0.75rem;">${p.executiveSummary}</p>
      <p><strong>Technologies:</strong> ${(p.technologies || []).map(esc).join(' · ')}</p>
      <button class="copy-btn" onclick="copyText(this)">Copy to clipboard</button>
    </div>`).join('');
}

function copyText(btn) {
  const block = btn.closest('.content-block');
  const text = block.innerText.replace('Copy to clipboard', '').trim();
  navigator.clipboard.writeText(text).then(() => {
    btn.textContent = 'Copied!';
    setTimeout(() => { btn.textContent = 'Copy to clipboard'; }, 2000);
  });
}

async function init() {
  try {
    const data = await loadData();
    renderHero(data);
    renderRoleClusters(data);
    renderRecruiterQuickScan(data);
    renderDqSpotlight(data);
    renderQaHome(data);
    renderSuite(data);
    renderFounder(data);
    renderSkillsDashboard(data);
    renderEducation(data);
    renderCtaSection(data);
    renderProjectsByCategory(data, 'analytics', 'analytics-projects');
    renderProjectsByCategory(data, 'ai', 'ai-projects');
    renderProjectsByCategory(data, 'applications', 'app-projects');
    renderProjectsByCategory(data, 'infrastructure', 'infra-projects');
    renderSqlWorkbooks(data);
    renderResumeBullets(data);
    renderContactPage(data);
    renderLinkedIn(data);
  } catch (err) {
    console.error(err);
  }
}

document.addEventListener('DOMContentLoaded', init);
