"""Fictional spreadsheets for demonstrations A, C, D and F, with answer keys recorded as each error is planted.

Written and committed BEFORE any engine was run on them (see git history). Run: python business/make_tables.py
"""
from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import Font
from common import *


# ------------------------------------------------------------------ A: order file with planted errors
def demo_a():
    rng = random.Random(20261220)
    cats = {'Shelving': (38, 190), 'Packaging': (6, 45), 'Safety Gear': (12, 88), 'Hand Tools': (9, 120), 'Lighting': (18, 140)}
    regions, statuses = ['Northeast', 'Southeast', 'Midwest', 'West'], ['Completed', 'Shipped', 'Processing', 'Cancelled']
    people, used = [], set()
    while len(people) < 260:
        f, l = rng.choice(FIRST), rng.choice(LAST); n = rng.randint(10, 99)
        if (f, l, n) in used: continue
        used.add((f, l, n))
        people.append((f'{f} {l}', f'{f}.{l}{n}@example.com'.lower(), f'({rng.choice([212, 312, 404, 503, 617])}) 555-01{n}', rng.choice(regions)))
    rows = []
    for i in range(420):
        name, email, phone, region = rng.choice(people)
        cat = rng.choice(list(cats)); lo, hi = cats[cat]
        qty, price = rng.randint(1, 40), round(rng.uniform(lo, hi), 2)
        d = date(2026, 7, 1) + timedelta(days=rng.randint(0, 145)); st = rng.choices(statuses, [6, 3, 2, 1])[0]
        rows.append(dict(order_id=f'HL-{10001 + i}', order_date=d.isoformat(), customer_name=name, email=email, phone=phone, region=region,
                         product_category=cat, quantity=str(qty), unit_price=f'{price:.2f}', order_total=f'{qty * price:.2f}', status=st,
                         ship_date=(d + timedelta(days=rng.randint(1, 7))).isoformat() if st in ('Completed', 'Shipped') else ''))
    truth = [dict(r) for r in rows]
    key, free = [], [j for j in range(20, 420) if j not in (31, 118, 240, 305, 77, 163, 290, 117, 203, 330)]; rng.shuffle(free)

    def plant(n, kind, label, col, change, ok=lambda r: True):
        done = 0
        while done < n:
            i = next(j for j in free if ok(rows[j])); free.remove(i)
            before = rows[i][col]; rows[i][col] = change(rows[i])
            key.append(dict(row=i + 2, order_id=rows[i]['order_id'], column=col, group=kind, error=label, correct_value=before, planted_value=rows[i][col])); done += 1

    swap = lambda v: v[:-1] + str((int(v[-1]) + 5) % 10)
    plant(4, 'Missing information', 'Customer name blank', 'customer_name', lambda r: '')
    plant(4, 'Missing information', 'Email blank', 'email', lambda r: '')
    plant(3, 'Missing information', 'Placeholder instead of a value', 'customer_name', lambda r: 'N/A')
    plant(2, 'Missing information', 'Order date blank', 'order_date', lambda r: '')
    plant(3, 'Incorrect formatting', 'Email without @', 'email', lambda r: r['email'].replace('@', ' at '))
    plant(3, 'Incorrect formatting', 'Copied "mailto:" prefix', 'email', lambda r: 'mailto:' + r['email'])
    plant(4, 'Incorrect formatting', 'Phone number missing a digit', 'phone', lambda r: r['phone'][:-1])
    plant(3, 'Incorrect formatting', 'Extra spaces', 'region', lambda r: ' ' + r['region'] + ' ')
    plant(3, 'Incorrect formatting', 'Currency symbol typed into a number', 'unit_price', lambda r: '$' + r['unit_price'])
    plant(4, 'Inconsistent information', 'Different capitalisation of a label', 'status', lambda r: r['status'].upper())
    for wrong, right in (('Compleeted', 'Completed'), ('Shiped', 'Shipped'), ('Procesing', 'Processing')):
        plant(1, 'Inconsistent information', 'Misspelled label', 'status', lambda r, w=wrong: w, lambda r, x=right: r['status'] == x)
    plant(4, 'Inconsistent information', 'Shipped before it was ordered', 'ship_date',
          lambda r: (date.fromisoformat(r['order_date']) - timedelta(days=9)).isoformat(), lambda r: r['ship_date'])
    plant(3, 'Invalid values', 'Impossible calendar date', 'order_date', lambda r: '2026-09-31', lambda r: not r['ship_date'])
    plant(3, 'Invalid values', 'Negative quantity', 'quantity', lambda r: '-' + r['quantity'])
    plant(2, 'Invalid values', 'Quantity of zero', 'quantity', lambda r: '0')
    plant(2, 'Invalid values', 'Words in a number column', 'quantity', lambda r: 'twelve')
    plant(6, 'Potential discrepancies', 'Total does not equal quantity x unit price', 'order_total',
          lambda r: f"{float(r['order_total']) * 1.1 + 7:.2f}")
    plant(2, 'Potential discrepancies', 'Total entered 100 times too large', 'order_total', lambda r: f"{float(r['order_total']) * 100:.2f}",
          lambda r: float(r['order_total']) > 900)
    for src in (31, 118, 240, 305):                       # exact copies appended at the end
        rows.append(dict(rows[src])); truth.append(dict(truth[src]))
        key.append(dict(row=len(rows) + 1, order_id=rows[-1]['order_id'], column='(whole row)', group='Duplicate records', error='Exact duplicate row', correct_value='remove', planted_value=f'copy of row {src + 2}'))
    for src in (77, 163, 290):                            # same order number, different order
        r = dict(rows[(src + 40)]); r['order_id'] = rows[src]['order_id']
        rows.append(r); truth.append(None)
        key.append(dict(row=len(rows) + 1, order_id=r['order_id'], column='order_id', group='Duplicate records', error='Order number used twice', correct_value='investigate', planted_value=f'same number as row {src + 2}'))
    planted_rows = {k['row'] for k in key}
    for src in (31, 118, 240, 305, 77, 163, 290, 117, 203, 330):
        assert src + 2 not in planted_rows, src           # duplicate sources must be clean rows
    write_csv(DEMOS / 'data-quality/orders_original.csv', rows)
    key.sort(key=lambda k: k['row'])
    write_csv(DEMOS / 'data-quality/answer_key.csv', key)
    write_json(KEYS / 'a_orders.json', dict(errors=key, records=len(rows)))
    print('A', len(rows), 'records,', len(key), 'planted errors')


