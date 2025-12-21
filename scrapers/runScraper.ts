import fs from "node:fs";
import path from "node:path";
import { URL } from "node:url";

import { chromium, type Browser, type Page } from "playwright";

import { SOURCES, type ScholarshipSource } from "./sources";

type CliOptions = {
  source: string; // name or "all"
  headless: boolean;
  maxLinks: number;
  output?: string;
  userAgent: string;
  timeoutMs: number;
};

type DiscoveredLink = {
  sourceName: string;
  sourceUrl: string;
  discoveredAtISO: string;
  url: string;
  kind: "detail" | "listing" | "unknown";
};

function parseArgs(argv: string[]): CliOptions {
  const opts: CliOptions = {
    source: "all",
    headless: true,
    maxLinks: 200,
    output: undefined,
    userAgent: "ScholarshipsInternalBot/0.1 (private-use)",
    timeoutMs: 45_000,
  };

  for (let i = 2; i < argv.length; i += 1) {
    const a = argv[i];
    if (a === "--source" && argv[i + 1]) {
      opts.source = argv[i + 1];
      i += 1;
      continue;
    }
    if (a === "--headed") {
      opts.headless = false;
      continue;
    }
    if (a === "--headless") {
      opts.headless = true;
      continue;
    }
    if (a === "--maxLinks" && argv[i + 1]) {
      opts.maxLinks = Number(argv[i + 1]);
      i += 1;
      continue;
    }
    if (a === "--output" && argv[i + 1]) {
      opts.output = argv[i + 1];
      i += 1;
      continue;
    }
    if (a === "--userAgent" && argv[i + 1]) {
      opts.userAgent = argv[i + 1];
      i += 1;
      continue;
    }
    if (a === "--timeoutMs" && argv[i + 1]) {
      opts.timeoutMs = Number(argv[i + 1]);
      i += 1;
      continue;
    }
  }

  if (!Number.isFinite(opts.maxLinks) || opts.maxLinks <= 0) opts.maxLinks = 200;
  if (!Number.isFinite(opts.timeoutMs) || opts.timeoutMs <= 0) opts.timeoutMs = 45_000;
  return opts;
}

function selectSources(all: ScholarshipSource[], selector: string): ScholarshipSource[] {
  if (selector === "all") return all;
  return all.filter((s) => s.name.toLowerCase() === selector.toLowerCase());
}

function sleep(ms: number): Promise<void> {
  return new Promise((r) => setTimeout(r, ms));
}

function toAbsoluteUrl(baseUrl: string, href: string): string | null {
  try {
    const u = new URL(href, baseUrl);
    u.hash = "";
    if (!["http:", "https:"].includes(u.protocol)) return null;
    return u.toString();
  } catch {
    return null;
  }
}

function isSameDomain(candidateUrl: string, expectedDomain: string): boolean {
  try {
    const u = new URL(candidateUrl);
    return u.hostname === expectedDomain || u.hostname.endsWith(`.${expectedDomain}`);
  } catch {
    return false;
  }
}

function classifyUrl(u: string): "detail" | "listing" | "unknown" {
  const s = u.toLowerCase();
  if (s.includes("/scholarship/") || s.includes("/scholarships/") || s.includes("scholarship")) return "detail";
  if (s.includes("page=") || s.includes("/financial-aid/") || s.includes("/scholarships")) return "listing";
  return "unknown";
}

/**
 * Very small robots.txt allow check.
 * - Only supports "User-agent: *" blocks with "Disallow:" rules.
 * - If robots fetch fails, we default to ALLOW for now, but you can flip that
 *   to "deny by default" once you have a strict allowlist.
 */
async function robotsAllows(urlToFetch: string, robotsTxtUrl: string | undefined, userAgent: string): Promise<boolean> {
  if (!robotsTxtUrl) return true;
  try {
    const res = await fetch(robotsTxtUrl, { headers: { "User-Agent": userAgent } });
    if (!res.ok) return true;
    const txt = await res.text();

    const lines = txt
      .split(/\r?\n/)
      .map((l) => l.trim())
      .filter((l) => l && !l.startsWith("#"));

    let inStarBlock = false;
    const disallows: string[] = [];

    for (const line of lines) {
      const [rawKey, ...rest] = line.split(":");
      const key = rawKey?.trim().toLowerCase();
      const value = rest.join(":").trim();

      if (key === "user-agent") {
        inStarBlock = value === "*" || value.toLowerCase() === userAgent.toLowerCase();
        continue;
      }
      if (!inStarBlock) continue;

      if (key === "disallow") {
        // empty disallow means allow all
        if (value) disallows.push(value);
      }
    }

    const p = new URL(urlToFetch).pathname;
    for (const rule of disallows) {
      if (rule === "/") return false;
      if (rule && p.startsWith(rule)) return false;
    }
    return true;
  } catch {
    return true;
  }
}

