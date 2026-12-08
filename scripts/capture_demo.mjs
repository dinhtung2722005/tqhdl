import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const output = path.join(root, 'demo');
fs.mkdirSync(output, { recursive: true });
const browser = await chromium.launch({ channel: 'msedge', headless: true });
try {
  const page = await browser.newPage({ viewport: { width: 1600, height: 1050 }, deviceScaleFactor: 1 });
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  const baseUrl = process.env.TQHDL_APP_URL || 'http://127.0.0.1:8501';
  let healthy = false;
  for (let attempt = 0; attempt < 60; attempt++) {
    try { healthy = (await fetch(baseUrl + '/_stcore/health')).ok; } catch {}
    if (healthy) break;
    await new Promise(resolve => setTimeout(resolve, 750));
  }
  if (!healthy) throw new Error('Dashboard health endpoint did not become ready.');
  await page.goto(baseUrl, { waitUntil: 'domcontentloaded' });
  await page.getByRole('heading', { name: 'Hiểu khán giả. Tìm phim phù hợp.' }).waitFor({ timeout: 90000 });
  await page.getByTestId('stDataFrame').first().waitFor();
  await page.screenshot({ path: path.join(output, '01_dashboard_overview.png'), fullPage: true });
  const sidebar = page.getByTestId('stSidebar');
  await sidebar.getByRole('combobox').nth(0).click();
  await page.getByRole('option', { name: '18–24', exact: true }).click();
  await sidebar.getByRole('combobox').nth(2).click();
  await page.getByRole('option', { name: 'Comedy', exact: true }).click();
  await page.getByTestId('stDataFrame').first().waitFor();
  await page.screenshot({ path: path.join(output, '02_dashboard_filtered.png'), fullPage: true });
  await page.getByRole('tab', { name: 'Kết quả kiểm chứng' }).click();
  await page.getByRole('heading', { name: 'Đánh giá trên dữ liệu giữ riêng' }).waitFor();
  await page.screenshot({ path: path.join(output, '03_dashboard_evidence.png'), fullPage: true });
  if (errors.length) throw new Error(`Browser errors: ${errors.join('; ')}`);
  const metadata = { browser: 'Microsoft Edge headless', viewport: '1600x1050', screenshots: ['01_dashboard_overview.png', '02_dashboard_filtered.png', '03_dashboard_evidence.png'], browser_errors: errors };
  fs.writeFileSync(path.join(output, 'capture_metadata.json'), JSON.stringify(metadata, null, 2));
  console.log(JSON.stringify(metadata));
} finally {
  await browser.close();
}
