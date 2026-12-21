"""Run the Data Quality Checker engines on the fictional spreadsheets and score the results against the answer keys.

CHECKER_SRC must point at an export of the engine (see README). Run: python business/run_tables.py [a c d f]
"""
import io
import re
import time
from collections import Counter, defaultdict
from decimal import Decimal as Dec

from common import *

engine('CHECKER_SRC')
from src import checker, cleaning, reconcile, remediation, scanner, tabular   # noqa: E402

clock = time.perf_counter
load = lambda p: tabular.load_table(Path(p).read_bytes(), Path(p).name)[0]
cols_of = lambda f: [c.strip() for c in str(f['column']).split(',') if c.strip()]


def style(data):
    """Readable widths, coloured headers and frozen header rows for a finished report."""
    from openpyxl import load_workbook
    from openpyxl.styles import Font, PatternFill
    wb = load_workbook(io.BytesIO(data))
    for ws in wb:
        ws.freeze_panes = 'A2'
        for c in ws[1]:
            c.font = Font(bold=True, color='FFFFFF')
            c.fill = PatternFill('solid', fgColor='1D4ED8')
        for col in ws.columns:
            ws.column_dimensions[col[0].column_letter].width = min(60, max(12, max(len(str(c.value or '')) for c in col) + 3))
            if col[0].value in ('total', 'amount', 'balance', 'paid', 'difference', 'invoice_amount', 'revenue'):
                for c in col[1:]:
                    c.number_format = '#,##0.00;(#,##0.00)'
    out = io.BytesIO()
    wb.save(out)
    return out.getvalue()


# ------------------------------------------------------------------ A: data quality
RULES = dict(required=['order_id', 'order_date', 'customer_name', 'email', 'quantity', 'unit_price', 'order_total', 'status'], unique=['order_id'],
             types=dict(email='email', quantity='integer', unit_price='number', order_total='number', order_date='date', ship_date='date'),
             allowed=dict(region=['Northeast', 'Southeast', 'Midwest', 'West'], status=['Completed', 'Shipped', 'Processing', 'Cancelled'],
                          product_category=['Shelving', 'Packaging', 'Safety Gear', 'Hand Tools', 'Lighting']),
             ranges=dict(quantity=dict(min=1, max=500), unit_price=dict(min=0.01)), duplicate_rows=True,
             comparisons=[dict(left='order_date', op='<=', right='ship_date', kind='date')])


def calc_check(rows):
    """Client-specific calculation rule, written for this file: order_total = quantity x unit_price (to the cent)."""
    out = []
    for n, r in enumerate(rows, 2):
        try:
            q, p, t = Dec(r['quantity']), Dec(r['unit_price']), Dec(r['order_total'])
        except Exception:
            continue                                   # unreadable numbers are reported by the other checks
        if q > 0 and abs(q * p - t) > Dec('0.01'):
            out.append(dict(row=n, column='order_total', rule='total_mismatch', severity='Likely error', value=r['order_total'],
                            message=f'{q} x {p} = {q * p:.2f}, but the file says {t}.'))
    return out


