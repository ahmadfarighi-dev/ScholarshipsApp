import { runScraper } from "../scrapers/runScraper";

type Cli = {
  apiBaseUrl: string;
  email?: string;
  password?: string;
};

function parseArgs(argv: string[]): Cli {
  const out: Cli = {
    apiBaseUrl: process.env.API_BASE_URL ?? "http://localhost:8000",
    email: process.env.SCRAPER_EMAIL,
    password: process.env.SCRAPER_PASSWORD,
  };

  for (let i = 2; i < argv.length; i += 1) {
    const a = argv[i];
    if (a === "--apiBaseUrl" && argv[i + 1]) {
      out.apiBaseUrl = argv[i + 1];
      i += 1;
      continue;
    }
    if (a === "--email" && argv[i + 1]) {
      out.email = argv[i + 1];
      i += 1;
      continue;
    }
    if (a === "--password" && argv[i + 1]) {
      out.password = argv[i + 1];
      i += 1;
      continue;
    }
    if (a === "--help" || a === "-h") {
      printHelpAndExit(0);
    }
  }

  return out;
}

function printHelpAndExit(code: number): never {
  // eslint-disable-next-line no-console
  console.log(
    [
      "Usage:",
      "  npm run ingest -- [--apiBaseUrl http://localhost:8000] [--email you@example.com] [--password ...]",
      "",
      "Env options:",
      "  API_BASE_URL        Base URL for FastAPI (default: http://localhost:8000)",
      "  API_TOKEN           If set, used directly (skips login)",
      "  SCRAPER_EMAIL       Email for /auth/login",
      "  SCRAPER_PASSWORD    Password for /auth/login",
      "",
      "Notes:",
      "  - The scraper persists discovered items via POST /ingest/discovered.",
      "  - You must have already registered the user once via /auth/register (or the UI).",
    ].join("\n"),
  );
  process.exit(code);
}

async function loginForToken(apiBaseUrl: string, email: string, password: string): Promise<string> {
  const form = new URLSearchParams();
  form.set("username", email);
  form.set("password", password);

  const res = await fetch(`${apiBaseUrl}/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body: form.toString(),
  });

  if (!res.ok) {
    const text = await res.text().catch(() => "");
    throw new Error(`Login failed (${res.status}): ${text || res.statusText}`);
  }

  const json = (await res.json()) as { access_token: string };
  if (!json?.access_token) throw new Error("Login failed: missing access_token");
  return json.access_token;
}

async function main(): Promise<void> {
  const cli = parseArgs(process.argv);

  process.env.API_BASE_URL = cli.apiBaseUrl;

  if (!process.env.API_TOKEN) {
    if (!cli.email || !cli.password) {
      // eslint-disable-next-line no-console
      console.error("Missing API_TOKEN or (--email/--password). Use --help for options.");
      process.exitCode = 1;
      return;
    }
    // eslint-disable-next-line no-console
    console.log(`[ingest] Logging in to ${cli.apiBaseUrl} as ${cli.email}...`);
    process.env.API_TOKEN = await loginForToken(cli.apiBaseUrl, cli.email, cli.password);
  }

  // eslint-disable-next-line no-console
  console.log("[ingest] Running scraper...");
  await runScraper();
  // eslint-disable-next-line no-console
  console.log("[ingest] Done.");
}

main().catch((err) => {
  // eslint-disable-next-line no-console
  console.error(err);
  process.exitCode = 1;
});

