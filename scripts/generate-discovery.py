"""Regenerate machine-readable site content from the public HTML. No dependencies."""
from html.parser import HTMLParser
from html import unescape
from pathlib import Path
import re
from xml.sax.saxutils import escape
ROOT = Path(__file__).resolve().parent.parent
BASE = 'https://schardtindustries.com/'
EXCLUDED = {'thank-you.html', 'application-thank-you.html'}
class Content(HTMLParser):
    void = {'img', 'br', 'hr', 'input', 'meta', 'link', 'source', 'wbr'}
    def __init__(self):
        super().__init__()
        self.inside = False
        self.stack = []
        self.parts = []
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'main':
            self.inside = True
        if not self.inside:
            return
        skip = (bool(self.stack and self.stack[-1][1]) or
                tag in ('script', 'style', 'form', 'dialog') or
                attrs.get('aria-hidden') == 'true' or 'hidden' in attrs)
        href = None
        if not skip:
            if tag in ('h1', 'h2', 'h3'):
                self.parts.append('\n\n' + '#' * int(tag[1]) + ' ')
            elif tag in ('p', 'article', 'section', 'div', 'ul', 'ol'):
                self.parts.append('\n\n')
            elif tag == 'li':
                self.parts.append('\n- ')
            elif tag == 'br':
                self.parts.append(' ')
            elif tag == 'a':
                href = attrs.get('href')
                if href:
                    href = href if ':' in href else BASE + href
                    self.parts.append('')
        if tag not in self.void:
            self.stack.append((tag, skip, href))
    def handle_endtag(self, tag):
        if not self.inside or not self.stack:
            return
        if tag in self.void:
            return
        _, skip, href = self.stack.pop()
        if not skip:
            if tag == 'a' and href:
                self.parts.append('\n\n[Open page](' + href + ')\n\n')
            elif tag in ('p', 'h1', 'h2', 'h3', 'article', 'section'):
                self.parts.append('\n\n')
            elif tag == 'span':
                self.parts.append(' ')
        if tag == 'main':
            self.inside = False
    def handle_data(self, data):
        if self.inside and not (self.stack and self.stack[-1][1]):
            self.parts.append(re.sub(r'\s+', ' ', data))
pages = []
for path in sorted(ROOT.glob('*.html')):
    html = path.read_text()
    # One skip link per page, including the careers page's previous inline link.
    seen = [False]
    def skip_link(match):
        if seen[0]: return ''
        seen[0] = True; return match.group()
    html = re.sub(r'<a class="skip-link"[^>]*>.*?</a>', skip_link, html)
    html = re.sub(r'<link rel="alternate" type="text/plain" href="llms.txt"[^>]*>', '<link rel="describedby" href="llms.txt" type="text/plain">', html)
    author = '<link rel="author" href="humans.txt" type="text/plain">'
    if author not in html:
        html = html.replace('</head>', author + '\n</head>')
    if path.name in EXCLUDED:
        if 'name="robots"' not in html: html = html.replace('</head>', '<meta name="robots" content="noindex, follow">\n</head>')
        path.write_text(html); continue
    parser = Content(); parser.feed(html)
    content = re.sub(r'\n[ \t]+','\n',''.join(parser.parts))
    content = re.sub(r'\n{3,}', '\n\n', content).strip()
    content = '\n'.join(line.rstrip() for line in content.splitlines())
    md = path.with_suffix('.md')
    # Contact details remain explicit even though the submission form is omitted.
    if path.name == 'contact.html': content += '\n\nEmail: matthewschardt@schardtindustries.com\n\nPhone: +1 412 720 7144\n\nRequest a quote using the form at ' + BASE + path.name
    md.write_text(content + '\n')
    link = f'<link rel="alternate" type="text/markdown" href="{md.name}">'
    if link not in html: html = html.replace('</head>', link + '\n</head>')
    path.write_text(html)
    title = unescape(re.search(r'<title>(.*?)</title>', html).group(1))
    desc = re.search(r'<meta\s+name="description"\s+content="([^"]*)"', html)
    pages.append((path.name, md.name, title, unescape(desc.group(1)) if desc else '', content))
