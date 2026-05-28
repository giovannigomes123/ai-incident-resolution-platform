import type { TimelineEntry } from '@/lib/api';

export function Timeline({ entries }: { entries: TimelineEntry[] }) {
  if (!entries || entries.length === 0) {
    return <p className="text-sm text-text-muted">No timeline produced.</p>;
  }
  return (
    <ol className="relative space-y-4 border-l border-border-subtle pl-5">
      {entries.map((e, i) => (
        <li key={i} className="relative">
          <span className="absolute -left-[26px] top-1.5 h-2.5 w-2.5 rounded-full border-2 border-accent bg-bg" />
          <div className="flex items-center gap-2">
            <span className="rounded-md border border-border bg-bg-elevated px-1.5 py-0.5 font-mono text-[11px] text-text-muted">
              {e.t}
            </span>
          </div>
          <p className="mt-1 text-sm text-text">{e.event}</p>
        </li>
      ))}
    </ol>
  );
}
