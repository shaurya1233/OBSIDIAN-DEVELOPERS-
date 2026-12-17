#!/usr/bin/env python3
"""Generate crawlable static pages (one per SPA route) from scripts/routes.json + the data
embedded in index.html. Re-run after content changes:  python3 scripts/generate-static-pages.py
routes.json is produced by rendering each hash route in a headless browser (see docs/SEO.md)."""
import json, html, os, re, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://obsidian-developers.vercel.app"
TODAY = datetime.date.today().isoformat()
src = open(os.path.join(ROOT, "index.html"), encoding="utf8").read()
D = json.loads(next(l for l in src.split("\n") if l.startswith("const D="))[8:].rstrip(";"))
R = json.load(open(os.path.join(ROOT, "scripts", "routes.json"), encoding="utf8"))
SKIP = {"/status", "/cookies", "/lab", "/design", "/hub"}   # interactive utilities, no standalone content
E = html.escape
PARENT = {"cat": ("Services", "/services/"), "industry": ("Industries", "/industries/"),
          "tech": ("Technologies", "/technologies/"), "project": ("Projects", "/projects/")}
TYPE = {"/about": "AboutPage", "/contact": "ContactPage"}
CATS = {c["s"]: c for c in D["CATS"]}

def clip(t, n=158):
    t = re.sub(r"\s+", " ", t).strip()
    if len(t) <= n: return t
    return t[:n].rsplit(" ", 1)[0].rstrip(",;:") + "…"

def short(title): return title.split(" | ")[0].strip()

seen = {}
def desc_for(d):
    base = (d["desc"] or "").strip().rstrip(".")
    st = short(d["title"])
    if not base or len(base) < 70 or base in seen.values():
        base = f"{st}: {base}. " if base and base not in seen.values() else f"{st}. "
        base += "Obsidian Developers is an AI, cybersecurity and web engineering studio in Lucknow, India."
    seen[d["route"]] = base
    return clip(base)

CSS = ("*{box-sizing:border-box}body{margin:0;background:#03060d;color:#e8eefc;font:16px/1.65 system-ui,-apple-system,Segoe UI,Roboto,sans-serif}"
 "a{color:#6fb0ff}a:hover{color:#3fd6ff}.w{max-width:960px;margin:0 auto;padding:0 20px}header{border-bottom:1px solid #16243d}"
 "header .w{display:flex;flex-wrap:wrap;gap:14px;align-items:center;justify-content:space-between;padding:14px 20px}"
 ".b{font-weight:800;letter-spacing:.04em;color:#fff;text-decoration:none}nav a{margin-right:14px;font-size:.92rem;text-decoration:none}"
 ".c{font-size:.85rem;color:#8fa3c7;padding:18px 0 0}.c a{color:#8fa3c7}h1{font-size:clamp(1.8rem,5vw,2.8rem);line-height:1.15;margin:.5em 0 .3em}"
 ".lead{font-size:1.15rem;color:#b9c8e6}h2{margin-top:1.8em;font-size:1.3rem}li{margin:.35em 0}"
 ".cta{display:inline-block;margin:1.4em 0;padding:12px 22px;border-radius:10px;background:#2f6bff;color:#fff;text-decoration:none;font-weight:600}"
 "footer{border-top:1px solid #16243d;margin-top:3em;padding:22px 0;font-size:.88rem;color:#8fa3c7}footer a{margin-right:12px}"
 ".g{columns:2 280px}@media(prefers-color-scheme:light){}")
NAV = [("Services", "/services/"), ("Industries", "/industries/"), ("Technologies", "/technologies/"), ("Projects", "/projects/"),
       ("About", "/about/"), ("Founder", "/founder/"), ("FAQ", "/faq/"), ("Contact", "/contact/")]
FOOT = [("Privacy", "/privacy/"), ("Terms", "/terms/"), ("Accessibility", "/accessibility/"), ("Security disclosure", "/security-disclosure/"), ("All pages", "/sitemap/")]

