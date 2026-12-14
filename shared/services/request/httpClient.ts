import type { HttpResult } from '../../api/contracts/envelope.contract';
import type { ApiEndpoint, HttpMethod } from '../api_url';
import { withAuthHeader } from './authInterceptor';

export interface RequestOptions {
  body?: unknown;
  /** Query string values. */
  params?: Record<string, string | number | boolean>;
  /** Fills :id-style segments in the endpoint url. */
  pathParams?: Record<string, string | number>;
  /** Default true. Public endpoints (registration, login) pass false. */
  requireAuth?: boolean;
}

type VerbOptions = Omit<RequestOptions, 'body'>;
type Target = ApiEndpoint | string;

function buildUrl(
  template: string,
  pathParams?: RequestOptions['pathParams'],
  params?: RequestOptions['params'],
): string {
  let url = template;
  if (pathParams) {
    for (const [key, value] of Object.entries(pathParams)) {
      url = url.replace(`:${key}`, encodeURIComponent(String(value)));
    }
  }
  if (params) {
    const query = new URLSearchParams(
      Object.entries(params).map(([k, v]) => [k, String(v)] as [string, string]),
    ).toString();
    if (query) url += `${url.includes('?') ? '&' : '?'}${query}`;
  }
  return url;
}

/**
 * request — the implementation every verb below calls. Takes an API_URL entry
 * ({ method, url }) so "where" (api_url.ts) and "how" (this file) stay separate.
 *
 * Makes a REAL fetch(), so requests show in the browser's Network tab (in dev
 * they are proxied to the test API, see the app's proxy.conf.json).
 */
async function request(endpoint: ApiEndpoint, opts: RequestOptions = {}): Promise<HttpResult> {
  const { body, params, pathParams, requireAuth = true } = opts;

  let headers: Record<string, string> = { 'Content-Type': 'application/json' };
  if (requireAuth) headers = await withAuthHeader(headers);

  const url = buildUrl(endpoint.url, pathParams, params);

  try {
    const res = await fetch(url, {
      method: endpoint.method,
      headers,
      body: body !== undefined && endpoint.method !== 'GET' ? JSON.stringify(body) : undefined,
      cache: 'no-store', // otherwise the browser can serve a stale cached GET
    });

    let responseBody: unknown = null;
    try {
      responseBody = await res.json();
    } catch {
      responseBody = null;
    }
    return { status: res.status, body: responseBody };
  } catch {
    // fetch() only throws when the server cannot be reached at all.
    return {
      status: 0,
      body: { code: 'NETWORK_ERROR', message: 'Cannot reach the server. Check your connection and try again.' },
    };
  }
}

/** Accepts a raw url string or a full api_url entry; the verb always wins over the entry's own method. */
function toEndpoint(target: Target, method: HttpMethod): ApiEndpoint {
  return typeof target === 'string' ? { method, url: target } : { method, url: target.url };
}

/** get/post/put/patch/delete — same shape as any REST client, so call sites read naturally. */
export const httpClient = {
  request,
  get: (target: Target, opts?: VerbOptions) => request(toEndpoint(target, 'GET'), opts),
  post: (target: Target, body?: unknown, opts?: VerbOptions) => request(toEndpoint(target, 'POST'), { ...opts, body }),
  put: (target: Target, body?: unknown, opts?: VerbOptions) => request(toEndpoint(target, 'PUT'), { ...opts, body }),
  patch: (target: Target, body?: unknown, opts?: VerbOptions) => request(toEndpoint(target, 'PATCH'), { ...opts, body }),
  delete: (target: Target, opts?: VerbOptions) => request(toEndpoint(target, 'DELETE'), opts),
};
