#!/usr/bin/env python3
"""sync-header.py — keep the header, language switch and theme button identical on every bulatapps site.

    python3 sync-header.py            # all sites
    python3 sync-header.py midiboard  # one site
    python3 sync-header.py --check    # report drift, change nothing

Source of truth: bh.css, bh.js, head.html in this folder + the SITES table below (nav labels per language).
It writes into each project's site/ (the source the publish scripts mirror), never into a -site mirror.
For each page it: rewrites <header>, puts hreflang alternates + the head script + /bh.css in <head>,
loads /bh.js, and once per site turns the stylesheet's prefers-color-scheme blocks into ones the
theme button can override. Pages are paired by path: EN `x.html` <-> TR `tr/x.html` (Kırışalım is the
other way round: TR at the root, EN under /en/).
"""
import os, re, sys, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
DEV = os.path.expanduser('~/Desktop/development')

def img(src): return f'<img src="{src}" alt="">'

SITES = {
 'hub': dict(dir='Web Development/safabulat.github.io', host='bulatapps.com', name='Safa&nbsp;Bulat', root='en',
     mark=img('/favicon.svg'), hub=False,
     nav={'en': [('#midiboard','Midiboard'),('#crossleaf','Crossleaf'),('#kirisalim','HouseSplit'),('#desk','Desk toys'),
                 ('#open-source','Open source'),('#how','How I build'),('#contact','Contact')],
          'tr': [('#midiboard','Midiboard'),('#crossleaf','Crossleaf'),('#kirisalim','Kırışalım'),('#desk','Masaüstü oyuncakları'),
                 ('#open-source','Açık kaynak'),('#how','Nasıl çalışıyorum'),('#contact','İletişim')]}),
 'midiboard': dict(dir='Mobile/midiboard/site', host='midiboard.bulatapps.com', name='Midiboard', root='en',
     mark='<svg class="mark" viewBox="0 0 100 100" aria-hidden="true"><rect x="8" y="8" width="38" height="38" rx="10" fill="#e14cc4"/><rect x="54" y="8" width="38" height="38" rx="10" fill="#f0a02c"/><rect x="8" y="54" width="38" height="38" rx="10" fill="#33bff0"/><rect x="54" y="54" width="38" height="38" rx="10" fill="#2fdd9b"/></svg>',
     nav={'en': [('#build','Build it'),('#play','Play it'),('#rig','Your rig'),('#pricing','Pricing'),('support.html','Support')],
          'tr': [('#build','Kur'),('#play','Çal'),('#rig','Bağlan'),('#pricing','Fiyat'),('support.html','Destek')]}),
 'crossleaf': dict(dir='Mobile/crossleaf/site', host='crossleaf.bulatapps.com', name='Crossleaf', root='en',
     mark=img('/img/appicon.png'),
     nav={'en': [('#how','How it works'),('#for',"Who it's for"),('#pricing','Pricing'),('#faq','FAQ'),('support.html','Support')],
          'tr': [('#how','Nasıl çalışır'),('#for','Kimler için'),('#pricing','Fiyat'),('#faq','SSS'),('support.html','Destek')]}),
 'kirisalim': dict(dir='Mobile/kirisalim/site', host='kirisalim.bulatapps.com', name={'tr':'Kırışalım','en':'HouseSplit'}, root='tr',
     mark=img('/img/icon.png'), skip=['404.html','app/index.html','app/r/index.html'],
     nav={'tr': [('#features','Neler yapar'),('#fiyat','Fiyat'),('support.html','Destek'),('privacy.html','Gizlilik')],
          'en': [('#features','Features'),('#pricing','Pricing'),('support.html','Support'),('privacy.html','Privacy')]}),
 'deskestra': dict(dir='Apps/floating-piano/site', host='deskestra.bulatapps.com', name='Deskestra', root='en',
     mark='<svg class="mark" viewBox="0 0 100 100" aria-hidden="true"><mask id="dm"><rect width="100" height="100" fill="#000"/><rect x="10.5" y="36" width="11" height="24" rx="5.5" fill="#fff"/><rect x="27.5" y="22" width="11" height="38" rx="5.5" fill="#fff"/><rect x="44.5" y="8" width="11" height="52" rx="5.5" fill="#fff"/><rect x="61.5" y="28" width="11" height="32" rx="5.5" fill="#fff"/><rect x="78.5" y="40" width="11" height="20" rx="5.5" fill="#fff"/><rect x="6" y="68" width="88" height="27" rx="4" fill="#fff"/><rect x="20.1" y="68" width="7" height="16" rx="2" fill="#000"/><rect x="37.7" y="68" width="7" height="16" rx="2" fill="#000"/><rect x="55.3" y="68" width="7" height="16" rx="2" fill="#000"/><rect x="72.9" y="68" width="7" height="16" rx="2" fill="#000"/></mask><rect width="100" height="100" fill="currentColor" mask="url(#dm)"/></svg>',
     nav={'en': [('#instruments','Instruments'),('#price','Price'),('support.html','Support')],
          'tr': [('#instruments','Enstrümanlar'),('#price','Fiyat'),('support.html','Destek')]}),
 'kickkick': dict(dir='Apps/deskick/site', host='kickkick.bulatapps.com', name='Kick Kick', root='en', mark=img('/img/appicon.png'),
     nav={'en': [('#how','How it plays'),('#price','Price'),('support.html','Support')],
          'tr': [('#how','Nasıl oynanır'),('#price','Fiyat'),('support.html','Destek')]}),
 'hoophoop': dict(dir='Apps/hooper/site', host='hoophoop.bulatapps.com', name='Hoop Hoop', root='en', mark=img('/img/appicon.png'),
     nav={'en': [('#how','How it plays'),('#price','Price'),('support.html','Support')],
          'tr': [('#how','Nasıl oynanır'),('#price','Fiyat'),('support.html','Destek')]}),
}

