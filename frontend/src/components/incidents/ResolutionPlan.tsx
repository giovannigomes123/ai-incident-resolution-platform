import type { FixStep } from '@/lib/api';
import { cn } from '@/lib/utils';
import { CheckCircle2, ShieldAlert } from 'lucide-react';

export function ResolutionPlan({ fixes }: { fixes: FixStep[] }) {
  if (!fixes || fixes.length === 0) {
    return <p className="text-sm text-text-muted">No resolution plan produced.</p>;
  }
  return (
    <ol className="space-y-3">
      {fixes
        .slice()
        .sort((a, b) => a.order - b.order)
        .map((f) => (
          <li
            key={f.order}
            className="rounded-lg border border-border bg-bg-subtle/60 p-3"
          >
            <div className="flex items-start gap-3">
              <div
                className={cn(
                  'mt-0.5 grid h-7 w-7 shrink-0 place-items-center rounded-md',
                  f.kind === 'mitigation'
                    ? 'bg-warning/10 text-warning'
                    : 'bg-success/10 text-success'
                )}
              >
                {f.kind === 'mitigation' ? (
                  <ShieldAlert className="h-3.5 w-3.5" />
                ) : (
                  <CheckCircle2 className="h-3.5 w-3.5" />
                )}
              </div>
              <div className="min-w-0 flex-1">
                <div className="flex flex-wrap items-center gap-2">
                  <span className="font-mono text-[11px] text-text-subtle">
                    #{f.order}
                  </span>
                  <span className="text-sm font-medium">{f.title}</span>
                  <span
                    className={cn(
                      'badge',
                      f.kind === 'mitigation'
                        ? 'border-warning/40 text-warning bg-warning/10'
                        : 'border-success/40 text-success bg-success/10'
                    )}
                  >
                    {f.kind}
                  </span>
                  <span
                    className={cn(
                      'badge',
                      f.risk === 'low' && 'border-success/40 text-success bg-success/10',
                      f.risk === 'medium' && 'border-warning/40 text-warning bg-warning/10',
                      f.risk === 'high' && 'border-danger/40 text-danger bg-danger/10'
                    )}
                  >
                    risk: {f.risk}
                  </span>
                </div>
                <p className="mt-1 text-sm text-text-muted">{f.description}</p>
                <div className="mt-2 flex flex-wrap items-center gap-3 text-[11px] text-text-subtle">
                  <span>owner: <span className="text-text-muted">{f.owner}</span></span>
                  <span>·</span>
                  <span>~{f.estimate_minutes} min</span>
                </div>
              </div>
            </div>
          </li>
        ))}
    </ol>
  );
}
