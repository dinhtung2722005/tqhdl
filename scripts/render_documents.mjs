/** PaperJSX rendering: structured JSON in, native DOCX and PPTX out. */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { renderToDocx } from '@paperjsx/json-to-docx';
import { PaperEngine, loadFont } from '@paperjsx/json-to-pptx';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const reports = path.join(root, 'reports');
const report = JSON.parse(fs.readFileSync(path.join(reports, 'project_report.spec.json'), 'utf8'));
const reportOnly = process.argv.includes('--report-only');
const slides = reportOnly ? null : JSON.parse(fs.readFileSync(path.join(reports, 'slides.spec.json'), 'utf8'));
const imageSource = file => `data:image/png;base64,${fs.readFileSync(path.join(root, file)).toString('base64')}`;
function imageDimensions(file, maxWidth = 560, maxHeight = 380) {
  const bytes = fs.readFileSync(path.join(root, file));
  const width = bytes.readUInt32BE(16), height = bytes.readUInt32BE(20);
  const scale = Math.min(maxWidth / width, maxHeight / height);
  return { width: width * scale, height: height * scale };
}
const paragraph = (text, extra = {}) => ({ type: 'paragraph', runs: [{ text, style: { fontFamily: 'Times New Roman', fontSize: 13, ...extra } }], style: { lineHeight: 1.3, textAlign: 'justify', margin: { top: 0, right: 0, bottom: 7, left: 0 } } });
const chapters = new Set();
const docxPages = report.pages.map(page => {
  const main = !chapters.has(page.chapter);
  chapters.add(page.chapter);
  const elements = [{ type: 'heading', level: main || page.kind !== 'body' ? 1 : 2, text: page.title,
                      runs: [{ text: page.title, style: { fontFamily: 'Times New Roman', fontSize: 15, fontWeight: 'bold' } }] }];
  for (const text of page.paragraphs) elements.push(paragraph(text));
  if (page.table) {
    elements.push(paragraph(page.table.caption, { fontStyle: 'italic' }));
    elements.push({ type: 'table', rows: [
      { isHeader: true, cells: page.table.columns.map(text => ({ text })) },
      ...page.table.rows.map(row => ({ cells: row.map(text => ({ text: String(text) })) }))
    ] });
  }
  for (const image of page.images) {
    const limits = page.images.length > 1 ? [560, 190] : [560, 365];
    elements.push({ type: 'image', src: imageSource(image.file), alt: image.caption, alignment: 'center', ...imageDimensions(image.file, ...limits) });
    elements.push(paragraph(image.caption, { fontStyle: 'italic' }));
  }
  for (const code of page.code || []) elements.push({ type: 'code-block', language: 'python', code });
  return { sectionBreak: 'nextPage', elements, footer: { includePageNumber: true, style: { textAlign: 'center' } } };
});
const docxInput = { type: 'DocxDocument', pageSize: 'a4', orientation: 'portrait',
                    theme: { preset: 'academic', fonts: { heading: 'Times New Roman', body: 'Times New Roman', monospace: 'Consolas' } },
                    pages: docxPages };
fs.writeFileSync(path.join(reports, 'report.docx.input.json'), JSON.stringify(docxInput));
const result = await renderToDocx(docxInput);
fs.writeFileSync(path.join(reports, 'report.docx'), result.buffer);
if (!result.buffer.length) throw new Error('DOCX is empty');
console.log(`DOCX generated: ${result.buffer.length} bytes`);
if (result.warnings?.length) console.log(JSON.stringify(result.warnings));

if (!reportOnly) {
const font = 'C:/Windows/Fonts/arial.ttf';
if (fs.existsSync(font)) loadFont('Arial', fs.readFileSync(font));
const presentation = {
  type: 'Document', meta: { title: slides.title, author: 'PT10 — AI-assisted technical reference' }, fontStrategy: 'system',
  slides: slides.slides.map((slide, index) => ({
    type: 'Slide', style: { padding: 40, backgroundColor: '#FFFFFF' },
    children: [
      { type: 'Text', content: slide.title, style: { fontFamily: 'Arial', fontSize: 30, fontWeight: 'bold', color: '#0F172A', marginBottom: 24 } },
      { type: 'View', style: { flexDirection: 'row', gap: 24, height: 450 }, children: [
        { type: 'View', style: { width: slide.image ? 420 : 1120, gap: 20 }, children:
          slide.bullets.map(text => ({ type: 'Text', content: '• ' + text, style: { fontFamily: 'Arial', fontSize: 21, color: '#334155' } })) },
        ...(slide.image ? [{ type: 'Image', src: imageSource(slide.image), style: imageDimensions(slide.image, 710, 420), fit: 'contain' }] : [])
      ] },
      { type: 'Text', content: `PT10 · MovieLens 1M · Bản tham khảo có hỗ trợ AI                                      ${index + 1} / ${slides.slides.length}`, style: { fontFamily: 'Arial', fontSize: 11, color: '#64748B', marginTop: 14 } }
    ]
  }))
};
fs.writeFileSync(path.join(reports, 'slides.pptx.input.json'), JSON.stringify(presentation));
const pptx = await PaperEngine.render(presentation);
fs.writeFileSync(path.join(reports, 'slides.pptx'), pptx);
if (!pptx.length) throw new Error('PPTX is empty');
console.log(`PPTX generated: ${pptx.length} bytes; ${slides.slides.length} slides`);
}
// Export the report HTML through Edge to preserve Vietnamese text in the PDF.
console.log('Next: node scripts/export_report_pdf.mjs');
