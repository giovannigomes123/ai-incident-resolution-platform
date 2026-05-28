import { Sidebar } from '@/components/layout/Sidebar';
import { Topbar } from '@/components/layout/Topbar';
import type { Metadata } from 'next';
import './globals.css';

export const metadata: Metadata = {
  title: 'AIRP — AI Incident Resolution Platform',
  description:
    'AI-powered incident resolution with semantic memory, root-cause diagnostics, and automatic postmortems.',
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className="dark">
      <body>
        <div className="flex">
          <Sidebar />
          <div className="flex min-h-screen flex-1 flex-col">
            <Topbar />
            <main className="mx-auto w-full max-w-7xl flex-1 px-6 py-8">
              {children}
            </main>
          </div>
        </div>
      </body>
    </html>
  );
}