def demo_a():
    folder = DEMOS / 'data-quality'
    rows = load(folder / 'orders_original.csv')
    key = read_json(KEYS / 'a_orders.json')['errors']
    t = clock(); auto = scanner.scan(rows)['issues']; t_auto = clock() - t
    t = clock(); rules = checker.analyze(rows, **RULES)['issues']; t_rules = clock() - t
    t = clock(); calc = calc_check(rows); t_calc = clock() - t
    by = {k['row']: k for k in key}

    def hit(k, issues):
        return any(i['row'] == k['row'] and (k['column'] == '(whole row)' or k['column'] in cols_of(i)) for i in issues)

    layers = dict(automatic=auto, rules=rules, calculation=calc)
    found = {name: {k['row'] for k in key if hit(k, i)} for name, i in layers.items()}
    every = set().union(*found.values())
    extra = [dict(source=n, **{f: str(i.get(f, '')) for f in ('row', 'column', 'rule', 'severity', 'value', 'message')}) for n, l in layers.items() for i in l if i['row'] not in by]
    groups = []
    for label in dict.fromkeys(k['group'] for k in key):
        ks = [k for k in key if k['group'] == label]
        groups.append(dict(group=label, planted=len(ks), automatic=sum(k['row'] in found['automatic'] for k in ks), all_checks=sum(k['row'] in every for k in ks)))
    missed = [dict(row=k['row'], error=k['error'], column=k['column'], value=k['planted_value']) for k in key if k['row'] not in every]

    # Corrected copy: safe fixes are automatic; every other fix is decided by a simulated reviewer who looks the value up in the answer key.
    session = remediation.CleaningSession(rows, dict(kind='scan', preferences={}), 'Orders')
    safe = session.accept_all_safe()['accepted']
    confirmed = typed = removed = 0
    for k in key:
        if k['row'] not in every or k['correct_value'] == 'investigate':
            continue
        if k['correct_value'] == 'remove':
            session.remove_row(k['row'], 'Exact duplicate'); removed += 1
            continue
        if session._cell(k['row'], k['column']) == k['correct_value']:
            continue
        s = next((i for i in session.items if i['row'] == k['row'] and i['column'] == k['column'] and i['after'] == k['correct_value']), None)
        if s:
            session.accept([s['id']]); confirmed += 1
        else:
            session.set_value(k['row'], k['column'], k['correct_value'], 'Value supplied from the source record'); typed += 1
    clean, _ = session.cleaned()
    changes = session.changed_cells()
    recheck = len(scanner.scan(clean)['issues']) + len(checker.analyze(clean, **RULES)['issues']) + len(calc_check(clean))
    truth = [dict(r) for r in rows]
    for k in key:
        if k['column'] in truth[0] and k['correct_value'] != 'investigate':
            truth[k['row'] - 2][k['column']] = k['correct_value']
    gone = {k['row'] for k in key if k['correct_value'] == 'remove'}
    truth = [r for n, r in enumerate(truth, 2) if n not in gone]
    wrong = sum(a[c] != b[c] for a, b in zip(clean, truth) for c in a) if len(clean) == len(truth) else None
    write_csv(folder / 'orders_corrected.csv', clean)
    write_csv(folder / 'change_log.csv', changes)

    # One readable list: a problem reported by several checks appears once per cell.
    merged = {}
    for name, l in layers.items():
        for i in l:
            c = cols_of(i)
            cell = c[0] if len(c) == 1 else ('(whole row)' if len(c) > 4 or not c else ', '.join(c))
            m = merged.setdefault((i['row'], cell), dict(row=i['row'], order_id=rows[i['row'] - 2]['order_id'], column=cell, value=str(i.get('value', ''))[:80],
                                                        severity=i.get('severity') or 'Rule broken', message=i['message'], checks=[]))
            if name not in m['checks']:
                m['checks'].append(name)
    listing = [merged[k] for k in sorted(merged, key=lambda k: (k[0], k[1]))]
    write_csv(folder / 'validation_report.csv', [dict(m, checks=' + '.join(m['checks'])) for m in listing])
    (folder / 'validation_report.xlsx').write_bytes(style(tabular.to_xlsx({
        'Summary': ([{'type of error': g['group'], 'planted in the sample': g['planted'], 'found by automatic scan': g['automatic'], 'found with client rules': g['all_checks']} for g in groups], ['type of error', 'planted in the sample', 'found by automatic scan', 'found with client rules']),
        'Findings': ([dict(m, checks=' + '.join(m['checks'])) for m in listing], ['row', 'order_id', 'column', 'value', 'severity', 'message', 'checks']),
        'Changes made': (changes, ['row', 'column', 'before', 'after', 'source', 'reason'])}, {'Summary': ['planted in the sample', 'found by automatic scan', 'found with client rules'], 'Findings': ['row'], 'Changes made': ['row']})))
    write_json(RESULTS / 'data-quality.json', dict(
        records=len(rows), columns=len(rows[0]), planted=len(key), found=dict(automatic=len(found['automatic']), rules=len(found['rules']), calculation=len(found['calculation']), all=len(every)),
        raw_findings={n: len(l) for n, l in layers.items()}, findings=listing, extra=extra, groups=groups, missed=missed,
        seconds=dict(automatic=round(t_auto, 2), rules=round(t_rules, 2), calculation=round(t_calc, 3)),
        correction=dict(safe=len(safe), confirmed=confirmed, typed=typed, removed=removed, records_after=len(clean), cells_changed=len(changes), findings_after=recheck, cells_still_wrong=wrong),
        changes=changes))
    print('A planted', len(key), {n: len(s) for n, s in found.items()}, 'all', len(every), '| extra', len(extra), '| missed', [m['error'] for m in missed],
          '| after', recheck, 'wrong cells', wrong, f'| {t_auto:.2f}s {t_rules:.2f}s', '| safe/confirmed/typed/removed', len(safe), confirmed, typed, removed)
    print('  extra:', Counter((e['source'], e['rule']) for e in extra))


