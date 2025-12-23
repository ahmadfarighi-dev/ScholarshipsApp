import Link from "next/link";

export default function HomePage() {
  return (
    <main className="space-y-4">
      <h1 className="text-2xl font-semibold">Scholarships</h1>
      <p className="text-sm text-zinc-600">
        This is the foundation: scholarships schema, discovery ingestion, filters,
        and AI matching are coming next.
      </p>

      <div className="rounded-lg border bg-white p-4">
        <div className="flex flex-wrap gap-3 text-sm">
          <Link className="rounded-md border px-3 py-2 hover:bg-zinc-50" href="/students">
            Manage students
          </Link>
          <Link className="rounded-md border px-3 py-2 hover:bg-zinc-50" href="/scholarships">
            Browse scholarships
          </Link>
        </div>
      </div>
    </main>
  );
}

