"use client";

import Link from "next/link";
import { useEffect, useMemo, useState } from "react";

import { apiFetch } from "@/lib/api";
import { clearToken, getToken } from "@/lib/auth";

type Student = {
  name: string;
  grade_level: "junior" | "senior";
  gpa_weighted: number | null;
  sat_score: number | null;
  intended_majors: string[];
  state: string | null;
  income_optional: number | null;
};

type Scholarship = {
  id: string;
  name: string;
  sponsor: string | null;
  award_amount: number | null;
  deadline: string | null;
  grade_eligibility: "junior" | "senior" | "both" | "unknown";
  grade_eligibility_missing: boolean;
  source_url: string;
};

type ScholarshipListResponse = { items: Scholarship[] };

function computeProfileCompleteness(s: Student | null): number {
  if (!s) return 0;
  const fields: Array<boolean> = [
    Boolean(s.name),
    Boolean(s.grade_level),
    s.gpa_weighted != null,
    s.sat_score != null,
    (s.intended_majors?.length ?? 0) > 0,
    Boolean(s.state),
    s.income_optional != null,
  ];
  const filled = fields.filter(Boolean).length;
  return Math.round((filled / fields.length) * 100);
}

export default function DashboardPage() {
  const [token] = useState<string | null>(() => getToken());
  const [student, setStudent] = useState<Student | null>(null);
  const [scholarships, setScholarships] = useState<Scholarship[] | null>(null);
  const [error, setError] = useState<string | null>(null);

  const completeness = useMemo(
    () => computeProfileCompleteness(student),
    [student],
  );

  useEffect(() => {
    if (!token) return;

    (async () => {
      try {
        setError(null);
        const me = await apiFetch<Student>("/students/me", { token });
        setStudent(me);
        const list = await apiFetch<ScholarshipListResponse>("/scholarships?limit=50", {
          token,
        });
        setScholarships(list.items);
      } catch (e) {
        setError(e instanceof Error ? e.message : "Unknown error");
      }
    })();
  }, [token]);

  if (!token) {
    return (
      <div className="min-h-screen bg-zinc-50 p-6">
        <div className="mx-auto max-w-2xl rounded-xl border bg-white p-6 shadow-sm">
          <h1 className="text-xl font-semibold">Scholarships Internal</h1>
          <p className="mt-2 text-zinc-700">
            Sign in to view scholarships and prepare applications.
          </p>
          <Link
            className="mt-4 inline-block rounded-md bg-black px-4 py-2 text-white"
            href="/login"
          >
            Go to login
          </Link>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-zinc-50 p-6">
      <div className="mx-auto max-w-5xl space-y-6">
        <div className="flex items-start justify-between gap-4">
          <div>
            <h1 className="text-2xl font-semibold">Dashboard</h1>
            <p className="text-sm text-zinc-600">
              Student Profile Complete: {completeness}%
            </p>
          </div>
          <div className="flex gap-2">
            <Link className="rounded-md border bg-white px-3 py-2" href="/login">
              Switch account
            </Link>
            <button
              className="rounded-md bg-black px-3 py-2 text-white"
              onClick={() => {
                clearToken();
                window.location.href = "/login";
              }}
            >
              Log out
            </button>
          </div>
        </div>

        {error && (
          <div className="rounded-md border border-red-200 bg-red-50 p-3 text-sm text-red-800">
            {error}
          </div>
        )}

        <div className="grid gap-6 md:grid-cols-[280px_1fr]">
          <div className="rounded-xl border bg-white p-4">
            <h2 className="text-sm font-semibold text-zinc-900">Filter Panel</h2>
            <p className="mt-2 text-sm text-zinc-600">
              Phase 4 will add grade, GPA, major, deadline, award, and “recently added”
              filters with graceful handling of missing data.
            </p>
          </div>

          <div className="rounded-xl border bg-white p-4">
            <div className="mb-3 flex items-center justify-between">
              <h2 className="text-sm font-semibold text-zinc-900">
                Scholarship List
              </h2>
              <span className="text-xs text-zinc-600">
                Showing {scholarships?.length ?? 0}
              </span>
            </div>

            {!scholarships && !error && (
              <div className="text-sm text-zinc-600">Loading…</div>
            )}

            {scholarships && scholarships.length === 0 && (
              <div className="text-sm text-zinc-600">
                No scholarships yet. Next phase will ingest sources automatically.
              </div>
            )}

            {scholarships && scholarships.length > 0 && (
              <div className="divide-y">
                {scholarships.map((s) => (
                  <a
                    key={s.id}
                    href={s.source_url}
                    target="_blank"
                    rel="noreferrer"
                    className="block py-3 hover:bg-zinc-50"
                  >
                    <div className="flex items-center justify-between gap-3">
                      <div>
                        <div className="font-medium text-zinc-900">{s.name}</div>
                        <div className="text-sm text-zinc-600">
                          {s.sponsor ?? "Unknown sponsor"} •{" "}
                          {s.deadline ? `Due ${s.deadline}` : "Deadline unknown"} •{" "}
                          {s.award_amount ? `$${s.award_amount.toLocaleString()}` : "Award unknown"}
                        </div>
                      </div>
                      <div className="text-xs text-zinc-600">
                        {s.grade_eligibility_missing
                          ? "Grade: missing"
                          : `Grade: ${s.grade_eligibility}`}
                      </div>
                    </div>
                  </a>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
