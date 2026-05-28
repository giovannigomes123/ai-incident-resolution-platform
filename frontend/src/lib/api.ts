// Server-side (SSR dentro do container) precisa do hostname interno da rede Docker.
// Client-side (browser do usuário) precisa do hostname público.
const BASE =
  typeof window === 'undefined'
    ? process.env.INTERNAL_API_URL ||
      process.env.NEXT_PUBLIC_API_URL ||
      'http://backend:8000'
    : process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export type Severity = 'SEV1' | 'SEV2' | 'SEV3' | 'SEV4';
export type IncidentStatus = 'open' | 'analyzing' | 'resolved' | 'closed';

export interface Incident {
  id: string;
  title: string;
  description: string;
  reporter: string;
  severity: Severity;
  severity_label: string;
  category: string;
  status: IncidentStatus;
  tags: string[];
  created_at: string;
  resolved_at: string | null;
  duration_minutes: number | null;
}

export interface SimilarIncident {
  incident_id: string;
  title: string;
  score: number;
  summary: string;
}

export interface FixStep {
  order: number;
  kind: 'mitigation' | 'fix';
  title: string;
  description: string;
  owner: string;
  estimate_minutes: number;
  risk: 'low' | 'medium' | 'high';
}

export interface TimelineEntry {
  t: string;
  event: string;
}

export interface Analysis {
  id: string;
  incident_id: string;
  root_cause: string;
  confidence: number;
  summary: string;
  fixes: FixStep[];
  timeline: TimelineEntry[];
  similar: SimilarIncident[];
  created_at: string;
}

export interface Postmortem {
  id: string;
  incident_id: string;
  title: string;
  markdown: string;
  impact: string;
  detection: string;
  response: string;
  root_cause: string;
  lessons_learned: string[];
  action_items: { description: string; owner: string; due: string }[];
  created_at: string;
}

export interface IncidentDetail {
  incident: Incident;
  analysis: Analysis | null;
  postmortem: Postmortem | null;
}

export interface IncidentList {
  items: Incident[];
  total: number;
}

export interface MetricsOverview {
  total_incidents: number;
  open_incidents: number;
  resolved_incidents: number;
  avg_resolution_minutes: number | null;
  by_severity: Record<string, number>;
  by_category: Record<string, number>;
  incidents_last_7_days: {
    date: string;
    total: number;
    SEV1: number;
    SEV2: number;
    SEV3: number;
    SEV4: number;
  }[];
}

export interface TopCause {
  root_cause: string;
  count: number;
  avg_confidence: number;
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}/api/v1${path}`, {
    ...init,
    headers: {
      'content-type': 'application/json',
      ...(init?.headers ?? {}),
    },
    cache: 'no-store',
  });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(`API ${path} → ${res.status}: ${text}`);
  }
  return res.json() as Promise<T>;
}

export const api = {
  listIncidents: (params: {
    status?: IncidentStatus;
    severity?: Severity;
    search?: string;
    limit?: number;
    offset?: number;
  } = {}) => {
    const qs = new URLSearchParams();
    Object.entries(params).forEach(([k, v]) => {
      if (v !== undefined && v !== null && v !== '') qs.set(k, String(v));
    });
    return request<IncidentList>(`/incidents?${qs}`);
  },
  getIncident: (id: string) => request<IncidentDetail>(`/incidents/${id}`),
  createIncident: (payload: {
    title: string;
    description: string;
    reporter?: string;
    tags?: string[];
  }) =>
    request<IncidentDetail>('/incidents', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
  reanalyze: (id: string) =>
    request<IncidentDetail>(`/incidents/${id}/reanalyze`, { method: 'POST' }),
  overview: () => request<MetricsOverview>('/metrics/overview'),
  topCauses: (limit = 10) =>
    request<TopCause[]>(`/metrics/top-causes?limit=${limit}`),
  mttr: () => request<Record<string, number | null>>('/metrics/mttr'),
  postmortemPdfUrl: (id: string) => `${BASE}/api/v1/incidents/${id}/postmortem.pdf`,
};
