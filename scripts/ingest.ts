import { runScraper } from "../scrapers/runScraper";

runScraper()
  .then(() => {
    console.log("Scholarship ingestion complete");
    process.exit(0);
  })
  .catch(err => {
    console.error(err);
    process.exit(1);
  });

