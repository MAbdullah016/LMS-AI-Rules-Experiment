export type EnvName = 'development' | 'production';

export interface EnvConfig {
  /** Origin of the backend. null/'' = same origin (dev: Angular proxy -> test API). */
  API_BASE_URL: string | null;
  /** true = requests are answered by shared/services/test (the temporary backend). */
  USE_TEST_API: boolean;
}

/** Placeholder until the real backend exists — swap API_BASE_URL when it is live. */
export const ENV: Record<EnvName, EnvConfig> = {
  development: { API_BASE_URL: null, USE_TEST_API: true },
  production: { API_BASE_URL: 'https://api.lms.example.com', USE_TEST_API: false },
};

export const CURRENT_ENV: EnvName = 'development';
