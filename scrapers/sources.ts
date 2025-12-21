/**
 * Whitelisted scholarship discovery sources.
 *
 * IMPORTANT:
 * - Only include sources we are confident we can access compliantly.
 * - Each source must declare automation policy + robots expectations + rate limits.
 * - Treat this as the single source of truth for what our ingestion runner is allowed to touch.
 */

export type SourceKind = "rss" | "sitemap" | "html" | "api" | "search";

export type AutomationPolicy = "allowed" | "manual_only" | "disallowed" | "unknown";

export type RobotsPolicy = "must_obey" | "prefer_obey" | "unknown";

export type SourceAuth =
  | { type: "none" }
  | { type: "api_key"; envVar: string }
  | { type: "oauth"; envVar: string };

export type RateLimit = {
  /** Hard cap to keep costs and risk low. */
  maxRequestsPerMinute: number;
  /** Suggested concurrency for Playwright/page fetchers. */
  maxConcurrency: number;
};

export type SourceConfig = {
  id: string;
  label: string;
  kind: SourceKind;

  /** Base domain we expect links to come from (used for dedup + safety checks). */
  domain: string;

  /** Entry point to discover new scholarships (listing, feed, sitemap, etc.). */
  entryUrl: string;

  /** Where to fetch robots.txt (explicit for clarity). */
  robotsTxtUrl?: string;

  /** Terms/usage URL for internal review. */
  termsUrl?: string;

  /** Whether we believe automated access is permitted. */
  automationPolicy: AutomationPolicy;

  /** Whether we must obey robots.txt for this source. */
  robotsPolicy: RobotsPolicy;

  /** Rate limit settings (default: very conservative). */
  rateLimit: RateLimit;

  /** Optional auth requirement (API-only sources). */
  auth: SourceAuth;

  /**
   * Optional allowlist for paths we will crawl from this domain.
   * If present, the crawler must reject URLs outside these prefixes.
   */
  allowedPathPrefixes?: string[];

  /** Notes for audit/compliance review. */
  notes?: string;

  /** Manually maintained timestamp of last ToS/robots review. */
  lastReviewedISO?: string;

  /** Temporarily disable without deleting. */
  enabled: boolean;
};

const conservativeRateLimit: RateLimit = { maxRequestsPerMinute: 20, maxConcurrency: 2 };

/**
 * Starter list:
 * - We intentionally begin with "low-risk" discovery channels (RSS/sitemaps/official pages).
 * - Aggregators often prohibit scraping; keep them disabled until explicitly reviewed.
 */
export const SOURCES: SourceConfig[] = [
  {
    id: "collegeboard-bigfuture-scholarships",
    label: "BigFuture Scholarships (College Board)",
    kind: "html",
    domain: "bigfuture.collegeboard.org",
    entryUrl: "https://bigfuture.collegeboard.org/scholarships",
    robotsTxtUrl: "https://bigfuture.collegeboard.org/robots.txt",
    termsUrl: "https://www.collegeboard.org/terms",
    automationPolicy: "unknown",
    robotsPolicy: "must_obey",
    rateLimit: conservativeRateLimit,
    auth: { type: "none" },
    allowedPathPrefixes: ["/scholarships"],
    notes:
      "Start with discovery only. Keep automation conservative; verify ToS/robots and add explicit allow rules before scaling.",
    lastReviewedISO: "2025-12-21",
    enabled: true,
  },
  {
    id: "nsf-stem-scholarships-search-placeholder",
    label: "NSF / Federal scholarship pages (placeholder set)",
    kind: "search",
    domain: "nsf.gov",
    entryUrl: "https://www.nsf.gov/",
    robotsTxtUrl: "https://www.nsf.gov/robots.txt",
    termsUrl: "https://www.nsf.gov/policies/",
    automationPolicy: "unknown",
    robotsPolicy: "must_obey",
    rateLimit: conservativeRateLimit,
    auth: { type: "none" },
    notes:
      "Placeholder for adding specific NSF scholarship/program pages. Avoid broad crawling; configure explicit URLs per program.",
    lastReviewedISO: "2025-12-21",
    enabled: false,
  },

  // Aggregators / commercial databases: disabled by default pending explicit review + allowlisting.
  {
    id: "fastweb-disabled",
    label: "Fastweb (disabled pending ToS review)",
    kind: "html",
    domain: "fastweb.com",
    entryUrl: "https://www.fastweb.com/",
    robotsTxtUrl: "https://www.fastweb.com/robots.txt",
    termsUrl: "https://www.fastweb.com/terms",
    automationPolicy: "unknown",
    robotsPolicy: "must_obey",
    rateLimit: conservativeRateLimit,
    auth: { type: "none" },
    notes:
      "Often restrictive. Keep disabled until ToS allows. Prefer official sponsor pages over aggregators when possible.",
    enabled: false,
  },
  {
    id: "scholarshipscom-disabled",
    label: "Scholarships.com (disabled pending ToS review)",
    kind: "html",
    domain: "scholarships.com",
    entryUrl: "https://www.scholarships.com/",
    robotsTxtUrl: "https://www.scholarships.com/robots.txt",
    termsUrl: "https://www.scholarships.com/privacy",
    automationPolicy: "unknown",
    robotsPolicy: "must_obey",
    rateLimit: conservativeRateLimit,
    auth: { type: "none" },
    notes: "Disabled pending ToS review. If disallowed, remove and rely on official sources + APIs.",
    enabled: false,
  },
];

export function getEnabledSources(): SourceConfig[] {
  return SOURCES.filter((s) => s.enabled);
}

export function getSourceById(id: string): SourceConfig | undefined {
  return SOURCES.find((s) => s.id === id);
}

