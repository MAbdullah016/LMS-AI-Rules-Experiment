/**
 * testRouter.ts — the temporary backend's routing layer. Conceptually this IS
 * "the backend" for now: it matches method + path, reads the bearer token, and
 * hands off to a handler. scripts/mock-server.ts is the only thing that calls
 * dispatch(): it bridges real HTTP requests into this function.
 *
 * Tokens are fake: `mock.jwt.access.<applicant|user>.<id>.<stamp>`. Nothing is
 * signed or verified — the real backend does that. What this layer DOES enforce
 * is the contract: protected routes need a token, and the token says who you are.
 */
export interface AuthInfo {
  kind: 'applicant' | 'user';
  id: number;
}
export interface RouteContext {
  params: Record<string, string>;
  body: Record<string, unknown>;
  /** Who the bearer token belongs to. Null on public routes called without a token. */
  auth: AuthInfo | null;
}
export interface RouteResult {
  status: number;
  body: unknown;
}
type RouteHandler = (ctx: RouteContext) => RouteResult | Promise<RouteResult>;
type Headers = Record<string, string | string[] | undefined>;

interface Route {
  method: string;
  pattern: string;
  handler: RouteHandler;
  requireAuth: boolean;
}

const routes: Route[] = [];

/** @param pattern e.g. '/api/v1/applicants/me/eligibility/' */
export function registerRoute(
  method: string,
  pattern: string,
  handler: RouteHandler,
  { requireAuth = true }: { requireAuth?: boolean } = {},
): void {
  routes.push({ method, pattern, handler, requireAuth });
}

/** Token format helpers — shared with the auth + applicant handlers that issue tokens. */
export function issueTokenPair(kind: AuthInfo['kind'], id: number): { access: string; refresh: string } {
  const stamp = Date.now();
  return { access: `mock.jwt.access.${kind}.${id}.${stamp}`, refresh: `mock.jwt.refresh.${kind}.${id}.${stamp}` };
}

export function parseToken(token: string, type: 'access' | 'refresh'): AuthInfo | null {
  const [mock, jwt, t, kind, id] = token.split('.');
  const n = Number(id);
  if (mock !== 'mock' || jwt !== 'jwt' || t !== type) return null;
  if ((kind !== 'applicant' && kind !== 'user') || !Number.isInteger(n)) return null;
  return { kind, id: n };
}

function authFrom(headers: Headers): AuthInfo | null {
  const raw = headers['authorization'] ?? headers['Authorization'];
  const header = Array.isArray(raw) ? raw[0] : raw;
  if (typeof header !== 'string' || !header.startsWith('Bearer ')) return null;
  return parseToken(header.slice('Bearer '.length), 'access');
}

function matchPath(pattern: string, path: string): Record<string, string> | null {
  const patternParts = pattern.split('/').filter(Boolean);
  const pathParts = path.split('/').filter(Boolean);
  if (patternParts.length !== pathParts.length) return null;

  const params: Record<string, string> = {};
  for (let i = 0; i < patternParts.length; i += 1) {
    const part = patternParts[i] as string;
    const actual = pathParts[i] as string;
    if (part.startsWith(':')) params[part.slice(1)] = decodeURIComponent(actual);
    else if (part !== actual) return null;
  }
  return params;
}

/** dispatch — always resolves with { status, body }, same as awaiting a real fetch().json(). */
export async function dispatch(
  method: string,
  path: string,
  { body = {}, headers = {} }: { body?: Record<string, unknown>; headers?: Headers } = {},
): Promise<RouteResult> {
  const route = routes.find((r) => r.method === method && matchPath(r.pattern, path));

  if (!route) {
    return { status: 404, body: { code: 'NOT_FOUND', message: `No route for ${method} ${path}` } };
  }

  const auth = authFrom(headers);
  if (route.requireAuth && !auth) {
    return { status: 401, body: { code: 'UNAUTHORIZED', message: 'Authentication required.' } };
  }

  const params = matchPath(route.pattern, path) ?? {};
  try {
    return await route.handler({ params, body, auth });
  } catch (err) {
    const message = err instanceof Error ? err.message : 'Unexpected error.';
    return { status: 500, body: { code: 'SERVER_ERROR', message } };
  }
}