# ------------------------------------------------------------------ C: workbook consolidation
MAPS = {'Sales_Q3_Spend.xlsx': ('Sales', dict(reference='Ref', date='Purchase Date', vendor='Supplier', category='Type', amount='Cost', approved_by='Approved By')),
        'Operations_Q3_Expenses.xlsx': ('Operations', dict(reference='PO/Ref No', date='Date', vendor='Vendor Name', category='Expense Category', amount='Amount (USD)', approved_by='Manager')),
        'Marketing_Spend_Tracker.xlsx': ('Marketing', dict(reference='Tracking #', date='When', vendor='Vendor', category='Bucket', amount='Spend', approved_by='Sign-off')),
        'Finance_GL_Export.xlsx': ('Finance', dict(reference='Doc No', date='Posting Date', vendor='Payee', category='GL Category', amount='Net Amount', approved_by='Approver'))}
VENDORS = ['Marlow Office Supply', 'Tidewater Freight', 'Copperleaf Catering', 'Bluestem Software', 'Granite Fleet Rental', 'Fernhill Printing', 'Orchard Lane Staffing', 'Summit Ridge Utilities']
CATS = ['Office Supplies', 'Shipping', 'Events', 'Software', 'Vehicles', 'Printing', 'Contract Labor', 'Utilities']
show = lambda v: '' if v is None else (f'{v:%Y-%m-%d}' if hasattr(v, 'year') else str(v))


def read_sheets(path):
    """Every sheet; the header row is found by content, so title rows above it are skipped."""
    from openpyxl import load_workbook
    for ws in load_workbook(path, data_only=True):
        rows = list(ws.iter_rows(values_only=True))
        h = next(i for i, r in enumerate(rows) if sum(v not in (None, '') for v in r) >= 5)
        for r in rows[h + 1:]:
            if any(v not in (None, '') for v in r):
                yield ws.title, dict(zip(rows[h], r))


