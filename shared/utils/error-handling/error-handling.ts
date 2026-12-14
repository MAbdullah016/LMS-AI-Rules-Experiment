import type { ErrorEnvelope } from '../../api/contracts/envelope.contract';

/** Normalizes anything thrown / returned into the { code, message } shape screens show. */
export function toDisplayError(
  err: unknown,
  fallbackMessage = 'Something went wrong. Please try again.',
): { code: string; message: string } {
  const e = err as { code?: unknown; message?: unknown } | null;
  if (e && typeof e.code === 'string' && typeof e.message === 'string') {
    return { code: e.code, message: e.message };
  }
  return { code: 'UNKNOWN', message: fallbackMessage };
}

/** Field-level messages from a VALIDATION_FAILED envelope (empty object otherwise). */
export function fieldErrorsOf(env: ErrorEnvelope): Record<string, string> {
  return env.field_errors ?? {};
}
