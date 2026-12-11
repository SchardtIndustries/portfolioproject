"""Build branded social cards and metadata. Requires Inkscape; no Python packages."""
from pathlib import Path
from html import escape, unescape
import base64
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'assets' / 'social'
OUT.mkdir(parents=True, exist_ok=True)
BASE = 'https://schardtindustries.com/'
# Lines are intentionally composed for legibility at small preview sizes.
CARDS = {
    'index': ('SOFTWARE & DEVELOPMENT', ['Complex work.', 'Clear solutions.'], ['Purpose-built software for the people', 'moving your business forward.']),
    'services': ('EXPERTISE / ENGINEERING / DELIVERY', ['Your workflow.', 'Our starting point.'], ['Custom platforms, internal tools,', 'and connected web and mobile products.']),
    'about': ('THE COMPANY', ['Engineering software.', 'Moving work forward.'], ['Meet Schardt Industries', 'and founder Matthew Schardt.']),
    'contact': ('START A CONVERSATION', ['Have a challenge?', 'Let’s build the solution.'], ['Tell us about your team, your workflow,', 'and what you want to make possible.']),
    'careers': ('CAREERS AT SCHARDT INDUSTRIES', ['Build what', 'comes next.'], ['Real problems. Useful technology.', 'Explore opportunities with our team.']),
    'destrier-os': ('DESTRIEROS / CONNECTED OPERATIONS', ['One operation.', 'Connected.'], ['Web live & accepting clients. Kiosks ship-ready.', 'Telematics in stock. Mobile & desktop: internal alpha UAT.']),
    'recovery-companion': ('RECOVERY COMPANION™ / MOBILE APP', ['Support for', 'the road ahead.'], ['Recovery tracking, meetings, and community.', 'A Schardt Industries product.']),
    'recovery_companion_policies': ('RECOVERY COMPANION™ / SUPPORT', ['Built on trust.', 'Designed for support.'], ['Privacy, terms, and support resources', 'for Recovery Companion™.']),
    'kws-employee': ('KWS EMPLOYEE PORTAL / CLIENT SOFTWARE', ['Your workforce.', 'Working together.'], ['Scheduling, communication, and operational', 'tools for Killion & Sons.']),
    'simon-scheduler': ('SIMON SCHEDULER', ['Shared schedules.', 'A little less chaos.'], ['Family scheduling, shared chores,', 'and everyday household coordination.']),
    'ledger-calendar': ('LEDGER CALENDAR / OPEN SOURCE', ['Your finances.', 'A clearer picture.'], ['Plan paychecks, bills, and savings.', 'Free, local-first budgeting for Ubuntu.']),
    'tap': ('MEET THE FOUNDER', ['Matthew Schardt.', 'Schardt Industries.'], ['Connect with the person behind the software.', 'Save contact details and start a conversation.']),
}
ALIASES = {'thank-you': 'contact', 'application-thank-you': 'careers'}
logo = base64.b64encode((ROOT / 'android-chrome-512x512.png').read_bytes()).decode()

