# Outside spending before and after Citizens United

**[View the interactive chart](https://petercaprio.github.io/PoliticalSpendAnalysis/web/)** · [PDF version](outside-spending-citizens-united.pdf)

[![Outside spending by cycle, 2000–2026](docs/chart.png)](https://petercaprio.github.io/PoliticalSpendAnalysis/web/)

Federal outside spending (money spent to elect or defeat candidates by anyone other than the candidates' campaigns), 2000 to 2026, from FEC and IRS filings. In 2024 dollars it rose from $913M in 2008 to $4.52B in 2024, and super PACs and nonprofits went from 3% of it to 92%. `web/index.html` is self-contained and also works opened straight from disk.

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
python3 scripts/page.py           # inline data.json into web/index.html
```

Run from any directory; the scripts find the repo from their own location. Needs Python 3 with pandas. `build.py` takes about a minute; `irs527.py` streams the 3 GB IRS file and takes longer.

Small derived inputs (`raw/cpi.json`, `raw/irs527_by_org.csv`, `raw/electioneering.csv`) are committed so `build.py` only needs the FEC bulk files.

## Sources

- FEC bulk data: https://www.fec.gov/data/browse-data/?tab=bulk-data
- IRS Political Organization Filing and Disclosure: https://forms.irs.gov/app/pod/dataDownload/dataDownload
- BLS CPI-U (CUUR0000SA0)


