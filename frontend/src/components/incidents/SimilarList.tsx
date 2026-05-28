import type { SimilarIncident } from '@/lib/api';
import Link from 'next/link';

export function SimilarList({ items }: { items: SimilarIncident[] }) {
  if (!items || items.length === 0) {
    return (
      <p className="text-sm text-text-muted">
        No similar incidents in memory yet.
      </p>
    );
  }
  return (
    <ul className="space-y-2">
      {items.map((s) => (
        <li
          key={s.incident_id}
          className="group rounded-lg border border-border bg-bg-subtle/60 p-3 hover:border-accent/40"
        >
          <div className="flex items-start justify-between gap-3">
            <Link
              href={`/incidents/${s.incident_id}`}
              className="flex-1 truncate text-sm font-medium hover:text-accent"
            >
              {s.title}
            </Link>
            <span className="shrink-0 rounded-md border border-accent/30 bg-accent/10 px-1.5 py-0.5 font-mono text-[11px] text-accent">
              {(s.score * 100).toFixed(0)}%
            </span>
          </div>
          <p className="mt-1 line-clamp-2 text-xs text-text-muted">{s.summary}</p>
        </li>
      ))}
    </ul>
  );
}
