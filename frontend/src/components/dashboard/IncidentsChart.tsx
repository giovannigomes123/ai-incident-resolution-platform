'use client';

import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';

interface Props {
  data: {
    date: string;
    SEV1: number;
    SEV2: number;
    SEV3: number;
    SEV4: number;
  }[];
}

export function IncidentsChart({ data }: Props) {
  return (
    <div className="h-64 w-full">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={data} barGap={2} margin={{ top: 8, right: 8, bottom: 8, left: 8 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#1f2128" />
          <XAxis
            dataKey="date"
            stroke="#6b6f7a"
            fontSize={11}
            tickFormatter={(v) => v.slice(5)}
            axisLine={false}
            tickLine={false}
          />
          <YAxis
            stroke="#6b6f7a"
            fontSize={11}
            axisLine={false}
            tickLine={false}
            allowDecimals={false}
          />
          <Tooltip
            cursor={{ fill: '#101115' }}
            contentStyle={{
              background: '#121317',
              border: '1px solid #2a2c35',
              borderRadius: 8,
              fontSize: 12,
            }}
            labelStyle={{ color: '#9ca0aa' }}
          />
          <Bar dataKey="SEV1" stackId="a" fill="#ef4444" radius={[0, 0, 0, 0]} />
          <Bar dataKey="SEV2" stackId="a" fill="#f59e0b" radius={[0, 0, 0, 0]} />
          <Bar dataKey="SEV3" stackId="a" fill="#3b82f6" radius={[0, 0, 0, 0]} />
          <Bar dataKey="SEV4" stackId="a" fill="#64748b" radius={[4, 4, 0, 0]} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
