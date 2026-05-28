import { IncidentsChart } from '@/components/dashboard/IncidentsChart';
import { SeverityDonut } from '@/components/dashboard/SeverityDonut';
import { PageHeader } from '@/components/layout/PageHeader';
import { CardSection } from '@/components/ui/Card';
import { Stat } from '@/components/ui/Stat';
import { api } from '@/lib/api';
import { formatMinutes } from '@/lib/utils';

export const dynamic = 'force-dynamic';

export default async function AnalyticsPage() {
  const [overview, top, mttr] = await Promise.all([
    api.overview().catch(() => null),
    api.topCauses(10).catch(() => []),
    api.mttr().catch(() => ({} as Record<string, number | null>)),
  ]);

  return (
    <>
      <PageHeader
        title="Executive analytics"
        description="High-signal metrics aggregated from the AI pipeline"
      />

      <div className="grid grid-cols-2 gap-4 xl:grid-cols-4">
        <Stat label="MTTR · SEV1" value={formatMinutes(mttr.SEV1 ?? null)} />
        <Stat label="MTTR · SEV2" value={formatMinutes(mttr.SEV2 ?? null)} />
        <Stat label="MTTR · SEV3" value={formatMinutes(mttr.SEV3 ?? null)} />
        <Stat label="MTTR · SEV4" value={formatMinutes(mttr.SEV4 ?? null)} />
      </div>

      <div className="mt-6 grid grid-cols-1 gap-4 xl:grid-cols-3">
        <CardSection title="Volume — last 7 days" className="xl:col-span-2">
          {overview ? <IncidentsChart data={overview.incidents_last_7_days} /> : null}
        </CardSection>
        <CardSection title="Severity distribution">
          {overview ? <SeverityDonut data={overview.by_severity} /> : null}
        </CardSection>
      </div>

      <CardSection title="Top root causes" className="mt-6">
        <table className="w-full text-sm">
          <thead className="text-[11px] uppercase tracking-wider text-text-subtle">
            <tr className="border-b border-border-subtle">
              <th className="px-3 py-2 text-left font-medium">#</th>
              <th className="px-3 py-2 text-left font-medium">Root cause</th>
              <th className="px-3 py-2 text-left font-medium">Count</th>
              <th className="px-3 py-2 text-left font-medium">Avg. confidence</th>
            </tr>
          </thead>
          <tbody>
            {top.map((c, i) => (
              <tr key={i} className="border-b border-border-subtle last:border-0">
                <td className="px-3 py-2 font-mono text-text-subtle">{i + 1}</td>
                <td className="px-3 py-2">{c.root_cause}</td>
                <td className="px-3 py-2 font-mono">{c.count}</td>
                <td className="px-3 py-2 font-mono">
                  {Math.round(c.avg_confidence * 100)}%
                </td>
              </tr>
            ))}
            {top.length === 0 && (
              <tr>
                <td colSpan={4} className="px-3 py-8 text-center text-text-muted">
                  Not enough data yet.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </CardSection>

      <CardSection title="Category mix" className="mt-6">
        {overview && (
          <div className="space-y-2">
            {Object.entries(overview.by_category)
              .sort((a, b) => b[1] - a[1])
              .map(([k, v]) => {
                const total = Object.values(overview.by_category).reduce(
                  (a, b) => a + b,
                  0
                );
                const pct = total > 0 ? (v / total) * 100 : 0;
                return (
                  <div key={k}>
                    <div className="flex items-center justify-between text-xs">
                      <span className="font-mono text-text-muted">{k}</span>
                      <span className="text-text-subtle">
                        {v} · {pct.toFixed(0)}%
                      </span>
                    </div>
                    <div className="mt-1 h-1.5 w-full overflow-hidden rounded bg-bg-elevated">
                      <div
                        className="h-full bg-gradient-to-r from-accent to-purple-400"
                        style={{ width: `${pct}%` }}
                      />
                    </div>
                  </div>
                );
              })}
          </div>
        )}
      </CardSection>
    </>
  );
}
