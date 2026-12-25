# Mysteries & Unexplained Events

Premium, evidence-first investigative magazine: unsolved history, disappearances,
paranormal claims, UFO reports, ancient technology, ocean mysteries, codes,
creatures and unexplained science. Every investigation separates documented
fact from popular theory with visible trust labels.

## Live

- Website: https://mysteries-unexplained-events.vercel.app/
- GitHub: https://github.com/infothetahirabbas-gith/mysteries-unexplained-events
- Hosting: Vercel project `mysteries-unexplained-events`, git-linked to the
  GitHub repository, production branch `main`. Every push to `main`
  deploys automatically.

## Phase 1 (live)

Static publication, no build step required to serve:

- Homepage with 14 editorial sections, mega menu for all 20 category hubs
- 20 category hubs at `/mysteries/<slug>/`, none empty, real article counts
- 55 original investigations at stable `/articles/<slug>/` URLs, each with
  breadcrumbs, table of contents, evidence labels, timeline, explanations,
  FAQs, references, bookmarks, share and feedback
- Search with instant suggestions, highlighting, category filter, relevance
  ranking and recent searches
- Interactive tools at `/discover/`: Mystery Timeline, Location Explorer,
  Evidence vs Theory comparison, Related Mystery Explorer, local bookmarks
- Local Editorial Studio at `/admin/` (noindex): real dashboard counts,
  create/edit/delete/preview/draft/publish-to-local-preview, SEO fields with
  search preview, import/export JSON, advertisement space setting.
  It is labelled local-only; it does not publish to the public site.
- Original SVG cover illustrations (labelled as artwork, not photography),
  dark/light reading mode, cookie consent, reserved labelled ad spaces
- SEO: unique titles/descriptions, canonicals, Open Graph, JSON-LD
  (Organization, WebSite, BreadcrumbList, Article, FAQPage), sitemap, robots

## Regenerating content

Article source data lives in `data-src/pack*.json`. Regenerate the whole site:

```bash
python3 scripts/generate.py
# after a domain change:
SITE_BASE=https://your-real-domain.example python3 scripts/generate.py
```

## Phase 3 (pending real credentials, never faked)

Server CMS, PostgreSQL (`db/schema.sql` is ready), authenticated admin with
roles, newsletter delivery, analytics and advertising activate only when the
owner supplies real credentials and IDs. See `docs/SETUP.md`, `.env.example`
and `DEVELOPMENT_STATUS.md` for the honest completed/partial/not-implemented
split.

## Editorial rules

No fabricated facts, statistics, quotations, sources, reviews or view counts.
Speculation is labelled. Deaths and disappearances are covered respectfully.
No em dash characters anywhere in site content.
