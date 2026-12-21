"""Hand classification of IRS-reporting 527 groups by whether their spending targeted federal elections.
FEDERAL: groups whose documented purpose was federal races (presidential/Senate/House ads, federal voter drives).
MIXED: national groups that spent on both federal and state races (mostly union funds); reported as an upper bound only.
Everything else (governors', attorneys-general and legislative associations, state groups, ActBlue's non-federal
accounts) is state/local and excluded. Matching is by organization name, case-insensitive.
"""
import re
FEDERAL = [
    r'^america coming together', r'^media fund', r'^progress for america voter fund', r'^swift boat veterans',
    r'^moveon\.?org voter fund', r'^citizens for a strong senate', r'^club for growth\.net', r'^citizens club for growth',
    r'^new democrat network', r'^voices for working families', r'sierra club voter education fund', r'^lcv political engagement fund',
    r'^and for the sake of the kids', r'^economic freedom fund', r'^september fund', r'^the fund for america', r'^patriot majority',
    r'^rightchange\.com', r'^new day for america', r'^our american revival', r'^texans for truth', r'^win back respect',
    r'^softer voices', r'^the real truth about obama', r'^grassroots democrats', r'^majority action', r'^campaign money watch',
    r'^american leadership project', r'^the november fund',
]
MIXED = [
    r'^service employees international union political ed', r'^afscme working families fund', r'^america votes',
    r"^emily'?s list non-federal", r'^college republican national committee', r'^the presidential coalition',
    r'^american solutions for winning the future', r'^ibew pac educational fund', r'^1199 seiu nonfederal', r'^afl-cio cope - treasury',
    r'^aft solidarity', r'^laborers political league', r'^unite here tip', r'^change to win', r'^progressive majority',
    r'^united association political issues', r'^national association of realtors fund', r'^afscme people - non-federal',
    r'^nea fund for children', r'^ufcw active ballot club education', r'^hotel employees restaurant employees international union tip',
    r'^smart political education league', r'^ironworkers political education fund', r'^iaff firepac educational',
]
# fundraising conduits that pass money to the groups above: never counted (their spending is the others')
CONDUIT = [r'^joint victory campaign']
_f = [re.compile(p, re.I) for p in FEDERAL]
_m = [re.compile(p, re.I) for p in MIXED]
_c = [re.compile(p, re.I) for p in CONDUIT]

def classify(name):
    n = (name or '').strip()
    if any(r.search(n) for r in _c):
        return 'conduit'
    if any(r.search(n) for r in _f):
        return 'federal'
    if any(r.search(n) for r in _m):
        return 'mixed'
    return 'state'
