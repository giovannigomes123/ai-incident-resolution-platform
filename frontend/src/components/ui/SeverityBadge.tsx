import { cn, severityColor } from '@/lib/utils';

export function SeverityBadge({ severity }: { severity: string }) {
  return (
    <span className={cn('badge', severityColor(severity))}>
      <span
        className={cn(
          'h-1.5 w-1.5 rounded-full',
          severity === 'SEV1' && 'bg-sev-1 animate-pulse-dot',
          severity === 'SEV2' && 'bg-sev-2',
          severity === 'SEV3' && 'bg-sev-3',
          severity === 'SEV4' && 'bg-sev-4'
        )}
      />
      {severity}
    </span>
  );
}