# ------------------------------------------------------------------ C: four department workbooks
def demo_c():
    rng = random.Random(4242)
    vendors = {'Marlow Office Supply': 'Office Supplies', 'Tidewater Freight': 'Shipping', 'Copperleaf Catering': 'Events', 'Bluestem Software': 'Software',
               'Granite Fleet Rental': 'Vehicles', 'Fernhill Printing': 'Printing', 'Orchard Lane Staffing': 'Contract Labor', 'Summit Ridge Utilities': 'Utilities'}
    short = {'Office Supplies': 'office supplies', 'Shipping': 'SHIPPING', 'Printing': 'Printing '}
    approvers = {'Sales': 'H. Northcott', 'Operations': 'R. Calloway', 'Marketing': 'T. Merriden', 'Finance': 'S. Osgood'}
    truth, messy, issues = [], {}, []
    for dept, n in (('Sales', 58), ('Operations', 74), ('Marketing', 46), ('Finance', 63)):
        rows = []
        for i in range(n):
            v = rng.choice(list(vendors)); cents = rng.randint(1800, 420000)
            if dept == 'Finance' and i % 21 == 5: cents = -rng.randint(1500, 30000)      # vendor credits
            rows.append(dict(reference=f'{dept[:2].upper()}-{3001 + i}', date=(date(2026, 7, 1) + timedelta(days=rng.randint(0, 91))).isoformat(), department=dept,
                             vendor=v, category=vendors[v], amount=f'{cents / 100:.2f}', approved_by=approvers[dept]))
        truth += rows; messy[dept] = [dict(r) for r in rows]
    # the same bill submitted by two departments
    for a, b, i, j in (('Sales', 'Marketing', 7, 11), ('Operations', 'Finance', 20, 30), ('Marketing', 'Finance', 25, 44)):
        for f in ('date', 'vendor', 'category', 'amount'):
            messy[b][j][f] = messy[a][i][f]
        t = next(t for t in truth if t['reference'] == messy[b][j]['reference']); t.update({f: messy[a][i][f] for f in ('date', 'vendor', 'category', 'amount')})
        issues.append(dict(issue='Same bill in two departments', reference=messy[b][j]['reference'], detail=f"same vendor, date and amount as {messy[a][i]['reference']}"))
    for dept, i, f, label in (('Sales', 15, 'amount', 'Amount missing'), ('Marketing', 30, 'amount', 'Amount missing'), ('Operations', 41, 'category', 'Category missing'),
                              ('Finance', 12, 'category', 'Category missing'), ('Operations', 60, 'approved_by', 'Approver missing')):
        messy[dept][i][f] = ''
        issues.append(dict(issue=label, reference=messy[dept][i]['reference'], detail=f'{f} blank in the {dept} workbook'))
    D = lambda s: date.fromisoformat(s)
    money = lambda s: '' if not s else (f'(${abs(float(s)):,.2f})' if float(s) < 0 else f'${float(s):,.2f}')
    vend = lambda v, i: {0: v.upper(), 1: v.replace(' ', '  ', 1), 2: v.lower()}.get(i % 9, v)
    out = DEMOS / 'excel-automation'; out.mkdir(parents=True, exist_ok=True)
    bold = Font(bold=True)

    def sheet(ws, header, rows, preamble=()):
        for p in preamble: ws.append(list(p))
        ws.append(header)
        for c in ws[ws.max_row]: c.font = bold
        for r in rows: ws.append(r)
        for col in 'ABCDEFG': ws.column_dimensions[col].width = 21

    wb = Workbook(); ws = wb.active; ws.title = 'Q3 Spend'                              # Sales: US dates as text
    sheet(ws, ['Ref', 'Purchase Date', 'Supplier', 'Type', 'Cost', 'Approved By'],
          [[r['reference'], f"{D(r['date']):%m/%d/%Y}", vend(r['vendor'], i), short.get(r['category'], r['category']) if i % 4 == 0 else r['category'], money(r['amount']), r['approved_by']] for i, r in enumerate(messy['Sales'])])
    wb.save(out / 'Sales_Q3_Spend.xlsx')
    wb = Workbook(); wb.remove(wb.active)                                              # Operations: one sheet per month, real dates and numbers
    for m, name in ((7, 'July'), (8, 'August'), (9, 'September')):
        sheet(wb.create_sheet(name), ['PO/Ref No', 'Date', 'Vendor Name', 'Expense Category', 'Amount (USD)', 'Manager'],
              [[r['reference'], datetime.combine(D(r['date']), datetime.min.time()), vend(r['vendor'], i), r['category'], float(r['amount']) if r['amount'] else None, r['approved_by']]
               for i, r in enumerate(messy['Operations']) if D(r['date']).month == m or (m == 9 and D(r['date']).month == 10)])
    wb.save(out / 'Operations_Q3_Expenses.xlsx')
    wb = Workbook(); ws = wb.active; ws.title = 'Tracker'                               # Marketing: title rows, different order, written dates
    sheet(ws, ['Vendor', 'Spend', 'Bucket', 'When', 'Tracking #', 'Sign-off'],
          [[vend(r['vendor'], i), float(r['amount']) if r['amount'] else None, short.get(r['category'], r['category']) if i % 5 == 0 else r['category'], f"{D(r['date']):%d %b %Y}", r['reference'], r['approved_by']] for i, r in enumerate(messy['Marketing'])],
          (['Cedarline Services Group (fictional)'], ['Marketing spend tracker, Q3 2026'], []))
    wb.save(out / 'Marketing_Spend_Tracker.xlsx')
    wb = Workbook(); ws = wb.active; ws.title = 'GL Export'                              # Finance: accounting negatives
    sheet(ws, ['Doc No', 'Posting Date', 'Payee', 'GL Category', 'Net Amount', 'Approver'],
          [[r['reference'], r['date'], vend(r['vendor'], i), r['category'], money(r['amount']), r['approved_by']] for i, r in enumerate(messy['Finance'])])
    wb.save(out / 'Finance_GL_Export.xlsx')
    write_json(KEYS / 'c_departments.json', dict(records=len(truth), truth=truth, issues=issues,
                                                control_total=f"{sum(round(float(t['amount']) * 100) for t in truth) / 100:.2f}"))
    print('C', len(truth), 'records in 4 workbooks,', len(issues), 'planted issues')


