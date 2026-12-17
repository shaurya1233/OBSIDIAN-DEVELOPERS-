#!/usr/bin/env node
'use strict';
// Builds sitemap.xml from the real index.html files on disk. Skips noindex pages and 404.html.
const fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '..');
const BASE = 'https://obsidian-developers.vercel.app';
const SKIP = new Set(['node_modules', '.git', '.github', 'scripts', 'tests', 'docs']);
function walk(dir, out = []) {
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    if (SKIP.has(e.name)) continue;
    const p = path.join(dir, e.name);
    if (e.isDirectory()) walk(p, out);
    else if (e.name === 'index.html' && !p.includes('original')) out.push(p);
  }
  return out;
}
const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const entries = walk(ROOT).filter(f => !/<meta[^>]+name=["']robots["'][^>]+noindex/i.test(fs.readFileSync(f, 'utf8'))).map(f => {
  const rel = path.relative(ROOT, path.dirname(f)).split(path.sep).join('/');
  return { loc: BASE + '/' + (rel ? rel + '/' : ''), lastmod: fs.statSync(f).mtime.toISOString().slice(0, 10) };
}).sort((a, b) => a.loc.length - b.loc.length || a.loc.localeCompare(b.loc));
const xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
  entries.map(e => `  <url><loc>${esc(e.loc)}</loc><lastmod>${e.lastmod}</lastmod></url>`).join('\n') + '\n</urlset>\n';
fs.writeFileSync(path.join(ROOT, 'sitemap.xml'), xml);
console.log(`sitemap.xml written with ${entries.length} URLs`);
