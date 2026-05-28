import { PageHeader } from '@/components/layout/PageHeader';
import { CardSection } from '@/components/ui/Card';

export default function SettingsPage() {
  return (
    <>
      <PageHeader
        title="Settings"
        description="Platform configuration. Values shown are read-only here — edit the .env file to change."
      />

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <CardSection title="AI">
          <Row k="Chat model" v={process.env.OPENAI_MODEL ?? 'gpt-4o-mini'} />
          <Row k="Embedding model" v="text-embedding-3-small" />
          <Row k="Temperature" v="0.2 (intake) / 0.3 (postmortem)" />
        </CardSection>

        <CardSection title="Vector memory">
          <Row k="Provider" v="Pinecone (serverless)" />
          <Row k="Index" v={process.env.PINECONE_INDEX ?? 'airp-incidents'} />
          <Row k="Dimension" v="1536" />
          <Row k="Top-K" v="5 (configurable per call)" />
        </CardSection>

        <CardSection title="Database">
          <Row k="Engine" v="PostgreSQL 16" />
          <Row k="ORM" v="SQLAlchemy 2 + Alembic" />
        </CardSection>

        <CardSection title="Pipeline">
          <Row k="Agents" v="Intake → Memory → Diagnostics → Resolution → Postmortem" />
          <Row k="Auto-retry" v="3 attempts with exponential backoff (LLM only)" />
          <Row k="Structured outputs" v="JSON mode + Pydantic validation" />
        </CardSection>
      </div>
    </>
  );
}

function Row({ k, v }: { k: string; v: string }) {
  return (
    <div className="flex items-center justify-between border-b border-border-subtle py-2 last:border-0">
      <span className="text-xs uppercase tracking-wider text-text-subtle">{k}</span>
      <span className="font-mono text-xs text-text-muted">{v}</span>
    </div>
  );
}
