import { SeverityBadge } from '@/components/ui/SeverityBadge';
import { StatusBadge } from '@/components/ui/StatusBadge';
import type { Incident } from '@/lib/api';
import { formatMinutes, formatRelative } from '@/lib/utils';
import Link from 'next/link';

export function IncidentTable({ items }: { items: Incident[] }) {
  if (items.length === 0) {
    return (
      <div className="card flex flex-col items-center justify-center py-16 text-center">
        <p className="text-sm text-text-muted">No incidents match your filters.</p>
      </div>
    );
  }
  return (
    <div className="card overflow-hidden">
      <table className="w-full text-sm">
        <thead className="text-[11px] uppercase tracking-wider text-text-subtle">
          <tr className="border-b border-border-subtle">
            <th className="px-4 py-2.5 text-left font-medium">Incident</th>
            <th className="px-4 py-2.5 text-left font-medium">Severity</th>
            <th className="px-4 py-2.5 text-left font-medium">Status</th>
            <th className="px-4 py-2.5 text-left font-medium">Category</th>
            <th className="px-4 py-2.5 text-left font-medium">Reporter</th>
            <th className="px-4 py-2.5 text-left font-medium">MTTR</th>
            <th className="px-4 py-2.5 text-left font-medium">Created</th>
          </tr>
        </thead>
        <tbody>
          {items.map((i) => (
            <tr
              key={i.id}
              className="border-b border-border-subtle last:border-0 hover:bg-bg-elevated/60"
            >
              <td className="px-4 py-3">
                <Link
                  href={`/incidents/${i.id}`}
                  className="block max-w-[420px] truncate font-medium hover:text-accent"
                >
                  {i.title}
                </Link>
                {i.tags.length > 0 && (
                  <div className="mt-1 flex flex-wrap gap-1">
                    {i.tags.slice(0, 4).map((t) => (
                      <span
                        key={t}
                        className="rounded border border-border bg-bg-elevated px-1.5 py-0.5 font-mono text-[10px] text-text-muted"
                      >
                        {t}
                      </span>
                    ))}
                  </div>
                )}
              </td>
              <td className="px-4 py-3">
                <SeverityBadge severity={i.severity} />
              </td>
              <td className="px-4 py-3">
                <StatusBadge status={i.status} />
              </td>
              <td className="px-4 py-3 font-mono text-xs text-text-muted">
                {i.category}
              </td>
              <td className="px-4 py-3 text-xs text-text-muted">{i.reporter}</td>
              <td className="px-4 py-3 font-mono text-xs">
                {formatMinutes(i.duration_minutes)}
              </td>
              <td className="px-4 py-3 text-xs text-text-muted">
                {formatRelative(i.created_at)}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
