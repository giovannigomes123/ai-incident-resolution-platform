import { cn, confidenceColor } from '@/lib/utils';

export function ConfidenceGauge({ value }: { value: number }) {
  const pct = Math.round(value * 100);
  return (
    <div className="card flex items-center gap-4 px-5 py-4">
      <div className="relative h-16 w-16">
        <svg viewBox="0 0 36 36" className="h-16 w-16 -rotate-90">
          <circle
            cx="18"
            cy="18"
            r="15.91"
            fill="none"
            stroke="#1f2128"
            strokeWidth="3"
          />
          <circle
            cx="18"
            cy="18"
            r="15.91"
            fill="none"
            stroke="currentColor"
            strokeWidth="3"
            strokeDasharray={`${pct} ${100 - pct}`}
            strokeLinecap="round"
            className={confidenceColor(value)}
          />
        </svg>
        <div className="absolute inset-0 flex items-center justify-center text-sm font-semibold">
          {pct}%
        </div>
      </div>
      <div>
        <div className="text-[11px] uppercase tracking-wider text-text-subtle">
          AI confidence
        </div>
        <div
          className={cn(
            'text-sm font-medium',
            confidenceColor(value)
          )}
        >
          {value >= 0.85
            ? 'High — strong historical match'
            : value >= 0.6
            ? 'Medium — reasonable hypothesis'
            : 'Low — needs human review'}
        </div>
      </div>
    </div>
  );
}