async function scrapeListPage(page: Page, source: ScholarshipSource, opts: CliOptions): Promise<DiscoveredLink[]> {
  // Derive "expected domain" from entry URL.
  const expectedDomain = new URL(source.url).hostname;

  await page.goto(source.url, { waitUntil: "domcontentloaded", timeout: opts.timeoutMs });
  await page.waitForTimeout(1000);

  const hrefs = await page.evaluate(() => {
    const anchors = Array.from(document.querySelectorAll("a[href]"));
    return anchors.map((a) => (a as HTMLAnchorElement).getAttribute("href") || "").filter(Boolean);
  });

  const out: DiscoveredLink[] = [];
  const seen = new Set<string>();
  const nowISO = new Date().toISOString();

  for (const href of hrefs) {
    const abs = toAbsoluteUrl(source.url, href);
    if (!abs) continue;
    if (!isSameDomain(abs, expectedDomain)) continue;
    if (abs.startsWith("mailto:") || abs.startsWith("javascript:")) continue;
    if (seen.has(abs)) continue;
    seen.add(abs);

    out.push({
      sourceName: source.name,
      sourceUrl: source.url,
      discoveredAtISO: nowISO,
      url: abs,
      kind: classifyUrl(abs),
    });

    if (out.length >= opts.maxLinks) break;
  }

  return out;
}

async function run(): Promise<void> {
  const opts = parseArgs(process.argv);
  const sources = selectSources(SOURCES, opts.source);

  if (sources.length === 0) {
    // eslint-disable-next-line no-console
    console.error(`No sources matched --source "${opts.source}". Available: ${SOURCES.map((s) => s.name).join(", ")}`);
    process.exitCode = 1;
    return;
  }

  let browser: Browser | null = null;
  const discovered: DiscoveredLink[] = [];

  try {
    browser = await chromium.launch({ headless: opts.headless });
    const context = await browser.newContext({ userAgent: opts.userAgent });
    const page = await context.newPage();

    for (const source of sources) {
      const allowed = await robotsAllows(source.url, `${new URL(source.url).origin}/robots.txt`, opts.userAgent);
      if (!allowed) {
        // eslint-disable-next-line no-console
        console.warn(`[SKIP robots] ${source.name}: ${source.url}`);
        continue;
      }

      // eslint-disable-next-line no-console
      console.log(`[SCRAPE] ${source.name} (${source.type}) -> ${source.url}`);

      if (source.type === "list") {
        const links = await scrapeListPage(page, source, opts);
        discovered.push(...links);
      } else if (source.type === "html") {
        // Placeholder: single-page extraction (future detail scrapers).
        await page.goto(source.url, { waitUntil: "domcontentloaded", timeout: opts.timeoutMs });
      } else if (source.type === "search") {
        // Placeholder: search-driven discovery (future).
      }

      // Cheap politeness delay (Phase 3 will formalize rate limiting per-domain).
      await sleep(1000);
    }
  } finally {
    if (browser) await browser.close();
  }

  const payload = {
    runAtISO: new Date().toISOString(),
    total: discovered.length,
    items: discovered,
  };

  const json = JSON.stringify(payload, null, 2);
  if (opts.output) {
    const outPath = path.isAbsolute(opts.output) ? opts.output : path.join(process.cwd(), opts.output);
    fs.mkdirSync(path.dirname(outPath), { recursive: true });
    fs.writeFileSync(outPath, json, "utf-8");
    // eslint-disable-next-line no-console
    console.log(`[WROTE] ${outPath}`);
  } else {
    // eslint-disable-next-line no-console
    console.log(json);
  }
}

run().catch((err) => {
  // eslint-disable-next-line no-console
  console.error(err);
  process.exitCode = 1;
});

