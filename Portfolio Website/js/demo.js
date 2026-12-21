/* Business demonstrations: replays the recorded engine run for one demo page.
   Every number comes from data/demos/<id>.json, written by the engine run itself. Nothing is processed or uploaded here. */
(function () {
  const root = document.getElementById('demo-app');
  if (!root) return;
  const id = root.dataset.demo;
  const A = `assets/demos/${id}/`;
  const esc = window.Portfolio.esc;
  const fmt = n => Number(n).toLocaleString('en-US');
  const money = n => (Number(n) < 0 ? '-$' : '$') + Math.abs(Number(n)).toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  const cap = s => String(s).replace(/_/g, ' ').replace(/^./, c => c.toUpperCase()).replace(/\b(id|po)\b/gi, m => m.toUpperCase());

  function parseCsv(text) {
    const rows = []; let row = [], cell = '', q = false;
    text = text.replace(/^\ufeff/, '');
    for (let i = 0; i < text.length; i++) {
      const c = text[i];
      if (q) { if (c === '"') { if (text[i + 1] === '"') { cell += '"'; i++; } else q = false; } else cell += c; }
      else if (c === '"') q = true;
      else if (c === ',') { row.push(cell); cell = ''; }
      else if (c === '\n') { row.push(cell.replace(/\r$/, '')); rows.push(row); row = []; cell = ''; }
      else cell += c;
    }
    if (cell || row.length) { row.push(cell); rows.push(row); }
    const head = rows.shift();
    return rows.map(r => Object.fromEntries(head.map((h, i) => [h, r[i] == null ? '' : r[i]])));
  }
  const getJson = async p => { const r = await fetch(p); if (!r.ok) throw new Error(p); return r.json(); };
  const getCsv = async p => { const r = await fetch(p); if (!r.ok) throw new Error(p); return parseCsv(await r.text()); };

  /* A paged table. opts: cols, label(col), mark(row, col) -> true to highlight, size, caption, cell(row, col) -> html */
  function table(rows, opts) {
    const box = document.createElement('div');
    const cols = opts.cols || Object.keys(rows[0] || {});
    const size = opts.size || 12;
    let page = 0;
    const draw = () => {
      const part = rows.slice(page * size, page * size + size);
      const pages = Math.max(1, Math.ceil(rows.length / size));
      box.innerHTML = `<div class="table-wrap" tabindex="0" role="region" aria-label="${esc(opts.caption || 'Table')}"><table class="data-table demo-table${cols.length <= 4 ? ' demo-table--fit' : ''}"><caption>${esc(opts.caption || '')}</caption>
        <thead><tr>${cols.map(c => `<th scope="col">${esc(opts.label ? opts.label(c) : cap(c))}</th>`).join('')}</tr></thead>
        <tbody>${part.map(r => `<tr>${cols.map(c => {
          const hot = opts.mark && opts.mark(r, c);
          const v = opts.cell ? opts.cell(r, c) : null;
          return `<td class="${hot ? 'cell-flag' : ''}${String(r[c]).length > 42 ? ' wrap' : ''}">${v != null ? v : (r[c] === '' || r[c] == null) ? '<span class="blank">(blank)</span>' : esc(r[c])}</td>`;
        }).join('')}</tr>`).join('') || `<tr><td colspan="${cols.length}">Nothing to show for this filter.</td></tr>`}</tbody></table></div>
        ${pages > 1 ? `<div class="pager"><button type="button" class="btn btn-ghost btn-sm" data-p="-1" ${page ? '' : 'disabled'}>Previous</button><span>Page ${page + 1} of ${pages} · ${fmt(rows.length)} rows</span><button type="button" class="btn btn-ghost btn-sm" data-p="1" ${page < pages - 1 ? '' : 'disabled'}>Next</button></div>` : ''}`;
      box.querySelectorAll('[data-p]').forEach(b => b.addEventListener('click', () => { page += Number(b.dataset.p); draw(); }));
    };
    draw();
    return box;
  }

  /* Filter chips above a table */
  function filtered(rows, field, opts) {
    const box = document.createElement('div');
    const values = [...new Set(rows.map(r => r[field]))];
    const bar = document.createElement('div');
    bar.className = 'chips'; bar.setAttribute('role', 'group'); bar.setAttribute('aria-label', 'Filter');
    const holder = document.createElement('div');
    const pick = v => {
      bar.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.v === (v == null ? '' : v))));
      holder.replaceChildren(table(v == null ? rows : rows.filter(r => r[field] === v), opts));
    };
    bar.innerHTML = [`<button type="button" class="chip" data-v="">All (${rows.length})</button>`]
      .concat(values.map(v => `<button type="button" class="chip" data-v="${esc(v)}">${esc(cap(v))} (${rows.filter(r => r[field] === v).length})</button>`)).join('');
    bar.querySelectorAll('button').forEach(b => b.addEventListener('click', () => pick(b.dataset.v || null)));
    box.append(bar, holder);
    pick(null);
    return box;
  }

  const html = s => { const d = document.createElement('div'); d.innerHTML = s; return d; };
  const stack = (...n) => { const d = document.createElement('div'); d.className = 'stack'; d.append(...n.filter(Boolean).map(x => typeof x === 'string' ? html(x) : x)); return d; };

  /* Single-series bar chart with hover values and a table view */
  function bars(title, rows, x, y, show, note) {
    const box = document.createElement('figure');
    box.className = 'chart';
    const W = 640, H = 230, L = 8, B = 34, T = 26, max = Math.max(...rows.map(r => r[y])) * 1.08;
    const step = (W - 2 * L) / rows.length, w = Math.min(46, step - 6);
    const top = rows.reduce((a, r) => r[y] > a[y] ? r : a, rows[0]);
    box.innerHTML = `<figcaption>${esc(title)}</figcaption>
      <div class="chart-plot"><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(title)}. Highest: ${esc(top[x])}, ${esc(show(top[y]))}.">
        <line x1="${L}" x2="${W - L}" y1="${H - B}" y2="${H - B}" class="axis"/>
        ${rows.map((r, i) => {
          const h = (H - B - T) * r[y] / max, cx = L + step * i + step / 2, y0 = H - B - h, rr = Math.min(4, h);
          return `<path class="bar" d="M${cx - w / 2} ${H - B}V${y0 + rr}q0 ${-rr} ${rr} ${-rr}H${cx + w / 2 - rr}q${rr} 0 ${rr} ${rr}V${H - B}Z"/>
            <text class="tick" x="${cx}" y="${H - 12}" text-anchor="middle">${esc(r.short || r[x])}</text>
            ${r === top || rows.length <= 5 ? `<text class="val" x="${cx}" y="${y0 - 7}" text-anchor="middle">${esc(show(r[y]))}</text>` : ''}
            <rect class="hit" x="${L + step * i}" y="0" width="${step}" height="${H - B}" data-tip="${esc(r[x])}: ${esc(show(r[y]))}" data-x="${cx / W * 100}"/>`;
        }).join('')}</svg><div class="tip" hidden></div></div>
      ${note ? `<p class="chart-note">${esc(note)}</p>` : ''}
      <details><summary>Show the numbers</summary><div class="table-wrap"><table class="data-table demo-table--fit"><tbody>${rows.map(r => `<tr><th scope="row">${esc(r[x])}</th><td>${esc(show(r[y]))}</td></tr>`).join('')}</tbody></table></div></details>`;
    const tip = box.querySelector('.tip');
    box.querySelectorAll('.hit').forEach(h => {
      const on = () => { tip.textContent = h.dataset.tip; tip.style.left = Math.min(88, Math.max(12, h.dataset.x)) + '%'; tip.hidden = false; };
      h.addEventListener('pointerenter', on); h.addEventListener('pointerdown', on); h.addEventListener('pointerleave', () => { tip.hidden = true; });
    });
    return box;
  }

  /* A document image with the areas the engine read, and what it read */
  function readView(sample, image) {
    const f = sample.fields.filter(x => x.value && x.box);
    const box = document.createElement('div');
    box.className = 'read-view';
    box.innerHTML = `<div class="doc-sheet"><img src="${esc(image)}" alt="Fictional sample document ${esc(sample.file)}" width="850" height="1100">${f.map((x, i) =>
      `<span class="doc-box" data-i="${i}" style="left:${x.box[0] * 100}%;top:${x.box[1] * 100}%;width:${(x.box[2] - x.box[0]) * 100}%;height:${(x.box[3] - x.box[1]) * 100}%"></span>`).join('')}</div>
      <div><p class="muted">Point at a value to see where it was read on the page.</p><dl class="read-list">${f.map((x, i) => `<div data-i="${i}" tabindex="0"><dt>${esc(x.label)}</dt><dd>${esc(x.value)} <small>OCR confidence ${esc(x.confidence)}</small></dd></div>`).join('')}</dl></div>`;
    const light = (i, on) => box.querySelectorAll(`[data-i="${i}"]`).forEach(e => e.classList.toggle('is-on', on));
    box.querySelectorAll('[data-i]').forEach(e => ['pointerenter', 'focus'].forEach(v => e.addEventListener(v, () => light(e.dataset.i, true))) || ['pointerleave', 'blur'].forEach(v => e.addEventListener(v, () => light(e.dataset.i, false))));
    return box;
  }

  const files = list => `<ul class="file-list">${list.map(([f, t, n]) => `<li><a href="${A}${f}" download>${esc(t)}</a><span>${esc(n)}</span></li>`).join('')}</ul>`;
  const kpis = list => `<div class="kpi-row">${list.map(([v, l]) => `<div class="kpi"><b>${esc(v)}</b><span>${esc(l)}</span></div>`).join('')}</div>`;
  const sevCell = (r, c) => c === 'severity' ? `<span class="sev sev--${/definite|rule|error/i.test(r[c]) ? 'definite' : /likely/i.test(r[c]) ? 'likely' : 'review'}">${esc(cap(r[c]))}</span>`
    : c === 'checks' ? esc([].concat(r[c]).map(x => ({ automatic: 'Automatic scan', rules: 'Business rules', calculation: 'Calculation check' })[x] || x).join(', ')) : null;

  /* Each demo: original() is shown first; the other panels unlock after "Run". */
  const DEMOS = {
    'data-quality': async () => {
      const [d, before, after] = await Promise.all([getJson('data/demos/data-quality.json'), getCsv(A + 'orders_original.csv'), getCsv(A + 'orders_corrected.csv')]);
      before.forEach((r, i) => { r._row = i + 2; });
      const flags = new Set(); const rowFlags = new Set();
      d.findings.forEach(f => { if (f.column === '(whole row)') rowFlags.add(f.row); f.column.split(', ').forEach(c => flags.add(f.row + '|' + c)); });
      const cols = Object.keys(before[0]).filter(c => c !== '_row');
      const label = c => c === '_row' ? 'Row' : cap(c);
      return {
        steps: [`Reading ${fmt(d.records)} records`, 'Automatic scan: nine check categories', 'Business rules agreed with the client', 'Calculation check: quantity × price = total', 'Writing the validation report'],
        original: () => table(before, { cols: ['_row', ...cols], label, caption: 'Harborlight Supply Co. (fictional): order file as received' }),
        panels: [
          ['Problems found', () => stack(`<p>${fmt(d.findings.length)} items to look at, in ${fmt(new Set(d.findings.map(f => f.row)).size)} of ${fmt(d.records)} records. Each one says what is wrong and which check found it.</p>`,
            filtered(d.findings, 'severity', { cols: ['row', 'order_id', 'column', 'value', 'severity', 'message', 'checks'], cell: sevCell, caption: 'Row 1 is the header, as in Excel' }))],
          ['File with problems marked', () => table(before.filter(r => rowFlags.has(r._row) || cols.some(c => flags.has(r._row + '|' + c))), { cols: ['_row', ...cols], label, mark: (r, c) => rowFlags.has(r._row) || flags.has(r._row + '|' + c), caption: 'Records with at least one finding; the cells in question are highlighted' })],
          ['Before and after', () => stack(`<p>${fmt(d.correction.cells_changed)} cells corrected and ${d.correction.removed} exact duplicates removed. ${d.correction.safe} were formatting fixes the software could make safely. The rest needed a decision, and here the reviewer took the right value from the answer key, as a client would from the source record.</p>`,
            table(d.changes, { cols: ['row', 'column', 'before', 'after', 'reason'], mark: (r, c) => c === 'before', caption: 'Every change is logged; the original file is never altered' }),
            table(after, { cols, caption: `Corrected file: ${fmt(after.length)} records`, size: 6 }))],
          ['Reports to download', () => html(files([['orders_original.csv', 'Original order file (CSV)', `${fmt(d.records)} records with planted errors`], ['validation_report.xlsx', 'Validation report (Excel)', 'Summary, findings and changes'],
            ['orders_corrected.csv', 'Corrected order file (CSV)', `${fmt(after.length)} records`], ['change_log.csv', 'Change log (CSV)', 'Before and after for every cell'], ['answer_key.csv', 'Answer key (CSV)', 'The errors we planted, to check our count']]))]
        ]
      };
    },
    'documents': async () => {
      const d = await getJson('data/demos/documents.json');
      return {
        steps: [`Reading ${d.documents} PDF documents (OCR)`, 'Extracting fields', 'Checking for missing information and arithmetic', 'Comparing with purchase orders', 'Comparing with the invoice spreadsheet'],
        original: () => stack(`<p>${d.invoices} supplier invoices in four different layouts and ${d.forms} vendor forms, some of them tilted scans or a poor fax. All fictional.</p>`,
          `<div class="doc-strip">${['invoice_01', 'invoice_02', 'invoice_03', 'invoice_20', 'vendor_form_2'].map(n => `<a href="${A}${n.startsWith('v') ? 'forms' : 'invoices'}/${n}.pdf" target="_blank" rel="noopener"><img src="${A}preview/${n}.jpg" alt="Fictional sample: ${cap(n)}" width="425" height="550" loading="lazy"><span>${cap(n)} (PDF)</span></a>`).join('')}</div>`),
        panels: [
          ['What was read', () => readView(d.sample, A + 'preview/invoice_01.jpg')],
          ['Extracted records', () => stack(table(d.rows, { cols: ['file', 'vendor', 'invoice_number', 'invoice_date', 'due_date', 'po_number', 'subtotal', 'tax', 'total'], mark: (r, c) => !r[c], caption: 'Invoices turned into a spreadsheet, after a reviewer filled in the values the software had left blank' }),
            table(d.form_rows, { mark: (r, c) => !r[c], caption: 'Vendor forms' }))],
          ['Sent to a person', () => stack('<p>The software left these values blank because it was not sure of them. A reviewer read them from the page, and the checks ran again.</p>', table(d.filled, { caption: 'Values filled in by the reviewer' }))],
          ['Problems found', () => filtered(d.flags, 'check', { cols: ['check', 'file', 'detail'], caption: 'Missing information, arithmetic, repeats, purchase orders and spreadsheet differences' })],
          ['Reports to download', () => html(files([['Document_Verification_Report.xlsx', 'Verification report (Excel)', 'Extracted invoices, forms and items to review'], ['invoice_register.xlsx', 'Invoice spreadsheet as typed (Excel)', 'With planted typing errors, plus purchase orders'],
            ['invoices/invoice_01.pdf', 'Sample invoice (PDF)', 'Clean'], ['invoices/invoice_20.pdf', 'Sample invoice (PDF)', 'Poor fax'], ['forms/vendor_form_2.pdf', 'Sample vendor form (PDF)', 'Tax ID left blank']]))]
        ]
      };
    },
    'excel-automation': async () => {
      const d = await getJson('data/demos/excel-automation.json');
      const sum = (k, name) => table(d.tables[k].map(r => ({ [name]: r[k], records: r.records, total: money(r.total) })), { caption: `Spend by ${name}`, size: 9 });
      return {
        steps: [`Opening ${d.workbooks} workbooks, ${d.sheets} sheets`, 'Finding the header row in each sheet', 'Matching different column names', 'Standardizing dates, amounts, suppliers and categories', 'Checking for gaps and repeated bills', 'Writing one report'],
        original: () => stack('<p>Four departments, four habits: different column names, date styles, currency formats and spellings. One workbook has a sheet per month; another has title rows above the table.</p>',
          ...Object.entries(d.before).map(([f, b]) => table(b.rows.slice(0, 4), { cols: b.header, label: c => c, caption: `${f} · ${b.department} · sheets: ${b.sheets.join(', ')} (first rows)` }))),
        panels: [
          ['One clean table', () => stack(`<p>${fmt(d.records)} records in one layout. ${fmt(d.standardized)} cells were standardized and each change is logged.</p>`, table(d.after, { caption: 'Consolidated table (first rows, by date)' }),
            table(d.change_sample, { cols: ['reference', 'field', 'before', 'after'], mark: (r, c) => c === 'before', caption: 'Before and after: examples from the change log' }))],
          ['Summary report', () => { const g = document.createElement('div'); g.className = 'grid-2 grid-2--fixed'; g.append(sum('department', 'department'), sum('month', 'month'), sum('category', 'category'), sum('vendor', 'supplier')); return stack(`<p>Total spend ${money(d.total)}, equal to the control total worked out separately from the source data.</p>`, g); }],
          ['Items to review', () => table(d.review, { caption: 'Blank cells and bills submitted by two departments' })],
          ['Reports to download', () => html(files([['Consolidated_Q3_Spend_Report.xlsx', 'Finished report (Excel)', 'Four summaries, full table, items to review, change log'], ...Object.keys(d.before).map(f => [f, f, `${d.before[f].department} original`])]))]
        ]
      };
    },
    'reconciliation': async () => {
      const [d, inv, pay, bank] = await Promise.all([getJson('data/demos/reconciliation.json'), getCsv(A + 'vendor_invoices.csv'), getCsv(A + 'payment_ledger.csv'), getCsv(A + 'bank_statement.csv')]);
      return {
        steps: [`Loading ${d.invoices} invoices, ${d.payments} payments, ${d.bank} bank lines`, 'Matching payments to invoices', 'Looking for repeated payments', 'Working out outstanding balances', 'Comparing the ledger with the bank statement'],
        original: () => stack(table(inv, { size: 6, caption: 'Vendor invoices' }), table(pay, { size: 6, caption: 'Payment ledger' }), table(bank, { size: 6, caption: 'Bank statement' })),
        panels: [
          ['Summary', () => stack(table(d.summary.map(r => ({ finding: r.finding, items: r.items, amount: money(r.amount) })), { caption: `As of ${d.as_of}` }), table(d.aging.map(r => ({ age: r.age, invoices: r.invoices, balance: money(r.balance) })), { caption: 'Outstanding balances by age' }))],
          ['Discrepancies', () => stack(filtered(d.findings, 'finding', { cols: ['finding', 'ref', 'amount', 'detail'], cell: (r, c) => c === 'amount' ? money(r[c]) : null, caption: 'Every finding, with the reason' }),
            d.cleared.length ? table(d.cleared, { caption: 'Checked and cleared: looked like double payments, but are installments' }) : null)],
          ['Outstanding balances', () => table(d.balances, { cell: (r, c) => ['invoice_amount', 'paid', 'balance'].includes(c) ? money(r[c]) : null, caption: 'Unpaid and partly paid invoices' })],
          ['Reports to download', () => html(files([['Reconciliation_Report.xlsx', 'Reconciliation report (Excel)', 'Summary, findings, balances, cleared items'], ['vendor_invoices.csv', 'Vendor invoices (CSV)', `${d.invoices} records`], ['payment_ledger.csv', 'Payment ledger (CSV)', `${d.payments} records`], ['bank_statement.csv', 'Bank statement (CSV)', `${d.bank} lines`], ['answer_key.csv', 'Answer key (CSV)', 'The discrepancies we planted']]))]
        ]
      };
    },
    'radiology-admin': async () => {
      const d = await getJson('data/demos/radiology-admin.json');
      return {
        steps: [`Reading ${d.documents} scanned documents (OCR)`, 'Extracting case details', 'Organizing one line per examination', 'Checking required fields and dates', 'Looking for repeated cases', 'Preparing the administrative report'],
        original: () => stack(`<p>${d.documents} invented request forms, referral letters and study sheets. No real patient, physician, law firm or facility appears in any of them.</p>`,
          `<div class="doc-strip">${['case_doc_01', 'case_doc_02', 'case_doc_03', 'case_doc_07', 'case_doc_19'].map(n => `<a href="${A}documents/${n}.pdf" target="_blank" rel="noopener"><img src="${A}preview/${n}.jpg" alt="Fictional sample: ${cap(n)}" width="425" height="550" loading="lazy"><span>${cap(n)} (PDF)</span></a>`).join('')}</div>`),
        panels: [
          ['What was read', () => readView(d.sample, A + 'preview/case_doc_01.jpg')],
          ['Case list', () => table(d.table, { mark: (r, c) => !r[c] && c !== 'referral_source' && r[c] !== 0, caption: 'One line per examination, ready for a person to approve' })],
          ['Items to review', () => filtered(d.flags, 'severity', { cols: ['case', 'file', 'field', 'severity', 'detail'], cell: sevCell, caption: 'Errors block approval; warnings need a second look' })],
          ['Reports to download', () => html(files([['Case_Administration_Report.xlsx', 'Case administration report (Excel)', 'Case list, items to review, counts by examination type'], ['documents/case_doc_01.pdf', 'Sample request form (PDF)', 'Fictional'], ['documents/case_doc_02.pdf', 'Sample referral letter (PDF)', 'Fictional'], ['documents/case_doc_19.pdf', 'Sample poor fax (PDF)', 'Fictional']]))]
        ]
      };
    },
    'reporting': async () => {
      const [d, rows] = await Promise.all([getJson('data/demos/reporting.json'), getCsv(A + 'sales_records.csv')]);
      const M = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split(' ');
      const monthly = d.monthly.map(m => ({ ...m, short: M[Number(m.month.slice(5)) - 1], label: `${M[Number(m.month.slice(5)) - 1]} ${m.month.slice(0, 4)}` }));
      return {
        steps: [`Reading ${fmt(d.records)} sales records`, 'Profiling every column', 'Grouping by month, store and category', 'Testing which differences are larger than chance', 'Writing the report'],
        original: () => table(rows, { caption: 'Pine & Paper Stationers (fictional): twelve months of sales' }),
        panels: [
          ['Trends', () => { const g = document.createElement('div'); g.className = 'grid-2 grid-2--fixed'; g.append(bars('Revenue by month', monthly, 'label', 'revenue', v => '$' + fmt(Math.round(v))), bars('Online share of revenue, by month', monthly, 'label', 'online_share', v => v + '%'), bars('Units per sale, by month', monthly, 'label', 'units_per_sale', v => String(v)), bars('Return rate by store', d.stores, 'store', 'return_rate', v => v + '%')); return g; }],
          ['What it means', () => html(document.getElementById('demo-insights').innerHTML)],
          ['Tables', () => stack(table(d.stores.map(s => ({ store: s.store, sales: s.sales, revenue: money(s.revenue), average_sale: money(s.average_sale), returns: s.returns, return_rate: s.return_rate + '%' })), { caption: 'By store' }), table(d.categories.map(s => ({ category: s.category, revenue: money(s.revenue) })), { caption: 'By category' }))],
          ['Reports to download', () => html(files([['Sales_Insights_Report.xlsx', 'Sales insights report (Excel)', 'Summary, months, stores, categories, findings'], ['sales_records.csv', 'Sales records (CSV)', `${fmt(d.records)} records`]]))]
        ]
      };
    }
  };

  function mount(demo) {
    root.innerHTML = `
      <div class="demo-head"><div class="demo-tabs" role="tablist" aria-label="Demonstration steps"></div>
        <button type="button" class="btn btn-primary" id="demo-run">Run the demonstration</button></div>
      <ol class="demo-progress" hidden></ol><p class="visually-hidden" role="status" id="demo-status"></p>
      <div class="demo-panel" role="tabpanel" id="demo-panel" tabindex="-1"></div>`;
    const tabs = root.querySelector('.demo-tabs'), panel = root.querySelector('#demo-panel'), run = root.querySelector('#demo-run'), prog = root.querySelector('.demo-progress'), status = root.querySelector('#demo-status');
    const all = [['Original data', demo.original], ...demo.panels];
    let ran = false;
    const open = i => {
      tabs.querySelectorAll('button').forEach((b, j) => { b.setAttribute('aria-selected', String(i === j)); b.tabIndex = i === j ? 0 : -1; });
      panel.setAttribute('aria-labelledby', 'demo-tab-' + i);
      panel.replaceChildren(all[i][1]());
    };
    all.forEach(([name], i) => {
      const b = document.createElement('button');
      b.type = 'button'; b.role = 'tab'; b.id = 'demo-tab-' + i; b.textContent = name; b.disabled = i > 0; b.setAttribute('aria-controls', 'demo-panel');
      b.addEventListener('click', () => open(i));
      b.addEventListener('keydown', e => {
        if (!ran || !['ArrowRight', 'ArrowLeft'].includes(e.key)) return;
        const n = (i + (e.key === 'ArrowRight' ? 1 : all.length - 1)) % all.length;
        open(n); tabs.children[n].focus();
      });
      tabs.append(b);
    });
    open(0);
    run.addEventListener('click', async () => {
      run.disabled = true; prog.hidden = false;
      prog.innerHTML = demo.steps.map(s => `<li>${esc(s)}</li>`).join('');
      const wait = matchMedia('(prefers-reduced-motion: reduce)').matches ? 0 : 420;
      for (const li of prog.children) { li.classList.add('is-active'); await new Promise(r => setTimeout(r, wait)); li.classList.replace('is-active', 'is-done'); }
      ran = true; tabs.querySelectorAll('button').forEach(b => { b.disabled = false; });
      run.textContent = 'Replay'; run.disabled = false; status.textContent = 'Results are ready.';
      open(1);
    });
  }

  /* Time estimate: plain arithmetic on the visitor's own numbers */
  function calculator() {
    const f = document.getElementById('time-calc');
    if (!f) return;
    const out = document.getElementById('time-out');
    const calc = () => {
      const v = n => Math.max(0, Number(f.elements[n].value) || 0);
      const manual = v('items') * v('manual') / 60, assisted = v('items') * Math.min(100, v('share')) / 100 * v('review') / 60 + v('setup');
      const saved = manual - assisted;
      out.innerHTML = `<div class="kpi-row"><div class="kpi"><b>${manual.toFixed(1)} h</b><span>by hand, per month</span></div><div class="kpi"><b>${assisted.toFixed(1)} h</b><span>software plus human review</span></div><div class="kpi"><b>${saved > 0 ? saved.toFixed(1) + ' h' : 'none'}</b><span>estimated saving</span></div></div>`;
    };
    f.addEventListener('input', calc); f.addEventListener('submit', e => e.preventDefault()); calc();
  }

  document.addEventListener('DOMContentLoaded', async () => {
    calculator();
    try { mount(await DEMOS[id]()); }
    catch (e) { console.error(e); root.innerHTML = '<p>The demonstration could not be loaded. The results are summarized below, and the sample files are linked there.</p>'; }
  });
})();