THEME_BTN = ('<button class="ctl theme-btn" type="button" aria-label="{l}" title="{l}">'
 '<svg class="sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>'
 '<svg class="moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg></button>')
THEME_LABEL = {'en': 'Switch light / dark', 'tr': 'Açık / koyu tema'}

def other(l): return 'tr' if l == 'en' else 'en'

def url_for(site, lang, rel):
    """Root-relative URL of page `rel` (path inside its language folder, e.g. 'support.html', 'index.html')."""
    pre = '/' if lang == site['root'] else f'/{lang}/'
    return pre + ('' if rel == 'index.html' else rel)

def header(site, lang, rel, paired=True):
    home = url_for(site, lang, 'index.html')
    name = site['name'][lang] if isinstance(site['name'], dict) else site['name']
    links = []
    for href, label in site['nav'][lang]:
        h = home + href if href.startswith('#') else url_for(site, lang, href)
        links.append(f'<a href="{h}">{label}</a>')
    sw = []
    for l in ('tr', 'en'):
        cur = ' aria-current="true"' if l == lang else ''
        if l != lang and not paired:
            sw.append(f'<a aria-disabled="true" title="{"Bu sayfa yalnız Türkçe" if lang == "tr" else "This page is in English only"}">{l.upper()}</a>'); continue
        sw.append(f'<a href="{url_for(site, l, rel)}" hreflang="{l}" lang="{l}" data-lang="{l}"{cur}>{l.upper()}</a>')
    hub = ''
    if site.get('hub', True):
        hub = f'<a class="hub" href="https://bulatapps.com/{"tr/" if lang == "tr" else ""}">bulatapps.com</a>'
    return ('<header class="bh"><div class="wrap">'
            f'<a class="wordmark" href="{home}">{site["mark"]}{name}</a>'
            f'<nav>{"".join(links)}</nav>'
            f'<div class="tools">{hub}<div class="ctl langsw" role="group" aria-label="{"Dil" if lang == "tr" else "Language"}">{"".join(sw)}</div>'
            f'{THEME_BTN.format(l=THEME_LABEL[lang])}</div>'
            '</div></header>')

