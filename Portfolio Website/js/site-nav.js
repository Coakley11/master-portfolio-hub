/** Shared site navigation, mobile menu, skip link and footer links — injected on every page. */
(function () {
  const ITEMS = [
    { href: 'index.html', page: 'home', label: 'Home' },
    { href: 'services.html', page: 'services', label: 'Business Services' },
    { href: 'demos.html', page: 'demos', label: 'Demonstrations' },
    { href: 'index.html#suite', page: 'projects', label: 'Software' },
    { href: 'evaluation.html', page: 'evaluation', label: 'Case Studies' },
    { href: 'career-profile.html', page: 'career', label: 'Founder' },
    { href: 'contact.html', page: 'contact', label: 'Contact' },
    { href: 'services.html#start', page: 'quote', label: 'Request a Quote', cta: true }
  ];

  const FOOTER = [
    ['index.html', 'Home'], ['services.html', 'Business Services'], ['demos.html', 'Demonstrations'], ['evaluation.html', 'AI Evaluation & Data Quality'], ['qa.html', 'QA & Verification'],
    ['index.html#suite', 'Daniel AI Suite'], ['career-profile.html', 'Career Profile'], ['executive-summary.html', 'Executive Summary'],
    ['resume.html', 'Resume'], ['sql-excel.html', 'SQL & Excel'], ['contact.html', 'Contact']
  ];

  function renderNav() {
    const nav = document.querySelector('.nav-links');
    if (!nav || nav.dataset.staticNav === 'true') return;
    const current = document.body.dataset.page || '';
    nav.innerHTML = ITEMS.map(item => {
      const isCurrent = item.page && item.page === current;
      const cls = [isCurrent ? 'active' : '', item.cta ? 'nav-cta' : ''].filter(Boolean).join(' ');
      return `<li><a href="${item.href}" data-page="${item.page || ''}"${cls ? ` class="${cls}"` : ''}${isCurrent ? ' aria-current="page"' : ''}>${item.label}</a></li>`;
    }).join('');

    const navEl = nav.closest('nav');
    const inner = document.querySelector('.header-inner');
    if (navEl && inner && !inner.querySelector('.nav-toggle')) {
      navEl.id = navEl.id || 'site-nav';
      navEl.setAttribute('aria-label', 'Main');
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'nav-toggle';
      btn.setAttribute('aria-expanded', 'false');
      btn.setAttribute('aria-controls', navEl.id);
      btn.textContent = 'Menu';
      btn.addEventListener('click', () => {
        const open = navEl.classList.toggle('is-open');
        btn.setAttribute('aria-expanded', String(open));
        btn.textContent = open ? 'Close' : 'Menu';
      });
      inner.insertBefore(btn, navEl);
      navEl.addEventListener('click', (e) => {
        if (e.target.closest('a') && navEl.classList.contains('is-open')) btn.click();
      });
    }
  }

  function renderSkipLink() {
    if (document.querySelector('.skip-link')) return;
    const main = document.querySelector('main') || document.querySelector('.hero') || document.querySelector('section');
    if (!main) return;
    if (!main.id) main.id = 'main';
    const a = document.createElement('a');
    a.className = 'skip-link';
    a.href = `#${main.id}`;
    a.textContent = 'Skip to content';
    document.body.insertBefore(a, document.body.firstChild);
  }

  function renderFooter() {
    const footer = document.querySelector('.site-footer .container');
    if (!footer || footer.querySelector('.footer-links')) return;
    const links = document.createElement('nav');
    links.className = 'footer-links';
    links.setAttribute('aria-label', 'Footer');
    links.innerHTML = FOOTER.map(([href, label]) => `<a href="${href}">${label}</a>`).join('');
    footer.insertBefore(links, footer.firstChild);
  }

  document.addEventListener('DOMContentLoaded', () => {
    renderSkipLink();
    renderNav();
    renderFooter();
  });
})();
