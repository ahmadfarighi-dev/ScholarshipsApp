import { chromium } from "playwright";
import { SOURCES } from "./sources.ts";
import { saveScholarshipIfNew } from "../lib/dedup.ts";

export async function runScraper() {
  const browser = await chromium.launch({ headless: true });
  const page = await browser.newPage();

  for (const source of SOURCES) {
    // eslint-disable-next-line no-console
    console.log(`Scraping ${source.name}...`);
    await page.goto(source.url, { waitUntil: "domcontentloaded" });

    const scholarships = await page.evaluate(() => {
      const items = Array.from(document.querySelectorAll("a"));
      return items
        .map((a) => ({
          name: a.textContent?.trim(),
          url: (a as HTMLAnchorElement).href,
        }))
        .filter((s) => s.name && s.name.length > 10);
    });

    for (const s of scholarships) {
      await saveScholarshipIfNew({
        name: s.name!,
        source_url: s.url,
      });
    }
  }

  await browser.close();
}

