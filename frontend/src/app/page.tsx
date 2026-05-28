import { IncidentsChart } from '@/components/dashboard/IncidentsChart';
import { SeverityDonut } from '@/components/dashboard/SeverityDonut';
import { CardSection } from '@/components/ui/Card';
import { SeverityBadge } from '@/components/ui/SeverityBadge';
import { Stat } from '@/components/ui/Stat';
import { StatusBadge } from '@/components/ui/StatusBadge';
import { PageHeader } from '@/components/layout/PageHeader';
import { api } from '@/lib/api';
import { formatMinutes, formatRelative } from '@/lib/utils';
import { Activity, AlertTriangle, BrainCircuit, Clock, Plus } from 'lucide-react';
import Link from 'next/link';

export const dynamic = 'force-dynamic';

export default async function DashboardPage() {
  const [overview, recent, topCauses] = await Promise.all([
    api.overview().catch(() => null),
    api.listIncidents({ limit: 6 }).catch(() => null),
    api.topCauses(5).catch(() => []),
  ]);

  return (
    <>
      <PageHeader
        title="Operations dashboard"
        description="Real-time view of incidents, AI confidence, and top causes."
        actions={
          <Link href="/incidents?new=1" className="btn-primary">
            <Plus className="h-4 w-4" /> New incident
          </Link>
        }
      />

      <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-4">
        <Stat
          label="Open incidents"
          value={overview?.open_incidents ?? '—'}
          hint="Currently active or analyzing"
          icon={<AlertTriangle className="h-4 w-4" />}
          trend={overview && overview.open_incidents > 0 ? 'up' : 'flat'}
        />
        <Stat
          label="Resolved"
          value={overview?.resolved_incidents ?? '—'}
          hint="All-time"
          icon={<Activity className="h-4 w-4" />}
        />
        <Stat
          label="Avg. resolution"
          value={formatMinutes(overview?.avg_resolution_minutes ?? null)}
          hint="MTTR across resolved incidents"
          icon={<Clock className="h-4 w-4" />}
        />
        <Stat
          label="Total this period"
          value={overview?.total_incidents ?? '—'}
          hint="Indexed in the semantic memory"
          icon={<BrainCircuit className="h-4 w-4" />}
        />
      </div>

      <div className="mt-6 grid grid-cols-1 gap-4 xl:grid-cols-3">
        <CardSection
          title="Incidents — last 7 days"
          description="Stacked by severity"
          className="xl:col-span-2"
        >
          {overview ? (
            <IncidentsChart data={overview.incidents_last_7_days} />
          ) : (
            <div className="h-64 skeleton" />
          )}
        </CardSection>

        <CardSection title="Distribution by severity">
          {overview ? (
            <SeverityDonut data={overview.by_severity} />
          ) : (
            <div className="h-44 skeleton" />
          )}
        </CardSection>
      </div>

      <div className="mt-6 grid grid-cols-1 gap-4 xl:grid-cols-3">
        <CardSection
          title="Recent incidents"
          description="Latest events flowing through the AI pipeline"
          className="xl:col-span-2"
          actions={
            <Link
              href="/incidents"
              className="text-xs text-accent hover:text-accent-hover"
            >
              View all →
            </Link>
          }
        >
          {recent ? (
            <ul className="divide-y divide-border-subtle">
              {recent.items.map((i) => (
                <li
                  key={i.id}
                  className="flex items-center justify-between gap-3 py-3"
                >
                  <div className="min-w-0">
                    <Link
                      href={`/incidents/${i.id}`}
                      className="block truncate text-sm font-medium hover:text-accent"
                    >
                      {i.title}
                    </Link>
                    <div className="mt-0.5 flex items-center gap-2 text-[11px] text-text-subtle">
                      <span>{i.reporter}</span>
                      <span>·</span>
                      <span>{formatRelative(i.created_at)}</span>
                      <span>·</span>
                      <span className="font-mono">{i.category}</span>
                    </div>
                  </div>
                  <div className="flex shrink-0 items-center gap-2">
                    <SeverityBadge severity={i.severity} />
                    <StatusBadge status={i.status} />
                  </div>
                </li>
              ))}
              {recent.items.length === 0 && (
                <li className="py-8 text-center text-sm text-text-muted">
                  No incidents yet. Create one to see the pipeline in action.
                </li>
              )}
            </ul>
          ) : (
            <div className="space-y-2">
              {[...Array(4)].map((_, i) => (
                <div key={i} className="h-12 skeleton" />
              ))}
            </div>
          )}
        </CardSection>

        <CardSection
          title="Top root causes"
          description="Aggregated from AI diagnoses"
        >
          <ul className="space-y-3">
            {topCauses.length === 0 && (
              <li className="text-sm text-text-muted">
                Not enough data yet. Run a few incidents first.
              </li>
            )}
            {topCauses.map((c, idx) => (
              <li key={idx} className="group">
                <div className="flex items-start justify-between gap-2">
                  <p className="line-clamp-2 text-sm text-text">
                    {c.root_cause}
                  </p>
                  <span className="shrink-0 rounded-md border border-border bg-bg-elevated px-1.5 py-0.5 font-mono text-[11px] text-text-muted">
                    {c.count}×
                  </span>
                </div>
                <div className="mt-1.5 h-1 w-full overflow-hidden rounded bg-bg-elevated">
                  <div
                    className="h-full bg-gradient-to-r from-accent to-purple-400"
                    style={{ width: `${Math.min(100, c.avg_confidence * 100)}%` }}
                  />
                </div>
                <div className="mt-1 text-[10px] text-text-subtle">
                  avg. confidence {Math.round(c.avg_confidence * 100)}%
                </div>
              </li>
            ))}
          </ul>
        </CardSection>
      </div>
    </>
  );
}
