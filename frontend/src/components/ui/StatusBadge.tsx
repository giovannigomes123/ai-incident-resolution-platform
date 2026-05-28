import { cn, statusColor } from '@/lib/utils';

export function StatusBadge({ status }: { status: string }) {
  return <span className={cn('badge', statusColor(status))}>{status}</span>;
}