def graph(url, title, desc, kind, crumbs, route):
    g = {"@context": "https://schema.org", "@graph": [
        {"@type": kind, "@id": url + "#webpage", "url": url, "name": short(title), "description": desc, "inLanguage": "en-IN",
         "isPartOf": {"@id": BASE + "/#website"}, "publisher": {"@id": BASE + "/#org"}, "dateModified": TODAY,
         **({"mainEntity": {"@id": BASE + "/#founder"}} if route == "/founder" else {})},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": BASE + u} for i, (n, u) in enumerate(crumbs)]}]}
    return json.dumps(g, ensure_ascii=False, separators=(",", ":"))

def page(url_path, title, desc, h1, body, crumbs, spa, kind="WebPage", route="", noindex=False):
    url = BASE + url_path
    nav = "".join(f'<a href="{u}">{n}</a>' for n, u in NAV)
    foot = "".join(f'<a href="{u}">{n}</a>' for n, u in FOOT)
    bc = " › ".join(f'<a href="{u}">{E(n)}</a>' for n, u in crumbs[:-1]) + (" › " if len(crumbs) > 1 else "") + E(crumbs[-1][0])
    robots = "noindex, follow" if noindex else "index, follow, max-image-preview:large, max-snippet:-1"
    return f'''<!DOCTYPE html>
<html lang="en-IN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<meta name="robots" content="{robots}">
<meta name="theme-color" content="#03060d">
<link rel="canonical" href="{url}">
<link rel="icon" href="/favicon.png" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/manifest.webmanifest">
<meta property="og:type" content="website"><meta property="og:site_name" content="Obsidian Developers"><meta property="og:locale" content="en_IN">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}/og-image.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="Obsidian Developers: Code. Secure. Innovate. Impact.">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{E(title)}"><meta name="twitter:description" content="{E(desc)}"><meta name="twitter:image" content="{BASE}/og-image.png">
<script type="application/ld+json">{graph(url, title, desc, kind, crumbs, route)}</script>
<style>{CSS}</style>
</head>
<body>
<header><div class="w"><a class="b" href="/">OBSIDIAN DEVELOPERS</a><nav aria-label="Primary">{nav}</nav></div></header>
<main class="w" id="main">
<p class="c" aria-label="Breadcrumb">{bc}</p>
<h1>{E(h1)}</h1>
<p class="lead">{E(desc)}</p>
{body}
<p><a class="cta" href="{spa}">Open the interactive version</a></p>
</main>
<footer><div class="w"><p>© Obsidian Developers, Lucknow, Uttar Pradesh, India. Founded by Shaurya Mittal.</p><p>{foot}</p></div></footer>
</body>
</html>
'''

def ul(items): return "<ul>" + "".join(f"<li>{E(i)}</li>" for i in items) + "</ul>" if items else ""

def body_for(d):
    kind, r = d["kind"], d["route"]; b = ""
    if kind == "cat":
        c = CATS[r.split("/")[-1]]
        b += "<h2>What this discipline covers</h2>" + ul(c["items"])
        b += "<h2>What you receive</h2>" + ul(c["del"]) + "<h2>Typical stack</h2>" + ul(c["stack"])
    elif kind == "industry":
        x = next(i for i in D["IND"] if i["s"] == r.split("/")[-1])
        b += "<h2>Relevant disciplines</h2><ul>" + "".join(f'<li><a href="/services/{D["CATS"][i]["s"]}/">{E(D["CATS"][i]["n"])}</a></li>' for i in x["cats"]) + "</ul>"
    elif kind == "project":
        p = D["PR"][int(r.split("/")[-1]) - 1]
        b += f"<h2>About this project</h2><p>{E(p[2])}</p><p><strong>Type:</strong> {E(p[1])}</p><p><strong>Tags:</strong> {E(p[3])}</p>"
    else:
        hs = [h for h in d["h"] if h.lower().strip(". ") != short(d["title"]).lower().strip(". ")][:6]
        if hs: b += "<h2>On this page</h2>" + ul(hs)
        if d["ps"]: b += "<h2>Overview</h2>" + ul(d["ps"][:12])
    if r == "/services":
        b += "<h2>Disciplines</h2><ul class=\"g\">" + "".join(f'<li><a href="/services/{c["s"]}/">{E(c["n"])}</a></li>' for c in D["CATS"]) + "</ul>"
    if r == "/industries":
        b += "<h2>All industries</h2><ul class=\"g\">" + "".join(f'<li><a href="/industries/{i["s"]}/">{E(i["n"])}</a></li>' for i in D["IND"]) + "</ul>"
    if r == "/technologies":
        b += "<h2>All technologies</h2><ul class=\"g\">" + "".join(f'<li><a href="/technologies/{t["s"]}/">{E(t["n"])}</a></li>' for t in D["TECH"]) + "</ul>"
    if r == "/projects":
        b += "<h2>All projects</h2><ul>" + "".join(f'<li><a href="/projects/{n}/">{E(p[0])}</a></li>' for n, p in enumerate(D["PR"], 1)) + "</ul>"
    return b

urls = [("/", 1.0)]
n = 0
for d in R:
    if d["route"] in SKIP: continue
    path = "/" + d["slug"] + "/"
    parent = PARENT.get(d["kind"])
    h1 = short(d["title"])
    crumbs = [("Home", "/")] + ([parent] if parent else []) + [(h1, path)]
    desc = desc_for(d)
    out = page(path, d["title"], desc, h1, body_for(d), crumbs, "/#" + d["route"], TYPE.get(d["route"], "WebPage"), d["route"])
    fp = os.path.join(ROOT, d["slug"], "index.html"); os.makedirs(os.path.dirname(fp), exist_ok=True)
    open(fp, "w", encoding="utf8").write(out); n += 1
    urls.append((path, 0.9 if d["kind"] == "page" and d["route"].count("/") == 1 and len(d["route"]) < 11 else 0.7))

# crawlable HTML sitemap
allp = "".join(f'<li><a href="{u}">{E(next((short(x["title"]) for x in R if "/"+x["slug"]+"/"==u), u))}</a></li>' for u, _ in urls if u != "/")
fp = os.path.join(ROOT, "sitemap", "index.html"); os.makedirs(os.path.dirname(fp), exist_ok=True)
open(fp, "w", encoding="utf8").write(page("/sitemap/", "Sitemap | Obsidian Developers", f"Every public page of Obsidian Developers: services, industries, technologies, projects and company information, {len(urls)} pages in total.",
    "Sitemap", f'<ul class="g">{allp}</ul>', [("Home", "/"), ("Sitemap", "/sitemap/")], "/#/sitemap"))
urls.append(("/sitemap/", 0.4))
json.dump([u for u, _ in urls], open(os.path.join(ROOT, "scripts", "static-urls.json"), "w"), indent=0)
print("generated", n + 1, "static pages")
