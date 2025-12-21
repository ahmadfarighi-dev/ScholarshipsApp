"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";

import { apiFetch } from "@/lib/api";
import { setToken } from "@/lib/auth";

type TokenResponse = { access_token: string; token_type: "bearer" };

export default function LoginPage() {
  const router = useRouter();
  const [mode, setMode] = useState<"login" | "register">("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [name, setName] = useState("");
  const [gradeLevel, setGradeLevel] = useState<"junior" | "senior">("junior");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      if (mode === "register") {
        await apiFetch("/auth/register", {
          method: "POST",
          body: JSON.stringify({ email, password, name, grade_level: gradeLevel }),
        });
      }

      const form = new URLSearchParams();
      form.set("username", email);
      form.set("password", password);
      const token = await apiFetch<TokenResponse>("/auth/login", {
        method: "POST",
        headers: { "Content-Type": "application/x-www-form-urlencoded" },
        body: form.toString(),
      });

      setToken(token.access_token);
      router.replace("/");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unknown error");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="min-h-screen bg-zinc-50 p-6">
      <div className="mx-auto w-full max-w-md rounded-xl border bg-white p-6 shadow-sm">
        <div className="mb-6 flex items-center justify-between">
          <h1 className="text-xl font-semibold">Scholarships Internal</h1>
          <button
            type="button"
            className="text-sm text-zinc-600 underline"
            onClick={() => setMode(mode === "login" ? "register" : "login")}
          >
            {mode === "login" ? "Create account" : "Have an account?"}
          </button>
        </div>

        <form onSubmit={onSubmit} className="space-y-4">
          <label className="block">
            <div className="mb-1 text-sm font-medium">Email</div>
            <input
              className="w-full rounded-md border px-3 py-2"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              autoComplete="email"
              required
            />
          </label>

          <label className="block">
            <div className="mb-1 text-sm font-medium">Password</div>
            <input
              className="w-full rounded-md border px-3 py-2"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              autoComplete={mode === "login" ? "current-password" : "new-password"}
              required
              type="password"
            />
          </label>

          {mode === "register" && (
            <>
              <label className="block">
                <div className="mb-1 text-sm font-medium">Student name</div>
                <input
                  className="w-full rounded-md border px-3 py-2"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  required
                />
              </label>

              <label className="block">
                <div className="mb-1 text-sm font-medium">Grade level</div>
                <select
                  className="w-full rounded-md border px-3 py-2"
                  value={gradeLevel}
                  onChange={(e) => setGradeLevel(e.target.value as "junior" | "senior")}
                >
                  <option value="junior">Junior</option>
                  <option value="senior">Senior</option>
                </select>
              </label>
            </>
          )}

          {error && (
            <div className="rounded-md border border-red-200 bg-red-50 p-3 text-sm text-red-800">
              {error}
            </div>
          )}

          <button
            className="w-full rounded-md bg-black px-4 py-2 text-white disabled:opacity-60"
            disabled={loading}
            type="submit"
          >
            {loading ? "Working..." : mode === "login" ? "Sign in" : "Register + sign in"}
          </button>

          <p className="text-xs text-zinc-600">
            This is an internal MVP. Token storage is local-only for now; we’ll upgrade to httpOnly cookies
            before deployment.
          </p>
        </form>
      </div>
    </div>
  );
}

