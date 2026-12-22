"""Inline web/data.json into web/template.html, writing the self-contained web/index.html."""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
t = open(f'{ROOT}/web/template.html').read()
d = open(f'{ROOT}/web/data.json').read().replace('</', '<\\/')
open(f'{ROOT}/web/index.html', 'w').write(t.replace('__DATA__', d))
print('wrote web/index.html')
