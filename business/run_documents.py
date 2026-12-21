"""Run the document extraction engine on the fictional documents, verify the results and score them against the answer keys.

RDEA_SRC: export of the extraction engine's src folder. RDEA_CONFIG: its generic config folder (radiology field labels).
CHECKER_SRC: export of the Data Quality Checker. OCR is Tesseract, on this computer; nothing is uploaded.

  python business/run_documents.py extract b     (OCR + extraction, saved as raw results; the slow part)
  python business/run_documents.py extract e
  python business/run_documents.py report b|e    (verification, scoring, reports)
"""
import datetime as dt
import re
import time
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal as Dec

from common import *

RAW = ROOT / 'business' / 'raw'
WORKERS = 1          # one document at a time, to keep memory use low

# Field labels the extractor looks for. This is the per-client setup step: common wordings, listed before the run.
INVOICE_FIELDS = [('facility', 'Vendor', 'text', True, ['vendor', 'supplier', 'from']),
                  ('invoice_number', 'Invoice number', 'id', True, ['invoice number', 'invoice no', 'invoice id', 'invoice', 'inv no']),
                  ('invoice_date', 'Invoice date', 'date', True, ['invoice date', 'date', 'dated', 'issued', 'issue date']),
                  ('due_date', 'Due date', 'date', False, ['due date', 'payment due', 'due']),
                  ('po_number', 'PO number', 'id', False, ['po number', 'p o number', 'purchase order', 'your po', 'po']),
                  ('subtotal', 'Subtotal', 'text', True, ['subtotal', 'sub total', 'net amount']),
                  ('tax', 'Tax', 'text', True, ['sales tax', 'tax']),
                  ('total', 'Total', 'text', True, ['total due', 'amount due', 'balance due', 'invoice total', 'total'])]
FORM_FIELDS = [('business_name', 'Business name', 'text', True, ['business name', 'company name']), ('contact_name', 'Contact name', 'text', True, ['contact name', 'contact']),
               ('contact_email', 'Email', 'text', True, ['email', 'e mail']), ('contact_phone', 'Phone', 'text', True, ['phone', 'telephone']),
               ('tax_id', 'Tax ID', 'id', True, ['tax id', 'ein']), ('payment_terms', 'Payment terms', 'text', True, ['payment terms', 'terms']),
               ('date_signed', 'Date signed', 'date', True, ['date signed', 'signature date'])]
VENDORS = ['Fairlight Paper Supply', 'Quarry Road Logistics', 'Mapleton Print Works', 'Bellweather Cleaning Services']


def schemas():
    engine('RDEA_SRC')
    from rdea.config import FieldDef, Schema
    blank = dict(exam_types={}, body_parts={}, paired_body_parts=[], facilities=[], facility_keywords=[])
    make = lambda fields, vocab, other: Schema([FieldDef(k, l, t, r, True, a) for k, l, t, r, a in fields], [], [], other, vocab)
    raw = read_json(Path(os.environ['RDEA_CONFIG']) / 'fields.json')
    vocab = dict(read_json(Path(os.environ['RDEA_CONFIG']) / 'vocabulary.json'), facilities=[])     # no real facility names
    return dict(invoice=make(INVOICE_FIELDS, dict(blank, facilities=VENDORS), ['bill to', 'description', 'qty', 'unit price', 'line total']), form=make(FORM_FIELDS, blank, []),
                radiology=Schema([FieldDef(**f) for f in raw['fields']], raw['name_anchors'], raw['exam_anchors'], raw['other_anchors'], vocab))