intro = '''# Schardt Industries

> Schardt Industries designs and develops custom operational software, internal tools, web platforms, and mobile applications. Founded by Matthew Schardt.

Base URL: https://schardtindustries.com/

Contact: matthewschardt@schardtindustries.com | +1 412 720 7144.
Project scope, pricing, and timelines are established through direct consultation. Product platforms and release status vary; consult the individual product pages for current details.

## Company and services
'''
products = '\n## Products and client tools\n'
for page,md,title,desc,_ in pages:
    entry = f'- [{title}]({BASE}{md}): {desc}\n'
    if page in ('index.html','services.html','about.html','contact.html','careers.html','tap.html'): intro += entry
    else: products += entry
index = intro + products + """
## Site information
- [People and credits](https://schardtindustries.com/humans.txt): Company founder, public contact details, and website technologies.
- [AI discovery](https://schardtindustries.com/ai.txt): Pointers to the machine-readable site content.
- [Crawler directives](https://schardtindustries.com/robots.txt): Public crawling configuration and sitemap location.
- [Security contact](https://schardtindustries.com/.well-known/security.txt): Where to report a security concern.
- [XML sitemap](https://schardtindustries.com/sitemap.xml): Public website URLs.
"""
(ROOT/'llms.txt').write_text(index)
(ROOT/'llm.txt').write_text(index)
(ROOT/'ai.txt').write_text('# Schardt Industries — AI discovery\n\nThis file provides informational discovery links. It does not define crawler access or licensing terms.\n\nWebsite: '+BASE+'\nCompany and content index: '+BASE+'llms.txt\nExpanded text: '+BASE+'llms-full.txt\nCrawler directives: '+BASE+'robots.txt\nSitemap: '+BASE+'sitemap.xml\nPeople and credits: '+BASE+'humans.txt\nSecurity contact: '+BASE+'.well-known/security.txt\n\nContact: matthewschardt@schardtindustries.com\n')
(ROOT/'llms-full.txt').write_text(index+'\n\n'+'\n\n---\n\n'.join(c for *_,c in pages))
(ROOT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('  <url><loc>'+escape(BASE+('' if p=='index.html' else p))+'</loc></url>\n' for p,*_ in pages)+'</urlset>\n')
print(f'Generated discovery content for {len(pages)} public pages.')

# Credits use only the founder and contact information already published on the site.
humans = """/* TEAM */
Company: Schardt Industries
Founder and Software Developer: Matthew Schardt
Contact: matthewschardt@schardtindustries.com
Phone: +1 412 720 7144
Website: https://schardtindustries.com/
GitHub: https://github.com/SchardtIndustries
LinkedIn: https://www.linkedin.com/in/matthew-schardt/

/* SITE */
Language: English
Standards: HTML5, CSS, JavaScript
Typography: Inter, with system sans-serif fallbacks
Hosting: Netlify
Source control: Git
Brand: Graphite black, metallic silver, and red

/* PRODUCTS */
DestrierOS: Web live and accepting clients; kiosks ship-ready; telematics devices in stock; mobile and desktop in internal alpha UAT.
Recovery Companion™: Mobile recovery support application.
KWS Employee Portal: Client workforce and operational tools.
Simon Scheduler: Family scheduling and shared chores.
Ledger Calendar: Free, open-source personal budgeting for Ubuntu.

/* DISCOVERY */
AI index: https://schardtindustries.com/llms.txt
Crawler directives: https://schardtindustries.com/robots.txt
Security contact: https://schardtindustries.com/.well-known/security.txt
"""
(ROOT / 'humans.txt').write_text(humans)
(ROOT / 'people.txt').write_text(humans)
# Review the contact and renew the expiry before December 1, 2027.
security = """Contact: mailto:matthewschardt@schardtindustries.com
Expires: 2027-12-01T00:00:00Z
Preferred-Languages: en
Canonical: https://schardtindustries.com/.well-known/security.txt
Canonical: https://schardtindustries.com/security.txt
"""
(ROOT / '.well-known').mkdir(exist_ok=True)
(ROOT / '.well-known' / 'security.txt').write_text(security)
(ROOT / 'security.txt').write_text(security)
(ROOT / 'robots.txt').write_text("""# Public website crawling is permitted.
User-agent: *
Allow: /

Sitemap: https://schardtindustries.com/sitemap.xml

# AI content index: https://schardtindustries.com/llms.txt
# People and credits: https://schardtindustries.com/humans.txt
# Security contact: https://schardtindustries.com/.well-known/security.txt
""")
(ROOT / 'sitemap.txt').write_text(''.join(BASE + ('' if page == 'index.html' else page) + '\n' for page, *_ in pages))
print('Generated humans.txt, people.txt, security contacts, robots.txt, and sitemap.txt.')
