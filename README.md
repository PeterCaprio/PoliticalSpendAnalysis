# Outside spending before and after Citizens United

Federal outside spending (money spent to elect or defeat candidates by anyone other than the candidates' campaigns), 2000 to 2026, from FEC and IRS filings. Open `web/index.html` in a browser; it is self-contained.

## What is counted

- **FEC independent expenditures** (Schedule E, `itpas2` transaction types 24E/24A), split by spender: super PACs (incl. hybrids; ActBlue and WinRed excluded), nonprofits and other Form 5 filers, traditional PACs, and party committees.
- **Party coordinated spending** (24C from party committees), shown separately. In 2026 the parties reported no independent spending and moved to coordinated spending.
- **Electioneering communications** (pre-2010 "issue ads"), deduplicated by filer, coverage period and distribution date.
- **527 groups reported only to the IRS** (Form 8872 Schedule B) for groups judged to be aimed at federal races (`scripts/irs527_classify.py`). This is a hand classification; union and mixed state/federal funds are excluded from the chart.

Dollars are adjusted to 2024 using the BLS CPI-U annual average.

## Reproduce

```bash
scripts/fetch.sh                  # raw FEC + IRS files into raw/
python3 scripts/irs527.py         # IRS full data file -> raw/irs527_by_org.csv
python3 scripts/build.py          # -> web/data.json
```

Then inline the data into the page:

```bash
python3 -c "s=open('web/template.html').read();d=open('web/data.json').read().replace('</','<\\\\/');open('web/index.html','w').write(s.replace('__DATA__',d))"
```

Small derived inputs (`raw/cpi.json`, `raw/irs527_by_org.csv`, `raw/electioneering.csv`) are committed so `build.py` only needs the FEC bulk files.

## Sources

- FEC bulk data: https://www.fec.gov/data/browse-data/?tab=bulk-data
- IRS Political Organization Filing and Disclosure: https://forms.irs.gov/app/pod/dataDownload/dataDownload
- BLS CPI-U (CUUR0000SA0)


