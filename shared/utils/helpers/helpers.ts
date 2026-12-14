export function groupBy<T>(items: readonly T[], keyFn: (item: T) => string): Record<string, T[]> {
  return items.reduce<Record<string, T[]>>((acc, item) => {
    (acc[keyFn(item)] ||= []).push(item);
    return acc;
  }, {});
}
