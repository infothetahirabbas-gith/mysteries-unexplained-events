# Setup Guide

## 1. Phase 1: static publication (current)

No installation or build step is needed to serve the site. Any static host
works; production runs on Vercel.

Local preview:

```bash
cd mysteries-unexplained-events
python3 -m http.server 8000
# open http://localhost:8000
```

Regenerate pages after editing `data-src/pack*.json`:

```bash
python3 scripts/generate.py
SITE_BASE=https://your-real-domain.example python3 scripts/generate.py
```

`SITE_BASE` controls canonicals, Open Graph URLs, sitemap and robots.
Always regenerate with the real production domain after deployment.

## 2. Environment variables

Copy `.env.example` to `.env.local` only when connecting real services.
Phase 1 needs none of them. Never commit real secrets.

## 3. Database setup (Phase 3, pending credentials)

1. Create a PostgreSQL database with your provider.
2. Set `DATABASE_URL` in the deployment environment.
3. Apply the schema: `psql "$DATABASE_URL" -f db/schema.sql`
4. The schema includes users, roles, articles, categories (multi-category
   articles with one stable URL), tags, authors, references, images,
   newsletter subscribers, bookmarks, feedback, site settings, redirects
   and editorial collections, with indexes and timestamps.

## 4. Admin account creation (Phase 3)

The current `/admin/` Editorial Studio is local-only and needs no account.
When server auth is connected: set `AUTH_SECRET` and `ADMIN_EMAIL`, create
the first `super_admin` user with a hashed password (never plain text),
then invite editors and authors from the admin. Roles: Super Admin, Editor,
Author.

## 5. Publishing

- Today: add or edit article JSON in `data-src/`, run the generator,
  verify locally, push to GitHub, deploy to Vercel, verify the plain URL.
- Local studio drafts export as JSON and can be folded into `data-src/`.
- Phase 3: draft, review, schedule and publish from the authenticated CMS.

## 6. Image management

Cover art is original generated SVG illustration in `assets/img/`, one per
article and category, with descriptive alt text and honest captions.
For future photography: use licensed sources only, record credit in the
caption and in `article_images.credit`, compress, and keep dimensions set
to avoid layout shift.

## 7. SEO management

Unique title/description per page, canonicals from `SITE_BASE`, JSON-LD,
`sitemap.xml` and `robots.txt` are generated. After any domain change,
regenerate and resubmit the sitemap in Search Console with the owner's
account. No analytics, Search Console or AdSense IDs are invented; add
real IDs via environment variables, loaded only after cookie consent.

## 8. Production deployment

Vercel project `mysteries-unexplained-events`, production target.
Deploy the repository root as a static site (no framework preset, no build
command). Verify after every deploy: plain production URL returns 200,
hero and title present, a sample article returns 200, images load,
em dash count is 0, sitemap URLs resolve.
