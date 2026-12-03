#!/usr/bin/env python3
"""
Splits vh.src.html into six self-contained GoHighLevel Custom Code blocks and
assembles a single-file static site for Vercel.

Every block carries the same scoped stylesheet (harmless to repeat — all of it
sits under .vh) and the same guarded script, so blocks can be pasted in any
order and still work on their own.

    python3 split_vh.py
"""
import base64, json, mimetypes, pathlib, re, shutil

SRC   = pathlib.Path('vh.src.html')
IMG   = pathlib.Path('assets/img')
OUT   = pathlib.Path(__file__).resolve().parent.parent  # repo root
BLOCKS = OUT / 'ghl'
SITE   = OUT          # the site IS the repo root, for Vercel

PREFIX = 'vh-'          # our own ids and anchors get namespaced
WK_JS  = pathlib.Path('assets/wk-init.js').read_text()

# ── WebinarKit's own assets. Their script reads
#    document.currentScript.dataset.delay on line one, so it has to stay a
#    plain <script src> tag — never injected dynamically.
WK_HEAD = """<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/intl-tel-input@19.5.6/build/css/intlTelInput.css">
<link rel="stylesheet" href="https://webinarkit.com/css/ewk_v5.css?cache=5">"""

WK_TAIL = """<script src="https://cdn.jsdelivr.net/npm/intl-tel-input@19.5.6/build/js/intlTelInput.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/luxon@3.4.4/build/global/luxon.min.js"></script>
<script src="https://webinarkit.com/js/ewk_v7.js?v=7&amp;sv=true"></script>
<script src="https://webinarkit.com/js/ewk_i.js?v=1"></script>"""

# ── shared behaviour: sticky-header border, mobile sheet, full-bleed breakout ──
SHARED_JS = """(function(){
  if (window.__vhUI) return; window.__vhUI = 1;

  /* GoHighLevel rows are not centred on the viewport, so calc(50% - 50vw)
     leaves a gap on one side. Measure instead: zero the margins, read where
     the element actually sits, then push each side out independently.
     clientWidth (not innerWidth) so a scrollbar can't cause overflow. */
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
    clearTimeout(window.__vhFb);
    window.__vhFb = setTimeout(fullBleed, 120);
  });
})();""".replace('PFX', PREFIX)


# ──────────────────────────────────────────────────────────────── helpers ────
def data_uri(rel: str) -> str:
    p = pathlib.Path(rel)
    mime = mimetypes.guess_type(p.name)[0] or 'application/octet-stream'
    return 'data:%s;base64,%s' % (mime, base64.b64encode(p.read_bytes()).decode())


def namespace(html: str) -> str:
    """Prefix our own ids and in-page anchors. WebinarKit's wk_element_* ids are
    left alone — their script looks them up by exact name. The lookbehind keeps
    the match off hyphenated attributes such as data-wk-webinar-id="..."."""
    def fix_id(m):
        val = m.group(1)
        return 'id="%s"' % val if val.startswith('wk_element') else 'id="%s%s"' % (PREFIX, val)

    html = re.sub(r'(?<![-\w])id="([^"]+)"', fix_id, html)

    def fix_href(m):
        val = m.group(1)
        return 'href="#%s%s"' % (PREFIX, val)

    # href="#name" only — a bare href="#" stays as it is
    return re.sub(r'href="#([A-Za-z][-\w]*)"', fix_href, html)


# ───────────────────────────────────────────────────────────────── parse ────
src = SRC.read_text()
style = re.search(r'<style>.*?</style>', src, re.S).group(0)
body  = src[src.index('<div class="vh vh-site">'):]

# strip the wrapper div so sections can be regrouped, keep its opening tag text
wrap_open  = '<div class="vh vh-site">'
wrap_close = '</div>\n'
inner = body[len(wrap_open):]
inner = inner[:inner.rstrip().rfind('</div>')]

MARKERS = [
    ('1-header',   '<a class="skip"',              '<!-- ══ hero ══ -->'),
    ('2-hero',     '<!-- ══ hero ══ -->',          '<!-- ══ signs ══ -->'),
    ('3-signs',    '<!-- ══ signs ══ -->',         '<!-- ══ coach ══ -->'),
    ('4-coach',    '<!-- ══ coach ══ -->',         '<!-- ══ faq + register ══ -->'),
    ('5-faq',      '<!-- ══ faq + register ══ -->','<!-- ══ footer ══ -->'),
    ('6-footer',   '<!-- ══ footer ══ -->',        None),
]

