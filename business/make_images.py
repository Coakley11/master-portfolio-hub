"""Document previews for the walkthroughs and the social card for the service pages. Run: python business/make_images.py"""
import pymupdf
from PIL import Image, ImageDraw, ImageFont
from common import *

for folder, sub, names in (('documents', 'invoices', ['invoice_01', 'invoice_02', 'invoice_03', 'invoice_20']), ('documents', 'forms', ['vendor_form_2']),
                           ('radiology-admin', 'documents', ['case_doc_01', 'case_doc_02', 'case_doc_03', 'case_doc_07', 'case_doc_19'])):
    out = DEMOS / folder / 'preview'; out.mkdir(exist_ok=True)
    for n in names:
        p = pymupdf.open(DEMOS / folder / sub / f'{n}.pdf')[0].get_pixmap(dpi=100, colorspace=pymupdf.csGRAY)
        Image.frombytes('L', (p.width, p.height), p.samples).save(out / f'{n}.jpg', quality=70, optimize=True)

W, H = 1200, 630
im = Image.new('RGB', (W, H), (15, 20, 25)); d = ImageDraw.Draw(im)
f = lambda s, b=True: ImageFont.truetype(r'C:\Windows\Fonts\segoeui%s.ttf' % ('b' if b else ''), s)
d.rectangle((0, 0, 14, H), fill=(37, 99, 235))
d.text((80, 74), 'Daniel AI Suite', font=f(34), fill=(96, 165, 250))
d.text((80, 150), 'Outsource your data', font=f(76), fill=(232, 237, 244)); d.text((80, 244), 'and document work', font=f(76), fill=(232, 237, 244))
for i, t in enumerate(('Data quality checks  ·  Document extraction  ·  Excel automation', 'Reconciliation  ·  Reporting  ·  Radiology administration')):
    d.text((80, 384 + i * 50), t, font=f(31, False), fill=(168, 182, 202))
d.text((80, 530), 'Software plus human review. Small paid pilots available.', font=f(31), fill=(232, 237, 244))
im.save(SITE / 'assets' / 'social-card-services.png', optimize=True)
print('previews and social card written')
