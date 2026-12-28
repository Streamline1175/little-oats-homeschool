"""Writes the same menu and footer into every page. Change them here, then run:  python3 scripts/site_shell.py

Each page keeps a pair of comments around its menu and its footer, and only what is between them is rewritten.
Link home as "/", never "index.html": on Android the Co-op app opens every address that starts with /i.
Pages without a menu (404, thank-you and the ones that only send visitors on) are left alone.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STYLES = '<link rel="stylesheet" href="css/layout.css?v=20261226e" />'
SCRIPT = 'js/site.js?v=20261226a'

RECORDS = [('daily-work-tracker', 'tracker', 'Daily Work Tracker', 'Work, attendance and report cards'),
           ('little-oat-books', 'books', 'Little Oat Books', 'A reading log for every child'),
           ('star-chart', 'star', 'Star Chart', 'Stars for good habits')]
PRACTICE = [('little-oat-phonics', 'reading', 'Little Oat Reading', 'Phonics, kindergarten to 5th grade'),
            ('little-oat-math', 'math', 'Little Oat Math', 'Pre-K to 6th grade'),
            ('little-oat-grammar', 'grammar', 'Little Oat Grammar', 'Pre-K to 6th grade'),
            ('little-oat-writing', 'writing', 'Little Oat Writing', 'Handwriting worksheets to print'),
            ('little-oat-spanish', 'spanish', 'Little Oat Spanish', 'Coming soon')]
TOGETHER = [('coop-connect', 'coop', 'Co-op Connect', 'Run your co-op from one place'),
            ('my-home-garden', 'garden', 'My Home Garden', 'Coming soon')]
GROUPS = [('Keep records', RECORDS), ('Practice and learn', PRACTICE), ('Together and at home', TOGETHER)]
GUIDES = {'blog', 'texas-standards', 'how-to-homeschool-kindergarten', 'homeschool-record-keeping',
          'blog-welcome', 'blog-daily-work-tracker', 'blog-apps-work-together'}

FOOTER = [
    ('OatSmart', [('oatsmart.html#tour', 'What is inside'), ('oatsmart.html#download', 'Download'), ('pricing.html', 'Plans and prices')]),
    ('Phone apps', [('/#records', 'Keep records'), ('/#practice', 'Practice and learn'),
                    ('/#co-op', 'Run a co-op'), ('software.html', 'All the apps')]),
    ('Free help', [('free-homeschool-printables.html', 'Printables'), ('texas-standards.html', 'Homeschooling in Texas'),
                   ('blog.html', 'All guides'), ('curriculum.html', 'About our curriculum')]),
    ('Help', [('mailto:support@littleoatlearners.com', 'Contact us'), ('oatsmart.html#key', 'Get my key again'),
              ('oatsmart.html#cancel', 'Cancel a plan'), ('policies.html#privacy', 'Privacy'),
              ('policies.html#terms', 'Terms of use'), ('policies.html#disclaimers', 'Disclaimers')]),
]

LOGO = ('<a class="lh-logo" href="/"><picture><source srcset="assets/web/logo-wide-dark.webp" media="(prefers-color-scheme: dark)" />'
        '<img src="assets/web/logo-wide.webp" alt="Little Oat Learners, home" width="516" height="168" /></picture></a>')
CARET = ('<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" '
         'stroke-linejoin="round" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg>')
BARS = ('<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" '
        'aria-hidden="true"><path class="bars" d="M4 7h16M4 12h16M4 17h16"/><path class="x" d="M6 6l12 12M18 6L6 18"/></svg>')


def menu(page):
    here = lambda is_it: ' aria-current="page"' if is_it else ''
    app_pages = {a[0] for _, apps in GROUPS for a in apps} | {'software'}
    groups = '\n'.join(
        f'        <div><p>{name}</p>\n' + '\n'.join(
            f'          <a class="lh-app" href="{a}.html"{here(a == page)}><img src="assets/web/icons/{icon}.webp" alt="" width="224" height="224" loading="lazy" />'
            f'<span><b>{title}</b><small>{what}</small></span></a>' for a, icon, title, what in apps)
        + ('\n          <a class="lh-all" href="software.html">See all the apps</a>' if name == GROUPS[-1][0] else '') + '\n        </div>'
        for name, apps in GROUPS)
    return f'''<header class="lh">
  <div class="lh-in lh-bar">
    {LOGO}
    <button type="button" class="lh-menu" aria-expanded="false" aria-controls="lh-nav">{BARS}Menu</button>
    <nav class="lh-nav" id="lh-nav" aria-label="Main">
      <a href="oatsmart.html"{here(page == 'oatsmart')}>OatSmart</a>
      <button type="button" class="lh-apps{' is-here' if page in app_pages else ''}" aria-expanded="false" aria-controls="lh-panel">Phone apps{CARET}</button>
      <div class="lh-panel" id="lh-panel"><div class="lh-in lh-groups">
{groups}
      </div></div>
      <a href="pricing.html"{here(page == 'pricing')}>Pricing</a>
      <a href="free-homeschool-printables.html"{here(page == 'free-homeschool-printables')}>Free printables</a>
      <a href="blog.html"{here(page == 'blog') or (' aria-current="true"' if page in GUIDES else '')}>Guides</a>
      <a class="lh-try" href="oatsmart.html#download">Try OatSmart free</a>
    </nav>
  </div>
</header>'''


def footer():
    columns = '\n'.join(f'    <div><h2>{name}</h2>' + ''.join(f'<a href="{to}">{words}</a>' for to, words in links) + '</div>' for name, links in FOOTER)
    return f'''<footer class="lh-foot">
  <div class="lh-in lh-cols">
    <div>{LOGO}<p>Homeschool tools, made by a homeschool mom.</p></div>
{columns}
  </div>
  <div class="lh-in lh-legal">© 2026 Little Oat LLC. All rights reserved.</div>
</footer>'''


def between(name, inside):
    return f'<!-- {name}: from scripts/site_shell.py -->\n{inside}\n<!-- end {name} -->'


def main():
    done = 0
    for path in sorted(ROOT.glob('*.html')):
        s = old = path.read_text()
        for name, inside in (('menu', menu(path.stem)), ('footer', footer())):
            s = re.sub(rf'<!-- {name}: from .*?<!-- end {name} -->', lambda _: between(name, inside), s, flags=re.S)
        if '<!-- menu: from' not in s:
            continue
        s = re.sub(r'<link rel="stylesheet" href="css/layout\.css[^>]*>', STYLES, s)
        s = re.sub(r'js/site\.js(\?v=\w+)?', SCRIPT, s)
        done += 1
        if s != old:
            path.write_text(s)
    print(f'{done} pages have the same menu and footer')


if __name__ == '__main__':
    main()