def demo_c():
    folder = DEMOS / 'excel-automation'
    key = read_json(KEYS / 'c_departments.json')
    t0 = clock()
    out, log, before, sheets = [], [], {}, 0
    for file, (dept, cols) in MAPS.items():
        seen, sample = {}, []
        for sheet, raw in read_sheets(folder / file):
            seen[sheet] = True
            rec = dict(department=dept, source_file=file)
            if len(sample) < 6:
                sample.append({k: show(v) for k, v in raw.items() if k})
            for f, c in cols.items():
                original = new = show(raw.get(c))
                ref = str(raw.get(cols['reference']))
                if original.strip():
                    try:
                        if f == 'date':
                            new = cleaning.standardize_date(original, day_first=False)[0]
                        elif f == 'amount':
                            new = f'{Dec(cleaning.standardize_number(original)[0]):.2f}'
                        elif f in ('vendor', 'category'):
                            new = cleaning.standardize_category(original, dict(allowed=VENDORS if f == 'vendor' else CATS))[0]
                    except cleaning.Flag as e:
                        log.append(dict(reference=ref, field=f, before=original, after='', note=f'NOT CHANGED, needs review: {e}'))
                        new = original
                rec[f] = new
                if new != original and not (f == 'amount' and re.fullmatch(r'-?[\d.]+', original)):
                    log.append(dict(reference=ref, field=f, before=original, after=new, note='standardized'))
            out.append(rec)
        sheets += len(seen)
        before[file] = dict(department=dept, sheets=list(seen), header=list(sample[0]), rows=sample)
    review = []
    for r in out:
        for f, label in (('amount', 'Amount missing'), ('category', 'Category missing'), ('approved_by', 'Approver missing')):
            if not r[f]:
                review.append(dict(issue=label, reference=r['reference'], department=r['department'], detail=f'{f} is blank in {r["source_file"]}'))
    scan = scanner.scan([{k: r[k] for k in ('reference', 'date', 'vendor', 'category', 'amount', 'approved_by')} for r in out],
                        dict(categories=['duplicates'], duplicate_combinations=[['vendor', 'date', 'amount']]))
    for i in scan['issues']:
        if i['rule'] == 'duplicate_combination':
            r, first = out[i['row'] - 2], out[int(re.search(r'record (\d+)', i['message'])[1]) - 2]
            review.append(dict(issue='Same bill in two departments', reference=r['reference'], department=r['department'],
                               detail=f"same vendor, date and amount as {first['reference']} ({first['department']})"))
    out.sort(key=lambda r: (r['date'], r['reference']))
    amt = lambda r: Dec(r['amount'] or 0)
    for r in out:
        r['month'] = r['date'][:7]

    def group(f):
        g = defaultdict(lambda: [0, Dec(0)])
        for r in out:
            g[r[f] or '(missing)'][0] += 1
            g[r[f] or '(missing)'][1] += amt(r)
        return [{f: k, 'records': n, 'total': f'{t:.2f}'} for k, (n, t) in sorted(g.items(), key=lambda x: -x[1][1])]

    tables = dict(department=group('department'), category=group('category'), vendor=group('vendor'), month=sorted(group('month'), key=lambda x: x['month']))
    fields = ['reference', 'date', 'department', 'vendor', 'category', 'amount', 'approved_by', 'source_file']
    book = {f'By {k}': (v, list(v[0])) for k, v in tables.items()}
    book.update({'Consolidated': (out, fields), 'Needs review': (review, ['issue', 'reference', 'department', 'detail']), 'Change log': (log, ['reference', 'field', 'before', 'after', 'note'])})
    numeric = {**{f'By {k}': ['records', 'total'] for k in tables}, 'Consolidated': ['amount']}
    (folder / 'Consolidated_Q3_Spend_Report.xlsx').write_bytes(style(tabular.to_xlsx(book, numeric)))
    seconds = clock() - t0

    truth = {t['reference']: t for t in key['truth']}
    blank = {(i['reference'], i['detail'].split()[0]) for i in key['issues'] if 'missing' in i['issue']}
    cells = right = 0
    for r in out:
        for f in ('date', 'vendor', 'category', 'amount', 'approved_by', 'department'):
            want = '' if (r['reference'], f) in blank else truth[r['reference']][f]
            cells += 1
            right += r[f] == want
    ids = lambda l: {(i['issue'], i['reference']) for i in l}
    want_ids, got = ids(key['issues']), ids(review)
    for i in key['issues']:                         # either copy of a cross-department duplicate counts as finding it
        if i['issue'].startswith('Same') and (i['issue'], i['reference']) not in got:
            other = (i['issue'], i['detail'].split()[-1])
            if other in got:
                got.discard(other)
                got.add((i['issue'], i['reference']))
    expected_total = sum(Dec(t['amount']) for t in key['truth']) - sum(Dec(truth[r]['amount']) for r, f in blank if f == 'amount')
    total = sum(amt(r) for r in out)
    write_json(RESULTS / 'excel-automation.json', dict(
        workbooks=4, sheets=sheets, records=len(out), expected_records=key['records'], cells_checked=cells, cells_right=right, standardized=sum(l['note'] == 'standardized' for l in log),
        not_changed=sum(l['note'] != 'standardized' for l in log), total=f'{total:.2f}', expected_total=f'{expected_total:.2f}', issues_planted=len(want_ids), issues_found=len(want_ids & got),
        issues_extra=len(got - want_ids), review=review, tables=tables, before=before, after=[{k: r[k] for k in fields} for r in out[:12]], change_sample=log[:14], seconds=round(seconds, 2)))
    print('C records', len(out), '/', key['records'], '| cells', right, '/', cells, '| total', total, expected_total, '| issues', len(want_ids & got), '/', len(want_ids), 'extra', got - want_ids,
          f'| {seconds:.2f}s | log', len(log), 'unchanged', [l for l in log if l['note'] != 'standardized'][:3])


