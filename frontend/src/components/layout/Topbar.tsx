'use client';

import { Bell, Command, Search } from 'lucide-react';

export function Topbar() {
  return (
    <div className="sticky top-0 z-20 flex h-14 items-center justify-between border-b border-border-subtle bg-bg/70 px-6 backdrop-blur-md">
      <div className="flex flex-1 items-center gap-3">
        <div className="relative w-full max-w-md">
          <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-text-subtle" />
          <input
            className="input pl-9"
            placeholder="Search incidents, root causes, tags…"
          />
          <span className="pointer-events-none absolute right-3 top-1/2 -translate-y-1/2 text-[10px] text-text-subtle">
            <span className="kbd"><Command className="inline h-3 w-3" /> K</span>
          </span>
        </div>
      </div>
      <div className="flex items-center gap-2">
        <button className="btn-ghost h-9 w-9 p-0">
          <Bell className="h-4 w-4" />
        </button>
        <div className="flex items-center gap-2 rounded-lg border border-border bg-bg-elevated px-2 py-1">
          <div className="grid h-6 w-6 place-items-center rounded bg-gradient-to-br from-accent to-purple-500 text-[11px] font-semibold text-white">
            G
          </div>
          <span className="text-xs text-text-muted">giovanni</span>
        </div>
      </div>
    </div>
  );
}
