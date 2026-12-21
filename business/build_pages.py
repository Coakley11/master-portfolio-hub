"""Write the Business Services, demonstration and industry pages. Figures come from data/demos/*.json, never typed by hand.

Run after run_tables.py and run_documents.py: python business/build_pages.py
"""
import html
from urllib.parse import quote

from common import *

R = {p.stem: read_json(p) for p in RESULTS.glob('*.json')}
EMAIL = read_json(SITE / 'data/projects.json')['site']['email']
BASE = 'https://coakley11.github.io/master-portfolio-hub/'
RUN_DATE = 'December 20, 2026'
e = html.escape
secs = lambda v: 'under 1 s' if v < 1 else f'{v:.1f} s'
n = lambda v: f'{v:,}'
pct = lambda a, b: f'{100 * a / b:.0f}%'


def mail(subject, body):
    return f'mailto:{EMAIL}?subject={quote(subject)}&body={quote(body)}'


CTAS = [('Request a Demonstration', 'demo', 'I would like to see a demonstration.\n\nCompany:\nWhat we process (files, documents, volumes):\nGood times to talk:\n'),
        ('Request a Quote', 'quote', 'I would like a quote.\n\nCompany:\nWork to be done:\nApproximate volume and how often:\nCurrent format (Excel, CSV, PDF, paper scans):\nDeadline:\n'),
        ('Outsource a Project', 'project', 'We have a one-time project to outsource.\n\nCompany:\nProject:\nVolume and format:\nDeadline:\n'),
        ('Discuss a Recurring Service Arrangement', 'recurring', 'We would like to discuss recurring work.\n\nCompany:\nWork that repeats (daily, weekly, monthly):\nVolume per period:\n'),
        ('Request a Paid Pilot', 'pilot', 'We would like to start with a small paid pilot.\n\nCompany:\nTask to test:\nSample we could share (de-identified or fictional):\nWhat a good result looks like:\n')]
NOTE = 'Please do not email patient, client or other confidential records. Describe the work first; a safe way to share a sample is agreed before anything is sent.'


def cta(name, about='', cls='btn-primary', text=None):
    label, _, body = next(c for c in CTAS if c[1] == name)
    return f'<a class="btn {cls}" href="{e(mail(label + (": " + about if about else ""), body))}">{e(text or label)}</a>'


def cta_band(about='', title='Start with one task'):
    links = ''.join(cta(c[1], about, 'btn-primary' if c[1] == 'pilot' else 'btn-secondary') for c in (CTAS[4], CTAS[1], CTAS[0], CTAS[2], CTAS[3]))
    return f'''<section class="section section--cta" id="start"><div class="container cta-panel"><div class="cta-content">
      <h2>{e(title)}</h2>
      <p>A paid pilot is a small, fixed-fee piece of your real work: one file, one batch or one month. We do the work with our own software and return the result, the error report and the time it took. You have nothing to buy or install.</p>
      <div class="cta-buttons cta-buttons--wrap">{links}</div>
      <p class="contact-line">Or write to <a href="mailto:{EMAIL}">{EMAIL}</a>. {e(NOTE)}</p>
    </div></div></section>'''


