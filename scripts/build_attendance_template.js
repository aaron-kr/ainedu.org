// Builds the ready-made attendance templates into downloads/.
// Needs ExcelJS:  npm install exceljs   (or set NODE_PATH to a folder that has it)
// Run from the repo root:  node scripts/build_attendance_template.js
const ExcelJS = require('exceljs');
const path = require('path');
const T = require(path.join(__dirname, '..', 'assets', 'js', 'attendance-template.js'));

const out = path.join(__dirname, '..', 'downloads');
const jobs = [
  ['attendance-template-3h.xlsx', { hours: 3 }],
  ['attendance-template-2h.xlsx', { hours: 2 }],
  ['attendance-template-4h.xlsx', { hours: 4 }],
  ['attendance-template-3h-grouped.xlsx', { hours: 3, homework: 'grouped', hwCount: 12 }],
  ['attendance-template-demo.xlsx', { hours: 3, demo: true, rows: 20 }],
];
(async () => {
  for (const [name, opts] of jobs) {
    await T.build(ExcelJS, opts).xlsx.writeFile(path.join(out, name));
    console.log('wrote', name);
  }
})();
