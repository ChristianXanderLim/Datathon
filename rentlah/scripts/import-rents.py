"""Build the compact HDB extract. Usage: python scripts/import-rents.py <CSV from data.gov.sg>"""
import csv
import hashlib
import json
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

target = Path(__file__).resolve().parents[1] / "data"
source = Path(sys.argv[1])
raw_hash = hashlib.sha256(source.read_bytes()).hexdigest()
with source.open(encoding="utf-8-sig", newline="") as f:
    data = list(csv.DictReader(f))
# Same block, month and price may represent distinct approved leases.
# There is no unit ID in this release, so preserve every approval.
months = sorted({r["rent_approval_date"] for r in data})[-24:]
assert len(months) == 24
dates = [datetime.strptime(m, "%Y-%m") for m in months]
assert all(28 <= (b-a).days <= 31 for a, b in zip(dates, dates[1:])), "Missing month"
streets = sorted({r["street_name"] for r in data if r["rent_approval_date"] in months})
indexes = {s:i for i,s in enumerate(streets)}
groups = defaultdict(lambda: defaultdict(list))
for row in data:
    date = row['rent_approval_date']
    if date not in months or row['flat_type'] == "1-ROOM":
        continue
    town = row['town'].title().replace('/',' / ')
    rent = int(row['monthly_rent'])
    assert rent > 0 and town and row['street_name']
    groups[row['flat_type']][town].append([months.index(date),indexes[row['street_name']],rent])

for flat, towns in groups.items():
    assert flat in ['2-ROOM','3-ROOM','4-ROOM','5-ROOM','EXECUTIVE']
    records = {k:sorted(v) for k,v in sorted(towns.items())}
    # Text import lets the worker decode just the requested flat type.
    (target/(flat+'.txt')).write_text(json.dumps(records,separators=(',',':'))+'\n')
    print(flat,sum(map(len,towns.values())))
meta = dict(months=months,streets=streets,rawRows=len(data),sha256=raw_hash)
(target/'info.json').write_text(json.dumps(meta,indent=2)+'\n')
