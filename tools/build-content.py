#!/usr/bin/env python3
"""Rebuild site-content.json, the full-text index used by the navigator and search page.
Run from the repository root after editing any page:  python3 tools/build-content.py"""
import glob, json, re
from html.parser import HTMLParser
SKIP = {'search.html', 'community-thanks.html'}
class P(HTMLParser):
    def __init__(s):
        super().__init__(); s.on = 0; s.mute = 0; s.id = ''; s.h = ''; s.buf = None; s.tag = ''; s.out = []; s.title = ''
    def handle_starttag(s, t, a):
        a = dict(a)
        if t == 'main': s.on = 1
        if t in ('script', 'style', 'form', 'svg', 'nav', 'button'): s.mute += 1
        if s.on and a.get('id') and a['id'] != 'main' and t in ('section', 'article', 'h1', 'h2', 'h3', 'div', 'figure'): s.id = a['id']
        if t in ('h1', 'h2', 'h3', 'p', 'li', 'figcaption', 'title') and (s.on or t == 'title') and not s.mute:
            s.flush(); s.buf = []; s.tag = t
        if t == 'br' and s.buf is not None: s.buf.append(' ')
    def handle_endtag(s, t):
        if t in ('script', 'style', 'form', 'svg', 'nav', 'button'): s.mute = max(0, s.mute - 1)
        if t == s.tag: s.flush()
        if t == 'main': s.flush(); s.on = 0
    def handle_data(s, d):
        if s.buf is not None and not s.mute: s.buf.append(d)
    def flush(s):
        if s.buf is None: return
        x = re.sub(r'\s+', ' ', ''.join(s.buf)).replace('View full size ↗', '').strip(); t = s.tag; s.buf = None; s.tag = ''
        if not x: return
        if t == 'title': s.title = x.split('|')[0].strip()
        elif t in ('h1', 'h2', 'h3'): s.h = x
        elif len(x) >= 45: s.out.append((s.id, s.h, x))
rows, seen = [], set()
for f in sorted(glob.glob('*.html') + glob.glob('publications/*.html') + glob.glob('blog/*.html')):
    if f in SKIP: continue
    p = P(); p.feed(open(f, encoding='utf8').read()); p.flush()
    for i, h, x in p.out:
        if (f, x) in seen: continue
        seen.add((f, x)); rows.append([f + ('#' + i if i else ''), p.title, h, x])
json.dump(rows, open('site-content.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
print(len(rows), 'passages from', len({r[0].split('#')[0] for r in rows}), 'pages')
