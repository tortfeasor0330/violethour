# The Violet Hour — life during and after cancer

Rebuilt on the layout of the supplied reference: sticky header with a pill CTA,
hero with a badge, three-line headline, stacked side cards, figure with a halo,
four-item stat strip; light "about" band; dark four-card band; light voices
band; FAQ accordion; footer.

Dark bands alternate `#2A0F47` and `#3E1668` in place of the reference's dark
green. Hero and FAQ are `#2A0F47`; journey and footer are `#3E1668`; about and
voices are cream. Type is Plus Jakarta Sans, matching the reference's weight
and tracking rather than the old Anton.

All previous content is gone — no 4Life, no Transfer Factor, no WebinarKit, no
AMARE. Verified clean.

## What's here

| Path | What it is |
|---|---|
| `blocks/block-1-header.html` … `block-7-footer.html` | Seven GoHighLevel Custom Code blocks, in order |
| `site/` | The same page as one static site, for Vercel |
| `site/index.html` | Everything inlined once, images as real files |
| `site/vercel.json` | Security headers, long cache on images |
| `vh.src.html` | Single source of truth — edit this |
| `split_vh.py` | Rebuilds the blocks and the site from the source |
| `preview.jpg` | Full-page desktop render |

## Placeholders you need to fill

Everything in square brackets on the page is a fact only you or the person
named can confirm. Search `vh.src.html` for `[`.

- **`[Host name]` and `[Role …]`** in the hero side card, and the hero figure's
  alt text. I used Proceso's photo because he has been the face of The Violet
  Hour throughout — change it if that's wrong. I have **not** written that he
  or anyone else is a cancer survivor. If that's the story, it has to come from
  him, in his words, with his permission.
- **Dr. Minerva Molon** — listed as the psychologist in the room, with a
  bracketed note. Confirm she's involved in this before publishing. Her name on
  a cancer support page is a professional commitment, not a design element.
- **`[Time]` Manila** in the stat strip.
- **Registration link** — the footer and header CTAs currently point at `#`.
- **Group size and recording** — bracketed in the "Who else will see me?" FAQ.
- **Privacy policy** — still `href="#"`, and this one matters more than usual
  given who is filling in the form.

## Testimonials are blank on purpose

The voices section ships as three marked placeholders, and there's a visible
note in the page saying why. I won't write testimonials in invented people's
voices, and least of all for cancer patients. Collect two or three real ones
with written permission and they will do more work than anything drafted for
you. If nobody is ready, delete the section — an empty space reads better than
a fabricated one.

## Safety content that should stay

- The footer crisis block with NCMH 1553 / 0917 899 8727, Spain 024, US 988,
  UK 111 and Samaritans 116 123, plus "contact your oncology team".
- The "What this isn't" card in the hero.
- The footer disclaimer: not a medical service, no diagnosis, treatment or
  medical advice, nothing sold.
- The FAQ answer on crisis days.

If you rewrite the copy, keep those four. A page aimed at people with a cancer
diagnosis is read by people having a bad night.

## GoHighLevel

Paste blocks 1 → 7 into seven Custom Code elements, in order.

- CSS is scoped to `.vh`, so nothing leaks into the builder.
- Ids and anchors are namespaced `vh-`.
- The script is guarded and runs once however many blocks are on the page.
- Cross-block anchors resolve once all seven are on the page.

## Rebuilding

Edit `vh.src.html`, then run `python3 split_vh.py` from that folder. It rewrites
both `blocks/` and `site/`.

## One thing to settle before this goes live

Five days ago this domain was a 4Life Transfer Factor Max sales page with a
clinical study and an order button. It cannot be both. See the note in the
conversation — short version: a supplement offer and a cancer audience must not
share a site, a Facebook page, an ad account or a mailing list.
