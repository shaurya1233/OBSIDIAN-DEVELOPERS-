# Security

## Reporting a vulnerability
Email **mittalshaurya66@gmail.com** with steps to reproduce. See also `/.well-known/security.txt` and https://obsidian-developers.vercel.app/security-disclosure/. Please test only your own browser session; no destructive testing of the live site.

## What is actually in place
- **HTTP headers** (`vercel.json`): Content-Security-Policy (adds `frame-ancestors 'none'`), HSTS, `X-Content-Type-Options`, `Referrer-Policy`, `Permissions-Policy`, `X-Frame-Options`.
- **CSP meta tag** in `index.html` is kept as it was (a header is the real control; the meta tag is a fallback).
- No secrets, API keys or credentials in the repository. `.gitignore` excludes `.env*`.
- The enquiry/booking flow opens an email (`mailto:`). Nothing is sent to or stored on a server.

## Known limits (honest)
- CSP still needs `'unsafe-inline'` for scripts and styles because the site is a single file with inline code. Hardening path: move scripts to external files or add per-build hashes.
- A static site has no login, database or API, so authentication, authorisation and rate limiting are **not applicable**. Add them only if a real backend is introduced.
- `robots.txt` is a crawling hint, not access control.
