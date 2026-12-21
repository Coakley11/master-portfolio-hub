"""Fictional scanned documents for demonstrations B (invoices, purchase orders, vendor forms) and E (radiology paperwork).

Answer keys are written with the documents, BEFORE extraction is run (see git history). Run: python business/make_documents.py
"""
import shutil
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from openpyxl import Workbook
from common import *

FONTS = Path(r'C:\Windows\Fonts')
FACES = dict(arial=('arial.ttf', 'arialbd.ttf'), georgia=('georgia.ttf', 'georgiab.ttf'), calibri=('calibri.ttf', 'calibrib.ttf'), verdana=('verdana.ttf', 'verdanab.ttf'))
FOOT = 'FICTIONAL SAMPLE DOCUMENT - created for demonstration; no real company, person or provider'


class Page:
    def __init__(self, face, accent=(30, 60, 110)):
        self.im = Image.new('RGB', (1700, 2200), 'white'); self.d = ImageDraw.Draw(self.im); self.face, self.accent = face, accent
        self.t(120, 2120, FOOT, 22, color=(110, 110, 110))

    def t(self, x, y, s, size=32, bold=False, right=False, color=(25, 25, 25)):
        f = ImageFont.truetype(str(FONTS / FACES[self.face][bold]), size)
        self.d.text((x - self.d.textlength(s, font=f) if right else x, y), s, font=f, fill=color)

    def line(self, y, x0=120, x1=1580, w=2): self.d.line((x0, y, x1, y), fill=(120, 120, 120), width=w)
    def bar(self, y, h): self.d.rectangle((0, y, 1700, y + h), fill=self.accent)
    def box(self, *b): self.d.rectangle(b, outline=(90, 90, 90), width=2)


def scan(im, rng, angle, noise, blur=0):
    im = im.rotate(angle, resample=Image.BICUBIC, fillcolor=(248, 248, 248))
    if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
    grain = Image.frombytes('L', im.size, rng.randbytes(im.width * im.height)).convert('RGB')
    return Image.blend(im, grain, noise)