# ------------------------------------------------------------------ D: invoices, payments, bank
def demo_d():
    rng = random.Random(777); asof = date(2026, 11, 30)
    vendors = ['Alderpoint Plumbing', 'Beacon Hill Janitorial', 'Crestline Roofing', 'Dovetail Carpentry', 'Evergreen Grounds Care', 'Foxglove Paint Co', 'Gable & Eave Windows', 'Hollowbrook Electric']
    inv, pay, bank, key = [], [], [], []
    for i in range(160):
        d = date(2026, 7, 6) + timedelta(days=rng.randint(0, 130))
        inv.append(dict(invoice_no=f'INV-{5001 + i}', vendor=rng.choice(vendors), invoice_date=d.isoformat(), due_date=(d + timedelta(days=30)).isoformat(), amount=f'{rng.randint(9000, 940000) / 100:.2f}'))
    idx = list(range(160)); rng.shuffle(idx); take = lambda n: [idx.pop() for _ in range(n)]
    unpaid, partial, halves, over, dup_same, dup_fmt = take(14), take(8), take(2), take(3), take(4), take(2)
    pid = [8000]

    def paid(i, amount, when=None, invoice=None):
        pid[0] += 1; r = inv[i]; when = when or min(date.fromisoformat(r['invoice_date']) + timedelta(days=rng.randint(8, 28)), asof)
        p = dict(payment_id=f'P-{pid[0]}', payment_date=when.isoformat(), vendor=r['vendor'], invoice_no=invoice or r['invoice_no'], amount=f'{amount:.2f}'); pay.append(p); return p

    for i in range(160):
        amt, no = float(inv[i]['amount']), inv[i]['invoice_no']
        if i in unpaid: key.append(dict(finding='Unpaid invoice', ref=no, amount=f'{amt:.2f}')); continue
        if i in partial:
            part = round(amt * rng.choice([.4, .5, .6]), 2); paid(i, part); key.append(dict(finding='Partly paid invoice', ref=no, amount=f'{amt - part:.2f}')); continue
        if i in halves:
            a = round(amt / 2, 2); paid(i, a); paid(i, round(amt - a, 2)); continue            # legitimate: two instalments
        if i in over:
            extra = round(rng.randint(2000, 30000) / 100, 2); paid(i, amt + extra); key.append(dict(finding='Overpaid invoice', ref=no, amount=f'{extra:.2f}')); continue
        first = paid(i, amt)
        if i in dup_same or i in dup_fmt:
            alt = no if i in dup_same else no.replace('-', ' ')
            p = paid(i, amt, min(date.fromisoformat(first['payment_date']) + timedelta(days=rng.randint(2, 9)), asof), alt)
            key.append(dict(finding='Duplicate payment', ref=p['payment_id'], amount=f'{amt:.2f}'))
    for no in ('INV-5911', 'INV-5920'):
        pid[0] += 1; a = rng.randint(20000, 90000) / 100
        pay.append(dict(payment_id=f'P-{pid[0]}', payment_date='2026-10-19', vendor=rng.choice(vendors), invoice_no=no, amount=f'{a:.2f}'))
        key.append(dict(finding='Payment with no matching invoice', ref=f'P-{pid[0]}', amount=f'{a:.2f}'))
    pay.sort(key=lambda p: (p['payment_date'], p['payment_id']))
    special = rng.sample([p for p in pay if p['invoice_no'] not in ('INV-5911', 'INV-5920')], 11)
    missing, swapped, rounding = special[:4], special[4:8], special[8:]
    for p in pay:
        if p in missing: key.append(dict(finding='Payment not on the bank statement', ref=p['payment_id'], amount=p['amount'])); continue
        a = float(p['amount'])
        if p in swapped:
            b = round(a + rng.choice([9, 18, 27, 90, -9]), 2); key.append(dict(finding='Bank amount differs', ref=p['payment_id'], amount=f'{b - a:.2f}')); a = b
        elif p in rounding: a = round(a + .01, 2)
        bank.append(dict(bank_date=(date.fromisoformat(p['payment_date']) + timedelta(days=rng.randint(1, 3))).isoformat(), reference=p['payment_id'], description=f"ACH {p['vendor'].upper()}", debit=f'{a:,.2f}'))
    for ref, desc, a in (('FEE-1031', 'WIRE FEE', '25.00'), ('FEE-1130', 'ACCOUNT ANALYSIS FEE', '41.50'), ('CHK-2207', 'CHECK 2207', '612.40')):
        bank.append(dict(bank_date='2026-11-02', reference=ref, description=desc, debit=a)); key.append(dict(finding='Bank item not in the payment ledger', ref=ref, amount=a))
    bank.sort(key=lambda b: (b['bank_date'], b['reference']))
    o = DEMOS / 'reconciliation'
    write_csv(o / 'vendor_invoices.csv', inv); write_csv(o / 'payment_ledger.csv', pay); write_csv(o / 'bank_statement.csv', bank); write_csv(o / 'answer_key.csv', key)
    write_json(KEYS / 'd_reconciliation.json', dict(as_of=asof.isoformat(), findings=key, invoices=len(inv), payments=len(pay), bank=len(bank)))
    print('D', len(inv), 'invoices,', len(pay), 'payments,', len(bank), 'bank lines,', len(key), 'planted findings')


