// Metric 5 / Test 5 (TC-40, TC-45): measures how long each primary page takes
// to load in a real browser, and checks it against the 3-second target (NFR1).
//
// Usage (with the Django backend and `npm run dev` both running):
//   npm install --no-save playwright && npx playwright install chromium
//   npm run measure
//   BASE_URL=http://localhost:4173 RUNS=10 npm run measure   (against `npm run preview`)

import { chromium } from "playwright";

const BASE_URL = process.env.BASE_URL || "http://localhost:5173";
const RUNS = Number(process.env.RUNS || 5);
const LIMIT_MS = 3000;

// Each page is "loaded" once its main content has rendered with API data.
const PAGES = [
  { name: "Applications (home)", path: "/", ready: "#wizard-heading, #grant-placeholder-heading" },
  { name: "Deadlines", path: "/deadlines", ready: ".data-table, .empty-state" },
  { name: "Reporting", path: "/reporting", ready: "#outstanding-heading" },
  { name: "Project Resources", path: "/tooling", ready: ".project-resources" },
];

const browser = await chromium.launch();
let successfulLoads = 0;
let totalLoadTests = 0;
const rows = [];

for (const target of PAGES) {
  const times = [];
  for (let run = 0; run < RUNS; run += 1) {
    const context = await browser.newContext(); // fresh cache each run
    const page = await context.newPage();
    const start = Date.now();
    try {
      await page.goto(BASE_URL + target.path, { waitUntil: "domcontentloaded" });
      await page.waitForSelector(target.ready, { timeout: 10000 });
      // Wait for loading placeholders to disappear.
      await page.waitForFunction(() => !document.body.innerText.includes("Loading"), null, { timeout: 10000 });
      const loadTime = Date.now() - start;
      times.push(loadTime);
      totalLoadTests += 1;
      if (loadTime <= LIMIT_MS) successfulLoads += 1;
    } catch (error) {
      totalLoadTests += 1;
      times.push(Number.NaN);
      console.error(`${target.name}: load failed (${error.message.split("\n")[0]})`);
    }
    await context.close();
  }
  const valid = times.filter(Number.isFinite);
  rows.push({
    page: target.name,
    "avg ms": valid.length ? Math.round(valid.reduce((a, b) => a + b, 0) / valid.length) : "-",
    "max ms": valid.length ? Math.max(...valid) : "-",
    "within 3s": `${times.filter((t) => t <= LIMIT_MS).length}/${RUNS}`,
  });
}

await browser.close();

console.table(rows);
const rate = (successfulLoads / totalLoadTests) * 100;
console.log(`\nPage load success rate: ${successfulLoads}/${totalLoadTests} = ${rate.toFixed(1)}% (target 100%, limit ${LIMIT_MS} ms)`);
process.exit(rate === 100 ? 0 : 1);
