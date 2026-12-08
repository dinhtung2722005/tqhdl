/** PDF from the same report JSON/HTML, with actual page-map based TOC and footers. */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { execFileSync } from 'node:child_process';
import { chromium } from 'playwright';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const spec = JSON.parse(fs.readFileSync(path.join(root, 'reports/project_report.spec.json'), 'utf8'));
const output = path.join(root, 'reports/report.pdf');
const python = process.env.TQHDL_PYTHON || path.join(root, '.venv/Scripts/python.exe');
const browser = await chromium.launch({ channel: 'msedge', headless: true });
try {
  const page = await browser.newPage();
  await page.goto(pathToFileURL(path.join(root, 'reports/report_preview.html')).href, { waitUntil: 'load' });
  await page.emulateMedia({ media: 'print' });
  await page.addStyleTag({ content: 'table,.caption{font-size:13pt}section img{max-height:95mm}section:has(img+ p+img) img{max-height:45mm}p{orphans:2;widows:2}.toc-row{display:flex;gap:12px;justify-content:space-between;font-size:13pt;line-height:1.3;margin:5px 0}.toc-title{flex:1}thead{display:table-header-group}tr,img{break-inside:avoid}' });
  let map = Object.fromEntries(spec.pages.map((entry, index) => [entry.title, index + 1]));
  const options = { path: output, format: 'A4', printBackground: true, preferCSSPageSize: true,
                    displayHeaderFooter: true, headerTemplate: '<span></span>',
                    footerTemplate: '<div style="font-family:Times New Roman;font-size:13pt;text-align:center;width:100%;"><span class="pageNumber"></span></div>',
                    margin: { top: '20mm', bottom: '20mm', left: '30mm', right: '20mm' } };
  for (let pass = 0; pass < 2; pass++) {
    await page.evaluate(({ pages, map }) => {
      const chapters = new Set();
      const contents = [];
      const figures = [], tables = [];
      for (const entry of pages) {
        if (entry.kind === 'body' && !chapters.has(entry.chapter)) {
          chapters.add(entry.chapter); contents.push({ title: entry.title, page: map[entry.title] });
        }
        if (['references', 'appendix'].includes(entry.kind)) contents.push({ title: entry.title, page: map[entry.title] });
        for (const image of entry.images || []) figures.push({ title: image.caption, page: map[entry.title] });
        if (entry.table) tables.push({ title: entry.table.caption, page: map[entry.title] });
      }
      for (const [marker, values] of Object.entries({ '__TOC__': contents, '__FIGURE_LIST__': figures, '__TABLE_LIST__': tables })) {
        let paragraph = [...document.querySelectorAll('p')].find(node => node.textContent === marker);
        if (!paragraph) paragraph = document.querySelector(`[data-marker="${marker}"]`);
        if (!paragraph) throw new Error(`Missing report marker ${marker}`);
        const container = document.createElement('div');
        container.dataset.marker = marker;
        for (const value of values) {
          const row = document.createElement('div'); row.className = 'toc-row';
          const label = document.createElement('span'); label.className = 'toc-title'; label.textContent = value.title;
          const number = document.createElement('span'); number.textContent = value.page;
          row.append(label, number); container.append(row);
        }
        paragraph.replaceWith(container);
      }
    }, { pages: spec.pages, map });
    await page.pdf(options);
    const result = JSON.parse(execFileSync(python, [path.join(root, 'scripts/inspect_publication.py'), '--map-only'], { encoding: 'utf8', env: { ...process.env, PYTHONIOENCODING: 'utf-8' } }));
    map = result.page_map;
  }
  fs.writeFileSync(path.join(root, 'reports/pdf_page_map.json'), JSON.stringify(map, null, 2));
  fs.writeFileSync(path.join(root, 'reports/report_preview.html'), await page.content());
  console.log(`PDF rendered: ${fs.statSync(output).size} bytes`);
} finally {
  await browser.close();
}