# ------------------------------------------------------------------ D: financial reconciliation
def demo_d():
    folder = DEMOS / 'reconciliation'
    key = read_json(KEYS / 'd_reconciliation.json')
    asof = date.fromisoformat(key['as_of'])
    inv, pay, bank = (load(folder / f) for f in ('vendor_invoices.csv', 'payment_ledger.csv', 'bank_statement.csv'))
    t0 = clock()
    norm = lambda s: re.sub(r'[^A-Z0-9]', '', s.upper())
    led = [dict(p, invoice_key=norm(p['invoice_no'])) for p in pay]
    found = []

    def add(finding, ref, amount, detail):
        found.append(dict(finding=finding, ref=ref, amount=f'{Dec(amount):.2f}', detail=detail))

    # 1. Payments against invoices: the duplicate check names repeated payments, balances decide whether a repeat is really an overpayment.
    dup = {}
    for i in scanner.scan(led, dict(categories=['duplicates'], duplicate_combinations=[['invoice_key', 'amount']]))['issues']:
        if i['rule'] == 'duplicate_combination':
            dup[led[i['row'] - 2]['payment_id']] = led[int(re.search(r'record (\d+)', i['message'])[1]) - 2]['payment_id']
    paid = defaultdict(list)
    for p in led:
        paid[p['invoice_key']].append(p)
    known, balances, cleared = {norm(i['invoice_no']) for i in inv}, [], []
    for i in inv:
        amount, ps = Dec(i['amount']), paid[norm(i['invoice_no'])]
        total = sum((Dec(p['amount']) for p in ps), Dec(0))
        bal = amount - total
        repeat = [p for p in ps if p['payment_id'] in dup]
        if bal < 0 and repeat:
            for p in repeat:
                typed = f" (invoice typed as '{p['invoice_no']}')" if p['invoice_no'] != i['invoice_no'] else ''
                add('Duplicate payment', p['payment_id'], p['amount'], f"{i['invoice_no']} was already paid by {dup[p['payment_id']]}{typed}")
        elif bal < 0:
            add('Overpaid invoice', i['invoice_no'], -bal, f'invoice {amount}, paid {total}')
        elif repeat:
            cleared.append(dict(ref=repeat[0]['payment_id'], detail=f"same amount as {dup[repeat[0]['payment_id']]}, but the two are installments of {i['invoice_no']}, not a double payment"))
        if bal > 0:
            late = (asof - date.fromisoformat(i['due_date'])).days
            bucket = 'Not yet due' if late <= 0 else '1-30 days' if late <= 30 else '31-60 days' if late <= 60 else 'Over 60 days'
            balances.append(dict(invoice_no=i['invoice_no'], vendor=i['vendor'], due_date=i['due_date'], invoice_amount=i['amount'], paid=f'{total:.2f}', balance=f'{bal:.2f}', age=bucket))
            add('Partly paid invoice' if total else 'Unpaid invoice', i['invoice_no'], bal, f'due {i["due_date"]}, {bucket.lower()}')
    for p in led:
        if p['invoice_key'] not in known:
            add('Payment with no matching invoice', p['payment_id'], p['amount'], f"{p['invoice_no']} is not in the invoice list")
    # 2. Payment ledger against the bank statement.
    rec = reconcile.reconcile(pay, bank, dict(keys=[['payment_id', 'reference']], compare=[dict(left='amount', right='debit', kind='number')], tolerance=dict(absolute='0.01')))
    for d in rec['discrepancies']:
        if d['type'] == 'missing_in_right':
            add('Payment not on the bank statement', d['key'], pay[int(d['left_row']) - 2]['amount'], 'in the ledger, not in the bank file')
        elif d['type'] == 'missing_in_left':
            b = bank[int(d['right_row']) - 2]
            add('Bank item not in the payment ledger', d['key'], b['debit'].replace(',', ''), b['description'].capitalize())
        elif d['type'] == 'value_mismatch':
            add('Bank amount differs', d['key'], d['difference'], f"ledger {d['left_value']}, bank {d['right_value']}")
    seconds = clock() - t0

    a = Counter((f['finding'], f['ref'], f['amount']) for f in found)
    b = Counter((f['finding'], f['ref'], f"{Dec(f['amount']):.2f}") for f in key['findings'])
    aging = defaultdict(lambda: [0, Dec(0)])
    for x in balances:
        aging[x['age']][0] += 1
        aging[x['age']][1] += Dec(x['balance'])
    names = list(dict.fromkeys(f['finding'] for f in key['findings']))
    kinds = [dict(finding=k, planted=sum(f['finding'] == k for f in key['findings']), found=sum(n for (f, _, _), n in (a & b).items() if f == k)) for k in names]
    summary = [dict(finding=k, items=sum(f['finding'] == k for f in found), amount=f"{sum(abs(Dec(f['amount'])) for f in found if f['finding'] == k):.2f}") for k in names]      # differences in both directions are added, not cancelled
    book = {'Summary': (summary, ['finding', 'items', 'amount']), 'All findings': (found, ['finding', 'ref', 'amount', 'detail']),
            'Outstanding balances': (balances, list(balances[0])), 'Checked and cleared': (cleared, ['ref', 'detail'])}
    (folder / 'Reconciliation_Report.xlsx').write_bytes(style(tabular.to_xlsx(book, {'Summary': ['items', 'amount'], 'All findings': ['amount'], 'Outstanding balances': ['invoice_amount', 'paid', 'balance']})))
    write_json(RESULTS / 'reconciliation.json', dict(
        as_of=key['as_of'], invoices=len(inv), payments=len(pay), bank=len(bank), planted=sum(b.values()), found=sum((a & b).values()), extra=[list(x) for x in (a - b)], missed=[list(x) for x in (b - a)],
        kinds=kinds, summary=summary, findings=found, cleared=cleared, balances=balances,
        aging=[dict(age=k, invoices=aging[k][0], balance=f'{aging[k][1]:.2f}') for k in ('Not yet due', '1-30 days', '31-60 days', 'Over 60 days') if k in aging],
        bank_summary=rec['summary'], seconds=round(seconds, 2)))
    print('D planted', sum(b.values()), 'found', sum((a & b).values()), '| extra', list(a - b), '| missed', list(b - a), '| cleared', len(cleared), '| tolerance', rec['summary']['within_tolerance'], f'| {seconds:.2f}s')


