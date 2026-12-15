/** 30 -> "30 days", 1 -> "1 day" */
export function formatDays(days: number): string {
  return `${days} ${days === 1 ? 'day' : 'days'}`;
}

/** 24 -> "24 learning hours" */
export function formatLearningHours(hours: number): string {
  return `${hours} learning ${hours === 1 ? 'hour' : 'hours'}`;
}
