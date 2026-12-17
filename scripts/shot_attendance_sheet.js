// Screenshot for the attendance sheet page: the demo template, computed, drawn as HTML, captured by Chrome.
// Needs exceljs and hyperformula@2.7 (GPL; used here only to compute the demo values), and Google Chrome.
//   NODE_PATH=<folder with both> node scripts/shot_attendance_sheet.js <work folder>
const ExcelJS = require('exceljs'), { HyperFormula } = require('hyperformula');
const fs = require('fs'), path = require('path'), { execFileSync } = require('child_process');
const T = require(path.join(__dirname, '..', 'assets', 'js', 'attendance-template.js'));
const work = path.resolve(process.argv[2] || '.');
const L = n => { let s = ''; while (n > 0) { const m = (n - 1) % 26; s = String.fromCharCode(65 + m) + s; n = Math.floor((n - 1) / 26); } return s; };

(async () => {
  const wb2 = new ExcelJS.Workbook();
  await wb2.xlsx.load(await T.build(ExcelJS, { demo: true, rows: 8 }).xlsx.writeBuffer());
  const sheets = {};
  wb2.eachSheet(s => {
    const a = []; let mx = 0;
    s.eachRow({ includeEmpty: true }, (row, r) => row.eachCell({ includeEmpty: true }, (c, ci) => {
      let v = c.value;
      if (v && v.formula) v = '=' + v.formula; else if (v instanceof Date) v = v.getTime() / 86400000 + 25569; else if (v && typeof v === 'object') v = null;
      (a[r - 1] = a[r - 1] || [])[ci - 1] = v; mx = Math.max(mx, ci);
    }));
    sheets[s.name] = Array.from({ length: a.length }, (_, i) => Array.from({ length: mx }, (_, j) => (a[i] && a[i][j] !== undefined) ? a[i][j] : null));
  });
  const hf = HyperFormula.buildFromSheets(sheets, { licenseKey: 'gpl-v3', useArrayArithmetic: true });
  const sid = hf.getSheetId('Attendance');
  const val = (c, r) => { const v = hf.getCellValue({ sheet: sid, col: c - 1, row: r - 1 }); return v == null ? '' : (typeof v === 'number' && !Number.isInteger(v) ? v.toFixed(1) : String(v)); };
  const ws = wb2.getWorksheet('Attendance');
  const lay = T.layout(Object.assign({}, T.DEFAULTS));
  const label = c => String(ws.getCell(5, c).value || '');
  const sumCol = name => { for (let c = lay.next; c < lay.next + 40; c++) if (label(c) === name) return c; };
  const weekCols = lay.cols.filter(c => c.w >= 4 && c.w <= 8).map(c => c.c);
  const cols = [1, 4, 5, 6, ...weekCols, 'gap', sumCol('Total'), sumCol('Abs+late'), sumCol('Grade'), sumCol('Given')];
  const MARK = { '.': 'D9EAD3', x: 'FCE5CD', '/': 'F4CCCC', e: 'C9DAF8', o: 'B7E1CD', '~': 'FFF2CC', '\\': 'E6B8AF' };
  const band = v => v >= 90 ? 'B7E1CD' : v >= 80 ? 'FFF2CC' : v >= 70 ? 'FCE5CD' : v >= 60 ? 'F4CCCC' : '333333';
  const gcol = g => ({ A: 'B7E1CD', B: 'FFF2CC', C: 'FCE5CD', D: 'F4CCCC', F: '333333' })[g[0]];
  const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');
  let html = '';
  // week label row
  html += '<tr>' + cols.map(c => {
    if (c === 'gap') return '<th class=gap></th>';
    if (c < 9 || c >= lay.next) return '<th></th>';
    const col = lay.cols.find(x => x.c === c), sp = lay.weekSpans.find(s => s.w === col.w);
    if (c !== sp.from && c !== weekCols[0]) return '';
    const span = Math.min(sp.to, weekCols[weekCols.length - 1]) - c + 1;
    return `<th colspan=${span} class="wk${sp.exam ? ' ex' : ''}${col.w === 6 ? ' hol' : ''}">${esc(val(c, 2))}${col.w === 6 ? ' · holiday' : ''}</th>`;
  }).join('') + '</tr>';
  html += '<tr>' + cols.map(c => c === 'gap' ? '<th class=gap>…</th>' : `<th class="${ws.getCell(6, c).value === '-' ? 'off' : ''}">${esc(label(c).replace(' 성명', '').replace(' 학번', '').replace(' 결석', ''))}</th>`).join('') + '</tr>';
  for (let r = 8; r <= 15; r++) {
    html += '<tr>' + cols.map(c => {
      if (c === 'gap') return '<td class=gap></td>';
      const v = val(c, r); let bg = '';
      if (c >= 9 && c < lay.next) bg = ws.getCell(6, c).value === '-' ? 'E5E5E5' : (MARK[v] || '');
      if (c === 6 && +v > 0) bg = +val(sumCol('Abs+late'), r) >= +val(sumCol('Abs+late'), 7) / 2 ? 'F4CCCC' : 'FFF2CC';
      if (c === sumCol('Total') || c === sumCol('Given')) bg = band(+v);
      if (c === sumCol('Grade')) bg = gcol(v);
      const dark = bg === '333333' ? ' style="color:#fff;background:#333"' : (bg ? ` style="background:#${bg}"` : '');
      return `<td class="${c === 5 ? 'nm' : ''}${c === 6 ? ' ab' : ''}"${dark}>${esc(v)}</td>`;
    }).join('') + '</tr>';
  }
  const CSS = `*{box-sizing:border-box;margin:0}body{width:1200px;height:750px;background:#f8f8ee;font-family:Inter,'Malgun Gothic',sans-serif;padding:44px 40px;overflow:hidden}
.w{background:#fff;border:1px solid #e4e4e7;border-radius:14px;height:662px;overflow:hidden;box-shadow:0 18px 40px rgba(24,24,27,.10)}
.b{height:52px;background:#18181b;color:#fafaf9;display:flex;align-items:center;gap:10px;padding:0 22px;font:600 18px 'Space Grotesk',Inter,sans-serif}
.b i{width:12px;height:12px;border-radius:50%;background:#f5a804}.b span{margin-left:auto;font:500 14px Inter;color:#fcd34d}
table{border-collapse:collapse;font:15px 'JetBrains Mono',Consolas,monospace;margin:20px 18px}
th{background:#f3f3f3;color:#3f3f46;font:600 13px Inter;padding:6px 4px;border:1px solid #e4e4e7}
th.wk{background:#fff3e0}th.ex{background:#d9d2e9}th.hol{background:#ea9999}th.off{background:#d9d9d9;color:#999}
td{padding:8px 4px;border:1px solid #e4e4e7;text-align:center;min-width:24px;white-space:nowrap}td.nm{text-align:left;font-family:Inter;padding:8px 8px}
td.ab{font-weight:700}.gap{border:none;background:#fff;color:#999;min-width:18px}
.k{display:flex;gap:14px;margin:6px 18px;font:14px Inter;color:#3f3f46;flex-wrap:wrap}.k b{display:inline-block;width:14px;height:14px;border-radius:3px;vertical-align:-2px;margin-right:5px}
.k code{font:14px 'JetBrains Mono',Consolas,monospace;margin-right:3px}`;
  const key = [['D9EAD3', '.', 'present'], ['FCE5CD', 'x', 'late'], ['F4CCCC', '/', 'absent'], ['C9DAF8', 'e', 'excused'], ['B7E1CD', 'o', 'HW done'], ['FFF2CC', '~', 'partial'], ['E6B8AF', '\\', 'missing']]
    .map(k => `<span><b style="background:#${k[0]}"></b><code>${esc(k[1])}</code>${k[2]}</span>`).join('');
  const page = `<!doctype html><meta charset=utf-8><link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@600&family=Inter:wght@400;500;600&family=JetBrains+Mono&display=swap" rel=stylesheet><style>${CSS}</style>
<div class=w><div class=b><i></i>attendance-template-demo.xlsx · Attendance<span>Computed sheet · made-up class</span></div><table>${html}</table><div class=k>${key}</div></div>`;
  fs.mkdirSync(work, { recursive: true });
  const f = path.join(work, 'sheet_shot.html'); fs.writeFileSync(f, page);
  const png = path.join(work, 'sheet_shot.png');
  execFileSync('C:/Program Files/Google/Chrome/Application/chrome.exe', ['--headless=new', '--disable-gpu', '--hide-scrollbars', `--user-data-dir=${path.join(work, 'chr')}`,
    '--window-size=1200,750', '--virtual-time-budget=8000', `--screenshot=${png}`, 'file:///' + f.replace(/\\/g, '/')], { stdio: 'ignore', timeout: 90000 });
  console.log('png', png);
})();
