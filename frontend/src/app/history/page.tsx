import { IncidentTable } from '@/components/incidents/IncidentTable';
import { PageHeader } from '@/components/layout/PageHeader';
import { api } from '@/lib/api';

export const dynamic = 'force-dynamic';

export default async function HistoryPage() {
  const list = await api
    .listIncidents({ status: 'resolved', limit: 200 })
    .catch(() => ({ items: [], total: 0 }));
  return (
    <>
      <PageHeader
        title="History"
        description={`${list.total} resolved incidents in the semantic memory`}
      />
      <IncidentTable items={list.items} />
    </>
  );
}