chunks = {}
for name, start, end in MARKERS:
    i = inner.index(start)
    j = inner.index(end) if end else len(inner)
    chunks[name] = inner[i:j].rstrip() + '\n'

# ──────────────────────────────────────────────────── GoHighLevel blocks ────
BLOCKS.mkdir(parents=True, exist_ok=True)
for f in BLOCKS.glob('*.html'):
    f.unlink()

sizes = []
for name, _, _ in MARKERS:
    markup = namespace(chunks[name])

    # Inline every local image this block references. Where a "-sm" variant
    # exists beside the original, inline that instead — a pasted block carries
    # its pictures as base64, so a 2000px banner would double the block size.
    for rel in sorted(set(re.findall(r'src="(assets/img/[^"]+)"', markup))):
        p = pathlib.Path(rel)
        small = p.with_name(p.stem + '-sm' + p.suffix)
        markup = markup.replace('src="%s"' % rel,
                                'src="%s"' % data_uri(small if small.exists() else p))

    parts = [
        '<!-- ═══ THE VIOLET HOUR — GoHighLevel block %s ═══\n'
        '     Paste into a Custom Code / HTML element. Self-contained: the\n'
        '     stylesheet is scoped to .vh so it cannot leak into the builder,\n'
        '     and the script runs once however many blocks are on the page. -->'
        % name,
    ]
    if name == '2-hero':
        parts.append(WK_HEAD)
    parts.append(style)
    parts.append('<div class="vh vh-site">\n%s</div>' % markup)
    parts.append('<script>\n%s\n</script>' % SHARED_JS)
    if name == '2-hero':
        parts.append(WK_TAIL)
        parts.append('<script>\n%s\n</script>' % WK_JS)

    out = BLOCKS / ('block-%s.html' % name)
    out.write_text('\n\n'.join(parts) + '\n')
    sizes.append((out.name, out.stat().st_size))

# ─────────────────────────────────────────────────────────── Vercel site ────
(SITE / 'assets/img').mkdir(parents=True, exist_ok=True)
for p in IMG.iterdir():
    if p.stem.endswith('-sm'):      # block-only variants, not served
        continue
    shutil.copy2(p, SITE / 'assets/img' / p.name)
# documents served alongside the page (the clinical white paper)
for p in pathlib.Path('assets').glob('*.pdf'):
    shutil.copy2(p, SITE / 'assets' / p.name)

page = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>4Life Transfer Factor Max &mdash; the clinical study, explained | The Violet Hour</title>
<meta name="description" content="A free one-hour online session on 4Life Transfer Factor Max and the crossover clinical study behind it, every Thursday and Friday at 9:00 PM Manila time.">
<meta name="theme-color" content="#0A0410">
<meta property="og:title" content="4Life Transfer Factor Max — the clinical study, explained">
<meta property="og:description" content="What a four-person crossover study measured in the three hours after a single serving — and what it doesn't claim. Free online session, Thursdays and Fridays.">
<meta property="og:image" content="https://www.violethour.online/assets/img/tf-max-banner.jpg">
<meta property="og:type" content="website">
<meta property="og:url" content="https://www.violethour.online/">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Anton&amp;family=Archivo:wght@400;500;600;700;800&amp;display=swap" rel="stylesheet">
__WKHEAD__
__STYLE__
</head>
<body>
<div class="vh vh-site">
__BODY__
</div>
<script>
__JS__
</script>
__WKTAIL__
<script>
__WKJS__
</script>
</body>
</html>
"""

# same namespacing as the blocks, so the one shared script finds the same ids
site_body = namespace(''.join(chunks[n] for n, _, _ in MARKERS))
page = (page
        .replace('__WKHEAD__', WK_HEAD)
        .replace('__STYLE__', style)
        .replace('__BODY__', site_body)
        .replace('__JS__', SHARED_JS)
        .replace('__WKTAIL__', WK_TAIL)
        .replace('__WKJS__', WK_JS))
# the @import belongs to the block builds; the site preloads the fonts instead
page = page.replace(
    "@import url('https://fonts.googleapis.com/css2?family=Anton&family=Archivo:wght@400;500;600;700;800&display=swap');\n", '')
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
