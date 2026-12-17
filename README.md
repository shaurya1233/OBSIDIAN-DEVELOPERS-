# Obsidian Developers website

Single-file SPA (`index.html`) plus crawlable static pages, sitemap, robots, security headers and SEO tooling. Hosted on Vercel (also works on GitHub Pages, except custom headers).

## Deploy (Vercel)
1. Push this folder to a GitHub repo.
2. Import it in Vercel: Framework **Other**, no build command, output directory `.` (root).
3. Deploy. `vercel.json` applies the headers and trailing-slash URLs.
4. Verify on the live URL: Google Search Console (add property, submit `/sitemap.xml`), Bing Webmaster Tools, PageSpeed Insights, Rich Results Test.

## Commands (Node 18+, no dependencies)
`npm run build` regenerate pages, sitemap, then audit · `npm run audit` · `npm test`

## Status
| Feature | State |
|---|---|
| Original site (all routes, 3D, booking, chatbots demos, Contact) | PRESERVED; only head tags, JSON-LD fields and a noscript link list were added; title and description were shortened |
| 104 static pages, canonical, OG/X, breadcrumb JSON-LD | IMPLEMENTED AND TESTED (audit: 0 errors) |
| robots.txt, sitemap.xml, 404.html, manifest, icons, og-image.png, llms.txt, security.txt | IMPLEMENTED AND TESTED |
| Security headers (`vercel.json`) | IMPLEMENTED; tested locally in a browser with CSP applied, live headers NOT TESTED |
| Lighthouse / Core Web Vitals | NOT TESTED (needs the deployed URL) |
| Search Console, Bing, GA4, Sentry | REQUIRES CREDENTIALS / your accounts |
| Backend, database, authentication, API | NOT APPLICABLE (static site) |
| 164 individual service pages | NOT IMPLEMENTED (see docs/SEO.md) |

See `SECURITY.md` and `docs/SEO.md`.
