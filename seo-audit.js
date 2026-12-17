#!/usr/bin/env node
'use strict';
// Static SEO audit. Reports PASS / WARNING / ERROR / NOT TESTED. Exits 1 on any ERROR.
// It inspects HTML on disk only: it cannot show that Google has indexed anything.
const fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '..');
const BASE = 'https://obsidian-developers.vercel.app';
const SKIP = new Set(['node_modules', '.git', '.github', 'scripts', 'tests', 'docs']);
const files = [];
(function walk(d) { for (const e of fs.readdirSync(d, { withFileTypes: true })) {
  if (SKIP.has(e.name)) continue; const p = path.join(d, e.name);
  if (e.isDirectory()) walk(p); else if (e.name.endsWith('.html') && !e.name.includes('original')) files.push(p); } })(ROOT);
const res = []; const add = (level, file, msg) => res.push({ level, file: path.relative(ROOT, file) || '.', msg });
const titles = new Map(), descs = new Map();
const urlToFile = u => { const p = u.replace(BASE, '').split('#')[0].split('?')[0];
  const c = [path.join(ROOT, p, 'index.html'), path.join(ROOT, p)]; return c.find(x => fs.existsSync(x) && fs.statSync(x).isFile()); };
for (const f of files) {
  const raw = fs.readFileSync(f, 'utf8');
  const noindex = /<meta[^>]+name=["']robots["'][^>]+noindex/i.test(raw);
  const html = raw.replace(/<script(?![^>]*ld\+json)[\s\S]*?<\/script>/gi, '').replace(/<style[\s\S]*?<\/style>/gi, '');
  const title = (html.match(/<title>([\s\S]*?)<\/title>/i) || [])[1];
  const desc = (html.match(/<meta[^>]+name=["']description["'][^>]+content=["']([^"']*)["']/i) || [])[1];
  const canon = (html.match(/<link[^>]+rel=["']canonical["'][^>]+href=["']([^"']*)["']/i) || [])[1];
  title ? (title.length > 70 ? add('WARNING', f, `title long (${title.length})`) : add('PASS', f, 'title')) : add('ERROR', f, 'missing title');
  desc ? (desc.length < 50 || desc.length > 170 ? add('WARNING', f, `description length ${desc.length}`) : add('PASS', f, 'description')) : add('ERROR', f, 'missing meta description');
  if (!noindex) {
    const rel = path.relative(ROOT, path.dirname(f)).split(path.sep).join('/');
    const expect = BASE + '/' + (rel ? rel + '/' : '');
    canon === expect ? add('PASS', f, 'canonical') : add('ERROR', f, `canonical ${canon} != ${expect}`);
    if (title) titles.set(title, [...(titles.get(title) || []), f]); if (desc) descs.set(desc, [...(descs.get(desc) || []), f]);
  }
  const h1 = (html.match(/<h1[\s>]/gi) || []).length;
  h1 === 1 || noindex ? add('PASS', f, 'one h1') : add('ERROR', f, `h1 count ${h1}`);
  const imgs = (html.match(/<img\b[^>]*>/gi) || []).filter(t => !/\balt=/.test(t)); imgs.length ? add('ERROR', f, `${imgs.length} img without alt`) : add('PASS', f, 'img alt');
  for (const m of raw.matchAll(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/g)) {
    try { JSON.parse(m[1]); add('PASS', f, 'JSON-LD valid'); } catch (e) { add('ERROR', f, 'JSON-LD invalid: ' + e.message); } }
  for (const m of html.matchAll(/\shref=["'](\/[^"'#?]*)["']/g)) if (!urlToFile(BASE + m[1]) && !/\.(png|xml|txt|webmanifest|ico)$/.test(m[1])) add('ERROR', f, 'broken internal link ' + m[1]);
}
for (const [t, fs_] of titles) if (fs_.length > 1) add('WARNING', fs_[0], `duplicate title shared by ${fs_.length} pages`);
for (const [t, fs_] of descs) if (fs_.length > 1) add('WARNING', fs_[0], `duplicate description shared by ${fs_.length} pages`);
const sm = path.join(ROOT, 'sitemap.xml'), rb = path.join(ROOT, 'robots.txt');
if (fs.existsSync(sm)) { const locs = [...fs.readFileSync(sm, 'utf8').matchAll(/<loc>(.*?)<\/loc>/g)].map(m => m[1]);
  add('PASS', sm, `${locs.length} URLs`); for (const l of locs) if (!urlToFile(l)) add('ERROR', sm, 'sitemap URL has no file: ' + l);
  const idx = files.filter(f => !/noindex/i.test(fs.readFileSync(f, 'utf8').match(/<meta[^>]+name=["']robots["'][^>]*>/i)?.[0] || '')).length;
  idx === locs.length ? add('PASS', sm, 'sitemap covers every indexable page') : add('WARNING', sm, `sitemap ${locs.length} vs indexable pages ${idx}`);
} else add('ERROR', sm, 'sitemap.xml missing');
fs.existsSync(rb) && /Sitemap:\s*https:\/\//i.test(fs.readFileSync(rb, 'utf8')) ? add('PASS', rb, 'robots.txt references sitemap') : add('ERROR', rb, 'robots.txt missing or no Sitemap line');
add('NOT TESTED', '-', 'Google indexing, Core Web Vitals field data, live HTTP headers (test on the deployed URL)');
const count = l => res.filter(r => r.level === l).length;
for (const r of res.filter(r => r.level !== 'PASS')) console.log(`${r.level.padEnd(10)} ${r.file}: ${r.msg}`);
console.log(`\nPASS ${count('PASS')} | WARNING ${count('WARNING')} | ERROR ${count('ERROR')} | NOT TESTED ${count('NOT TESTED')}  (${files.length} HTML files)`);
if (process.argv.includes('--json')) fs.writeFileSync(path.join(ROOT, 'seo-report.json'), JSON.stringify(res, null, 1));
process.exit(count('ERROR') ? 1 : 0);
