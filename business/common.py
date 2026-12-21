"""Shared paths and helpers for the business demonstrations. All data is fictional."""
import csv, json, os, random, sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / 'Portfolio Website'
DEMOS = SITE / 'assets' / 'demos'
KEYS = ROOT / 'business' / 'answer_keys'
RESULTS = SITE / 'data' / 'demos'


def write_csv(path, rows, cols=None):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    cols = cols or list(rows[0])
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction='ignore'); w.writeheader(); w.writerows(rows)


def write_json(path, data):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')


def read_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def engine(name):
    """Import path for a private engine export: CHECKER_SRC (folder holding src/) or RDEA_SRC (folder holding rdea/)."""
    p = os.environ.get(name)
    if not p or not Path(p).is_dir():
        sys.exit(f'Set {name} to an export of the private engine (see business/README.md)')
    sys.path.insert(0, p)


FIRST = 'Avery Jordan Morgan Riley Casey Quinn Harper Rowan Emerson Finley Skyler Dakota Reese Parker Sage Elliot Marlow Tatum Hollis Wren'.split()
LAST = 'Ashdown Birchall Calloway Denholm Eastwick Fairbourne Garrick Hartwell Ingleby Jessop Kirkwood Langford Merriden Northcott Osgood Pembroke Quimby Ravensby Selwyn Thornbury'.split()
