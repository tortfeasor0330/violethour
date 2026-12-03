# violethour.online — 4Life Transfer Factor Max

Same palette, typography and layout as before. All of the content is new: the
page is now about 4Life Transfer Factor Max and the crossover clinical study
behind it, instead of mental wellness coaching.

Registration still runs on WebinarKit, webinar `6aac26cd9cdc894daeb71a6c`.

## What's here

| Path | What it is |
|---|---|
| `blocks/block-1-header.html` … `block-6-footer.html` | Six GoHighLevel Custom Code blocks, in order |
| `site/` | The same page as one static site, for Vercel |
| `site/index.html` | Everything inlined once, images and the PDF as real files |
| `site/assets/tf-max-clinical-study.pdf` | The white paper, served from the site |
| `violet-hour-site.zip` | `site/` zipped, ready to drag onto Vercel |
| `violethour-github-repo.zip` | The same thing laid out as a git repo |
| `vh.src.html` | Single source of truth — edit this |
| `split_vh.py` | Rebuilds the blocks and the site from the source |
| `preview.jpg` | Full-page desktop render |

## Page structure

1. **Header** — The study, The product, FAQ, Register
2. **Hero** — 4Life banner, the registration form, and an *Order Transfer
   Factor Max* button beneath it
3. **The study** — what the paper found, the two figures redrawn in the site
   palette, and a link to the PDF and to 4Life's announcement
4. **The product** — the bottle, 4Life's own label claims verbatim, buy button;
   then your host
5. **FAQ + register** — including how many people were in the study, and the
   commission disclosure
6. **Footer** — FDA statement, independent-distributor notice, no income claims

## Two things to change before this goes live

- **The order link.** Every "Order Transfer Factor Max" button currently points
  at `https://www.4life.com/`. Replace it with your own distributor store URL,
  or you earn nothing on the orders. Search `vh.src.html` for `4life.com/` —
  four hits.
- **The webinar topic.** WebinarKit still has the mental-wellness session behind
  webinar `6aac26cd9cdc894daeb71a6c`. The page now promises an hour on the study
  and the product, so change the webinar in WebinarKit to match.

Also still open: the footer privacy policy link is `href="#"`.

## What the study actually says

Four healthy adults, each acting as their own control in a crossover design with
a one-week washout. Blood drawn at baseline and at one, two and three hours.
Measured increases in cell surface markers on gamma/delta T cells and dendritic
cells, and increased mobilisation of immune stem cells.

The page states the participant count plainly rather than burying it, and the
FAQ says what the study did not measure. That is deliberate: a reader who finds
"four people" somewhere else after being sold on the page is a reader you lose.

Source: Clinical Study Report 058-010, NIS Labs, Klamath Falls, Oregon,
December 2025. The two figures on the page are redrawn from the white paper.

## Claims and compliance

- The FDA disclaimer appears in the footer and again in the FAQ.
- The label claims under "The product" are reproduced as 4Life prints them, and
  marked as 4Life's claims rather than presented as our own findings.
- The footer states that this is an independent distributor's site and not
  4Life's, that store links are commissioned, and that nothing is an income
  claim.
- No disease, treatment, prevention or cure language anywhere on the page.

If you rewrite the copy, keep those four.

## GoHighLevel

Paste each block into its own Custom Code element, blocks 1 → 6 top to bottom.

- The stylesheet is scoped to `.vh`, so nothing leaks into the builder.
- Our ids and anchors are namespaced `vh-`; WebinarKit's `wk_element_*` ids are
  untouched because their script looks them up by exact name.
- Block 2 carries the WebinarKit stylesheet, scripts and init. Their script
  reads `document.currentScript.dataset.delay` on its first line, so it must
  stay a plain `<script src>` tag.
- The white paper link inside the blocks is absolute
  (`https://www.violethour.online/assets/...`), so the site has to be deployed
  for it to resolve.

## Rebuilding

Edit `vh.src.html`, then run `python3 split_vh.py` from that folder. It rewrites
both `blocks/` and `site/`.
