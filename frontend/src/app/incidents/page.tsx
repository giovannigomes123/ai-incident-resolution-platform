import { IncidentTable } from '@/components/incidents/IncidentTable';
import { NewIncidentForm } from '@/components/incidents/NewIncidentForm';
import { PageHeader } from '@/components/layout/PageHeader';
import { CardSection } from '@/components/ui/Card';
import { api, type IncidentStatus, type Severity } from '@/lib/api';
import { Sparkles } from 'lucide-react';

export const dynamic = 'force-dynamic';

interface SearchParams {
  status?: IncidentStatus;
  severity?: Severity;
  search?: string;
  new?: string;
}

export default async function IncidentsPage({
  searchParams,
}: {
  searchParams: SearchParams;
}) {
  const list = await api
    .listIncidents({
      status: searchParams.status,
      severity: searchParams.severity,
      search: searchParams.search,
      limit: 100,
    })
    .catch(() => ({ items: [], total: 0 }));

  return (
    <>
      <PageHeader
        title="Incidents"
        description={`${list.total} total incidents indexed in the semantic memory`}
      />

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-[1fr,360px]">
        <div className="space-y-4">
          <div className="flex flex-wrap items-center gap-2">
            <a
              href="/incidents"
              className={
                searchParams.status
                  ? 'btn-ghost'
                  : 'btn-outline bg-bg-card'
              }
            >
              All
            </a>
            <a
              href="/incidents?status=open"
              className={
                searchParams.status === 'open'
                  ? 'btn-outline bg-bg-card'
                  : 'btn-ghost'
              }
            >
              Open
            </a>
            <a
              href="/incidents?status=analyzing"
              className={
                searchParams.status === 'analyzing'
                  ? 'btn-outline bg-bg-card'
                  : 'btn-ghost'
              }
            >
              Analyzing
            </a>
            <a
              href="/incidents?status=resolved"
              className={
                searchParams.status === 'resolved'
                  ? 'btn-outline bg-bg-card'
                  : 'btn-ghost'
              }
            >
              Resolved
            </a>
            <div className="ml-auto flex items-center gap-2 text-xs text-text-subtle">
              <Sparkles className="h-3.5 w-3.5 text-accent" />
              Each incident triggers 5 agents
            </div>
          </div>

          <IncidentTable items={list.items} />
        </div>

        <aside className="space-y-4">
          <CardSection
            title="Report new incident"
            description="The AI pipeline runs end-to-end on submit"
          >
            <NewIncidentForm />
          </CardSection>
        </aside>
      </div>
    </>
  );
}
