/**
 * Every function in shared/services/handlers/ resolves to one of these two
 * shapes. errorHandler.toEnvelope() produces them from an httpClient result,
 * and every screen checks `res.status === 'success'` against them.
 */
export interface SuccessEnvelope<T> {
  status: 'success';
  data: T;
}

export interface ErrorEnvelope {
  status: 'error';
  /** e.g. 'DUPLICATE_CNIC', 'VALIDATION_FAILED', 'NOT_FOUND', 'NETWORK_ERROR' */
  code: string;
  /** Human-readable, safe to show directly in the UI. */
  message: string;
  /** Present for VALIDATION_FAILED: field name -> message. */
  field_errors?: Record<string, string>;
  [extra: string]: unknown;
}

export type Envelope<T> = SuccessEnvelope<T> | ErrorEnvelope;

/** What httpClient resolves with: the raw HTTP status plus the parsed JSON body. */
export interface HttpResult {
  status: number;
  body: unknown;
}
