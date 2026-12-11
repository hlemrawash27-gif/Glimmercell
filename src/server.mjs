import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import { dirname, resolve } from 'node:path';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const files = new Map([
  ['/', ['studio/index.html', 'text/html; charset=utf-8']],
  ['/app.js', ['studio/app.js', 'text/javascript; charset=utf-8']],
  ['/style.css', ['studio/style.css', 'text/css; charset=utf-8']],
  ['/fonts/novem___.ttf', ['studio/fonts/novem___.ttf', 'font/ttf']],
  ['/project.mjs', ['src/project.mjs', 'text/javascript; charset=utf-8']],
  ['/lighting.mjs', ['src/lighting.mjs', 'text/javascript; charset=utf-8']],
  ['/logo.png', ['assets/logo.png', 'image/png']]
]);
const port = Number(process.env.GLIMMERCELL_PORT ?? 4173);
if (!Number.isInteger(port) || port < 1 || port > 65535) throw new Error('Invalid GLIMMERCELL_PORT');
const server = createServer(async (request, response) => {
  const pathname = new URL(request.url, 'http://localhost').pathname;
  const entry = files.get(pathname);
  if (!entry || request.method !== 'GET') { response.writeHead(404); response.end('Not found'); return; }
  try {
    const body = await readFile(resolve(root, entry[0]));
    response.writeHead(200, { 'content-type': entry[1], 'cache-control': 'no-store', 'x-content-type-options': 'nosniff' });
    response.end(body);
  } catch {
    response.writeHead(500); response.end('Studio asset missing');
  }
});
server.listen(port, '127.0.0.1', () => console.log(`Glimmercell Studio: http://127.0.0.1:${port}`));
