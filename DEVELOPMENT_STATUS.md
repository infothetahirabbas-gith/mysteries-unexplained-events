# Development Status

Project: Mysteries & Unexplained Events
Commissioned: 26 December 2026
Phase 1: premium static publication. Server CMS phase pending real credentials.

## Completed

- Brand and design system: dark investigative magazine, gold accent
  (#C6A15B), Playfair Display headings, Inter body, light reading mode,
  reduced-motion support, responsive mobile menu and mega menu.
- Homepage: all 14 PRD sections, individually designed (hero, featured
  investigations, 20 category grid with real counts, latest with load
  more, editorial most popular with no invented view counts, historical
  spotlight, around-the-world location explorer, paranormal, UFO and
  space, latest research with dates, editorial picks, newsletter, footer).
- 20 category hubs at `/mysteries/<slug>/`, expanded display names, unique
  title/meta/H1, intro, featured/latest/popular, subtopics, breadcrumbs,
  FAQ, real counts. No empty hubs: every category has at least 2 primary
  investigations.
- 55 original investigations at stable `/articles/<slug>/` URLs (PRD 25
  included, Oak Island Treasure and Money Pit merged into one article to
  avoid duplication, library expanded so all 20 hubs have genuine content).
  Each article: breadcrumbs, author desk, published/updated dates, reading
  time, featured illustration with caption, sticky desktop TOC and
  collapsible mobile TOC, background, what happened, labelled evidence,
  investigations and leading explanations, timeline, what remains
  unexplained, conclusion, FAQs, references, reading progress, share and
  copy link, localStorage bookmarks, related, previous/next, author bio,
  feedback, newsletter call to action, back to top, dark/light mode.
- Trust labels exactly as specified: Documented Fact, Historical Record,
  Scientific Explanation, Unverified Report, Popular Theory, Still
  Unexplained. Established explanations labelled honestly.
- Legal and information pages: About, Contact, Editorial Policy,
  Fact-Checking, Authors, Sources Policy, Privacy, Terms, Disclaimer,
  Cookie Policy, Search, Discover, Saved bookmarks, 404.
- Search: instant suggestions, highlighting, category filter, relevance
  ranking, recent searches, editorial suggestions, useful empty state.
- Interactive tools, all functional: Mystery Timeline, Location Explorer,
  Evidence vs Theory comparison, Related Mystery Explorer, bookmarks,
  article feedback.
- Local Editorial Studio at `/admin/` (noindex): real dashboard counts
  from the published library, create/edit/delete/preview/draft/
  publish-to-local-preview, categories, trust labels, SEO fields with
  search preview and character counts, references, featured flag,
  export/import JSON, advertisement space enable/disable setting.
  Labelled local-only in the interface.
- Database architecture: `db/schema.sql` with users, roles, articles,
  categories, tags, authors, references, images, subscribers, bookmarks,
  feedback, settings, redirects and editorial collections, indexes,
  timestamps, multi-category articles with a single URL.
- Newsletter form: validation, success and error states, privacy
  statement, honest local storage label. Cookie consent: accept/decline
  stored, analytics only after consent and only with real IDs.
- SEO and AdSense readiness: unique titles/descriptions, canonicals,
  Open Graph, JSON-LD (Organization, WebSite, BreadcrumbList, Article,
  FAQPage), sitemap, robots, reserved labelled advertisement spaces,
  no fake advertisements, no invented GA4/GSC/AdSense IDs.
- Docs: README, `docs/SETUP.md`, `.env.example`, this status file.
- Standing rules: em dash count 0 across the project, nothing fabricated,
  no public personal email, no fake social links.

## Partial

- CMS: local editorial studio is real and working in-browser; server CMS
  with authenticated roles is not connected (see below).
- Newsletter: form, validation and local storage work; email delivery
  needs a real provider account.
- Analytics/ads: consent flow and reserved spaces are ready; no GA4,
  Search Console or AdSense account is connected, so nothing is measured
  or monetised yet. Lighthouse/Core Web Vitals: not measured, not claimed.
- Images: original SVG illustrations for every article and category,
  captioned as artwork. Licensed photography can replace them later with
  credits recorded per the sources policy.
- Spanish: architecture is language-ready (clean slugs, structured data);
  no translated content is faked.

## Not implemented (pending real credentials from owner)

- PostgreSQL database connection and migrations against a live database
  (`DATABASE_URL`).
- Server authentication, admin accounts and role enforcement
  (`AUTH_SECRET`, first admin creation per `docs/SETUP.md`).
- Server-side publishing, scheduling and media uploads.
- Newsletter delivery provider (`NEWSLETTER_PROVIDER_API_KEY`, list ID).
- GA4, Search Console verification and AdSense (`NEXT_PUBLIC_GA4_ID`,
  `NEXT_PUBLIC_ADSENSE_CLIENT_ID`).
- Reader accounts with server-side bookmarks and comments.

## QA (local, 26 December 2026)

- 93 HTML pages, 93 unique titles, 0 duplicate titles.
- 55 articles, 20 hubs, 89 sitemap URLs, about 39,500 article words.
- Broken internal references: 0. Images missing alt text: 0.
- Homepage image tags: 84. JSON-LD blocks: 89, invalid: 0.
- JavaScript syntax check passed for app and admin scripts.
- Em dash count: 0. Placeholder/lorem content: 0.
- Local route smoke test: home, hubs, article, articles index, discover,
  search, admin, about, sitemap, search index and hero image all HTTP 200.

## Deployment

- GitHub: https://github.com/infothetahirabbas-gith/mysteries-unexplained-events
  (public, branch `main`, 191 files published 26 December 2026).
- Production: https://mysteries-unexplained-events.vercel.app/
  (Vercel project `mysteries-unexplained-events`, git-linked, production
  branch `main`, deployment READY, public with no login wall).
- Canonicals, Open Graph URLs, sitemap (89 URLs) and robots all use the
  real production domain above.
- Plain-URL verification 26 December 2026: homepage HTTP 200 with hero
  headline present, 84 homepage images, em dash count 0; article page,
  category hub, sitemap.xml, robots.txt, search, discover and admin all
  HTTP 200 on the plain production URL.
