#!/usr/bin/env python3
"""
Splits vh.src.html into GoHighLevel Custom Code blocks and assembles the
static site for Vercel.

    python3 split_vh.py
"""
import base64, json, mimetypes, pathlib, re, shutil

SRC    = pathlib.Path('vh.src.html')
IMG    = pathlib.Path('assets/img')
OUT    = pathlib.Path(__file__).resolve().parent.parent  # repo root
BLOCKS = OUT / 'ghl'
SITE   = OUT          # the site IS the repo root, for Vercel
PREFIX = 'vh-'

SHARED_JS = """(function(){
  if (window.__vhUI) return; window.__vhUI = 1;

  /* Page-builder rows are not centred on the viewport, so calc(50% - 50vw)
     leaves a gap on one side. Measure instead: zero the margins, read where
     the element really sits, then push each side out on its own. */
  function fullBleed(){
    document.querySelectorAll('.vh-site').forEach(function(el){
      el.style.marginLeft = '0'; el.style.marginRight = '0'; el.style.width = 'auto';
      var r = el.getBoundingClientRect(), w = document.documentElement.clientWidth;
      el.style.marginLeft  = (-r.left) + 'px';
      el.style.marginRight = (r.right - w) + 'px';
      el.style.width = 'auto';
    });
  }

  function header(){
    var bar = document.getElementById('PFXtopbar');
    if (!bar) return;
    var onScroll = function(){ bar.classList.toggle('stuck', window.scrollY > 8); };
    onScroll(); addEventListener('scroll', onScroll, {passive:true});
  }

  function menu(){
    var b = document.getElementById('PFXburger'), s = document.getElementById('PFXsheet');
    if (!b || !s) return;
    b.addEventListener('click', function(){
      var open = s.classList.toggle('open');
      b.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
    s.addEventListener('click', function(e){
      if (e.target.tagName === 'A'){ s.classList.remove('open'); b.setAttribute('aria-expanded','false'); }
    });
  }

  function run(){ fullBleed(); header(); menu(); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', run);
  else run();
  addEventListener('resize', function(){
    clearTimeout(window.__vhFb); window.__vhFb = setTimeout(fullBleed, 120);
  });
})();""".replace('PFX', PREFIX)


def data_uri(p: pathlib.Path) -> str:
    mime = mimetypes.guess_type(p.name)[0] or 'application/octet-stream'
    return 'data:%s;base64,%s' % (mime, base64.b64encode(p.read_bytes()).decode())


def namespace(html: str) -> str:
    """Prefix our ids and in-page anchors. The lookbehind keeps the match off
    hyphenated attributes such as data-something-id="…"."""
    html = re.sub(r'(?<![-\w])id="([^"]+)"', lambda m: 'id="%s%s"' % (PREFIX, m.group(1)), html)
    return re.sub(r'href="#([A-Za-z][-\w]*)"', lambda m: 'href="#%s%s"' % (PREFIX, m.group(1)), html)


src   = SRC.read_text()
style = re.search(r'<style>.*?</style>', src, re.S).group(0)
body  = src[src.index('<div class="vh vh-site">'):]
inner = body[len('<div class="vh vh-site">'):]
inner = inner[:inner.rstrip().rfind('</div>')]

MARKERS = [
    ('1-header',  '<a class="skip"',            '<!-- ══ hero ══ -->'),
    ('2-hero',    '<!-- ══ hero ══ -->',        '<!-- ══ about ══ -->'),
    ('3-about',   '<!-- ══ about ══ -->',       '<!-- ══ journey ══ -->'),
    ('4-journey', '<!-- ══ journey ══ -->',     '<!-- ══ voices ══ -->'),
    ('5-voices',  '<!-- ══ voices ══ -->',      '<!-- ══ faq ══ -->'),
    ('6-faq',     '<!-- ══ faq ══ -->',         '<!-- ══ footer ══ -->'),
    ('7-footer',  '<!-- ══ footer ══ -->',      None),
]
chunks = {}
for name, start, end in MARKERS:
    i = inner.index(start)
    j = inner.index(end) if end else len(inner)
    chunks[name] = inner[i:j].rstrip() + '\n'

# ── GoHighLevel blocks ──
BLOCKS.mkdir(parents=True, exist_ok=True)
for f in BLOCKS.glob('*.html'):
    f.unlink()

sizes = []
for name, _, _ in MARKERS:
    markup = namespace(chunks[name])
    # inline local images; prefer a "-sm" variant where one exists, because a
    # pasted block carries its pictures as base64
    for rel in sorted(set(re.findall(r'src="(assets/img/[^"]+)"', markup))):
        p = pathlib.Path(rel)
        small = p.with_name(p.stem + '-sm' + p.suffix)
        markup = markup.replace('src="%s"' % rel,
                                'src="%s"' % data_uri(small if small.exists() else p))
    out = BLOCKS / ('block-%s.html' % name)
    out.write_text(
        '<!-- ═══ THE VIOLET HOUR — GoHighLevel block %s ═══\n'
        '     Paste into a Custom Code / HTML element. Self-contained: the\n'
        '     stylesheet is scoped to .vh so it cannot leak into the builder,\n'
        '     and the script runs once however many blocks are on the page. -->\n\n'
        % name + style + '\n\n<div class="vh vh-site">\n' + markup +
        '</div>\n\n<script>\n' + SHARED_JS + '\n</script>\n')
    sizes.append((out.name, out.stat().st_size))

# ── Vercel site ──
(SITE / 'assets/img').mkdir(parents=True, exist_ok=True)
for p in IMG.iterdir():
    if p.stem.endswith('-sm'):
        continue
    shutil.copy2(p, SITE / 'assets/img' / p.name)

page = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>The Violet Hour &mdash; a weekly circle for life during and after cancer</title>
<meta name="description" content="A free weekly online support circle for people living with and after cancer, and for the people caring for them. Peer-led, with a psychologist in the room.">
<meta name="theme-color" content="#2A0F47">
<meta property="og:title" content="The Violet Hour — life during and after cancer">
<meta property="og:description" content="Treatment ends, everyone says congratulations, and the hard part starts. An hour a week where that is the normal thing to say out loud.">
<meta property="og:type" content="website">
<meta property="og:url" content="https://www.violethour.online/">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&amp;display=swap" rel="stylesheet">
__STYLE__
</head>
<body>
<div class="vh vh-site">
__BODY__
</div>
<script>
__JS__
</script>
</body>
</html>
"""
site_body = namespace(''.join(chunks[n] for n, _, _ in MARKERS))
page = (page.replace('__STYLE__', style)
            .replace('__BODY__', site_body)
            .replace('__JS__', SHARED_JS)
            .replace("@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');\n", ''))
(SITE / 'index.html').write_text(page)

(SITE / 'vercel.json').write_text(json.dumps({
    "$schema": "https://openapi.vercel.sh/vercel.json",
    "headers": [
        {"source": "/(.*)", "headers": [
            {"key": "X-Content-Type-Options", "value": "nosniff"},
            {"key": "Referrer-Policy", "value": "strict-origin-when-cross-origin"},
            {"key": "X-Frame-Options", "value": "SAMEORIGIN"},
            {"key": "Permissions-Policy", "value": "geolocation=(), microphone=(), camera=()"}]},
        {"source": "/assets/img/(.*)", "headers": [
            {"key": "Cache-Control", "value": "public, max-age=31536000, immutable"}]}]
}, indent=2) + '\n')

for n, s in sizes:
    print('%-26s %7.0f KB' % (n, s / 1024))
print('%-26s %7.0f KB' % ('site/index.html', (SITE / 'index.html').stat().st_size / 1024))
