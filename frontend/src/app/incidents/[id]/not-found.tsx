import Link from 'next/link';

export default function NotFound() {
  return (
    <div className="flex min-h-[60vh] flex-col items-center justify-center text-center">
      <div className="text-5xl">404</div>
      <p className="mt-2 text-sm text-text-muted">Incident not found.</p>
      <Link href="/incidents" className="btn-outline mt-4">
        Back to incidents
      </Link>
    </div>
  );
}
