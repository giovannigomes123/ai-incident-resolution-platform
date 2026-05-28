'use client';

import { Cell, Pie, PieChart, ResponsiveContainer, Tooltip } from 'recharts';

interface Props {
  data: Record<string, number>;
}

const colorFor = (sev: string) =>
  ({ SEV1: '#ef4444', SEV2: '#f59e0b', SEV3: '#3b82f6', SEV4: '#64748b' })[sev] ??
  '#475569';

export function SeverityDonut({ data }: Props) {
  const rows = Object.entries(data).map(([name, value]) => ({ name, value }));
  const total = rows.reduce((s, r) => s + r.value, 0);

  return (
    <div className="flex items-center gap-6">
      <div className="relative h-44 w-44">
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Pie
              data={rows}
              dataKey="value"
              innerRadius={48}
              outerRadius={70}
              paddingAngle={2}
              stroke="#08090b"
              strokeWidth={2}
            >
              {rows.map((r) => (
                <Cell key={r.name} fill={colorFor(r.name)} />
              ))}
            </Pie>
            <Tooltip
              contentStyle={{
                background: '#121317',
                border: '1px solid #2a2c35',
                borderRadius: 8,
                fontSize: 12,
              }}
            />
          </PieChart>
        </ResponsiveContainer>
        <div className="pointer-events-none absolute inset-0 flex flex-col items-center justify-center">
          <span className="text-xs text-text-subtle">Total</span>
          <span className="text-2xl font-semibold">{total}</span>
        </div>
      </div>
      <ul className="space-y-2 text-xs">
        {rows
          .sort((a, b) => (a.name < b.name ? -1 : 1))
          .map((r) => (
            <li key={r.name} className="flex items-center gap-2">
              <span
                className="h-2.5 w-2.5 rounded-sm"
                style={{ background: colorFor(r.name) }}
              />
              <span className="w-12 font-mono">{r.name}</span>
              <span className="text-text-muted">{r.value}</span>
              {total > 0 && (
                <span className="text-text-subtle">
                  · {Math.round((r.value / total) * 100)}%
                </span>
              )}
            </li>
          ))}
      </ul>
    </div>
  );
}
