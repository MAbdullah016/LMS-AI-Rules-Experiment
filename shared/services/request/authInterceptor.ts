import { API_URL } from '../api_url';
import type { RefreshResponse } from '../../api/response-models/login.response';
import * as tokenStore from './tokenStore';

/**
 * withAuthHeader — makes the JWT apply to every authenticated call. Uses a raw
 * fetch() (not httpClient) on purpose: httpClient imports this file, so this
 * file cannot import httpClient back without a circular dependency.
 */
export async function withAuthHeader(headers: Record<string, string> = {}): Promise<Record<string, string>> {
  if (!tokenStore.hasSession()) return headers;

  if (tokenStore.isAccessTokenExpired()) {
    const refresh = tokenStore.getRefreshToken();
    if (!refresh) {
      tokenStore.clearSession();
      return headers;
    }

    const { method, url } = API_URL.AUTH.REFRESH;
    const res = await fetch(url, {
      method,
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ refresh }),
      cache: 'no-store',
    });

    if (res.ok) {
      const data = (await res.json()) as RefreshResponse;
      tokenStore.updateAccessToken(data.access, data.expires_in);
    } else {
      tokenStore.clearSession();
      return headers;
    }
  }

  return { ...headers, Authorization: `Bearer ${tokenStore.getAccessToken()}` };
}