def save(im, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    im.convert('L').save(path, 'PDF', resolution=200, quality=62)


VENDORS = {'Fairlight Paper Supply': ('arial', (24, 78, 119)), 'Quarry Road Logistics': ('verdana', (120, 53, 15)),
           'Mapleton Print Works': ('georgia', (22, 101, 52)), 'Bellweather Cleaning Services': ('calibri', (88, 28, 135))}
ITEMS = {'Fairlight Paper Supply': [('Copy paper, case of 10', 48.5), ('Letterhead envelopes, box', 31.25), ('File folders, pack', 14.8), ('Label sheets', 22.4)],
         'Quarry Road Logistics': [('Pallet delivery, zone 2', 185.0), ('Liftgate service', 65.0), ('Storage, per week', 120.0), ('Same-day courier', 74.5)],
         'Mapleton Print Works': [('Brochures, tri-fold (500)', 310.0), ('Business cards (250)', 42.0), ('Poster, 24 x 36', 28.5), ('Binding, spiral', 6.75)],
         'Bellweather Cleaning Services': [('Office cleaning, evening', 210.0), ('Carpet care', 340.0), ('Window cleaning', 155.0), ('Supplies restock', 58.6)]}
ALL = ['vendor', 'invoice_number', 'invoice_date', 'due_date', 'po_number', 'subtotal', 'tax', 'total']
us = lambda d: f'{d:%m/%d/%Y}'
m = lambda c: f'{c / 100:,.2f}'


def invoice(v, r, lines):
    """Four different layouts, one per vendor, with that vendor's own wording."""
    face, color = VENDORS[v]; p = Page(face, color); d1, d2 = r['_d'], r['_due']
    if v == 'Fairlight Paper Supply':
        p.bar(0, 26); p.t(120, 90, v, 54, True, color=color); p.t(1580, 100, 'INVOICE', 60, True, right=True)
        p.t(120, 165, '410 Example Parkway, Sampleton, NY 10001', 26)
        for y, l, x in ((260, 'Invoice No:', r['invoice_number']), (312, 'Invoice Date:', us(d1)), (364, 'Due Date:', us(d2) if d2 else ''), (416, 'PO Number:', r['po_number'])):
            if x: p.t(960, y, l, 32, True); p.t(1290, y, x, 32)
        labels, sep = ('Subtotal:', 'Sales Tax:', 'Total Due:'), '$'
    elif v == 'Quarry Road Logistics':
        p.t(120, 90, v.upper(), 46, True, color=color); p.line(170, w=5)
        cells = [('Invoice Number', r['invoice_number']), ('Date', us(d1)), ('Payment Due', us(d2) if d2 else ''), ('P.O. Number', r['po_number'])]
        for i, (l, x) in enumerate(cells):
            x0 = 120 + i * 365; p.box(x0, 220, x0 + 365, 330); p.t(x0 + 16, 232, l, 24, True); p.t(x0 + 16, 276, x, 30)
        labels, sep = ('Sub-total:', 'Tax:', 'Amount Due:'), 'USD '
    elif v == 'Mapleton Print Works':
        p.t(850 - 260, 90, v, 52, True, color=color); p.t(720, 170, 'Statement of Work Billed', 28); p.line(230)
        p.t(120, 270, f"Invoice # {r['invoice_number']}", 34, True); p.t(120, 325, f'Dated: {d1:%B} {d1.day}, {d1.year}', 32)
        if d2: p.t(120, 378, f'Due Date: {d2:%B} {d2.day}, {d2.year}', 32)
        if r['po_number']: p.t(900, 325, f"Your PO: {r['po_number']}", 32)
        labels, sep = ('Subtotal:', 'Tax:', 'TOTAL:'), '$'
    else:
        p.t(120, 100, v, 50, True, color=color); p.t(120, 175, 'Service Invoice', 34)
        rows = [('Invoice ID:', r['invoice_number']), ('Issued:', f'{d1.day} {d1:%b} {d1.year}'), ('Due Date:', f'{d2.day} {d2:%b} {d2.year}' if d2 else ''), ('Purchase Order:', r['po_number'])]
        for i, (l, x) in enumerate(rows):
            if x: p.t(120, 250 + i * 52, l, 32, True); p.t(460, 250 + i * 52, x, 32)
        labels, sep = ('Net amount:', 'Sales Tax:', 'Balance Due:'), '$'
    p.t(120, 510, 'Bill To: Juniper & Vale Interiors', 32, True); p.t(120, 556, '77 Placeholder Avenue, Mockville, NY 11201', 28)
    p.d.rectangle((120, 650, 1580, 706), fill=(228, 232, 240))
    for x, h, rt in ((140, 'Description', 0), (980, 'Qty', 1), (1260, 'Unit Price', 1), (1560, 'Line Total', 1)): p.t(x, 660, h, 30, True, right=bool(rt))
    y = 730
    for desc, q, c in lines:
        p.t(140, y, desc, 30); p.t(980, y, str(q), 30, right=True); p.t(1260, y, m(c), 30, right=True); p.t(1560, y, m(q * c), 30, right=True); y += 62; p.line(y - 12, w=1)
    y += 50
    for l, k in zip(labels, ('subtotal', 'tax', 'total')):
        p.t(1000, y, l, 34, True); p.t(1560, y, sep + r[k], 34, k == 'total', right=True); y += 62
    p.t(120, y + 60, 'Thank you for your business.', 28)
    return p.im


def demo_b():
    rng = random.Random(5150); out = DEMOS / 'documents'; shutil.rmtree(out, ignore_errors=True)
    truth, books, pos = [], [], []
    names = list(VENDORS)
    for i in range(24):
        v = names[i % 4]; d = date(2026, 10, 1) + timedelta(days=rng.randint(0, 55)); lines = []
        for desc, price in rng.sample(ITEMS[v], rng.randint(2, 4)): lines.append((desc, rng.randint(1, 12), round(price * 100)))
        sub = sum(q * c for _, q, c in lines); tax = round(sub * .08875)
        prefix = {'Fairlight Paper Supply': 'FPS-', 'Quarry Road Logistics': 'QR', 'Mapleton Print Works': '', 'Bellweather Cleaning Services': 'BW-2026-'}[v]
        r = dict(vendor=v, invoice_number=f'{prefix}{4100 + i * 7}', _d=d, _due=d + timedelta(days=30), po_number=f'PO-{7001 + i}', subtotal=m(sub), tax=m(tax), total=m(sub + tax))
        issue = ''
        if i in (5, 14): r['po_number'], issue = '', 'PO number missing'
        if i == 11: r['_due'], issue = None, 'Due date missing'
        if i in (8, 17): r['total'], issue = m(sub + tax + rng.choice([900, 1800])), 'Total does not equal subtotal + tax'
        im = invoice(v, r, lines); quality = 'clean'
        if i in (3, 6, 9, 13, 18, 21): im, quality = scan(im, rng, rng.choice([-1.4, .9, 1.8]), .07), 'tilted scan'
        if i == 19: im, quality = scan(im, rng, -2.2, .16, 1.1), 'poor fax'
        f = f'invoice_{i + 1:02d}.pdf'; save(im, out / 'invoices' / f)
        t = {k: r.get(k, '') for k in ALL}; t.update(invoice_date=us(r['_d']), due_date=us(r['_due']) if r['_due'] else '')
        truth.append(dict(file=f, type='invoice', quality=quality, planted=issue, fields=t))
        po_amt = sub + tax if i not in (2, 15) else round((sub + tax) * .8)
        pos.append(dict(po_number=f'PO-{7001 + i}', vendor=v, approved_amount=m(po_amt), _over=i in (2, 15)))
    # the same invoice sent twice, second copy scanned
    dup = 4; src = truth[dup]; im = Image.new('RGB', (10, 10))
    rng2 = random.Random(5150)
    from io import BytesIO
    import pypdfium2 as pdfium
    im = pdfium.PdfDocument(str(out / 'invoices' / src['file']))[0].render(scale=200 / 72).to_pil().convert('RGB')
    save(scan(im, rng2, 1.1, .06), out / 'invoices' / 'invoice_25.pdf')
    truth.append(dict(file='invoice_25.pdf', type='invoice', quality='tilted scan', planted='Invoice received twice', fields=dict(src['fields']), copy_of=src['file']))
    # vendor information forms
    forms = []
    for i in range(6):
        f = dict(business_name=['Larkfield Signs', 'Westbrook Pest Control', 'Ivory Key Piano Movers', 'Copper Kettle Coffee Service', 'Stonebridge Locksmiths', 'Hazel Lane Florist'][i],
                 contact_name=f'{FIRST[i * 3]} {LAST[i * 3 + 1]}', contact_email=f'accounts{i + 1}@example.com', contact_phone=f'(212) 555-01{20 + i}', tax_id=f'00-00000{i + 11}',
                 payment_terms=['Net 30', 'Net 15', 'Net 30', 'Net 45', 'Net 30', 'Net 15'][i], date_signed=us(date(2026, 11, 3) + timedelta(days=i * 2)))
        gone = {1: 'tax_id', 3: 'date_signed', 4: 'contact_email'}.get(i)
        if gone: f[gone] = ''
        p = Page('arial'); p.t(120, 100, 'NEW VENDOR INFORMATION FORM', 48, True, color=(30, 60, 110)); p.t(120, 170, 'Juniper & Vale Interiors - Accounts Payable', 30); p.line(230, w=4); y = 300
        for l, k in (('Business Name:', 'business_name'), ('Contact Name:', 'contact_name'), ('Email:', 'contact_email'), ('Phone:', 'contact_phone'), ('Tax ID:', 'tax_id'), ('Payment Terms:', 'payment_terms'), ('Date Signed:', 'date_signed')):
            p.t(120, y, l, 34, True); p.t(560, y, f[k], 34); p.line(y + 58, 550, 1500, 1); y += 110
        im, quality = (scan(p.im, rng, 1.2, .07), 'tilted scan') if i in (2, 5) else (p.im, 'clean')
        n = f'vendor_form_{i + 1}.pdf'; save(im, out / 'forms' / n); forms.append(dict(file=n, type='vendor form', quality=quality, planted=f'{gone} blank' if gone else '', fields=f))
    # the spreadsheet a person typed from the same invoices, with typing errors
    reg, errors = [], []
    for i, t in enumerate(truth[:24]):
        x = t['fields']; reg.append(dict(invoice_number=x['invoice_number'], vendor=x['vendor'], invoice_date=x['invoice_date'], po_number=x['po_number'], total=x['total']))
    def err(i, col, new, label): errors.append(dict(invoice_number=reg[i]['invoice_number'], column=col, issue=label, document=reg[i][col], spreadsheet=new)); reg[i][col] = new
    sw = lambda s: s.replace(s[-2:], s[-1] + s[-2]) if s[-1] != s[-2] else s[:-1] + str((int(s[-1]) + 3) % 10)
    err(1, 'total', sw(reg[1]['total']), 'Amount typed wrong'); err(12, 'total', m(round(float(reg[12]['total'].replace(',', '')) * 100) + 27000), 'Amount typed wrong')
    err(7, 'invoice_date', us(date(2026, 1, 9)), 'Date typed wrong'); err(16, 'po_number', 'PO-7071', 'PO typed wrong'); err(20, 'vendor', 'Quarry Road Logistics', 'Wrong vendor')
    for i in (22, 10): errors.append(dict(invoice_number=reg[i]['invoice_number'], column='', issue='Invoice missing from spreadsheet', document=reg[i]['invoice_number'], spreadsheet='')); reg.pop(i)
    reg.append(dict(invoice_number='FPS-9999', vendor='Fairlight Paper Supply', invoice_date='11/20/2026', po_number='PO-7099', total='1,204.00'))
    errors.append(dict(invoice_number='FPS-9999', column='', issue='Spreadsheet entry with no document', document='', spreadsheet='FPS-9999'))
    wb = Workbook(); ws = wb.active; ws.title = 'Invoice register'; ws.append(['invoice_number', 'vendor', 'invoice_date', 'po_number', 'total'])
    for r in reg: ws.append(list(r.values()))
    ws2 = wb.create_sheet('Purchase orders'); ws2.append(['po_number', 'vendor', 'approved_amount'])
    for r in pos: ws2.append([r['po_number'], r['vendor'], r['approved_amount']])
    wb.save(out / 'invoice_register.xlsx')
    write_json(KEYS / 'b_documents.json', dict(documents=truth + forms, register_errors=errors, over_po=[r['po_number'] for r in pos if r['_over']], purchase_orders=len(pos), register_rows=len(reg)))
    print('B', len(truth) + len(forms), 'documents,', len(errors), 'register errors')


def demo_e():
    rng = random.Random(3030); out = DEMOS / 'radiology-admin'; shutil.rmtree(out, ignore_errors=True)
    fac = ['Lakeshore Sample Imaging', 'Harbor Example Radiology', 'Midtown Demo Diagnostic']; docs = ['Dr. Alma Fictional', 'Dr. Reuben Sampleton', 'Dr. Ingrid Mockley']
    firms = ['Placeholder & Example LLP', 'Demo Law Group', '']; exams = [('MRI', 'Lumbar Spine'), ('MRI', 'Cervical Spine'), ('X-ray', 'Left Knee'), ('CT', 'Chest'), ('MRI', 'Right Shoulder'), ('Ultrasound', 'Abdomen'), ('X-ray', 'Right Wrist'), ('CT', 'Brain')]
    last = ['Sampleman', 'Testerly', 'Demoway', 'Fauxberg', 'Mockingham', 'Pretendson', 'Placeholt', 'Exampler']
    truth = []
    for i in range(22):
        f, l = FIRST[(i * 7) % 20], last[i % 8]; dob = date(1950 + (i * 11) % 50, 1 + i * 5 % 12, 1 + i * 13 % 28); ex = date(2026, 11, 2) + timedelta(days=i)
        t, b = exams[i % 8]
        r = dict(patient_first_name=f, patient_middle_name='', patient_last_name=l, date_of_birth=us(dob), patient_id=f'DM-{60100 + i * 3}', patient_address=f'{12 + i} Example Street, Sampleton, NY 100{10 + i}',
                 exam_date=us(ex), exam_type=t, body_part=b, facility=fac[i % 3], referring_physician=docs[i % 3], referral_source=firms[i % 3], notes='')
        issue, second = '', None
        if i in (4, 13): r['date_of_birth'], issue = '', 'Date of birth missing'
        if i == 8: r['referring_physician'], issue = '', 'Referring physician missing'
        if i == 10: r['body_part'], issue = 'Knee', 'Left or right side not stated'
        if i == 15: r['exam_date'], issue = '', 'Examination date missing'
        if i == 17: r['exam_date'], issue = us(dob - timedelta(days=400)), 'Examination dated before birth'
        if i == 6: second = ('MRI', 'Right Wrist')
        p = Page(['arial', 'calibri', 'verdana'][i % 3]); name = f'{f} {l}'; exam = f"{r['exam_type']} {r['body_part']}"
        if i % 3 == 0:                                   # request form
            p.t(120, 100, r['facility'], 50, True); p.t(120, 170, 'Imaging Request Form', 34); p.line(235, w=4); y = 300
            for lab, x in (('Patient Name:', name), ('Date of Birth:', r['date_of_birth']), ('Patient ID:', r['patient_id']), ('Address:', r['patient_address']), ('Exam Date:', r['exam_date']), ('Exam:', exam),
                           ('', f'{second[0]} {second[1]}' if second else ''), ('Referring Physician:', r['referring_physician']), ('Law Firm:', r['referral_source'])):
                if not x and lab: p.t(120, y, lab, 34, True); y += 88; continue
                if not x: continue
                if lab: p.t(120, y, lab, 34, True)
                p.t(620, y, x, 34); y += 70 if (second and lab == 'Exam:') else 88
        elif i % 3 == 1:                                 # referral letter
            p.t(120, 100, r['referral_source'] or 'Referral Office', 46, True); p.t(120, 170, '88 Specimen Plaza, Mockville, NY 11201', 28); y = 290
            for lab, x in (('Re:', name), ('DOB:', r['date_of_birth']), ('Patient ID:', r['patient_id']), ('Date of Service:', r['exam_date']), ('Study:', exam), ('Facility:', r['facility']), ('Referring Physician:', r['referring_physician']), ('Law Firm:', r['referral_source']), ('Address:', r['patient_address'])):
                if x: p.t(200, y, f'{lab} {x}', 34); y += 64
            for s in ('To the records department,', 'Please prepare the administrative file for the study listed above', 'and confirm that all identifying details agree with your records.', 'Regards,', 'Intake Desk'): y += 62; p.t(120, y, s, 32)
        else:                                            # two-column study sheet
            p.t(120, 90, 'STUDY SHEET', 54, True); p.t(120, 180, f"Imaging Center: {r['facility']}", 34); p.line(250); y = 310
            pairs = [('Patient', name), ('DOB', r['date_of_birth']), ('MRN', r['patient_id']), ('Exam Date', r['exam_date']), ('Modality', r['exam_type']), ('Body Part', r['body_part'])]
            for j, (lab, x) in enumerate(pairs): p.t(120 if j % 2 == 0 else 900, y + (j // 2) * 90, f'{lab}: {x}', 34)
            y += 300
            for lab, x in (('Address', r['patient_address']), ('Referring Physician', r['referring_physician']), ('Referral Source', r['referral_source'])):
                if x: p.t(120, y, f'{lab}: {x}', 34); y += 90
        im, q = p.im, 'clean'
        if i in (2, 7, 11, 16, 20): im, q = scan(im, rng, rng.choice([-1.6, 1.3, 2.0]), .08), 'tilted scan'
        if i == 18: im, q = scan(im, rng, 1.9, .17, 1.1), 'poor fax'
        n = f'case_doc_{i + 1:02d}.pdf'; save(im, out / 'documents' / n)
        recs = [r] + ([dict(r, exam_type=second[0], body_part=second[1])] if second else [])
        truth.append(dict(file=n, quality=q, planted=issue or ('Two examinations on one form' if second else ''), records=recs))
    import pypdfium2 as pdfium
    im = pdfium.PdfDocument(str(out / 'documents' / 'case_doc_10.pdf'))[0].render(scale=200 / 72).to_pil().convert('RGB')
    save(scan(im, rng, -1.2, .07), out / 'documents' / 'case_doc_23.pdf')
    truth.append(dict(file='case_doc_23.pdf', quality='tilted scan', planted='Same case received twice', records=[dict(truth[9]['records'][0])], copy_of='case_doc_10.pdf'))
    write_json(KEYS / 'e_radiology.json', dict(documents=truth))
    print('E', len(truth), 'documents,', sum(len(t['records']) for t in truth), 'records')


if __name__ == '__main__':
    demo_b(); demo_e()
