export const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

export type Token = string;

export async function apiFetch<T>(
  path: string,
  opts: RequestInit & { token?: Token } = {},
): Promise<T> {
  const url = `${API_BASE_URL}${path}`;
  const headers = new Headers(opts.headers);
  headers.set("Content-Type", headers.get("Content-Type") ?? "application/json");
  if (opts.token) headers.set("Authorization", `Bearer ${opts.token}`);

  const res = await fetch(url, { ...opts, headers });
  if (!res.ok) {
    const text = await res.text().catch(() => "");
    throw new Error(`API ${res.status}: ${text || res.statusText}`);
  }
  return (await res.json()) as T;
}
