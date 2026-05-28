import { type ClassValue, clsx } from 'clsx';
import { twMerge } from 'tailwind-merge';

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatRelative(iso: string | Date): string {
  const date = typeof iso === 'string' ? new Date(iso) : iso;
  const diffSec = Math.round((Date.now() - date.getTime()) / 1000);
  if (diffSec < 60) return `${diffSec}s ago`;
  const diffMin = Math.round(diffSec / 60);
  if (diffMin < 60) return `${diffMin}m ago`;
  const diffHour = Math.round(diffMin / 60);
  if (diffHour < 24) return `${diffHour}h ago`;
  const diffDay = Math.round(diffHour / 24);
  if (diffDay < 7) return `${diffDay}d ago`;
  return date.toLocaleDateString(undefined, {
    month: 'short',
    day: 'numeric',
    year: 'numeric',
  });
}

export function formatMinutes(min: number | null | undefined): string {
  if (min === null || min === undefined) return '—';
  if (min < 60) return `${Math.round(min)}m`;
  const h = Math.floor(min / 60);
  const rest = Math.round(min % 60);
  return `${h}h ${rest}m`;
}

export function severityColor(sev: string): string {
  return {
    SEV1: 'border-sev-1/40 text-sev-1 bg-sev-1/10',
    SEV2: 'border-sev-2/40 text-sev-2 bg-sev-2/10',
    SEV3: 'border-sev-3/40 text-sev-3 bg-sev-3/10',
    SEV4: 'border-sev-4/40 text-sev-4 bg-sev-4/10',
  }[sev] ?? 'border-border text-text-muted bg-bg-elevated';
}

export function statusColor(s: string): string {
  return {
    open: 'border-warning/40 text-warning bg-warning/10',
    analyzing: 'border-accent/40 text-accent bg-accent/10',
    resolved: 'border-success/40 text-success bg-success/10',
    closed: 'border-border text-text-muted bg-bg-elevated',
  }[s] ?? 'border-border text-text-muted bg-bg-elevated';
}

export function confidenceColor(c: number): string {
  if (c >= 0.85) return 'text-success';
  if (c >= 0.6) return 'text-warning';
  return 'text-danger';
}
