#!/usr/bin/env bash
# Downloads the raw inputs into raw/ (about 4.4 GB unzipped). Run from the repo root.
set -euo pipefail
B=https://cg-519a459a-0ea3-42c2-b7bc-fa1143481f74.s3-us-gov-west-1.amazonaws.com/bulk-downloads
for y in 2000 2002 2004 2006 2008 2010 2012 2014 2016 2018 2020 2022 2024 2026; do
  s=${y:2}; d=raw/$y; mkdir -p "$d"
  for f in pas2 cm cn weball webk; do
    [ -f "$d/$f$s.zip" ] || curl -sfL -o "$d/$f$s.zip" "$B/$y/$f$s.zip"
    unzip -oq "$d/$f$s.zip" -d "$d"
  done
done
# IRS Political Organization Filing and Disclosure, full data file (~3 GB unzipped)
mkdir -p raw/irs
[ -f raw/irs/full.zip ] || curl -sfL -o raw/irs/full.zip https://forms.irs.gov/app/pod/dataDownload/fullData
unzip -oq raw/irs/full.zip -d raw/irs
echo "Also download the electioneering communications CSV from https://www.fec.gov/data/browse-data/?tab=bulk-data to raw/electioneering.csv"
