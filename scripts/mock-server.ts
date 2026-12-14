/**
 * mock-server.ts — serves the test API over real HTTP so requests show in the
 * browser's Network tab. Angular's dev server proxies /api here
 * (see apps/student-portal/proxy.conf.json).
 *
 *   npm run mock-api            (PORT=3000 by default)
 */
import { createServer } from 'node:http';
import { dispatch } from '../shared/services/test/testRouter';
import '../shared/services/test/index';

const PORT = Number(process.env['PORT'] ?? 3000);

const server = createServer(async (req, res) => {
  const [pathname = '/', queryString] = (req.url ?? '/').split('?');

  const chunks: Buffer[] = [];
  for await (const chunk of req) chunks.push(chunk as Buffer);
  const rawBody = Buffer.concat(chunks).toString('utf-8');

  let body: Record<string, unknown> = {};
  if (rawBody) {
    try { body = JSON.parse(rawBody) as Record<string, unknown>; } catch { body = {}; }
  }
  if (queryString) {
    body['params'] = { ...(body['params'] as object | undefined), ...Object.fromEntries(new URLSearchParams(queryString)) };
  }

  const result = await dispatch(req.method ?? 'GET', pathname, { body, headers: req.headers });

  res.statusCode = result.status;
  res.setHeader('Content-Type', 'application/json');
  res.setHeader('Cache-Control', 'no-store');
  res.end(JSON.stringify(result.body));
});

server.listen(PORT, () => console.info(`LMS test API listening on http://localhost:${PORT}/api/v1`));
