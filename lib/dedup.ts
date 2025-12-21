import crypto from "node:crypto";
import fs from "node:fs";
import path from "node:path";

type ScholarshipInput = {
  name: string;
  source_url: string;
};

type CacheShape = {
  seen: Record<string, true>;
};

const CACHE_PATH = path.join(process.cwd(), "scrapers", ".cache", "seen.json");

function normalizeText(value: string): string {
  return value
    .trim()
    .toLowerCase()
    .replace(/[^\w\s]+/g, " ")
    .replace(/\s+/g, " ")
    .trim();
}

function fingerprint(name: string, sourceUrl: string): string {
  // Minimal discovery fingerprint: normalized name + URL hostname.
  // (Full schema-level dedup runs server-side later.)
  const u = new URL(sourceUrl);
  const raw = `${normalizeText(name)}|${u.hostname.toLowerCase()}`;
  return crypto.createHash("sha256").update(raw, "utf8").digest("hex");
}

function loadCache(): CacheShape {
  try {
    const raw = fs.readFileSync(CACHE_PATH, "utf-8");
    const parsed = JSON.parse(raw) as CacheShape;
    if (parsed && typeof parsed === "object" && parsed.seen && typeof parsed.seen === "object") return parsed;
  } catch {
    // ignore
  }
  return { seen: {} };
}

function saveCache(cache: CacheShape): void {
  fs.mkdirSync(path.dirname(CACHE_PATH), { recursive: true });
  fs.writeFileSync(CACHE_PATH, JSON.stringify(cache, null, 2), "utf-8");
}

async function postToApi(item: ScholarshipInput): Promise<void> {
  const baseUrl = process.env.API_BASE_URL ?? "http://localhost:8000";
  const token = process.env.API_TOKEN;

  if (!token) {
    // If you want to require DB persistence, change this to throw.
    // eslint-disable-next-line no-console
    console.warn("[dedup] API_TOKEN not set; skipping API ingest");
    return;
  }

  const res = await fetch(`${baseUrl}/ingest/discovered`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${token}`,
    },
    body: JSON.stringify([item]),
  });

  if (!res.ok) {
    const text = await res.text().catch(() => "");
    throw new Error(`Ingest failed (${res.status}): ${text || res.statusText}`);
  }
}

export async function saveScholarshipIfNew(item: ScholarshipInput): Promise<boolean> {
  const cache = loadCache();
  const fp = fingerprint(item.name, item.source_url);
  if (cache.seen[fp]) return false;

  cache.seen[fp] = true;
  saveCache(cache);

  // Best-effort persistence to API (server-side dedup will run later).
  await postToApi(item);
  return true;
}