# ------------------------------------------------------------------ F: analysis and reporting
def demo_f():
    from src import analysis, inference          # pandas: loaded only here, to keep the other runs small
    folder = DEMOS / 'reporting'
    rows = load(folder / 'sales_records.csv')
    t0 = clock()
    res = analysis.analyze(rows, dict(group_by='store', measures=['revenue', 'units']))
    ret = {s: [sum(r['returned'] == 'Yes' for r in rows if r['store'] == s), sum(r['store'] == s for r in rows)] for s in ('Lakeview', 'Riverside', 'Old Town', 'Online')}
    others = [sum(ret[s][j] for s in ret if s != 'Lakeview') for j in (0, 1)]
    test = inference.two_proportions(*ret['Lakeview'], *others)
    corr = next(p for p in res['correlation_pairs'] if {p['a'], p['b']} == {'units', 'discount_pct'})
    months, n, units, cats = defaultdict(lambda: defaultdict(float)), Counter(), Counter(), defaultdict(float)
    for r in rows:
        k = r['sale_date'][:7]
        months[k][r['store']] += float(r['revenue'])
        n[k] += 1
        units[k] += int(r['units'])
        cats[r['category']] += float(r['revenue'])
    monthly = [dict(month=k, revenue=round(sum(v.values()), 2), online=round(v['Online'], 2), online_share=round(100 * v['Online'] / sum(v.values()), 1), sales=n[k], units_per_sale=round(units[k] / n[k], 1))
               for k, v in sorted(months.items())]
    trend = inference.correlation(list(range(len(monthly))), [x['online_share'] for x in monthly], 'spearman')
    seconds = clock() - t0
    stores = [dict(store=g['group'], sales=g['records'], revenue=g['revenue sum'], average_sale=round(g['revenue mean'], 2), returns=ret[g['group']][0],
                   return_rate=round(100 * ret[g['group']][0] / g['records'], 1)) for g in res['grouped']]
    categories = [dict(category=k, revenue=round(v, 2)) for k, v in sorted(cats.items(), key=lambda x: -x[1])]
    revenue = round(sum(float(r['revenue']) for r in rows), 2)
    book = {'Summary': ([dict(metric='Sales records', value=len(rows)), dict(metric='Total revenue', value=revenue)], ['metric', 'value']), 'By month': (monthly, list(monthly[0])),
            'By store': (stores, list(stores[0])), 'By category': (categories, ['category', 'revenue']), 'Automatic findings': ([dict(finding=f) for f in res['findings']], ['finding'])}
    (folder / 'Sales_Insights_Report.xlsx').write_bytes(style(tabular.to_xlsx(book)))
    write_json(RESULTS / 'reporting.json', dict(records=len(rows), revenue=revenue, monthly=monthly, stores=stores, categories=categories, returns=dict(lakeview=ret['Lakeview'], others=others, test=test),
                                               discount=corr, online_trend=trend, findings=res['findings'], seconds=round(seconds, 2)))
    print('F', stores, '\n  test', test, '\n  corr', corr['r'], corr['p_value'], '\n  trend', trend, '\n ', [(m['month'], m['units_per_sale'], m['online_share']) for m in monthly], '\n ', res['findings'], f'| {seconds:.2f}s')


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    for name in sys.argv[1:] or 'acdf':
        dict(a=demo_a, c=demo_c, d=demo_d, f=demo_f)[name]()
