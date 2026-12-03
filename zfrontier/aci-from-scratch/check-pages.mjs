/**
 * Light smoke test: hub + class pages load; prev/next/hub links return 200; no page errors.
 * From repo root:
 *   npx --yes playwright@1.49.1 install chromium
 *   node zfrontier/aci-from-scratch/check-pages.mjs
 */
import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const repoRoot = path.resolve(__dirname, '../..');
const pages = [
  '/zfrontier/aci-from-scratch/index.html',
  '/zfrontier/aci-from-scratch/class-01-why-aci.html',
  '/zfrontier/aci-from-scratch/class-02-ecmp-routed-fabric.html',
  '/zfrontier/aci-from-scratch/class-03-spine-leaf.html',
  '/zfrontier/aci-from-scratch/class-04-fabric-discovery.html',
  '/zfrontier/aci-from-scratch/class-05-isis-apic-cluster.html',
  '/zfrontier/aci-from-scratch/class-06-mtu-vxlan-arp-flooding.html',
];

function contentType(fp) {
  if (fp.endsWith('.css')) return 'text/css';
  if (fp.endsWith('.html')) return 'text/html; charset=utf-8';
  return 'application/octet-stream';
}

const server = createServer(async (req, res) => {
  try {
    const url = new URL(req.url || '/', 'http://127.0.0.1');
    let fp = path.join(repoRoot, decodeURIComponent(url.pathname));
    if (url.pathname.endsWith('/')) fp = path.join(fp, 'index.html');
    const data = await readFile(fp);
    res.writeHead(200, { 'Content-Type': contentType(fp) });
    res.end(data);
  } catch {
    res.writeHead(404);
    res.end('not found');
  }
});

await new Promise((r) => server.listen(0, '127.0.0.1', r));
const { port } = server.address();
const base = `http://127.0.0.1:${port}`;
let failed = false;

const browser = await chromium.launch();
const context = await browser.newContext();
for (const route of pages) {
  const errors = [];
  const page = await context.newPage();
  page.on('pageerror', (e) => errors.push(String(e)));
  page.on('console', (msg) => {
    if (msg.type() === 'error') errors.push(msg.text());
  });
  const resp = await page.goto(base + route, { waitUntil: 'domcontentloaded' });
  if (!resp || !resp.ok()) {
    failed = true;
    console.error('FAIL load', route, resp && resp.status());
    await page.close();
    continue;
  }
  const hrefs = await page.$$eval('nav.pn a[href]', (as) => as.map((a) => a.getAttribute('href')));
  for (const href of hrefs) {
    const target = new URL(href, base + route).pathname;
    const lr = await page.request.get(base + target);
    if (!lr.ok()) {
      failed = true;
      console.error('FAIL link', route, '->', target, lr.status());
    }
  }
  const css = await page.request.get(base + '/zfrontier/aci-from-scratch/aci-class.css');
  if (!css.ok()) {
    failed = true;
    console.error('FAIL css', css.status());
  }
  if (errors.length) {
    failed = true;
    console.error('FAIL console', route, errors);
  } else {
    console.log('OK', route);
  }
  await page.close();
}
await browser.close();
server.close();
process.exit(failed ? 1 : 0);