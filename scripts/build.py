"""Outside spending before and after Citizens United (Jan 21, 2010), FEC bulk data 2000-2026.

Outputs web/data.json with, per two-year cycle:
  ie[spender type]        independent expenditures (itpas2 24E/24A) split by who spent it, nominal and 2024 dollars
  ie_cong / ie_pres       the same, congressional vs presidential races
  ec                      electioneering communications ("issue ads" naming a candidate near an election)
  cand_spend              disbursements by House + Senate candidates (weball)
  outspent                House/Senate races where outside spending exceeded what the candidates spent
  superpac                super PAC count and receipts (webk, committee type O/U/V/W)
"""
import json, os, sys
from collections import defaultdict
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CYCLES = list(range(2000, 2027, 2))
P2 = ['CMTE_ID', 'AMNDT', 'RPT', 'PGI', 'IMG', 'TP', 'ENTITY', 'NAME', 'CITY', 'STATE', 'ZIP', 'EMP', 'OCC', 'DT', 'AMT', 'OTHER_ID', 'CAND_ID',
      'TRAN_ID', 'FILE', 'MEMO_CD', 'MEMO_TXT', 'SUB_ID']
CM = ['CMTE_ID', 'NM', 'TRES', 'ST1', 'ST2', 'CITY', 'ST', 'ZIP', 'DSGN', 'TP', 'PTY', 'FREQ', 'ORG', 'CONNECTED', 'CAND_ID']
WEBALL = ['CAND_ID', 'CAND_NAME', 'CAND_ICI', 'PTY_CD', 'PTY', 'RECEIPTS', 'TRANS_FROM_AUTH', 'DISB', 'TRANS_TO_AUTH', 'COH_BOP', 'COH_COP',
          'CAND_CONTRIB', 'CAND_LOANS', 'OTHER_LOANS', 'CAND_LOAN_REPAY', 'OTHER_LOAN_REPAY', 'DEBTS', 'INDIV', 'ST', 'DIST', 'SPEC', 'PRIM',
          'RUN', 'GEN', 'GEN_PCT', 'PAC', 'PARTY_CONTRIB', 'CVG_END', 'INDIV_REFUNDS', 'CMTE_REFUNDS']
WEBK = ['CMTE_ID', 'NM', 'TP', 'DSGN', 'FREQ', 'RECEIPTS', 'TRANS_FROM_AFF', 'INDIV', 'OTHER_POL', 'CAND_CONTRIB', 'CAND_LOANS', 'TTL_LOANS',
        'DISB', 'TRANS_TO_AFF', 'INDIV_REFUNDS', 'OTHER_REFUNDS', 'CAND_LOAN_REPAY', 'LOAN_REPAY', 'COH_BOP', 'COH_COP', 'DEBTS', 'NONFED_TRANS',
        'CONTRIB_TO_OTHER', 'IE', 'PARTY_COORD', 'NONFED_SHARE', 'CVG_END']

# CPI-U annual averages (BLS series CUUR0000SA0). 2026 uses the latest annual figure available (2025) as a stand-in.
CPI = json.load(open(f'{ROOT}/raw/cpi.json'))


def rd(path, cols):
    return pd.read_csv(path, sep='|', names=cols, dtype=str, encoding='latin-1', quoting=3, index_col=False)


def spender(tp, cmte_id):
    if tp in ('X', 'Y', 'Z'):
        return 'Party committees'
    if tp in ('O', 'U', 'V', 'W'):
        return 'Super PACs'
    if tp == 'I' or str(cmte_id).startswith('C9'):
        return 'Nonprofits & other groups'
    return 'Traditional PACs'