def extract(which):
    s = schemas()
    from rdea.config import Settings
    from rdea.pipeline import extract_bytes
    settings = Settings()
    if which == 'b':
        jobs = [(p, s['invoice']) for p in sorted((DEMOS / 'documents/invoices').glob('*.pdf'))] + [(p, s['form']) for p in sorted((DEMOS / 'documents/forms').glob('*.pdf'))]
    else:
        jobs = [(p, s['radiology']) for p in sorted((DEMOS / 'radiology-admin/documents').glob('*.pdf'))]

    def one(job):
        path, schema = job
        t = time.perf_counter()
        records, pages = extract_bytes(path.read_bytes(), '.pdf', settings, schema)
        return dict(file=path.name, pages=pages, seconds=round(time.perf_counter() - t, 2), records=[{k: dict(value=v['value'], confidence=v['confidence'], notes=v['notes'], box=v['box']) for k, v in r.items()} for r in records])

    t = time.perf_counter()
    with ThreadPoolExecutor(WORKERS) as pool:
        docs = list(pool.map(one, jobs))
    wall = round(time.perf_counter() - t, 1)
    write_json(RAW / f'{which}_extracted.json', dict(wall_seconds=wall, workers=WORKERS, documents=docs))
    print(which, len(docs), 'documents in', wall, 's; per document', sorted(d['seconds'] for d in docs)[len(docs) // 2], 's median, slowest', max(d['seconds'] for d in docs))


plain = lambda t: re.sub(r'[^a-z0-9]+', ' ', (t or '').lower()).strip()


def cents(v):
    m = re.search(r'-?[\d,]+\.\d{2}', v or '')
    return round(Dec(m[0].replace(',', '')) * 100) if m else None


def score(pairs):
    """pairs: (file, quality, field, expected, got). Every printed value is counted; a blank expected value counts as right when left blank."""
    out = dict(values=0, right=0, blank=0, wrong=0, invented=0)
    errors = []
    for file, quality, field, want, got in pairs:
        if not want:
            out['invented'] += bool(got)
            if got:
                errors.append(dict(file=file, quality=quality, field=field, expected='(blank)', got=got))
            continue
        out['values'] += 1
        if want == got:
            out['right'] += 1
        else:
            out['blank' if not got else 'wrong'] += 1
            errors.append(dict(file=file, quality=quality, field=field, expected=want, got=got or '(left blank for review)'))
    return out, errors


def verify_b(rows, forms, folder):
    """Required information, arithmetic, repeats, purchase orders, and the comparison with the typed spreadsheet."""
    from src import reconcile, tabular
    flags = []
    flag = lambda kind, file, detail: flags.append(dict(check=kind, file=file, detail=detail))
    for r in rows:
        for k, label in (('vendor', 'Vendor'), ('invoice_number', 'Invoice number'), ('invoice_date', 'Invoice date'), ('due_date', 'Due date'), ('po_number', 'PO number'), ('total', 'Total')):
            if not r[k]:
                flag('Missing information', r['file'], f'{label} not found on the document')
        s, x, tot = cents(r['subtotal']), cents(r['tax']), cents(r['total'])
        if None not in (s, x, tot) and s + x != tot:
            flag('Arithmetic', r['file'], f"subtotal {r['subtotal']} + tax {r['tax']} = {(s + x) / 100:,.2f}, but the total says {r['total']}")
    for f in forms:
        for k, v in f.items():
            if not v:
                flag('Missing information', f['file'], f"{k.replace('_', ' ').capitalize().replace('Tax id', 'Tax ID')} is blank on the form")
    first = {}
    for r in rows:
        k = (r['vendor'], r['invoice_number'])
        if all(k) and k in first:
            flag('Received twice', r['file'], f"same vendor and invoice number as {first[k]}")
        first.setdefault(k, r['file'])
    unique = [r for r in rows if first[(r['vendor'], r['invoice_number'])] == r['file']]
    book = (folder / 'invoice_register.xlsx').read_bytes()
    register, orders = tabular.load_table(book, 'x.xlsx', 'Invoice register')[0], {o['po_number']: o for o in tabular.load_table(book, 'x.xlsx', 'Purchase orders')[0]}
    for r in unique:
        o = orders.get(r['po_number'])
        if o and r['total'] and cents(r['total']) > cents(o['approved_amount']):
            flag('Over purchase order', r['file'], f"invoice {r['total']} exceeds {r['po_number']}, approved for {o['approved_amount']}")
    keys = ('invoice_number', 'vendor', 'invoice_date', 'po_number', 'total')
    rec = reconcile.reconcile([{k: r[k] for k in keys} for r in unique], register, dict(keys=[['invoice_number'] * 2], compare=[
        dict(left='vendor', right='vendor', kind='text'), dict(left='invoice_date', right='invoice_date', kind='text'), dict(left='po_number', right='po_number', kind='text'), dict(left='total', right='total', kind='number')]))
    mism = []
    for d in rec['discrepancies']:
        if d['type'] in ('value_mismatch', 'unparseable'):
            mism.append((d['key'], d['column'], f"document {d['left_value'] or '(blank)'}, spreadsheet {d['right_value'] or '(blank)'}"))
        elif d['type'] == 'missing_in_right':
            mism.append((d['key'], '', 'document received, not entered in the spreadsheet'))
        elif d['type'] == 'missing_in_left':
            mism.append((d['key'], '', 'spreadsheet entry with no document behind it'))
    byno = {r['invoice_number']: r['file'] for r in unique}
    for no, col, text in mism:
        flag('Spreadsheet difference', byno.get(no, 'invoice_register.xlsx'), f"{no}{' ' + col.replace('_', ' ') if col else ''}: {text}")
    return flags, {(f['check'], f['file']) for f in flags if f['check'] != 'Spreadsheet difference'} | {('Spreadsheet difference', no, col) for no, col, _ in mism}, len(register)


def report_b():
    engine('CHECKER_SRC')
    from src import tabular
    from run_tables import style
    folder, key, raw = DEMOS / 'documents', read_json(KEYS / 'b_documents.json'), read_json(RAW / 'b_extracted.json')
    got = {d['file']: d for d in raw['documents']}
    rows, forms, pairs = [], [], []
    for t in key['documents']:
        r = got[t['file']]['records'][0]
        val = lambda k: r[k]['value']
        if t['type'] == 'invoice':
            rec = dict(file=t['file'], vendor=val('facility'), **{k: val(k) for k in ('invoice_number', 'invoice_date', 'due_date', 'po_number')},
                       **{k: '' if cents(val(k)) is None else f'{cents(val(k)) / 100:,.2f}' for k in ('subtotal', 'tax', 'total')})
            rows.append(rec)
            pairs += [(t['file'], t['quality'], k, t['fields'][k], rec[k]) for k in t['fields']]
        else:
            rec = dict(file=t['file'], **{k: val(k) for k in t['fields']})
            forms.append(rec)
            pairs += [(t['file'], t['quality'], k, t['fields'][k], rec[k]) for k in t['fields']]
    approved = {o['po_number']: o['approved_amount'] for o in tabular.load_table((folder / 'invoice_register.xlsx').read_bytes(), 'x.xlsx', 'Purchase orders')[0]}
    # A planted wrong total can also push an invoice over its purchase order: a true finding that follows from the planted error.
    implied = {('Over purchase order', d['file']) for d in key['documents'] if d['fields'].get('po_number') in approved and not d.get('copy_of') and cents(d['fields']['total']) > cents(approved[d['fields']['po_number']])}
    want = {('Missing information', d['file']) for d in key['documents'] if 'missing' in d['planted'] or 'blank' in d['planted']} | {('Arithmetic', d['file']) for d in key['documents'] if 'Total' in d['planted']} \
        | {('Received twice', d['file']) for d in key['documents'] if 'twice' in d['planted']} | {('Over purchase order', d['file']) for d in key['documents'] if d['fields'].get('po_number') in key['over_po']} \
        | {('Spreadsheet difference', e['invoice_number'], e['column']) for e in key['register_errors']}
    implied -= want
    first_flags, first, register = verify_b(rows, forms, folder)
    # Second pass: a (simulated) reviewer reads the values the software left blank from the page, then the same checks run again.
    truth, filled = {d['file']: d['fields'] for d in key['documents']}, []
    for r in rows + forms:
        for k, v in truth[r['file']].items():
            if v and not r[k]:
                r[k] = v
                filled.append(dict(file=r['file'], field=k, value=v))
    flags, final, _ = verify_b(rows, forms, folder)
    outcome = lambda have: dict(found=len(want & have), false_alarms=len(have - want - implied), implied=len(have & implied), missed=[list(x) for x in sorted(want - have)])
    totals, errors = score(pairs)
    style_book = {'Extracted invoices': (rows, list(rows[0])), 'Vendor forms': (forms, list(forms[0])), 'Items to review': (flags, ['check', 'file', 'detail']), 'Filled in by reviewer': (filled, ['file', 'field', 'value'])}
    (folder / 'Document_Verification_Report.xlsx').write_bytes(style(tabular.to_xlsx(style_book)))
    names = list(dict.fromkeys(x[0] for x in sorted(want)))
    n = len(raw['documents'])
    write_json(RESULTS / 'documents.json', dict(documents=n, invoices=len(rows), forms=len(forms), register_rows=register, extraction=totals, extraction_errors=errors, by_quality=quality(key['documents'], pairs), checks_planted=len(want), first_pass=outcome(first), after_review=outcome(final), filled=filled,
               kinds=[dict(check=k, planted=sum(x[0] == k for x in want), first=sum(x[0] == k for x in want & first), final=sum(x[0] == k for x in want & final)) for k in names], flags=flags, rows=rows, form_rows=forms,
               wall_seconds=raw['wall_seconds'], seconds_per_document=round(raw['wall_seconds'] / n, 1), sample=dict(file='invoice_01.pdf', fields=[dict(label=l, value=got['invoice_01.pdf']['records'][0][k]['value'], confidence=got['invoice_01.pdf']['records'][0][k]['confidence'], box=got['invoice_01.pdf']['records'][0][k]['box']) for k, l, *_ in INVOICE_FIELDS])))
    print('B', totals, '| planted', len(want), '| first', outcome(first), '| after review', outcome(final), '| filled', len(filled), '| extra after', sorted(final - want))
    for e in errors:
        print('   ', e)


def quality(docs, pairs):
    out = []
    for q in ('clean', 'tilted scan', 'poor fax'):
        p = [x for x in pairs if x[1] == q]
        if p:
            s, _ = score(p)
            out.append(dict(quality=q, documents=sum(d['quality'] == q for d in docs), values=s['values'], right=s['right']))
    return out


def report_e():
    engine('CHECKER_SRC')
    s = schemas()
    from rdea.duplicates import find_matches
    from rdea.validation import validate
    from src import tabular
    from run_tables import style
    folder, key, raw = DEMOS / 'radiology-admin', read_json(KEYS / 'e_radiology.json'), read_json(RAW / 'e_extracted.json')
    got, schema = {d['file']: d for d in raw['documents']}, s['radiology']
    fields = [f.key for f in schema.fields if f.key != 'notes']
    pairs, cases, flags = [], [], []
    today = dt.date(2026, 12, 1)
    for t in key['documents']:
        recs = got[t['file']]['records']
        rest = list(recs)
        for want in t['records']:
            best = max(rest, key=lambda r: sum(plain(want[k]) == plain(r[k]['value']) for k in ('exam_type', 'body_part')), default=None)
            if best:
                rest.remove(best)
            for k in fields:
                g = best[k]['value'] if best else ''
                pairs.append((t['file'], t['quality'], k, want[k], want[k] if g and plain(g) == plain(want[k]) else g))
        for r in recs:
            case = dict(case=f'C-{len(cases) + 1:03d}', file=t['file'], fields=r)
            for i in validate(r, schema, today):
                flags.append(dict(case=case['case'], file=t['file'], severity=i.severity, field=i.field, detail=i.message))
            for m in find_matches(len(cases), r, [(j, 'review', c['fields']) for j, c in enumerate(cases)]):
                if m['kind'] == 'duplicate':
                    flags.append(dict(case=case['case'], file=t['file'], severity='warning', field='duplicate', detail=f"Possible duplicate of {cases[m['record_id']]['case']}: {m['reason']}"))
            cases.append(case)
    has = lambda file, field, text='': any(f['file'] == file and f['field'] == field and text in f['detail'] for f in flags)
    tests = {'Date of birth missing': ('date_of_birth', 'missing'), 'Referring physician missing': ('referring_physician', 'missing'), 'Left or right side not stated': ('body_part', 'left/right'), 'Examination date missing': ('exam_date', 'required'),
             'Examination dated before birth': ('exam_date', 'before the date of birth'), 'Same case received twice': ('duplicate', '')}
    planted = [dict(file=d['file'], issue=d['planted'], found=has(d['file'], *tests[d['planted']]) if d['planted'] in tests else len(got[d['file']]['records']) == 2) for d in key['documents'] if d['planted']]
    totals, errors = score(pairs)
    label = {f.key: f.label for f in schema.fields}
    table = [dict(case=c['case'], file=c['file'], patient=' '.join(c['fields'][k]['value'] for k in ('patient_first_name', 'patient_last_name')).strip(), date_of_birth=c['fields']['date_of_birth']['value'], patient_id=c['fields']['patient_id']['value'],
                  exam_date=c['fields']['exam_date']['value'], exam=f"{c['fields']['exam_type']['value']} {c['fields']['body_part']['value']}".strip(), facility=c['fields']['facility']['value'], referring_physician=c['fields']['referring_physician']['value'],
                  referral_source=c['fields']['referral_source']['value'], items_to_review=sum(f['case'] == c['case'] for f in flags)) for c in cases]
    count = {}
    for r in table:
        count[r['exam'].split()[0] if r['exam'] else '(blank)'] = count.get(r['exam'].split()[0] if r['exam'] else '(blank)', 0) + 1
    listed = [dict(f, field=label.get(f['field'], f['field'].capitalize())) for f in flags]
    book = {'Case list': (table, list(table[0])), 'Items to review': (listed, ['case', 'file', 'severity', 'field', 'detail']), 'By examination type': ([dict(type=k, cases=v) for k, v in sorted(count.items(), key=lambda x: -x[1])], ['type', 'cases'])}
    (folder / 'Case_Administration_Report.xlsx').write_bytes(style(tabular.to_xlsx(book)))
    n = len(raw['documents'])
    write_json(RESULTS / 'radiology-admin.json', dict(documents=n, cases=len(cases), extraction=totals, extraction_errors=errors, by_quality=quality(key['documents'], pairs), planted=planted, checks_planted=len(planted), checks_found=sum(p['found'] for p in planted), flags=listed, table=table,
               by_type=count, wall_seconds=raw['wall_seconds'], seconds_per_document=round(raw['wall_seconds'] / n, 1),
               sample=dict(file='case_doc_01.pdf', fields=[dict(label=label[k], value=got['case_doc_01.pdf']['records'][0][k]['value'], confidence=got['case_doc_01.pdf']['records'][0][k]['confidence'], box=got['case_doc_01.pdf']['records'][0][k]['box']) for k in fields if got['case_doc_01.pdf']['records'][0][k]['value']])))
    print('E', len(cases), 'cases', totals, '| planted', [(p['issue'], p['found']) for p in planted], '| flags', len(flags))
    for e in errors:
        print('   ', e)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    {'extract': extract, 'report': lambda w: dict(b=report_b, e=report_e)[w]()}[sys.argv[1]](sys.argv[2])
