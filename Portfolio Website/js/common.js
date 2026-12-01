/* Shared helpers: status vocabulary, screenshot normalisation and figure markup. */
(function (global) {
  const STATUS = {
    live: { label: 'Live · verified', cls: 'status--live', long: 'Implemented and verified on the live / hosted build' },
    dev: { label: 'In development build', cls: 'status--dev', long: 'Implemented and available in the development build' },
    await: { label: 'Awaiting verification', cls: 'status--await', long: 'Implemented on a development branch; verification or merge still pending' },
    proto: { label: 'Prototype', cls: 'status--proto', long: 'Experimental or prototype functionality' },
    planned: { label: 'Planned', cls: 'status--planned', long: 'Future capability — not implemented' }
  };

  function esc(value) {
    return String(value == null ? '' : value)
      .replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  }

  function statusBadge(key, labelOverride) {
    const s = STATUS[key];
    if (!s) return '';
    return `<span class="status-badge ${s.cls}" title="${esc(s.long)}">${esc(labelOverride || s.label)}</span>`;
  }

  function statusLegend() {
    return `<dl class="status-legend" aria-label="Status labels">${Object.keys(STATUS).map(k =>
      `<dt>${statusBadge(k)}</dt><dd>${esc(STATUS[k].long)}</dd>`).join('')}</dl>`;
  }

  function humanize(filename) {
    return (filename || '').replace(/\.(png|jpe?g|webp)$/i, '').replace(/^\d+-/, '')
      .replace(/[-_]+/g, ' ').replace(/\b\w/g, c => c.toUpperCase());
  }

  /** Accepts "path.png" or {src, title, caption, status}; returns a uniform object. */
  function normalizeShot(shot) {
    if (typeof shot === 'string') {
      const fname = shot.split('/').pop();
      return { src: shot, title: humanize(fname), caption: '', status: '' };
    }
    return { src: shot.src, title: shot.title || humanize((shot.src || '').split('/').pop()), caption: shot.caption || '', status: shot.status || '', badge: shot.badge || '' };
  }

  function shotStatusLabel(status, badge) {
    if (badge) return badge;
    if (status === 'dev') return 'Development preview';
    if (status === 'await') return 'Development preview · awaiting verification';
    if (status === 'proto') return 'Prototype';
    return '';
  }

  function registerGallery(id, shots, title) {
    if (!global.PortfolioLightbox || !id || !shots || !shots.length) return;
    global.PortfolioLightbox.registerGallery(id, shots.map(normalizeShot).map(s => {
      const tag = shotStatusLabel(s.status, s.badge);
      return { src: s.src, caption: [tag, s.title, s.caption].filter(Boolean).join(' — '), alt: `${title} — ${s.title}` };
    }));
  }

  function shotFigure(shot, opts) {
    const s = normalizeShot(shot);
    const o = opts || {};
    const tag = shotStatusLabel(s.status, s.badge);
    const open = o.galleryId != null
      ? `data-lightbox-open data-lightbox-gallery="${esc(o.galleryId)}" data-lightbox-index="${Number(o.index) || 0}"`
      : 'disabled';
    const alt = `${o.title ? o.title + ' — ' : ''}${s.title}${s.caption ? '. ' + s.caption : ''}`;
    const cap = o.noCaption ? '' : `<figcaption class="screenshot-caption"><span class="cap-title">${esc(s.title)}</span>${s.caption && !o.short ? `<span class="cap-text">${esc(s.caption)}</span>` : ''}</figcaption>`;
    return `
      <figure class="screenshot-figure">
        ${tag ? `<span class="status-badge shot-status ${(STATUS[s.status] || STATUS.dev).cls}">${esc(tag)}</span>` : ''}
        <button type="button" class="screenshot-trigger" ${open} aria-label="Enlarge screenshot: ${esc(s.title)}">
          <img src="${esc(s.src)}" alt="${esc(alt)}" class="screenshot-img" loading="lazy" decoding="async"
            onerror="this.classList.add('screenshot-img--missing');this.nextElementSibling&&this.nextElementSibling.classList.add('screenshot-missing--show')">
          <span class="screenshot-missing">Screenshot unavailable</span>
          <span class="screenshot-zoom-hint" aria-hidden="true">Expand</span>
        </button>
        ${cap}
      </figure>`;
  }

  global.Portfolio = { STATUS, esc, statusBadge, statusLegend, normalizeShot, registerGallery, shotFigure, humanize };
})(window);