OLD_SCRIPTS = [
    re.compile(r"<script>try\{var t=localStorage\.getItem\('theme'\).*?</script>\n?"),
    re.compile(r"<script>try\{if\(!localStorage\.getItem\('lang'\).*?</script>\n?"),
    re.compile(r"<script>document\.querySelectorAll\('\[data-lang\]'\).*?</script>\n?", re.S),
    re.compile(r"<script>\s*document\.querySelectorAll\('\[data-lang\]'\).*?</script>\n?", re.S),
    re.compile(r'<script>!function\(\)\{var d=document\.documentElement,g=.*?</script>\n?'),
    re.compile(r'<script src="/bh\.js" defer></script>\n?'),
    re.compile(r'<link rel="stylesheet" href="/bh\.css">\n?'),
    re.compile(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*">\n?'),
]
HEAD_JS = open(os.path.join(HERE, 'head.html')).read().strip()

def page(site, path, lang, rel, check):
    s = open(path, encoding='utf-8').read()
    root = os.path.join(DEV, site['dir'])
    twin = os.path.join(root, url_for(site, other(lang), rel).lstrip('/') or 'index.html')
    if twin.endswith('/'): twin += 'index.html'
    paired = os.path.exists(twin)
    o = s
    for rx in OLD_SCRIPTS: s = rx.sub('', s)
    s = re.sub(r'<html lang="[^"]*"', f'<html lang="{lang}"', s, count=1)
    host = site['host']
    langs = ('en', 'tr') if paired else (lang,)
    alts = ''.join(f'<link rel="alternate" hreflang="{l}" href="https://{host}{url_for(site, l, rel)}">\n' for l in langs)
    if paired: alts += f'<link rel="alternate" hreflang="x-default" href="https://{host}{url_for(site, "en", rel)}">\n'
    block = alts + HEAD_JS + '\n<link rel="stylesheet" href="/bh.css">\n'
    # after the last stylesheet link (so bh.css wins), else before </head>
    m = list(re.finditer(r'<link rel="stylesheet"[^>]*>\n?', s))
    if m:
        e = m[-1].end(); s = s[:e] + ('' if s[e-1] == '\n' else '\n') + block + s[e:]
    else:
        s = s.replace('</head>', block + '</head>', 1)
    s, n = re.subn(r'<header\b.*?</header>', lambda _: header(site, lang, rel, paired), s, count=1, flags=re.S)
    if not n: print(f'  ! no <header> in {path}')
    s = s.replace('</body>', '<script src="/bh.js" defer></script>\n</body>', 1)
    if s != o:
        print(('  ~ ' if check else '  ✓ ') + os.path.relpath(path, DEV))
        if not check: open(path, 'w', encoding='utf-8').write(s)
    return s != o

# ── stylesheet: make prefers-color-scheme blocks overridable by data-theme ────────────────────────────
def blocks(body):
    """Split a CSS body into (selector, declarations) rules; nested @media inside is not expected."""
    out = []; i = 0
    while True:
        j = body.find('{', i)
        if j < 0: break
        k = body.find('}', j)
        out.append((body[i:j].strip(), body[j+1:k].strip())); i = k + 1
    return out

def scope(sel, pre):
    parts = []
    for p in sel.split(','):
        p = re.sub(r'/\*.*?\*/', '', p, flags=re.S).strip()
        parts.append(pre + p[len(':root'):] if p.startswith(':root') else f'{pre} {p}')
    return ', '.join(parts)

def theme_css(css):
    if 'data-theme' in css: return css   # already converted (or hand-written like the hub)
    out = ''; i = 0
    rx = re.compile(r'@media\s*\(prefers-color-scheme:\s*(light|dark)\)\s*\{')
    while True:
        m = rx.search(css, i)
        if not m: out += css[i:]; break
        depth = 1; k = m.end()
        while depth:
            if css[k] == '{': depth += 1
            elif css[k] == '}': depth -= 1
            k += 1
        mode = m.group(1); body = css[m.end():k-1]
        rules = blocks(body)
        forced = '\n'.join(f'{scope(s, f":root[data-theme=\"{mode}\"]")} {{ {d} }}' for s, d in rules)
        sysm = '\n'.join(f'    {scope(s, f":root:not([data-theme=\"{other_mode(mode)}\"])")} {{ {d} }}' for s, d in rules)
        out += css[i:m.start()] + f'/* {mode}: picked with the header button, or from the system when nothing is picked */\n{forced}\n@media (prefers-color-scheme: {mode}) {{\n{sysm}\n}}'
        i = k
    return out

def other_mode(m): return 'dark' if m == 'light' else 'light'

def run(key, check):
    site = SITES[key]; root = os.path.join(DEV, site['dir'])
    print(f'· {key}')
    for f in ('bh.css', 'bh.js'):
        src = os.path.join(HERE, f); dst = os.path.join(root, f)
        if not os.path.exists(dst) or open(src).read() != open(dst).read():
            print(('  ~ ' if check else '  ✓ ') + f)
            if not check: shutil.copy(src, dst)
    css = os.path.join(root, 'style.css'); c = open(css).read(); c2 = theme_css(c)
    if c2 != c:
        print(('  ~ ' if check else '  ✓ ') + 'style.css (theme blocks)')
        if not check: open(css, 'w').write(c2)
    alt = other(site['root'])
    for d, _, fs in os.walk(root):
        if '.git' in d.split(os.sep): continue
        for f in sorted(fs):
            if not f.endswith('.html'): continue
            p = os.path.join(d, f); r = os.path.relpath(p, root)
            if r in site.get('skip', []): continue
            if r.startswith(alt + '/'): lang, rel = alt, r[len(alt)+1:]
            else: lang, rel = site['root'], r
            if '/' in rel: continue
            page(site, p, lang, rel, check)

if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('-')]; check = '--check' in sys.argv
    for k in (args or SITES): run(k, check)