def cycle(y):
    s = str(y)[2:]
    d = f'{ROOT}/raw/{y}'
    p = rd(f'{d}/itpas2.txt', P2)
    p['AMT'] = pd.to_numeric(p.AMT, errors='coerce').fillna(0)
    p = p[(p.MEMO_CD.fillna('') != 'X') & p.TP.isin(['24E', '24A', '24C'])]
    p = p.drop_duplicates(['CMTE_ID', 'TRAN_ID', 'CAND_ID', 'AMT', 'DT'])
    cm = rd(f'{d}/cm.txt', CM).drop_duplicates('CMTE_ID').set_index('CMTE_ID')
    p['who'] = [spender(cm.TP.get(c, ''), c) for c in p.CMTE_ID]
    # coordinated party expenditures (24C) are not independent, but they are the parties' main alternative to IEs,
    # and in 2026 the parties moved almost entirely to them. Kept as their own series; other 24C filers dropped.
    p.loc[p.TP == '24C', 'who'] = 'Party coordinated'
    p = p[(p.TP != '24C') | p.CMTE_ID.map(lambda c: cm.TP.get(c, '') in ('X', 'Y', 'Z'))]
    p['office'] = p.CAND_ID.fillna('?').str[0]
    cong = p[p.office.isin(['H', 'S'])]
    wb = rd(f'{d}/weball{s}.txt', WEBALL)
    wb['DISB'] = pd.to_numeric(wb.DISB, errors='coerce').fillna(0)
    whs = wb[wb.CAND_ID.str[0].isin(['H', 'S'])]
    # races where outside money beat candidate money: race = state + office + district (Senate: state)
    def race(cid):
        return cid[0] + cid[2:4] + (cid[4:] if False else '')
    cn = rd(f'{d}/cn.txt', ['CAND_ID', 'CAND_NAME', 'PTY', 'YR', 'ST', 'OFFICE', 'DIST', 'ICI', 'STATUS', 'PCC', 'A', 'B', 'C', 'D', 'E'])
    loc = {r.CAND_ID: (r.OFFICE, r.ST, '00' if r.OFFICE == 'S' else str(r.DIST).zfill(2)) for r in cn.itertuples()}
    for r in whs.itertuples():
        loc.setdefault(r.CAND_ID, (r.CAND_ID[0], r.ST, '00' if r.CAND_ID[0] == 'S' else str(r.DIST).zfill(2)))
    rk = lambda c: loc.get(c)
    ie_only = cong[cong.TP != '24C']
    out_by_race = ie_only.groupby(ie_only.CAND_ID.map(rk)).AMT.sum()
    cand_by_race = whs.groupby(whs.CAND_ID.map(rk)).DISB.sum()
    # only candidates whose cycle is this one (cn lists current-cycle filers); Senate seats not up still file, weball covers activity
    both = pd.DataFrame({'out': out_by_race, 'cand': cand_by_race}).fillna(0)
    both = both[both.cand + both.out > 100000]
    outspent = int((both.out > both.cand).sum())
    # super PACs
    wk = rd(f'{d}/webk{s}.txt', WEBK)
    wk['RECEIPTS'] = pd.to_numeric(wk.RECEIPTS, errors='coerce').fillna(0)
    # ActBlue and WinRed register as hybrid PACs but are payment processors for candidates: excluded
    sp = wk[wk.TP.isin(['O', 'U', 'V', 'W']) & ~wk.CMTE_ID.isin(['C00401224', 'C00694323'])]
    f = CPI['2024'] / CPI[str(min(y, 2025))]
    order = ['Party coordinated', 'Party committees', 'Traditional PACs', 'Super PACs', 'Nonprofits & other groups']
    g = lambda df: {k: round(float(df[df.who == k].AMT.sum())) for k in order}
    return dict(cycle=y, mid=y % 4 == 2, cpi_factor=round(f, 4),
                ie=g(p), ie_cong=g(cong), ie_pres=g(p[p.office == 'P']),
                cand_spend=round(float(whs.DISB.sum())), outspent=outspent, races=int(len(both)),
                superpac_n=int((sp.RECEIPTS > 0).sum()), superpac_receipts=round(float(sp.RECEIPTS.sum())),
                top=[dict(name=cm.NM.get(c, c), who=spender(cm.TP.get(c, ''), c), amt=round(float(a)))
                     for c, a in p[p.TP != '24C'].groupby('CMTE_ID').AMT.sum().sort_values(ascending=False).head(5).items()])


def electioneering():
    e = pd.read_csv(f'{ROOT}/raw/electioneering.csv', dtype=str, skipinitialspace=True)
    e.columns = [c.strip().replace(' ', '') for c in e.columns]
    for c in e.columns:
        e[c] = e[c].str.strip()
    e['amt'] = pd.to_numeric(e.TOTAL_DISBURSEMENTS_THIS_STMT, errors='coerce').fillna(0)
    e['dist'] = pd.to_datetime(e.PUBLIC_DISTRIBUTION_DT, format='%d-%b-%y', errors='coerce')
    e['recv'] = pd.to_datetime(e.RECEIPT_DT, format='%d-%b-%y', errors='coerce')
    # an amended statement replaces the original for the same filer + coverage period + distribution date
    e = e.sort_values('recv').drop_duplicates(['FILER_ID', 'BEG_CVG_DT', 'END_CVG_DT', 'PUBLIC_DISTRIBUTION_DT'], keep='last')
    # two 2016 statements are clearly misfiled ($100M from a private individual, $45M from an unrelated services LLC):
    # together 20x every other 2016 filing. Excluded.
    e = e[~e.FILER_NAME.isin(['DAVIS MARIE', 'CAPE FOX PROFESSIONAL SERVICE AGENCY LLC'])]
    y = e.dist.dt.year
    e['cycle'] = y + (y % 2)
    return {int(k): round(float(v)) for k, v in e.groupby('cycle').amt.sum().items() if 2000 <= k <= 2026}


def irs527():
    sys.path.insert(0, f'{ROOT}/scripts')
    from irs527_classify import classify
    d = pd.read_csv(f'{ROOT}/raw/irs527_by_org.csv')
    d['k'] = d.org.map(classify)
    out = {}
    for cy, g in d.groupby('cycle'):
        f = g[g.k == 'federal'].sort_values('spent', ascending=False)
        out[int(cy)] = dict(fed=round(float(f.spent.sum())), mixed=round(float(g[g.k == 'mixed'].spent.sum())),
                            top=[dict(name=o, amt=int(a)) for o, a in zip(f.org, f.spent)][:6])
    return out


if __name__ == '__main__':
    rows = [cycle(y) for y in CYCLES]
    irs = irs527()
    for r in rows:
        x = irs.get(r['cycle'], dict(fed=0, mixed=0, top=[]))
        r['irs527'], r['irs527_mixed'], r['irs527_top'] = x['fed'], x['mixed'], x['top']
    ec = electioneering()
    for r in rows:
        r['ec'] = ec.get(r['cycle'], 0)
    json.dump(dict(cycles=rows, cpi=CPI), open(f'{ROOT}/web/data.json', 'w'), separators=(',', ':'))
    for r in rows:
        t = sum(r['ie'].values())
        print(r['cycle'], f"IE ${t/1e6:7.0f}M  cong ${sum(r['ie_cong'].values())/1e6:6.0f}M  EC ${r['ec']/1e6:5.0f}M  cand ${r['cand_spend']/1e6:6.0f}M  outspent {r['outspent']:3d}/{r['races']}  SPAC n={r['superpac_n']} ${r['superpac_receipts']/1e6:.0f}M",
              {k: round(v / 1e6) for k, v in r['ie'].items()}, '|', r['top'][0]['name'][:30])
