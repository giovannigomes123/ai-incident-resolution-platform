'use client';

import { api } from '@/lib/api';
import { Loader2, Send } from 'lucide-react';
import { useRouter } from 'next/navigation';
import { useState } from 'react';

const SAMPLE = `Stripe webhooks for invoice.payment_succeeded started timing out at 504. Spike of 2k events queued in Stripe dashboard. No code deploy in the last 6h.`;

export function NewIncidentForm() {
  const router = useRouter();
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [reporter, setReporter] = useState('on-call@airp.dev');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const onSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    try {
      const r = await api.createIncident({
        title: title || 'New incident',
        description,
        reporter,
      });
      router.push(`/incidents/${r.incident.id}`);
      router.refresh();
    } catch (err) {
      setError((err as Error).message);
      setLoading(false);
    }
  };

  return (
    <form onSubmit={onSubmit} className="space-y-4">
      <div>
        <label className="mb-1 block text-xs font-medium text-text-muted">
          Title (optional — AI will rewrite)
        </label>
        <input
          className="input"
          placeholder="e.g. Stripe webhooks failing"
          value={title}
          onChange={(e) => setTitle(e.target.value)}
        />
      </div>
      <div>
        <label className="mb-1 block text-xs font-medium text-text-muted">
          Describe the incident
        </label>
        <textarea
          className="textarea"
          placeholder={SAMPLE}
          value={description}
          onChange={(e) => setDescription(e.target.value)}
          required
        />
        <button
          type="button"
          className="mt-1 text-[11px] text-accent hover:text-accent-hover"
          onClick={() => setDescription(SAMPLE)}
        >
          Use sample
        </button>
      </div>
      <div>
        <label className="mb-1 block text-xs font-medium text-text-muted">
          Reporter
        </label>
        <input
          className="input"
          value={reporter}
          onChange={(e) => setReporter(e.target.value)}
        />
      </div>

      {error && (
        <div className="rounded-md border border-danger/40 bg-danger/10 px-3 py-2 text-xs text-danger">
          {error}
        </div>
      )}

      <button type="submit" className="btn-primary w-full" disabled={loading}>
        {loading ? (
          <>
            <Loader2 className="h-4 w-4 animate-spin" /> Running pipeline…
          </>
        ) : (
          <>
            <Send className="h-4 w-4" /> Run AI pipeline
          </>
        )}
      </button>
      <p className="text-center text-[11px] text-text-subtle">
        5 agents will run sequentially. Typical latency: 8–15s.
      </p>
    </form>
  );
}