# ------------------------------------------------------------------ F: retail sales with four built-in patterns
def demo_f():
    rng = random.Random(909); rows = []
    base = {'Notebooks': 9, 'Pens & Markers': 6, 'Gift Wrap': 7, 'Desk Accessories': 24, 'Art Supplies': 17}
    stores = ['Riverside', 'Old Town', 'Lakeview', 'Online']
    season = {8: 1.7, 9: 1.35, 12: 1.45}
    for i in range(900):
        d = date(2025, 12, 1) + timedelta(days=rng.randint(0, 364)); store = rng.choices(stores, [3, 3, 3, 3 + 3 * ((d - date(2025, 12, 1)).days / 364)])[0]
        cat = rng.choice(list(base)); disc = rng.choice([0, 0, 0, 5, 10, 15, 20, 25])
        units = max(1, round(rng.gauss(14, 4) * season.get(d.month, 1) * (1 + disc / 40)))
        returned = rng.random() < (.17 if store == 'Lakeview' else .05)
        rows.append(dict(sale_id=f'PP-{70001 + i}', sale_date=d.isoformat(), store=store, category=cat, units=str(units), discount_pct=str(disc),
                         revenue=f'{units * base[cat] * rng.uniform(.9, 1.1) * (1 - disc / 100):.2f}', returned='Yes' if returned else 'No'))
    rows.sort(key=lambda r: (r['sale_date'], r['sale_id']))
    write_csv(DEMOS / 'reporting/sales_records.csv', rows)
    write_json(KEYS / 'f_sales.json', dict(records=len(rows), patterns=[
        dict(id='returns', text='Lakeview returns are set to about 17% against 5% elsewhere'),
        dict(id='discount', text='Units per sale rise with the discount'),
        dict(id='season', text='August units are about 1.7x and September 1.35x a normal month; December 1.45x'),
        dict(id='online', text="Online's share of sales grows through the year")]))
    print('F', len(rows), 'records')


if __name__ == '__main__':
    demo_a(); demo_c(); demo_d(); demo_f()
