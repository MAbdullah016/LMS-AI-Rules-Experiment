import type { Envelope, ErrorEnvelope, HttpResult } from '../../api/contracts/envelope.contract';

export function isSuccess(res: HttpResult): boolean {
  return res.status >= 200 && res.status < 300;
}

const CODE_BY_STATUS: Record<number, string> = {
  400: 'VALIDATION_FAILED',
  401: 'UNAUTHORIZED',
  403: 'FORBIDDEN',
  404: 'NOT_FOUND',
  409: 'CONFLICT',
  422: 'VALIDATION_FAILED',
};

function fallbackCode(status: number): string {
  return CODE_BY_STATUS[status] ?? (status >= 500 ? 'SERVER_ERROR' : 'UNKNOWN');
}

/** DRF serializer errors look like { field: ["msg", ...] } — keep the first message per field. */
function firstMessages(body: Record<string, unknown>): Record<string, string> {
  return Object.fromEntries(
    Object.entries(body).map(([k, v]) => [k, String(Array.isArray(v) ? (v[0] ?? '') : v)] as [string, string]),
  );
}

/**
 * toEnvelope — converts { status, body } into { status: 'success', data } or
 * { status: 'error', code, message, ... }. Handlers never expose raw HTTP
 * status codes to screens: this is the seam that keeps screens unaware of HTTP.
 *
 * Understands three error body shapes, so the same handlers work against the
 * test API and a stock Django REST Framework backend:
 *   1. { code, message, field_errors? }   (test API / a custom DRF exception handler)
 *   2. { message } or { detail }          (DRF default for auth / permission / 404; the reference's ApplicationException)
 *   3. { field: ["msg"], ... }            (DRF serializer validation, HTTP 400)
 * When `code` is missing it is derived from the HTTP status.
 */
export function toEnvelope<T>(res: HttpResult): Envelope<T> {
  if (isSuccess(res)) {
    return { status: 'success', data: res.body as T };
  }
  const body: Record<string, unknown> =
    res.body && typeof res.body === 'object' && !Array.isArray(res.body) ? (res.body as Record<string, unknown>) : {};

  const hasEnvelopeKeys = 'code' in body || 'message' in body || 'detail' in body;
  if (!hasEnvelopeKeys && (res.status === 400 || res.status === 422) && Object.keys(body).length > 0) {
    return {
      status: 'error',
      code: 'VALIDATION_FAILED',
      message: 'Please correct the highlighted fields.',
      field_errors: firstMessages(body),
    };
  }

  const { code, message, detail, ...rest } = body;
  const text = typeof message === 'string' ? message : typeof detail === 'string' ? detail : null;
  const error: ErrorEnvelope = {
    ...rest,
    status: 'error',
    code: typeof code === 'string' ? code : fallbackCode(res.status),
    message: text ?? 'Something went wrong. Please try again.',
  };
  return error;
}
