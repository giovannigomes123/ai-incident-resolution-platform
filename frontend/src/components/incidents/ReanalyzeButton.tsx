'use client';

import { api } from '@/lib/api';
import { Loader2, Repeat } from 'lucide-react';
import { useRouter } from 'next/navigation';
import { useState } from 'react';

export function ReanalyzeButton({ id }: { id: string }) {
  const router = useRouter();
  const [loading, setLoading] = useState(false);

  const onClick = async () => {
    setLoading(true);
    try {
      await api.reanalyze(id);
      router.refresh();
    } finally {
      setLoading(false);
    }
  };

  return (
    <button className="btn-primary" onClick={onClick} disabled={loading}>
      {loading ? (
        <>
          <Loader2 className="h-4 w-4 animate-spin" /> Reanalyzing…
        </>
      ) : (
        <>
          <Repeat className="h-4 w-4" /> Reanalyze
        </>
      )}
    </button>
  );
}
