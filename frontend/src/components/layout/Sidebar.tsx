'use client';

import { cn } from '@/lib/utils';
import {
  Activity,
  AlertTriangle,
  BarChart3,
  ListChecks,
  Settings,
  Sparkles,
} from 'lucide-react';
import Link from 'next/link';
import { usePathname } from 'next/navigation';

const items = [
  { href: '/', label: 'Dashboard', icon: Activity },
  { href: '/incidents', label: 'Incidents', icon: AlertTriangle },
  { href: '/analytics', label: 'Analytics', icon: BarChart3 },
  { href: '/history', label: 'History', icon: ListChecks },
  { href: '/settings', label: 'Settings', icon: Settings },
];

export function Sidebar() {
  const pathname = usePathname();
  return (
    <aside className="sticky top-0 hidden h-screen w-60 shrink-0 border-r border-border-subtle bg-bg-subtle/80 backdrop-blur-md lg:flex lg:flex-col">
      <div className="flex h-14 items-center gap-2 border-b border-border-subtle px-5">
        <div className="grid h-7 w-7 place-items-center rounded-md bg-gradient-to-br from-accent to-accent/40 shadow-glow">
          <Sparkles className="h-4 w-4 text-white" />
        </div>
        <div className="leading-tight">
          <div className="text-sm font-semibold tracking-tight">AIRP</div>
          <div className="text-[10px] text-text-subtle">incident resolution</div>
        </div>
      </div>

      <nav className="flex-1 space-y-1 px-3 py-4">
        {items.map((item) => {
          const Icon = item.icon;
          const active =
            item.href === '/'
              ? pathname === '/'
              : pathname?.startsWith(item.href);
          return (
            <Link
              key={item.href}
              href={item.href}
              className={cn(
                'group flex items-center gap-2.5 rounded-md px-2.5 py-1.5 text-sm transition',
                active
                  ? 'bg-bg-elevated text-text shadow-card'
                  : 'text-text-muted hover:bg-bg-elevated hover:text-text'
              )}
            >
              <Icon
                className={cn(
                  'h-4 w-4',
                  active ? 'text-accent' : 'text-text-subtle group-hover:text-text-muted'
                )}
              />
              {item.label}
            </Link>
          );
        })}
      </nav>

      <div className="border-t border-border-subtle p-4 text-[11px] text-text-subtle">
        <div className="flex items-center gap-2">
          <span className="h-1.5 w-1.5 rounded-full bg-success animate-pulse-dot" />
          All systems operational
        </div>
        <div className="mt-2 font-mono text-[10px]">v1.0.0 · build {process.env.NEXT_PUBLIC_BUILD ?? 'dev'}</div>
      </div>
    </aside>
  );
}