def svg_card(label, lines, summary):
    headlines = ''.join(f'<text x="70" y="{265 + i * 83}" class="headline">{escape(line)}</text>' for i, line in enumerate(lines))
    descriptions = ''.join(f'<text x="73" y="{407 + i * 30}" class="description">{escape(line)}</text>' for i, line in enumerate(summary))
    # One shared company mark keeps the identity consistent across product cards.
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1200" height="630" viewBox="0 0 1200 630">
<defs>
  <radialGradient id="glow"><stop stop-color="#34363d"/><stop offset="1" stop-color="#08090b"/></radialGradient>
  <pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse"><path d="M32 0H0V32" fill="none" stroke="#202329" stroke-width=".6"/></pattern>
  <clipPath id="logo-clip"><rect x="913" y="223" width="174" height="174" rx="36"/></clipPath>
  <style>text{{font-family:'Liberation Sans',Arial,sans-serif}}.headline{{font-size:66px;font-weight:700;letter-spacing:-2px;fill:#f4f4f5}}.description{{font-size:21px;fill:#adb1ba}}.small{{font-size:11px;letter-spacing:2px;fill:#a4a7ae}}</style>
</defs>
<rect width="1200" height="630" fill="#08090b"/>
<rect x="812" y="108" width="388" height="405" fill="url(#glow)"/>
<rect x="820" y="108" width="380" height="405" fill="url(#grid)"/>
<path d="M70 125H1130M70 535H1130" stroke="#30333a"/>
<image x="72" y="53" width="44" height="44" xlink:href="data:image/png;base64,{logo}"/>
<text x="131" y="72" fill="#f4f4f5" font-size="18" font-weight="700" letter-spacing="2">SCHARDT</text>
<text x="132" y="94" class="small" font-size="10" letter-spacing="4">INDUSTRIES</text>
<text x="1130" y="82" text-anchor="end" class="small">SOFTWARE BUILT FOR REAL WORK</text>
<rect x="73" y="176" width="6" height="6" fill="#e32630"/>
<text x="92" y="184" class="small">{escape(label)}</text>
{headlines}
{descriptions}
<circle cx="1000" cy="310" r="178" fill="none" stroke="#30333a"/>
<circle cx="1000" cy="310" r="141" fill="none" stroke="#444850" stroke-dasharray="3 8"/>
<circle cx="1000" cy="310" r="108" fill="none" stroke="#67252b"/>
<circle cx="894" cy="167" r="5" fill="#e32630"/>
<circle cx="1120" cy="454" r="4" fill="#b8bbc3"/>
<image x="913" y="223" width="174" height="174" clip-path="url(#logo-clip)" xlink:href="data:image/png;base64,{logo}"/>
<text x="73" y="578" class="small">SCHARDTINDUSTRIES.COM</text>
<rect x="994" y="556" width="136" height="32" fill="#e32630"/>
<text x="1062" y="577" text-anchor="middle" fill="#fff" font-size="10" letter-spacing="1.5">LET’S BUILD ↗</text>
</svg>'''

for slug, data in CARDS.items():
    source = OUT / f'{slug}-v2.svg'
    source.write_text(svg_card(*data))
    if '--metadata-only' not in sys.argv:
        subprocess.run(['inkscape', str(source), '--export-type=png', f'--export-filename={OUT / (slug + "-v2.png")}'], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)

for path in ROOT.glob('*.html'):
    text = path.read_text()
    title = unescape(re.search(r'<title>(.*?)</title>', text, re.S)[1])
    match = re.search(r'<meta\s+name="description"\s+content="([^"]*)"', text, re.S)
    if not match:
        raise ValueError(f'Missing description: {path}')
    description = unescape(match[1])
    slug = ALIASES.get(path.stem, path.stem)
    image = BASE + f'assets/social/{slug}-v2.png'
    alt = 'Schardt Industries — ' + ' '.join(CARDS[slug][1]) + ' ' + ' '.join(CARDS[slug][2])
    values = [
        ('property', 'og:site_name', 'Schardt Industries'),
        ('property', 'og:type', 'website'),
        ('property', 'og:locale', 'en_US'),
        ('property', 'og:title', title),
        ('property', 'og:description', description),
        ('property', 'og:url', BASE + ('' if path.stem == 'index' else path.name)),
        ('property', 'og:image', image),
        ('property', 'og:image:type', 'image/png'),
        ('property', 'og:image:width', '1200'),
        ('property', 'og:image:height', '630'),
        ('property', 'og:image:alt', alt),
        ('name', 'twitter:card', 'summary_large_image'),
        ('name', 'twitter:title', title),
        ('name', 'twitter:description', description),
        ('name', 'twitter:image', image),
        ('name', 'twitter:image:alt', alt),
    ]
    text = re.sub(r'<meta\s+(?:property|name)="(?:og:|twitter:)[^"]*"[^>]*>[ \t]*\n?', '', text, flags=re.M)
    text = re.sub(r'\s*<!-- (?:OpenGraph Social Preview|Twitter Card) -->', '', text)
    block = '\n  <!-- Social sharing: generated by scripts/generate-social.py -->\n' + '\n'.join(f'  <meta {kind}="{key}" content="{escape(value, quote=True)}">' for kind, key, value in values) + '\n'
    text = re.sub(r'\s*<!-- Social sharing: generated by scripts/generate-social.py -->', '', text)
    text = text.replace('</head>', block + '</head>')
    path.write_text("\n".join(line.rstrip() for line in text.splitlines()) + "\n")
print(f'Generated {len(CARDS)} social cards and updated all HTML sharing metadata.')