def page(file, title, desc, main, scripts='', nav='services'):
    (SITE / file).write_text(f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{e(title)} | Daniel AI Suite</title>
  <meta name="description" content="{e(desc)}">
  <link rel="canonical" href="{BASE}{file}">
  <meta property="og:type" content="website">
  <meta property="og:title" content="{e(title)} | Daniel AI Suite">
  <meta property="og:description" content="{e(desc)}">
  <meta property="og:url" content="{BASE}{file}">
  <meta property="og:image" content="{BASE}assets/social-card-services.png">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="theme-color" content="#0f1419">
  <link rel="icon" href="assets/brand/suite-mark.png">
  <link rel="stylesheet" href="css/style.css">
  <link rel="stylesheet" href="css/professional.css">
  <link rel="stylesheet" href="css/refresh.css">
  <link rel="stylesheet" href="css/business.css">
</head>
<body data-page="{nav}">
  <header class="site-header"><div class="header-inner">
    <a href="index.html" class="logo logo-mark"><span>Daniel AI Suite<small>Business data services</small></span></a>
    <nav><ul class="nav-links"></ul></nav>
  </div></header>
  <main id="main">
{main}
  </main>
  <footer class="site-footer"><div class="container"><p>Daniel AI Suite · Business data services and software · Founded by Daniel Cohen</p></div></footer>
  <script src="js/site-nav.js"></script>
{scripts}</body>
</html>
''', encoding='utf-8', newline='\n')


# ------------------------------------------------------------------ demonstrations
A, B, C, D, E, F = (R[k] for k in ('data-quality', 'documents', 'excel-automation', 'reconciliation', 'radiology-admin', 'reporting'))
ext = lambda x: x['extraction']
rowset = lambda head, rows: f'<div class="table-wrap"><table class="data-table demo-table--fit"><thead><tr>{"".join(f"<th scope=col>{e(h)}</th>" for h in head)}</tr></thead><tbody>' + ''.join('<tr>' + ''.join(f'<td>{e(str(c))}</td>' for c in r) + '</tr>' for r in rows) + '</tbody></table></div>'
flagged = len({f['row'] for f in A['findings']})


def extraction_text(x):
    t = ext(x)
    if not t['blank'] + t['wrong'] + t['invented']:
        return f"All {n(t['values'])} printed values were read correctly."
    left = f"{t['blank']} {'was' if t['blank'] == 1 else 'were'} left blank for a person to fill in"
    wrong = 'none were read wrongly' if not t['wrong'] + t['invented'] else f"{t['wrong'] + t['invented']} {'was' if t['wrong'] + t['invented'] == 1 else 'were'} read wrongly"
    return f"{n(t['right'])} of {n(t['values'])} printed values were read correctly ({pct(t['right'], t['values'])}); {left} and {wrong}."


def error_list(x, limit=8):
    rows = [(i['file'], i['quality'], i['field'].replace('_', ' '), i['expected'], i['got']) for i in x['extraction_errors'][:limit]]
    return ('<h3>Every value that was not read correctly</h3>' if len(x['extraction_errors']) <= limit else f'<h3>Values not read correctly (first {limit} of {len(x["extraction_errors"])})</h3>') + rowset(('Document', 'Quality', 'Field', 'Printed', 'Read as'), rows) if rows else ''


a_miss = f"The {len(A['missed'])} not found: " + '; '.join(f"{m['error'].lower()} (row {m['row']})" for m in A['missed']) + '.' if A['missed'] else 'No planted error was missed on this file.'
assert not A['missed'] and len(A['extra']) == 1 and A['correction']['findings_after'] == 7       # the wording below describes this run
a_extra = 'There was one false alarm: a correct but unusually small amount was flagged for a second look.'
e_routine = sum('letterhead' in f['detail'] or f['field'].startswith('Law firm') for f in E['flags'])
rt = F['returns']
season = {m['month']: m['units_per_sale'] for m in F['monthly']}
normal = [v for k, v in season.items() if k[5:] not in ('08', '09', '12')]
insights = [
    ('Lakeview has a returns problem.', f"{rt['lakeview'][0]} of {rt['lakeview'][1]} Lakeview sales were returned ({pct(*rt['lakeview'])}), against {rt['others'][0]} of {rt['others'][1]} elsewhere ({pct(*rt['others'])}). The gap is {'larger than chance would explain' if rt['test']['p_value'] < .05 else 'not large enough to rule out chance'} (95% interval {100 * rt['test']['difference_ci'][0]:.0f} to {100 * rt['test']['difference_ci'][1]:.0f} percentage points). Worth checking: packing, product condition, staff advice."),
    ('Discounts go with bigger baskets.', f"Units per sale and discount move together (r = {F['discount']['r']:.2f}, {n(F['discount']['n'])} sales). This is an association, so a trial on one store would be the next step before changing prices."),
    ('August is the month to stock for.', f"Customers bought {season['2026-08']} units per sale in August, against {sum(normal) / len(normal):.1f} in an ordinary month."),
    ('Online is growing.' if F['online_trend']['r'] > 0 else 'Online share is flat.', f"Online averaged {sum(m['online_share'] for m in F['monthly'][:6]) / 6:.0f}% of revenue in the first six months and {sum(m['online_share'] for m in F['monthly'][6:]) / 6:.0f}% in the last six. The direction over twelve months is {'consistent' if F['online_trend']['p_value'] < .05 else 'uneven, so treat it as a lead rather than a conclusion'} (rank correlation {F['online_trend']['r']:.2f}).")]

DEMOS = {
    'data-quality': dict(
        letter='A', name='Data quality checking', file='demo-data-quality.html', company='Harborlight Supply Co.',
        line=f"An order file with {A['records']} records and {A['planted']} errors we planted on purpose. See which ones the Checker finds and what a corrected file looks like.",
        kpis=[(n(A['records']), 'records checked'), (f"{A['found']['all']} of {A['planted']}", 'planted errors found'), (secs(sum(A['seconds'].values())), 'checking time'), (n(A['correction']['cells_changed'] + A['correction']['removed']), 'corrections logged')],
        results=lambda: f'''<p>We planted {A['planted']} errors of known type, then counted how many were found. The standard automatic scan found <strong>{A['found']['automatic']}</strong> with no setup. Adding this client's business rules and one calculation check brought the total to <strong>{A['found']['all']} of {A['planted']}</strong>. {e(a_miss)} {e(a_extra)}</p>
          {rowset(('Type of error', 'Planted', 'Found by the automatic scan', 'Found with client rules added'), [(g['group'], g['planted'], g['automatic'], g['all_checks']) for g in A['groups']])}
          <p>In the corrected file, {A['correction']['cells_still_wrong']} cells still differ from the true values, and re-running every check leaves {A['correction']['findings_after']} items: the order numbers used twice, which only the client can resolve, and the one unusual but correct amount.</p>''',
        how=['The automatic scan and the business-rule engine are the Daniel AI Data Quality Checker, unchanged.', 'The calculation check (quantity × price = total) is a small rule written for this file, the kind of customization a client project includes.',
             f"Of {A['correction']['cells_changed'] + A['correction']['removed']} corrections, {A['correction']['safe']} were made by the software and the rest by a reviewer. In this demonstration the reviewer’s answers come from the answer key."],
        value='A weekly order or customer export can be checked in seconds, so people spend their time on the records that need a decision instead of reading every row.',
        calc=dict(items=A['records'], manual=1, share=round(100 * flagged / A['records']), review=2, setup=1, unit='records per month')),
    'documents': dict(
        letter='B', name='Document processing and verification', file='demo-documents.html', company='Juniper & Vale Interiors',
        line=f"{B['documents']} supplier invoices and vendor forms, including tilted scans and a poor fax, turned into a spreadsheet and checked against purchase orders and a typed register.",
        kpis=[(n(B['documents']), 'documents processed'), (f"{ext(B)['right']} of {ext(B)['values']}", 'printed values read correctly'), (f"{B['first_pass']['found']} of {B['checks_planted']}", 'planted problems found before review'), (f"{B['seconds_per_document']} s", 'per document')],
        results=lambda: f'''<p>{e(extraction_text(B))} Six of the blanks are the invoice numbers from one supplier, whose “Invoice # 4114” style the software had not been set up for.</p>
          <p>Because of those blanks, the first pass found <strong>{B['first_pass']['found']} of {B['checks_planted']}</strong> planted problems and raised {B['first_pass']['false_alarms']} false alarms. A reviewer then filled in the {len(B['filled'])} blank values and the same checks ran again: <strong>{B['after_review']['found']} of {B['checks_planted']}</strong> found, {B['after_review']['false_alarms'] or 'no'} false alarms. Two further findings were genuine: the invoices with a wrong total also exceed their purchase orders. This is how a real job runs: the software asks for help instead of guessing. In this demonstration the reviewer’s values come from the answer key.</p>
          {rowset(('Document quality', 'Documents', 'Printed values', 'Read correctly'), [(q['quality'].capitalize(), q['documents'], q['values'], f"{q['right']} ({pct(q['right'], q['values'])})") for q in B['by_quality']])}
          {rowset(('Check', 'Planted', 'Found by software alone', 'Found after review'), [(k['check'], k['planted'], k['first'], k['final']) for k in B['kinds']])}{error_list(B)}''',
        how=['Text recognition and field extraction use the document engine we built for scanned office paperwork, set up here with invoice and form labels. It runs on our own computer, not in an online service.', 'Invoices are compared with the spreadsheet by the Checker’s reconciliation engine.',
             'Unclear values are left blank and sent to a person. Typed and printed documents only: handwriting needs human entry.'],
        value='Accounts payable gets a checked spreadsheet, a list of invoices that do not match their purchase order, and no re-typing of clean documents.',
        calc=dict(items=300, manual=4, share=25, review=2, setup=1, unit='documents per month')),
    'excel-automation': dict(
        letter='C', name='Excel automation', file='demo-excel-automation.html', company='Cedarline Services Group',
        line=f"Four department workbooks with different columns, date styles and spellings, combined into one checked quarterly report.",
        kpis=[(f"{C['workbooks']} / {C['sheets']}", 'workbooks / sheets'), (n(C['records']), 'records combined'), (f"{n(C['cells_right'])} of {n(C['cells_checked'])}", 'cells match the source'), (secs(C['seconds']), 'processing time')],
        results=lambda: f'''<p>All <strong>{C['records']} of {C['expected_records']}</strong> records arrived in the report. {n(C['cells_right'])} of {n(C['cells_checked'])} cells match the known correct values, and the report total of ${float(C['total']):,.2f} equals the control total. {C['issues_found']} of {C['issues_planted']} planted problems were found (blank cells and bills submitted by two departments){f"; {C['issues_extra']} other pairs were flagged too" if C['issues_extra'] else ', with no false alarms'}.</p>
          {rowset(('Issue', 'Reference', 'Department', 'Detail'), [(r['issue'], r['reference'], r['department'], r['detail']) for r in C['review']])}''',
        how=['A short script written for these four workbooks maps each department’s columns to one layout. Every client gets a mapping like this once, and it is reused each month.', 'Dates, amounts, suppliers and categories are standardized by the Checker’s cleaning engine; repeated bills are found by its duplicate check.', 'Blank cells are reported, never filled in.'],
        value='A month-end consolidation that someone builds by copy and paste becomes a repeatable job with a control total and a change log.',
        calc=dict(items=C['records'], manual=2, share=5, review=3, setup=1, unit='rows per month')),
    'reconciliation': dict(
        letter='D', name='Financial data reconciliation', file='demo-reconciliation.html', company='Oakmere Property Services',
        line=f"{D['invoices']} vendor invoices, {D['payments']} payments and a bank statement, checked for double payments, open balances and differences.",
        kpis=[(n(D['invoices'] + D['payments'] + D['bank']), 'records compared'), (f"{D['found']} of {D['planted']}", 'planted discrepancies found'), (n(len(D['extra'])), 'false alarms'), (secs(D['seconds']), 'processing time')],
        results=lambda: f'''<p><strong>{D['found']} of {D['planted']}</strong> planted discrepancies were found, each with the correct reference and amount, and {len(D['extra']) or 'no'} false alarms were raised. One payment pair with identical amounts was correctly recognized as installments, and {D['bank_summary']['within_tolerance']} one-cent rounding differences were accepted by the agreed tolerance.</p>
          {rowset(('Discrepancy', 'Planted', 'Found', 'Amount'), [(k['finding'], k['planted'], k['found'], f"${float(s['amount']):,.2f}") for k, s in zip(D['kinds'], D['summary'])])}''',
        how=['Bank matching and duplicate detection are the Checker’s engines. A project script adds the balances, the aging and the test that separates a double payment from an installment.', 'Nothing is posted to an accounting system. The client receives a report and decides.', 'Two of the double payments had the invoice number typed differently (“INV 5014” for “INV-5014”), which a simple spreadsheet lookup would miss.'],
        value='Double payments and missing bank items surface every month, with the reference and the reason, before the books close.',
        calc=dict(items=D['payments'], manual=3, share=round(100 * len(D['findings']) / D['payments']), review=4, setup=1, unit='payments per month')),
    'radiology-admin': dict(
        letter='E', name='Radiology administrative processing', file='demo-radiology.html', company='three invented imaging centers',
        line=f"{E['documents']} invented request forms, referral letters and study sheets, turned into an organized, checked case list.",
        kpis=[(n(E['documents']), 'documents processed'), (f"{ext(E)['right']} of {ext(E)['values']}", 'printed values read correctly'), (f"{E['checks_found']} of {E['checks_planted']}", 'planted problems found'), (f"{E['seconds_per_document']} s", 'per document')],
        results=lambda: f'''<p>{e(extraction_text(E))} The documents became {E['cases']} case lines, because one form requests two examinations. <strong>{E['checks_found']} of {E['checks_planted']}</strong> planted situations were handled correctly. The software listed {len(E['flags'])} items for a person: {len(E['flags']) - e_routine} came from the planted situations, and {e_routine} were routine confirmations that needed no correction (a facility name taken from the letterhead, or a document that names no law firm).</p>
          {rowset(('Situation planted', 'Document', 'Handled'), [(p['issue'], p['file'], 'Yes' if p['found'] else 'No') for p in E['planted']])}
          {rowset(('Document quality', 'Documents', 'Printed values', 'Read correctly'), [(q['quality'].capitalize(), q['documents'], q['values'], f"{q['right']} ({pct(q['right'], q['values'])})") for q in E['by_quality']])}{error_list(E)}''',
        how=['Extraction, validation and duplicate checks are our radiology document engine with its general settings.', 'The work is administrative: names, dates, examinations, facilities and referrals. It does not read images or give medical opinions.', 'A person approves every case. These are typed, tidy samples; unfamiliar layouts read less well until they are set up, and handwriting needs human entry.',
             'Work with real patient information starts only under a written agreement, with the safeguards that agreement requires in place.'],
        value='Intake staff check a prepared case list instead of typing each form, and missing dates, sides and duplicates are caught before the case moves on.',
        calc=dict(items=200, manual=5, share=30, review=2, setup=1, unit='documents per month')),
    'reporting': dict(
        letter='F', name='Data analysis and reporting', file='demo-reporting.html', company='Pine & Paper Stationers',
        line=f"Twelve months of sales from four stores, summarized into trends, comparisons and next steps a manager can act on.",
        kpis=[(n(F['records']), 'sales records'), (f"${F['revenue']:,.0f}", 'revenue analyzed'), ('4', 'findings reported'), (secs(F['seconds']), 'processing time')],
        results=lambda: '<div id="demo-insights"><ol class="insights">' + ''.join(f'<li><strong>{e(t)}</strong> {e(x)}</li>' for t, x in insights) + '</ol></div><p>These patterns were built into the fictional data beforehand (<a href="https://github.com/Coakley11/master-portfolio-hub/blob/master/business/answer_keys/f_sales.json">recorded here</a>), so the analysis could be checked against a known answer.</p>',
        how=['Profiling, correlations and tests come from the Checker’s analysis and statistics engines.', 'A person writes the interpretation. Each statement gives the sample size or range behind it.', 'The founder holds an M.A. in Statistics and an MBA in Finance, and reviews every report.'],
        value='Owners get a short monthly report that says what changed, how sure we are and what to check next, instead of another export.',
        calc=dict(items=12, manual=120, share=100, review=25, setup=1, unit='reports per month')),
}


EXCHANGE = {
    'data-quality': ('Your order, customer or product file (Excel or CSV) and the rules it should follow.', 'Test every record, correct formatting, and look up or query anything that needs a decision.', 'A corrected file, a report of every problem, and a log of every change.'),
    'documents': ('Invoices, forms or other printed documents as PDFs or scans, and any list they should agree with.', 'Read the documents, organize the details, and check them against your records.', 'A spreadsheet of the details, and a list of missing items and mismatches.'),
    'excel-automation': ('The workbooks each person or department already keeps, in whatever layout they use.', 'Bring them into one layout, tidy the entries, and look for gaps and repeats.', 'One finished report with totals you can check, and a log of what was changed.'),
    'reconciliation': ('Invoice list, payment list and bank statement exports.', 'Match them line by line and investigate what does not agree.', 'A list of double payments, open balances and differences, each with the reason.'),
    'radiology-admin': ('De-identified or sample request forms, referrals and study sheets to begin with.', 'Read them, build the case list, and check required details and repeats.', 'An organized case list and a list of what is missing, ready for your approval.'),
    'reporting': ('A sales, activity or operations export.', 'Summarize it, compare periods and groups, and test which differences are real.', 'A short report: what changed, how sure we are, and what to check next.')}


def build_demo(k, d):
    send, do, get = EXCHANGE[k]
    c = d['calc']
    others = ''.join(f'<li><a href="{x["file"]}">{e(x["name"])}</a></li>' for j, x in DEMOS.items() if j != k)
    main = f'''  <section class="hero hero--compact hero-biz"><div class="container">
      <p class="hero-eyebrow">Demonstration {d['letter']}</p><h1>{e(d['name'])}</h1>
      <p class="hero-lead">{e(d['line'])}</p>
      <div class="badges"><span class="status-badge status--live">Real engine output</span><span class="tech-tag">Recorded {RUN_DATE}</span><span class="tech-tag">Fictional data: {e(d['company'])}</span></div>
      <div class="kpi-row">{''.join(f'<div class="kpi"><b>{e(str(v))}</b><span>{e(l)}</span></div>' for v, l in d['kpis'])}</div>
    </div></section>
  <section class="section section--alt" id="exchange"><div class="container"><div class="grid-3">
      <article class="card"><h2 class="card-title">You send</h2><p>{e(send)}</p></article><article class="card"><h2 class="card-title">We do</h2><p>{e(do)}</p></article><article class="card"><h2 class="card-title">You receive</h2><p>{e(get)}</p></article>
    </div></div></section>
  <section class="section" id="try"><div class="container">
      <h2 class="section-title">Walk through it</h2>
      <p class="section-desc">Look at the original data, then run it. This page replays a recorded run of our software, so you see its actual output without uploading anything.</p>
      <div id="demo-app" data-demo="{k}"><noscript><p>The walkthrough needs JavaScript. The measured results are below.</p></noscript></div>
    </div></section>
  <section class="section section--alt" id="results"><div class="container prose">
      <h2 class="section-title">{'What the analysis found' if k == 'reporting' else 'Measured results'}</h2>
      {d['results']()}
      <p class="engine-note">{'Figures describe this fictional sample.' if k == 'reporting' else 'Figures describe this fictional sample, which we wrote ourselves with its answer key fixed before the software was run. Your files will differ, which is what a pilot measures.'} Processing time was measured on an ordinary laptop.</p>
    </div></section>
  <section class="section" id="value"><div class="container"><div class="grid-2">
      <div class="prose"><h2 class="section-title">What it means for your business</h2><p>{e(d['value'])}</p><p>You would not need this software yourself. You send the files, we run the process, and finished work comes back for a fixed price or a monthly fee.</p>
        <h3>How the run was done</h3><ul>{''.join(f'<li>{e(x)}</li>' for x in d['how'])}</ul></div>
      <form class="card calc" id="time-calc"><h3>Estimate your time saving</h3><p>These starting values are assumptions, not measurements. Replace them with your own.</p>
        <label>{e(c['unit'].capitalize())}<input type="number" name="items" min="0" value="{c['items']}"></label>
        <label>Minutes each, done by hand<input type="number" name="manual" min="0" step="0.5" value="{c['manual']}"></label>
        <label>Share that needs a person to look (%)<input type="number" name="share" min="0" max="100" value="{c['share']}"></label>
        <label>Minutes for each of those<input type="number" name="review" min="0" step="0.5" value="{c['review']}"></label>
        <label>Hours to run and deliver, per month<input type="number" name="setup" min="0" step="0.5" value="{c['setup']}"></label>
        <div id="time-out" aria-live="polite"></div></form>
    </div></div></section>
  <section class="section section--alt"><div class="container"><h2 class="section-title">Other demonstrations</h2><ul class="link-list">{others}<li><a href="services.html">All services</a></li></ul></div></section>
{cta_band(d['name'], 'Try it on your own work')}'''
    page(d['file'], f"{d['name']} demonstration", d['line'], main, '  <script src="js/common.js"></script>\n  <script src="js/demo.js"></script>\n', 'demos')


def demo_card(k, note=''):
    d, stat = DEMOS[k], 0 if k == 'reporting' else 1
    return f'''<article class="card demo-card"><span class="eyebrow">Demonstration {d['letter']}</span><h3><a href="{d['file']}">{e(d['name'])}</a></h3><p>{e(note or d['line'])}</p>
      <p class="demo-stat"><b>{e(str(d['kpis'][stat][0]))}</b> {e(d['kpis'][stat][1])}</p><a class="card-link" href="{d['file']}">Open the demonstration →</a></article>'''


# ------------------------------------------------------------------ services
NOW, SETUP, DEV = ('Available now', 'status--live'), ('Set up per client', 'status--dev'), ('In development', 'status--await')
SERVICES = [
    ('Check and clean data', [
        ('Data quality checking and verification', NOW, 'Every record tested against nine kinds of check plus your own rules, with a plain-English reason for each problem.', 'data-quality'),
        ('Data cleaning and standardization', NOW, 'Dates, amounts, phone numbers, names and categories brought to one format. Every change is logged.', 'data-quality'),
        ('Duplicate record detection', NOW, 'Exact copies, repeated IDs and repeated combinations such as supplier + date + amount.', 'data-quality'),
        ('Missing information detection', NOW, 'Blank required fields and placeholders such as “N/A”, listed by record so they can be chased.', 'data-quality')]),
    ('Process documents and data entry', [
        ('PDF and document information extraction', SETUP, 'Typed and printed PDFs and scans read into a spreadsheet. We set up the fields for your documents first.', 'documents'),
        ('Document verification and validation', SETUP, 'Required fields, arithmetic, dates, and agreement with your purchase orders or records.', 'documents'),
        ('Data entry and automated data processing', SETUP, 'Records keyed or extracted into your spreadsheet layout, with a person checking what the software is unsure of.', 'documents'),
        ('Radiology administrative documents', SETUP, 'Request forms, referrals and study sheets organized into a checked case list. Administrative work only.', 'radiology-admin')]),
    ('Work with spreadsheets and finance records', [
        ('Excel and CSV processing', NOW, 'Large or messy files split, merged, reshaped and validated.', 'excel-automation'),
        ('Spreadsheet automation and integration', SETUP, 'Workbooks from several people or systems combined into one repeatable report with a control total.', 'excel-automation'),
        ('Financial data reconciliation', NOW, 'Invoices, payments and bank lines matched, with double payments, open balances and differences listed.', 'reconciliation'),
        ('Data analysis and reporting', NOW, 'Trends, comparisons and next steps, with the statistics behind them.', 'reporting')]),
    ('Take over a process', [
        ('Customized business processing', SETUP, 'You describe the routine and the rules. We build the steps, run them and hand back finished work.', ''),
        ('Administrative workflow automation', DEV, 'Unattended, scheduled runs and typing approved records into your own software. Being built; today a person starts and checks each run.', '')])]
HIRE = [('Paid pilot', 'One small batch of your real work at a fixed fee, so you can judge the result before committing to more.', 'the finished batch, a list of every problem found, and the time it took.', 'pilot'),
        ('Fixed-price project', 'A defined job with a price agreed before it starts: a clean-up, a consolidation, a reconciliation, a stack of documents.', 'the completed files, a change log, and a short summary of anything that needs your decision.', 'project'),
        ('Recurring service', 'The same task every week or month for a set fee, using the rules agreed in the pilot.', 'the same report on the same schedule, with exceptions explained.', 'recurring')]
STEPS = [('Describe the task', 'Send a short description: what comes in, what should come out, how much and how often.'), ('Agree a sample', 'We work on a de-identified or fictional sample and agree the rules and what counts as correct.'),
         ('Paid pilot', 'A fixed fee for one small, real batch. You get the output, an error report and the time it took.'), ('Regular service', 'A project fee or a monthly fee. Same rules, same report format, every time.')]
INDUSTRIES = {
    'radiology': ('Radiology practices', 'Referral forms, requisitions and study sheets arrive in every format. We turn them into a checked case list and flag what is missing before it delays anyone.', ['radiology-admin', 'documents', 'data-quality'],
                  ['Request forms and referrals entered into a case list', 'Missing dates of birth, examination dates and left/right sides flagged', 'Repeated cases found', 'Counts and turnaround lists by facility or examination type'], 'one week of de-identified or sample request forms', True),
    'medical-billing': ('Medical billing companies', 'Payments, statements and client lists rarely agree the first time. We compare them and hand back the differences with reasons.', ['reconciliation', 'data-quality', 'documents'],
                        ['Payment files compared with your ledger', 'Duplicate and unmatched payments listed', 'Demographic files checked for missing or invalid fields', 'Open balances by age'], 'one month of de-identified payment and ledger exports', True),
    'medical-examinations': ('Independent medical examination companies', 'Each file mixes letters, forms and studies from several parties. We organize the paperwork so reviewers start from a complete index.', ['radiology-admin', 'documents', 'excel-automation'],
                             ['Referral letters and forms read into a case index', 'Missing documents and details listed per case', 'Appointment and report trackers kept consistent', 'Billing lists checked against completed work'], 'ten sample case files with invented or removed identities', True),
    'insurance': ('Insurance companies', 'Claims support files need consistent data and documents that agree with each other. We check both and show the exceptions.', ['documents', 'data-quality', 'reconciliation'],
                  ['Invoices and forms extracted and checked for arithmetic', 'Policy and claim lists tested for duplicates and gaps', 'Vendor payments compared with approvals', 'Exception reports for adjusters to act on'], 'a de-identified batch of vendor invoices or a claim list export', True),
    'accounting': ('Accounting firms', 'Client records arrive late and untidy. Send us the clean-up and the matching, and keep your staff on the work clients pay you for.', ['reconciliation', 'excel-automation', 'documents'],
                   ['Bank, ledger and invoice matching', 'Client workbooks brought to your chart of accounts', 'Invoices and receipts extracted to a spreadsheet', 'Month-end exception lists'], 'one client’s month of bank and ledger exports', False),
    'law-firms': ('Law firms', 'Document lists, vendor invoices and case spreadsheets take hours that are hard to bill. We index, check and organize them.', ['documents', 'excel-automation', 'data-quality'],
                  ['Document details extracted to an index', 'Expert and vendor invoices checked', 'Case and contact lists cleaned and de-duplicated', 'Settlement or expense schedules consolidated'], 'one matter’s invoices or a contact list, non-privileged', True),
    'data-processing': ('Data processing companies', 'Use us as an extra pair of hands for overflow work, or as an independent quality check before you deliver.', ['data-quality', 'documents', 'excel-automation'],
                        ['Second-pass quality checks on finished batches', 'Overflow data entry and extraction', 'Error counts by type for your own reporting', 'Client-specific validation rules'], 'one finished batch for an independent check', False),
    'ecommerce': ('E-commerce businesses', 'Orders, stock and payouts live in different systems. We check the exports and find what does not add up.', ['data-quality', 'reconciliation', 'reporting'],
                  ['Order files checked for duplicates and bad totals', 'Marketplace payouts compared with orders', 'Product and customer lists standardized', 'Monthly sales and returns report'], 'one month of order and payout exports', False),
    'retail': ('Retail businesses', 'Each store keeps its numbers a little differently. We combine them and report what changed and why it matters.', ['reporting', 'excel-automation', 'data-quality'],
               ['Store workbooks combined into one report', 'Sales, returns and discount trends', 'Supplier and stock lists cleaned', 'Supplier invoices matched to purchase orders'], 'last quarter’s sales from each store', False),
    'small-business': ('Small and medium-sized businesses', 'You may not need another system or another hire. You may need someone to take one recurring data task off your desk.', ['excel-automation', 'reconciliation', 'data-quality'],
                       ['Customer and supplier lists cleaned', 'Monthly spreadsheets built and checked', 'Bank and invoice matching', 'Typing from PDFs into Excel'], 'the one spreadsheet task you like least', False)}


def service_cards():
    out = ''
    for group, items in SERVICES:
        cards = ''.join(f'''<article class="card service"><span class="status-badge {s[1]}">{s[0]}</span><h3>{e(t)}</h3><p>{e(x)}</p>{f'<a class="card-link" href="{DEMOS[k]["file"]}">See it in a demonstration →</a>' if k else ''}</article>''' for t, s, x, k in items)
        out += f'<h3 class="service-group">{e(group)}</h3><div class="grid-2 grid-2--fixed">{cards}</div>'
    return out


def build_services():
    main = f'''  <section class="hero hero-v2 hero-biz"><div class="container">
      <p class="hero-eyebrow">Daniel AI Suite · Business services</p>
      <h1>Outsource your data and document work</h1>
      <p class="hero-lead">Send us the task and get finished work back. There is no software to buy, install or learn: we run our own tools, a person reviews the result, and you pay a fixed price or a monthly fee.</p>
      <div class="hero-cta hero-cta--wrap">{cta('pilot')}{cta('quote', cls='btn-secondary')}<a class="btn btn-ghost" href="demos.html">See the demonstrations</a></div>
    </div></section>
  <section class="section" id="services"><div class="container">
      <h2 class="section-title">What we can take off your desk</h2>
      <p class="section-desc"><strong>Available now</strong> means the tools are working and shown in a demonstration. <strong>Set up per client</strong> means we configure them for your files during a pilot. <strong>In development</strong> is not offered yet.</p>
      {service_cards()}
    </div></section>
  <section class="section section--alt" id="arrangements"><div class="container">
      <h2 class="section-title">Three ways to hire us</h2>
      <p class="section-desc">You are buying the finished work. We operate the software, so your team keeps using the files it already has.</p>
      <div class="grid-3">{''.join(f'<article class="card hire"><h3>{e(t)}</h3><p>{e(x)}</p><p><strong>You receive:</strong> {e(r)}</p>{cta(k, cls="btn-primary btn-sm")}</article>' for t, x, r, k in HIRE)}</div>
    </div></section>
  <section class="section" id="how"><div class="container">
      <h2 class="section-title">How working together goes</h2>
      <ol class="process process--4">{''.join(f'<li><b>{e(t)}</b>{e(x)}</li>' for t, x in STEPS)}</ol>
      <div class="grid-2 grid-2--fixed">
        <article class="card"><h3>Software and people, each where they are better</h3><p>Software reads every row the same way and never gets tired. People decide unclear cases, talk to you about exceptions and sign off the result. Uncertain values are flagged, never guessed.</p></article>
        <article class="card"><h3>You work directly with the founder</h3><p>Daniel Cohen designs the tools and reviews the work: M.A. in Statistics, MBA in Finance, passed SOA Exams P, FM and MFE, with earlier bookkeeping and bank-reconciliation experience. <a href="career-profile.html">Background</a></p></article>
        <article class="card"><h3>Custom to your rules</h3><p>Your column names, your allowed values, your tolerance, your report layout. Because we write the software, a new rule is part of the job.</p></article>
        <article class="card" id="data-handling"><h3>How your data is handled</h3><p>Everything on this site is fictional, and there is no upload on this site. Pilots begin with de-identified or sample files. Patient or other regulated information is accepted only under a written agreement, once the safeguards it calls for are in place.</p></article>
      </div></div></section>
  <section class="section section--alt" id="industries"><div class="container">
      <h2 class="section-title">By industry</h2><p class="section-desc">Typical tasks, relevant demonstrations and a suggested pilot for each.</p>
      <ul class="industry-list">{''.join(f'<li><a href="industry-{k}.html">{e(v[0])}</a></li>' for k, v in INDUSTRIES.items())}</ul>
    </div></section>
  <section class="section" id="demos"><div class="container"><h2 class="section-title">See the work first</h2><p class="section-desc">Six walkthroughs with fictional companies, real output and measured results.</p>
      <div class="grid-3">{''.join(demo_card(k) for k in DEMOS)}</div></div></section>
{cta_band()}'''
    page('services.html', 'Outsourced data processing, quality checks and document work', 'Data quality checks, document extraction, Excel automation, reconciliation and reporting, done for your business for a project or monthly fee. Paid pilots available.', main)


def build_demos():
    total = A['records'] + C['records'] + D['invoices'] + D['payments'] + D['bank'] + F['records']
    main = f'''  <section class="hero hero--compact hero-biz"><div class="container"><p class="hero-eyebrow">Demonstrations</p><h1>See finished work before you send any</h1>
      <p class="hero-lead">Six fictional companies, {n(total)} spreadsheet records and {B['documents'] + E['documents']} documents. Each demonstration shows the original files, what our software found, what was corrected and what it missed.</p></div></section>
  <section class="section"><div class="container"><div class="grid-2 grid-2--fixed">{''.join(demo_card(k) for k in DEMOS)}</div></div></section>
  <section class="section section--alt" id="method"><div class="container prose"><h2 class="section-title">How the results were measured</h2>
      <ul><li>We wrote the sample files and recorded every planted error in an answer key before running any software. The keys are in the public repository.</li><li>The software then ran unchanged, and its findings were compared with the key.</li><li>The walkthroughs replay those recorded runs. The time estimates are the only live calculation, using numbers you type in.</li><li>Results describe these samples. A pilot measures results on your files.</li></ul>
      {rowset(('Demonstration', 'Processed', 'Result against the answer key', 'Processing time'), [
        ('Data quality', f"{A['records']} records", f"{A['found']['all']} of {A['planted']} planted errors found", secs(sum(A['seconds'].values()))),
        ('Documents', f"{B['documents']} documents", f"{ext(B)['right']} of {ext(B)['values']} values read; {B['first_pass']['found']} of {B['checks_planted']} problems found before review, {B['after_review']['found']} after", f"{B['wall_seconds']:.0f} s"),
        ('Excel automation', f"{C['workbooks']} workbooks, {C['records']} records", f"{n(C['cells_right'])} of {n(C['cells_checked'])} cells correct; {C['issues_found']} of {C['issues_planted']} problems found", secs(C['seconds'])),
        ('Reconciliation', f"{D['invoices'] + D['payments'] + D['bank']} records", f"{D['found']} of {D['planted']} discrepancies found, {len(D['extra'])} false alarms", secs(D['seconds'])),
        ('Radiology administration', f"{E['documents']} documents", f"{ext(E)['right']} of {ext(E)['values']} values read; {E['checks_found']} of {E['checks_planted']} situations handled", f"{E['wall_seconds']:.0f} s"),
        ('Reporting', f"{F['records']} records", 'Four built-in patterns analyzed', secs(F['seconds']))])}</div></section>
{cta_band()}'''
    page('demos.html', 'Business demonstrations', 'Six walkthroughs with fictional data: data quality, documents, Excel automation, reconciliation, radiology administration and reporting.', main, nav='demos')


def build_industry(k, v):
    name, intro, demos, tasks, pilot, sensitive = v
    first = DEMOS[demos[0]]
    care = '<p class="engine-note">Privacy: the pilot uses de-identified or invented records. Files with patient, client or claimant information are accepted only under a written agreement, once the safeguards it calls for are in place.</p>' if sensitive else ''
    main = f'''  <section class="hero hero--compact hero-biz"><div class="container"><p class="hero-eyebrow">Services for</p><h1>{e(name)}</h1><p class="hero-lead">{e(intro)}</p>
      <div class="hero-cta hero-cta--wrap">{cta('pilot', name)}<a class="btn btn-secondary" href="{first['file']}">See a relevant demonstration</a></div></div></section>
  <section class="section"><div class="container"><div class="grid-2 grid-2--fixed">
      <article class="card"><h2 class="card-title">Work you can hand over</h2><ul>{''.join(f'<li>{e(t)}</li>' for t in tasks)}</ul><a class="card-link" href="services.html#services">All services and their status →</a></article>
      <article class="card"><h2 class="card-title">A sensible first pilot</h2><p>Send {e(pilot)}. For a fixed fee you get the finished output, a list of every problem found, and the time it took, so you can judge the value on your own work.</p>{cta('quote', name, 'btn-secondary btn-sm')}</article>
    </div>{care}</div></section>
  <section class="section section--alt"><div class="container"><h2 class="section-title">Demonstrations to look at</h2><p class="section-desc">Fictional companies, real output from our software.</p><div class="grid-3">{''.join(demo_card(d) for d in demos)}</div></div></section>
{cta_band(name)}'''
    page(f'industry-{k}.html', f'Data and document services for {name.lower() if name != "Independent medical examination companies" else "independent medical examination companies"}', intro, main)


def build_home():
    import re
    p = SITE / 'index.html'
    s = p.read_text(encoding='utf-8')
    for tag, body in (('DEMO-CARDS', '<div class="grid-3">' + ''.join(demo_card(k) for k in DEMOS) + '</div>'),
                      ('INDUSTRIES', '<ul class="industry-list">' + ''.join(f'<li><a href="industry-{k}.html">{e(v[0])}</a></li>' for k, v in INDUSTRIES.items()) + '</ul>')):
        s, count = re.subn(f'<!--{tag}-->.*?<!--/{tag}-->', lambda _: f'<!--{tag}-->{body}<!--/{tag}-->', s, flags=re.S)
        assert count == 1, tag
    p.write_text(s, encoding='utf-8', newline='\n')


def outreach():
    rows = '\n'.join(f"| {v[0]} | {BASE}industry-{k}.html | {' '.join(BASE + DEMOS[d]['file'] for d in v[2][:1])} |" for k, v in INDUSTRIES.items())
    demos = '\n'.join(f"| {d['letter']}. {d['name']} | {BASE}{d['file']} |" for d in DEMOS.values())
    (ROOT / 'business' / 'OUTREACH_LINKS.md').write_text(f'''# Links for company outreach

These links work once the release is published.

| Industry | Page to send | Strongest demonstration |
|---|---|---|
{rows}

| Demonstration | Link |
|---|---|
{demos}

General: {BASE}services.html and {BASE}demos.html

Useful anchors: `#results` (measured results) and `#try` (walkthrough) on any demonstration; `services.html#data-handling`.

## Short email to adapt

> Subject: [Their task, for example "Invoice matching"] for [Company]
>
> Hello [Name],
>
> I run Daniel AI Suite. We take over data and document work for businesses: [one task from their industry page]. We use our own software for the repetitive part and check the results by hand.
>
> This page shows a finished example with fictional data: [demonstration link]
>
> If it looks useful, I would suggest a small fixed-fee pilot on one batch, so you can judge it on your own work. Would a short call next week suit you?
>
> Daniel Cohen
> {BASE}services.html
''', encoding='utf-8', newline='\n')


if __name__ == '__main__':
    for k, d in DEMOS.items():
        build_demo(k, d)
    build_services(); build_demos(); build_home()
    for k, v in INDUSTRIES.items():
        build_industry(k, v)
    outreach()
    print(len(DEMOS) + len(INDUSTRIES) + 2, 'pages')
