export const CNIC_PATTERN = /^\d{5}-\d{7}-\d$/;
export const PK_MOBILE_PATTERN = /^03\d{2}-\d{7}$/;

export function isValidCnic(v: string): boolean {
  return CNIC_PATTERN.test(v);
}

export function isValidPkMobile(v: string): boolean {
  return PK_MOBILE_PATTERN.test(v);
}
