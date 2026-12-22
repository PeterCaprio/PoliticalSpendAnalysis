"""Spending by IRS-reporting '527' political organizations, from the IRS Political Organization Filing and Disclosure
full data file (forms.irs.gov). Writes raw/irs527_by_org.csv: ein, org, cycle, spent, n.

- Uses Form 8872 Schedule B itemized expenditures.
- An amended 8872 replaces the original for the same organization and period: only the latest filing's items count.
- Payments to another organization that itself files Form 8872 are dropped (money moving between 527s, e.g. a joint
  fundraising vehicle paying the groups it raised for), so it is counted once, where it is finally spent.
"""
import csv, glob, os, re, sys
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# fetch.sh unzips the IRS archive into raw/irs/; the text file sits a few folders down inside it
_found = glob.glob(f'{ROOT}/raw/irs/**/FullDataFile.txt', recursive=True)
F = sys.argv[1] if len(sys.argv) > 1 else (_found[0] if _found else f'{ROOT}/raw/irs/FullDataFile.txt')
OUT = f'{ROOT}/raw/irs527_by_org.csv'


def norm(s):
    return re.sub(r'[^A-Z0-9]', '', s.upper())[:40]


def main():
    latest = {}   # (ein, pbeg, pend) -> (insert_dt, form_id)
    names = {}    # ein -> org name
    b_rows = []   # (form_id, ein, recip_norm, amount, date)
    org_norms = set()
    with open(F, encoding='latin-1', errors='replace') as fh:
        for line in fh:
            t = line[:2]
            if t == '2|':
                f = line.rstrip('\n').split('|')
                if len(f) < 20:
                    continue
                form_id, pbeg, pend, org, ein = f[2], f[3], f[4], f[9], f[10]
                ins = f[-2] if f[-1] == '' else f[-1]
                k = (ein, pbeg, pend)
                if k not in latest or ins > latest[k][0]:
                    latest[k] = (ins, form_id)
                names[ein] = org
                org_norms.add(norm(org))
            elif t == 'B|':
                f = line.rstrip('\n').split('|')
                if len(f) < 16:
                    continue
                try:
                    amt = float(f[13] or 0)
                except ValueError:
                    continue
                b_rows.append((f[1], f[4], norm(f[5]), amt, f[15][:4]))
    keep = {v[1] for v in latest.values()}
    agg = defaultdict(lambda: [0.0, 0])
    dropped = 0.0
    for form_id, ein, rn, amt, yr in b_rows:
        if form_id not in keep or not yr.isdigit():
            continue
        if rn and rn in org_norms and rn != norm(names.get(ein, '')):
            dropped += amt
            continue
        y = int(yr)
        cy = y + (y % 2)
        a = agg[(ein, cy)]
        a[0] += amt
        a[1] += 1
    with open(OUT, 'w', newline='') as o:
        w = csv.writer(o)
        w.writerow(['ein', 'org', 'cycle', 'spent', 'n'])
        for (ein, cy), (s, n) in agg.items():
            w.writerow([ein, names.get(ein, ''), cy, round(s), n])
    print('filings', len(latest), 'kept forms', len(keep), 'B rows', len(b_rows), 'dropped inter-527 $', round(dropped / 1e6), 'M', file=sys.stderr)


if __name__ == '__main__':
    main()
