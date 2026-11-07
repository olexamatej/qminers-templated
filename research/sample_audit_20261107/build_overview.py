"""Build the offline Czech overview from the audited results; standard library only."""
import csv
import hashlib
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
RESULTS = BASE / 'results' / '00_sample'
summary = json.loads((RESULTS / 'summary.json').read_text())
with (RESULTS / 'grid_1s.csv').open() as file:
    prices = [[float(row['t_s']) / 60, float(row['mid'])] for row in csv.DictReader(file)]
payload = {
    'summary': summary,
    'prices': prices,
    'summary_sha256': hashlib.sha256((RESULTS / 'summary.json').read_bytes()).hexdigest(),
}
html = (BASE / 'overview.template.html').read_text().replace(
    '__AUDIT_DATA__', json.dumps(payload, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/'))
assert '__AUDIT_DATA__' not in html
(BASE / 'overview.html').write_text(html)
print(f'Created {BASE / "overview.html"} ({len(html.encode()):,} bytes)')
