/* Attendance + grade sheet template generator (ainedu.org).
 * Works in the browser (window.AttendanceTemplate) and in Node (module.exports).
 * build(ExcelJS, options) returns an ExcelJS workbook with three sheets:
 *   Attendance – roster, 16 weeks of marks, counts, scores, grade
 *   Setup      – class info, start date, holidays, scoring rules, grade table
 *   Roster       – one row per student: the week-1 roster form (GitHub, Classroom e-mail, KakaoTalk), checked
 *   Form         – paste the Google Form responses here (tools/attendance/roster_form.gs makes the form)
 *   Student view – IDs masked, absences only (for sharing via IMPORTRANGE)
 *   Guide      – how to use it
 * Layouts: homework inside each week (version 1), in a block after the weeks, none, or 'grouped'
 * (version 2: all class hours, then all homework, then the exam blocks, then the scores and the grade).
 * Every formula reads a "kind" row (row 6: A = class hour, H = homework, MID/FIN
 * = exam score, N = note, T = exam total, - = not counted), so attendance and
 * homework marks can sit side by side without confusing the counts.
 * Plain .xlsx (not "Strict Open XML"), so Google Sheets opens it directly.
 * MIT licence. */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.AttendanceTemplate = factory();
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  var DEFAULTS = {
    hours: 3,            // class hours per week (1–6)
    weeks: 16,           // weeks in the sheet (15 + a make-up week)
    midWeek: 8,
    finalWeek: 16,
    homework: 'weekly',  // 'weekly' (inside each week) | 'separate' (block after week 16) | 'none'
                         // | 'grouped' (version 2: every class hour first, then all homework, then the exams)
    hwCount: 12,         // homework columns in the 'grouped' layout
    examParts: [{ label: 'Q', max: 45 }, { label: 'C', max: 20 }],
    rows: 80,            // student rows
    start: '2027-03-02', // first class date (yyyy-mm-dd); can be changed in the sheet
    weights: { att: 10, hw: 40, mid: 25, fin: 25, proj: 0 },
    late: 0.5, excused: 0, absent: 1, hwFull: 2, hwHalf: 1,
    latesPerAbsence: 3, limit: 0.25, autoF: 'Y',
    course: '', term: '', instructor: '',
    demo: false          // fill made-up students and marks (for screenshots / testing)
  };

  // ---- colours (same as the existing sheets) ----
  var C = {
    present: 'FFD9EAD3', late: 'FFFCE5CD', absent: 'FFF4CCCC', excused: 'FFC9DAF8',
    hwDone: 'FFB7E1CD', hwHalf: 'FFFFF2CC', hwMiss: 'FFE6B8AF',
    exam: 'FFD9D2E9', head: 'FFF3F3F3', weekA: 'FFFFF3E0', weekB: 'FFFFFFFF',
    holiday: 'FFEA9999', unused: 'FFD9D9D9', input: 'FFFFFDE7', orange: 'FFE8711A',
    g90: 'FFB7E1CD', g80: 'FFFFF2CC', g70: 'FFFCE5CD', g60: 'FFF4CCCC', black: 'FF000000', white: 'FFFFFFFF'
  };
  var MARKS = {
    present: ['.'], late: ['x', 'ㅌ', '#'], absent: ['/'], excused: ['e', 'ㄷ', '◆', '♦'],
    hwDone: ['o', 'ㅐ'], hwHalf: ['~'], hwMiss: ['\\', '₩']
  };

  function L(n) { var s = ''; while (n > 0) { var m = (n - 1) % 26; s = String.fromCharCode(65 + m) + s; n = Math.floor((n - 1) / 26); } return s; }
  function fill(argb) { return { type: 'pattern', pattern: 'solid', fgColor: { argb: argb } }; }
  function dxf(argb, font) { var s = { fill: { type: 'pattern', pattern: 'solid', bgColor: { argb: argb } } }; if (font) s.font = font; return s; }
  function q(s) { return '"' + String(s).replace(/"/g, '""') + '"'; }
  function anyOf(ref, list) { return list.map(function (m) { return '(' + ref + '=' + q(m) + ')'; }).join('+'); }
  function orOf(ref, list) { return 'OR(' + list.map(function (m) { return ref + '=' + q(m); }).join(',') + ')'; }
  function parseDate(s) { var p = String(s || '').split('-').map(Number); return p.length === 3 && p[0] ? new Date(Date.UTC(p[0], p[1] - 1, p[2])) : new Date(Date.UTC(2027, 2, 2)); }

  // ---- Setup sheet fixed cells ----
  var S = {
    info: 4,            // B4..B12
    start: 'B15', off0: 16, // B16..B21 hour offsets
    late: 'B24', exc: 'B25', abs: 'B26', hwFull: 'B27', hwHalf: 'B28', lpa: 'B29', limitFrac: 'B30', autoF: 'B31',
    attHours: 'B32', limitHours: 'B33', hwCount: 'B34',
    wAtt: 'B37', wHw: 'B38', wMid: 'B39', wFin: 'B40', wProj: 'B41', projMax: 'B42', wSum: 'B43',
    week0: 4,           // week table D..H from row 4
    hol: ['J4', 'J23'],
    grade0: 26          // grade table rows 26..34
  };
  var GRADES = [['A+', 95, 95, 100], ['A0', 90, 90, 94], ['B+', 85, 85, 89], ['B0', 80, 80, 84], ['C+', 75, 75, 79],
    ['C0', 70, 70, 74], ['D+', 65, 65, 69], ['D0', 60, 60, 64], ['F', 0, 0, 59]];
  function SU(a) { return 'Setup!$' + a.replace(/(\d+)/, '$$$1'); }  // B24 -> Setup!$B$24

  function layout(o) {
    var cols = [], c = 9; // first week column = I
    var weekSpans = [];
    if (o.homework === 'grouped') return layoutGrouped(o);
    for (var w = 1; w <= o.weeks; w++) {
      var exam = w === o.midWeek ? 'MID' : (w === o.finalWeek ? 'FIN' : null);
      var first = c;
      if (!exam && o.homework === 'weekly') cols.push({ c: c++, kind: 'H', label: 'HW', w: w });
      for (var h = 1; h <= o.hours; h++) cols.push({ c: c++, kind: 'A', label: String(h), w: w, h: h });
      if (exam) {
        o.examParts.forEach(function (p) { cols.push({ c: c++, kind: exam, label: p.label, max: p.max, w: w }); });
        cols.push({ c: c++, kind: 'N', label: 'Note', w: w, exam: exam });
        cols.push({ c: c++, kind: 'T', label: 'Ttl', w: w, exam: exam });
      }
      weekSpans.push({ w: w, from: first, to: c - 1, exam: exam });
    }
    var hwSpan = null;
    if (o.homework === 'separate') {
      var f = c;
      for (var k = 1; k <= o.weeks; k++) if (k !== o.midWeek && k !== o.finalWeek) cols.push({ c: c++, kind: 'H', label: String(k), w: k });
      hwSpan = { from: f, to: c - 1 };
    }
    return { cols: cols, weekSpans: weekSpans, hwSpan: hwSpan, last: c - 1, next: c };
  }

  // Version 2: attendance together on the left (easy to paste from a system export), then every homework
  // (Wk1, Wk2 ...), then each exam with its version, parts, note and total.
  function layoutGrouped(o) {
    var cols = [], c = 9, weekSpans = [];
    for (var w = 1; w <= o.weeks; w++) {
      var first = c;
      for (var h = 1; h <= o.hours; h++) cols.push({ c: c++, kind: 'A', label: String(h), w: w, h: h });
      weekSpans.push({ w: w, from: first, to: c - 1, exam: null, tag: w === o.midWeek ? 'Midterm' : (w === o.finalWeek ? 'Final' : '') });
    }
    var hf = c;
    for (var k = 1; k <= o.hwCount; k++) cols.push({ c: c++, kind: 'H', label: 'Wk' + k, w: Math.min(k, o.weeks) });
    var hwSpan = o.hwCount > 0 ? { from: hf, to: c - 1 } : null;
    [['MID', o.midWeek], ['FIN', o.finalWeek]].forEach(function (e) {
      var f = c;
      cols.push({ c: c++, kind: 'N', label: 'Ver', w: e[1], exam: e[0] });
      o.examParts.forEach(function (p) { cols.push({ c: c++, kind: e[0], label: p.label, max: p.max, w: e[1] }); });
      cols.push({ c: c++, kind: 'N', label: 'Note', w: e[1], exam: e[0] });
      cols.push({ c: c++, kind: 'T', label: 'Ttl', w: e[1], exam: e[0] });
      weekSpans.push({ w: e[1], from: f, to: c - 1, exam: e[0], block: true });
    });
    return { cols: cols, weekSpans: weekSpans, hwSpan: hwSpan, last: c - 1, next: c, grouped: true };
  }

  function build(ExcelJS, opts) {
    var o = {}, k;
    for (k in DEFAULTS) o[k] = DEFAULTS[k];
    for (k in (opts || {})) if (opts[k] !== undefined && opts[k] !== null && opts[k] !== '') o[k] = opts[k];
    o.hours = Math.max(1, Math.min(6, +o.hours || 3));
    if (o.homework === 'grouped') {          // 15 weeks of classes; the final is in the last week
      if (!(opts && opts.weeks)) o.weeks = 15;
      if (!(opts && opts.finalWeek)) o.finalWeek = Math.min(18, +o.weeks || 15);
      o.hwCount = Math.max(0, Math.min(30, +o.hwCount || 0));
    }
    o.weeks = Math.max(o.finalWeek, Math.min(18, +o.weeks || 16));
    o.rows = Math.max(5, Math.min(300, +o.rows || 80));
    var W = o.weights || DEFAULTS.weights;
    if (o.homework === 'none' && !(opts && opts.weights)) W = { att: 10, hw: 0, mid: 45, fin: 45, proj: 0 };

    var wb = new ExcelJS.Workbook();
    wb.creator = 'ainedu.org attendance template';
    wb.calcProperties = { fullCalcOnLoad: true };
    var ws = wb.addWorksheet('Attendance', { views: [{ state: 'frozen', xSplit: 6, ySplit: 7 }], properties: { defaultColWidth: 3 } });
    var st = wb.addWorksheet('Setup');
    var ro = wb.addWorksheet('Roster', { views: [{ state: 'frozen', xSplit: 3, ySplit: 7 }] });
    var fm = wb.addWorksheet('Form', { views: [{ state: 'frozen', ySplit: 1 }] });
    var sv = wb.addWorksheet('Student view', { views: [{ state: 'frozen', ySplit: 3 }] });
    var gd = wb.addWorksheet('Guide');

    var lay = layout(o);
    var R0 = 8, R1 = 7 + o.rows;            // student rows
    var first = 'I', lastW = L(lay.last);
    var KIND = '$I$6:$' + lastW + '$6', DATES = '$I$3:$' + lastW + '$3';
    var font = { name: 'Arial', size: 10 };
    var small = { name: 'Arial', size: 8, color: { argb: 'FF888888' } };

    // ================= Setup =================
    st.getColumn(1).width = 34; st.getColumn(2).width = 16; st.getColumn(3).width = 3;
    [6, 10, 14, 13, 18].forEach(function (wd, i) { st.getColumn(4 + i).width = wd; });
    st.getColumn(9).width = 3; st.getColumn(10).width = 13; st.getColumn(11).width = 22; st.getColumn(12).width = 12;
    function sset(a, v, opt) { var cell = st.getCell(a); cell.value = v; cell.font = (opt && opt.font) || font; if (opt && opt.fmt) cell.numFmt = opt.fmt; if (opt && opt.input) { cell.fill = fill(C.input); cell.border = { bottom: { style: 'hair', color: { argb: 'FFBBBBBB' } } }; } return cell; }
    var H1 = { name: 'Arial', size: 12, bold: true, color: { argb: C.orange } };
    var HB = { name: 'Arial', size: 10, bold: true };
    sset('A1', 'Setup · 설정  —  yellow cells are yours to fill in · 노란 칸만 입력하세요', { font: H1 });
    sset('A3', 'Class info · 수업 정보 (paste from the school sheet)', { font: HB });
    var info = [['University · 학교', ''], ['Department · 학과', ''], ['Course · 교과목명', o.course], ['Course code / section · 강좌코드·분반', ''],
      ['Credits · 학점', ''], ['Term · 학기', o.term], ['Instructor · 담당교수', o.instructor], ['Day / time · 요일·시간', ''], ['Room · 강의실', '']];
    info.forEach(function (r, i) { sset('A' + (4 + i), r[0]); sset('B' + (4 + i), r[1] || null, { input: true }); });
    sset('A14', 'Dates · 날짜', { font: HB });
    sset('A15', 'First class date · 첫 수업일'); sset('B15', parseDate(o.start), { input: true, fmt: 'yyyy-mm-dd (ddd)' });
    for (var hh = 1; hh <= 6; hh++) {
      sset('A' + (15 + hh), hh <= o.hours ? 'Hour ' + hh + ' is on day +  · ' + hh + '교시 요일 (+일)' : '(hour ' + hh + ' not used)', hh <= o.hours ? null : { font: small });
      if (hh <= o.hours) sset('B' + (15 + hh), 0, { input: true });
    }
    sset('A22', '+0 = same day as the first class. A class that also meets 2 days later: +2.', { font: small });

    sset('A23', 'Scoring · 점수 규칙', { font: HB });
    var rules = [['Late costs (hours) · 지각 1회 감점', o.late], ['Excused costs (hours) · 공결 감점', o.excused], ['Absent costs (hours) · 결석 1시간 감점', o.absent],
      ['Homework done (o) points · 과제 완료 점수', o.hwFull], ['Homework partial (~) points · 과제 미흡 점수', o.hwHalf],
      ['Lates that count as 1 absence (0 = none) · 지각 n회 = 결석 1회', o.latesPerAbsence], ['Absence limit, share of hours · 결석 한도 비율', o.limit],
      ['F when over the limit (Y/N) · 한도 초과 시 F', o.autoF]];
    rules.forEach(function (r, i) { sset('A' + (24 + i), r[0]); sset('B' + (24 + i), r[1], { input: true, fmt: i === 6 ? '0%' : undefined }); });
    sset('A32', 'Class hours counted · 출석 시수'); sset('B32', { formula: 'COUNTIF(Attendance!' + KIND + ',"A")' });
    sset('A33', 'Absence limit (hours) · 결석 한도 (시간)'); sset('B33', { formula: 'B32*B30' }, { fmt: 'General' });
    sset('A34', 'Homework count · 과제 수'); sset('B34', { formula: 'COUNTIF(Attendance!' + KIND + ',"H")' });
    sset('A36', 'Weights · 반영 비율 (should add up to 100)', { font: HB });
    [['Attendance · 출석', W.att], ['Homework · 과제', W.hw], ['Midterm · 중간', W.mid], ['Final · 기말', W.fin], ['Project / other · 프로젝트·기타', W.proj], ['Project max points · 프로젝트 만점', 100]]
      .forEach(function (r, i) { sset('A' + (37 + i), r[0]); sset('B' + (37 + i), r[1], { input: true }); });
    sset('A43', 'Sum · 합계'); sset('B43', { formula: 'SUM(B37:B41)' });
    sset('A45', 'Week-1 bonus points (Roster: came in week 1) · 1주차 출석 보너스'); sset('B45', o.wk1Bonus || 0, { input: true });
    st.addConditionalFormatting({ ref: 'B43', rules: [{ type: 'expression', priority: 1, formulae: ['B43<>100'], style: dxf(C.absent, { bold: true }) }] });

    // week table
    ['Week 주', 'Shift days 이동', 'Date override 날짜 지정', 'Date 날짜', 'Note 비고'].forEach(function (t, i) { sset(L(4 + i) + '3', t, { font: HB }); });
    for (var w = 1; w <= o.weeks; w++) {
      var r = S.week0 + w - 1;
      sset('D' + r, w); sset('E' + r, 0, { input: true }); sset('F' + r, null, { input: true, fmt: 'yyyy-mm-dd' });
      sset('G' + r, { formula: 'IF(F' + r + '<>"",F' + r + ',$B$15+7*(D' + r + '-1)+E' + r + ')' }, { fmt: 'yyyy-mm-dd (ddd)' });
      sset('H' + r, w === o.midWeek ? 'Midterm · 중간고사' : (w === o.finalWeek ? 'Final · 기말고사' : null), { input: true });
    }
    sset('D' + (S.week0 + o.weeks), 'Shift moves one week (e.g. +2 for a make-up two days later). Override types an exact date. 보강은 이동 또는 날짜 지정.', { font: small });
    sset('J3', 'Holidays · 휴일 (type dates)', { font: HB }); sset('K3', 'What · 내용', { font: HB });
    for (var hr = 4; hr <= 23; hr++) { sset('J' + hr, null, { input: true, fmt: 'yyyy-mm-dd' }); sset('K' + hr, null, { input: true }); }
    sset('J24', 'Class days that fall on these dates turn red. 해당 날짜 열은 빨간색.', { font: small });

    // grade table
    ['Grade 등급', 'Min total 최소 총점', 'Upper 상한', 'Given min 환산 최저', 'Given max 환산 최고', 'Count 인원', '% 비율', 'Cum % 누적', 'Cap % 누적 상한']
      .forEach(function (t, i) { sset(L(4 + i) + '25', t, { font: HB }); });
    GRADES.forEach(function (g, i) {
      var r = S.grade0 + i;
      sset('D' + r, g[0], { font: HB });
      sset('E' + r, g[1], { input: true });
      sset('F' + r, i === 0 ? 100 : { formula: 'E' + (r - 1) }, { input: i === 0 });
      sset('G' + r, g[2], { input: true }); sset('H' + r, g[3], { input: true });
    });
    sset('D36', 'Students · 수강생'); sset('D37', 'Set "Min total" so the counts fit your school\'s rules; Given = total stretched into the band.', { font: small });
    sset('D38', '최소 총점을 조정해 학교 비율에 맞추세요. 환산점수 = 총점을 등급 구간에 맞춰 늘린 값.', { font: small });

    // ================= Attendance =================
    var lastSumCol; // filled below
    var cellA = function (a) { return ws.getCell(a); };
    ws.getColumn(1).width = 4; ws.getColumn(2).width = 9; ws.getColumn(3).width = 3.5; ws.getColumn(4).width = 10.5;
    ws.getColumn(5).width = 8.5; ws.getColumn(6).width = 5; ws.getColumn(7).width = 12; ws.getColumn(8).width = 4;
    var hdr = ['No', 'Dept 학과', 'Yr', 'ID 학번', 'Name 성명', 'Abs 결석', 'GitHub', 'Team'];
    hdr.forEach(function (t, i) { var c = ws.getCell(5, i + 1); c.value = t; });
    ws.getCell('F6').value = 'limit'; ws.getCell('F7').value = { formula: SU(S.limitHours) }; ws.getCell('F7').numFmt = 'General';
    ws.getCell('A1').value = { formula: 'IF(Setup!$B$6="","Course name → Setup · 과목명은 설정 시트에",Setup!$B$6)&IF(Setup!$B$7<>"","  ·  "&Setup!$B$7,"")&IF(Setup!$B$9<>"","  ·  "&Setup!$B$9,"")&IF(Setup!$B$10<>"","  ·  "&Setup!$B$10,"")' };
    ws.getCell('A1').font = { name: 'Arial', size: 12, bold: true };
    ws.getCell('A2').value = 'Fill in Setup first · 설정 먼저';
    ws.getCell('A2').font = small;
    ws.getCell('I1').value = 'Marks 출석:  .  present 출석   x  late 지각   /  absent 결석   e  excused 공결 (◆ ok)      Homework 과제:  o  done   ~  partial   \\  missing';
    ws.getCell('I1').font = { name: 'Arial', size: 9, color: { argb: 'FF555555' } };

    // week columns
    var colOf = {}; // exam totals
    lay.cols.forEach(function (col) {
      var X = L(col.c);
      var wr = S.week0 + col.w - 1;
      var dateF = 'Setup!$G$' + wr + (col.kind === 'A' ? '+Setup!$B$' + (S.off0 + col.h - 1) : '');
      ws.getCell(X + '3').value = { formula: dateF }; ws.getCell(X + '3').numFmt = 'd';
      ws.getCell(X + '4').value = { formula: 'IF(COUNTIF(Setup!$J$4:$J$23,' + X + '3)>0,"휴","")' };
      ws.getCell(X + '5').value = col.label;
      ws.getCell(X + '6').value = col.kind;
      ws.getCell(X + '6').dataValidation = { type: 'list', allowBlank: true, formulae: ['"A,H,MID,FIN,N,T,-"'] };
      if (col.max != null) ws.getCell(X + '7').value = col.max;
      var wdt = col.kind === 'N' ? 10 : (col.kind === 'MID' || col.kind === 'FIN' || col.kind === 'T') ? 4.5 : (col.kind === 'H' ? 3.2 : 2.7);
      ws.getColumn(col.c).width = wdt;
      if (col.kind === 'T') colOf[col.exam] = col;
    });
    // exam total formulas
    ['MID', 'FIN'].forEach(function (ex) {
      var t = colOf[ex]; if (!t) return;
      var parts = lay.cols.filter(function (c) { return c.kind === ex; }).map(function (c) { return L(c.c); });
      var T = L(t.c);
      ws.getCell(T + '7').value = { formula: 'SUM(' + parts.map(function (p) { return p + '7'; }).join(',') + ')' };
      for (var r = R0; r <= R1; r++) ws.getCell(T + r).value = { formula: 'IF($D' + r + '&$E' + r + '="","",SUM(' + parts.map(function (p) { return p + r; }).join(',') + '))' };
    });
    // week label row 2
    lay.weekSpans.forEach(function (sp) {
      var a = L(sp.from) + '2';
      var lbl = sp.exam === 'MID' ? 'Midterm' : (sp.exam === 'FIN' ? 'Final' : (sp.tag || ''));
      ws.getCell(a).value = sp.block ? (sp.exam === 'MID' ? 'Midterm 중간고사' : 'Final 기말고사')
        : { formula: '"W' + sp.w + (lbl ? ' ' + lbl : '') + ' · "&TEXT(Setup!$G$' + (S.week0 + sp.w - 1) + ',"m/d")' };
      if (sp.to > sp.from) ws.mergeCells(a + ':' + L(sp.to) + '2');
    });
    if (lay.hwSpan) {
      ws.getCell(L(lay.hwSpan.from) + '2').value = lay.grouped ? 'Homework 과제' : 'Homework 과제 (by week)';
      ws.mergeCells(L(lay.hwSpan.from) + '2:' + L(lay.hwSpan.to) + '2');
    }

    // summary columns
    var c0 = lay.next;
    var SUMC = [
      { key: 'P', label: '. ', grp: 'Counts 집계' }, { key: 'Lt', label: 'Late', grp: 'Counts 집계' }, { key: 'Ab', label: 'Abs', grp: 'Counts 집계' },
      { key: 'Ex', label: 'Exc', grp: 'Counts 집계' }, { key: 'Un', label: 'Blank', grp: 'Counts 집계' },
      { key: 'HWs', label: 'HW pts', grp: 'HW check 과제 확인', input: true, w: 5 }, { key: 'HWn', label: 'HW notes', grp: 'HW check 과제 확인', input: true, w: 16 },
      { key: 'rAtt', label: 'Att', grp: 'Raw 원점수' }, { key: 'rHw', label: 'HW', grp: 'Raw 원점수' }, { key: 'rMid', label: 'Mid', grp: 'Raw 원점수' },
      { key: 'rFin', label: 'Fin', grp: 'Raw 원점수' }, { key: 'rProj', label: 'Proj', grp: 'Raw 원점수', input: true }, { key: 'rTtl', label: 'Ttl', grp: 'Raw 원점수' },
      { key: 'wAtt', label: 'Att', grp: 'Weighted 반영' }, { key: 'wHw', label: 'HW', grp: 'Weighted 반영' }, { key: 'wMid', label: 'Mid', grp: 'Weighted 반영' },
      { key: 'wFin', label: 'Fin', grp: 'Weighted 반영' }, { key: 'wProj', label: 'Proj', grp: 'Weighted 반영' }, { key: 'Bon', label: 'Bonus', grp: 'Weighted 반영', input: true },
      { key: 'Tot', label: 'Total', grp: 'Weighted 반영', w: 5.5 },
      { key: 'Lim', label: 'Abs+late', grp: 'Grade 성적', w: 5.5 }, { key: 'Auto', label: 'Auto', grp: 'Grade 성적', w: 4.5 },
      { key: 'Ovr', label: 'Override', grp: 'Grade 성적', input: true, w: 6 }, { key: 'Fin', label: 'Grade', grp: 'Grade 성적', w: 5 },
      { key: 'Giv', label: 'Given', grp: 'Grade 성적', w: 5 }, { key: 'Note', label: 'Note 비고', grp: 'Grade 성적', input: true, w: 18 }
    ];
    var A = {};
    SUMC.forEach(function (s, i) { s.c = c0 + i; A[s.key] = L(s.c); ws.getColumn(s.c).width = s.w || 4.5; ws.getCell(A[s.key] + '5').value = s.label; });
    lastSumCol = c0 + SUMC.length - 1;
    // group headers
    var groups = [];
    SUMC.forEach(function (s) { var g = groups[groups.length - 1]; if (g && g.name === s.grp) g.to = s.c; else groups.push({ name: s.grp, from: s.c, to: s.c }); });
    groups.forEach(function (g) { ws.getCell(L(g.from) + '2').value = g.name; if (g.to > g.from) ws.mergeCells(L(g.from) + '2:' + L(g.to) + '2'); });
    // row 7 maxes
    var mid = colOf.MID ? L(colOf.MID.c) : null, fin = colOf.FIN ? L(colOf.FIN.c) : null;
    ws.getCell(A.rAtt + '7').value = { formula: SU(S.attHours) };
    ws.getCell(A.rHw + '7').value = { formula: SU(S.hwCount) + '*' + SU(S.hwFull) };
    ws.getCell(A.rMid + '7').value = mid ? { formula: mid + '7' } : 0;
    ws.getCell(A.rFin + '7').value = fin ? { formula: fin + '7' } : 0;
    ws.getCell(A.rProj + '7').value = { formula: SU(S.projMax) };
    ws.getCell(A.wAtt + '7').value = { formula: SU(S.wAtt) }; ws.getCell(A.wHw + '7').value = { formula: SU(S.wHw) };
    ws.getCell(A.wMid + '7').value = { formula: SU(S.wMid) }; ws.getCell(A.wFin + '7').value = { formula: SU(S.wFin) };
    ws.getCell(A.wProj + '7').value = { formula: SU(S.wProj) };
    ws.getCell(A.Tot + '7').value = { formula: 'SUM(' + A.wAtt + '7:' + A.wProj + '7)' };
    ws.getCell(A.Lim + '7').value = { formula: SU(S.limitHours) }; ws.getCell(A.Lim + '7').numFmt = 'General';
    ws.getCell(A.Lim + '6').value = 'limit';
    ws.getCell(A.rAtt + '6').value = 'max'; ws.getCell(A.wAtt + '6').value = 'weight';

    var g0 = S.grade0, g1 = S.grade0 + GRADES.length - 1;
    var GR = 'Setup!$D$' + g0 + ':$D$' + g1, CUT = 'Setup!$E$' + g0 + ':$E$' + g1, UP = 'Setup!$F$' + g0 + ':$F$' + g1,
      GMIN = 'Setup!$G$' + g0 + ':$G$' + g1, GMAX = 'Setup!$H$' + g0 + ':$H$' + g1;

    for (var r = R0; r <= R1; r++) {
      var M = '$I' + r + ':$' + lastW + r;
      var blank = '$D' + r + '&$E' + r + '=""';
      var wrap = function (f) { return { formula: 'IF(' + blank + ',"",' + f + ')' }; };
      var cnt = function (kind, list) { return 'SUMPRODUCT((' + KIND + '="' + kind + '")*(' + anyOf(M, list) + '))'; };
      ws.getCell('A' + r).value = r - R0 + 1;
      ws.getCell(A.P + r).value = wrap(cnt('A', MARKS.present));
      ws.getCell(A.Lt + r).value = wrap(cnt('A', MARKS.late));
      ws.getCell(A.Ab + r).value = wrap(cnt('A', MARKS.absent));
      ws.getCell(A.Ex + r).value = wrap(cnt('A', MARKS.excused));
      ws.getCell(A.Un + r).value = wrap('SUMPRODUCT((' + KIND + '="A")*(' + DATES + '<=TODAY())*(' + M + '=""))');
      ws.getCell('F' + r).value = wrap(A.Ab + r);
      ws.getCell(A.rAtt + r).value = wrap('MAX(0,' + A.rAtt + '$7-' + A.Ab + r + '*' + SU(S.abs) + '-' + A.Lt + r + '*' + SU(S.late) + '-' + A.Ex + r + '*' + SU(S.exc) + ')');
      ws.getCell(A.rHw + r).value = wrap(cnt('H', MARKS.hwDone) + '*' + SU(S.hwFull) + '+' + cnt('H', MARKS.hwHalf) + '*' + SU(S.hwHalf));
      ws.getCell(A.rMid + r).value = wrap(mid ? 'SUM(' + mid + r + ')' : '0');
      ws.getCell(A.rFin + r).value = wrap(fin ? 'SUM(' + fin + r + ')' : '0');
      ws.getCell(A.rTtl + r).value = wrap('SUM(' + A.rAtt + r + ':' + A.rProj + r + ')');
      [['wAtt', 'rAtt'], ['wHw', 'rHw'], ['wMid', 'rMid'], ['wFin', 'rFin'], ['wProj', 'rProj']].forEach(function (p) {
        var W1 = A[p[0]], R1c = A[p[1]];
        ws.getCell(W1 + r).value = wrap('IF(' + R1c + '$7>0,SUM(' + R1c + r + ')/' + R1c + '$7*' + W1 + '$7,0)');
      });
      ws.getCell(A.Tot + r).value = wrap('SUM(' + A.wAtt + r + ':' + A.Bon + r + ')+IF(Roster!$I' + r + '="yes",' + SU('B45') + ',0)');
      ws.getCell('G' + r).value = { formula: 'IF(Roster!$F' + r + '="","",Roster!$F' + r + ')' };   // GitHub from the roster form (type over it if you like)
      ws.getCell(A.Lim + r).value = wrap(A.Ab + r + '+IF(' + SU(S.lpa) + '>0,INT(' + A.Lt + r + '/' + SU(S.lpa) + '),0)');
      ws.getCell(A.Auto + r).value = wrap('IF(AND(UPPER(' + SU(S.autoF) + ')="Y",' + SU(S.limitHours) + '>0,' + A.Lim + r + '>=' + SU(S.limitHours) + '),"F",INDEX(' + GR + ',MIN(' + GRADES.length + ',COUNTIF(' + CUT + ',">"&' + A.Tot + r + ')+1)))');
      ws.getCell(A.Fin + r).value = wrap('IF(' + A.Ovr + r + '<>"",' + A.Ovr + r + ',' + A.Auto + r + ')');
      var ix = 'MATCH(' + A.Fin + r + ',' + GR + ',0)';
      var gmin = 'INDEX(' + GMIN + ',' + ix + ')', gmax = 'INDEX(' + GMAX + ',' + ix + ')', lo = 'INDEX(' + CUT + ',' + ix + ')', hi = 'INDEX(' + UP + ',' + ix + ')';
      ws.getCell(A.Giv + r).value = wrap('IFERROR(ROUND(MIN(' + gmax + ',MAX(' + gmin + ',' + gmin + '+(' + A.Tot + r + '-' + lo + ')/MAX(' + hi + '-' + lo + ',0.0001)*(' + gmax + '-' + gmin + '))),0),"")');
      [A.Tot, A.wAtt, A.wHw, A.wMid, A.wFin, A.wProj, A.rAtt].forEach(function (x) { ws.getCell(x + r).numFmt = '0.0'; });
    }
    // grade counts on Setup
    var FINR = 'Attendance!$' + A.Fin + '$' + R0 + ':$' + A.Fin + '$' + R1;
    st.getCell('E36').value = { formula: 'SUMPRODUCT(--(LEN(' + FINR + ')>0))' };
    GRADES.forEach(function (g, i) {
      var rr = S.grade0 + i;
      st.getCell('I' + rr).value = { formula: 'COUNTIF(' + FINR + ',D' + rr + ')' };
      st.getCell('J' + rr).value = { formula: 'IF($E$36>0,I' + rr + '/$E$36,0)' }; st.getCell('J' + rr).numFmt = '0%';
      st.getCell('K' + rr).value = { formula: 'IF($E$36>0,SUM($I$' + S.grade0 + ':I' + rr + ')/$E$36,0)' }; st.getCell('K' + rr).numFmt = '0%';
      sset('L' + rr, null, { input: true, fmt: '0%' });
    });
    st.addConditionalFormatting({ ref: 'K' + S.grade0 + ':K' + (S.grade0 + GRADES.length - 1), rules: [{ type: 'expression', priority: 1, formulae: ['AND(L' + S.grade0 + '<>"",K' + S.grade0 + '>L' + S.grade0 + ')'], style: dxf(C.absent, { bold: true }) }] });

    // ---- styling ----
    var lastC = lastSumCol;
    for (var rr = 1; rr <= R1; rr++) {
      var row = ws.getRow(rr);
      for (var cc = 1; cc <= lastC; cc++) {
        var cell = row.getCell(cc);
        cell.font = rr === 1 ? cell.font : (rr <= 7 ? (rr === 6 ? small : { name: 'Arial', size: 9, bold: rr === 2 || rr === 5 }) : font);
        if (rr === 1 && cc >= 9) cell.font = ws.getCell('I1').font;
        cell.alignment = { horizontal: (cc === 2 || cc === 5 || cc === 7) && rr >= R0 ? 'left' : 'center', vertical: 'middle' };
        if (rr >= 2 && rr <= 7) cell.fill = fill(C.head);
      }
    }
    ws.getCell('A1').alignment = { horizontal: 'left', vertical: 'middle' };
    ws.getCell('A2').alignment = { horizontal: 'left', vertical: 'middle' };
    ws.getCell('I1').alignment = { horizontal: 'left', vertical: 'middle' };
    // week shading + borders + exam fills
    lay.weekSpans.forEach(function (sp, i) {
      for (var cc = sp.from; cc <= sp.to; cc++) {
        for (var rr = 2; rr <= R1; rr++) {
          var cell = ws.getCell(rr, cc);
          if (rr === 2 || rr === 5) cell.fill = fill(sp.exam ? C.exam : (i % 2 ? C.weekB : C.weekA));
          if (rr >= R0 && /MID|FIN|N|T/.test(ws.getCell(6, cc).value || '') && ws.getCell(6, cc).value !== '-') cell.fill = fill(C.exam);
          if (cc === sp.from) cell.border = { left: { style: 'thin', color: { argb: 'FF999999' } } };
        }
      }
    });
    if (lay.hwSpan) for (var cc2 = lay.hwSpan.from; cc2 <= lay.hwSpan.to; cc2++) { ws.getCell(2, cc2).fill = fill(C.hwHalf); ws.getCell(5, cc2).fill = fill(C.hwHalf); }
    groups.forEach(function (g, i) {
      for (var cc = g.from; cc <= g.to; cc++) {
        ws.getCell(2, cc).fill = fill(i % 2 ? C.weekA : C.head);
        for (var rr = R0; rr <= R1; rr++) {
          var cell = ws.getCell(rr, cc);
          if (cc === g.from) cell.border = { left: { style: 'thin', color: { argb: 'FF999999' } } };
        }
      }
    });
    SUMC.forEach(function (s) { if (s.input) for (var rr = R0; rr <= R1; rr++) ws.getCell(A[s.key] + rr).fill = fill(C.input); });
    [A.HWn, A.Note].forEach(function (x) { for (var rr = R0; rr <= R1; rr++) ws.getCell(x + rr).alignment = { horizontal: 'left', vertical: 'middle' }; });
    // roster area: light borders under every 5th student
    for (var rr3 = R0; rr3 <= R1; rr3++) if ((rr3 - R0 + 1) % 5 === 0) for (var cc3 = 1; cc3 <= lastC; cc3++) {
      var cl = ws.getCell(rr3, cc3); cl.border = Object.assign({}, cl.border || {}, { bottom: { style: 'hair', color: { argb: 'FFBBBBBB' } } });
    }
    ws.getCell('F5').fill = fill(C.absent);

    // ---- conditional formatting ----
    var markRef = 'I' + R0 + ':' + lastW + R1, tl = 'I' + R0;
    var pr = 1, rulesM = [];
    [['present', C.present], ['late', C.late], ['absent', C.absent], ['excused', C.excused], ['hwDone', C.hwDone], ['hwHalf', C.hwHalf], ['hwMiss', C.hwMiss]]
      .forEach(function (p) { rulesM.push({ type: 'expression', priority: pr++, formulae: [orOf(tl, MARKS[p[0]])], style: dxf(p[1]) }); });
    ws.addConditionalFormatting({ ref: markRef, rules: rulesM });
    ws.addConditionalFormatting({ ref: 'I2:' + lastW + R1, rules: [{ type: 'expression', priority: pr++, formulae: ['I$6="-"'], style: dxf(C.unused, { color: { argb: 'FF999999' } }) }] });
    ws.addConditionalFormatting({ ref: 'I3:' + lastW + '5', rules: [{ type: 'expression', priority: pr++, formulae: ['I$4<>""'], style: dxf(C.holiday, { bold: true }) }] });
    var lim = '$' + A.Lim + '$7';
    ws.addConditionalFormatting({ ref: 'F' + R0 + ':F' + R1, rules: [
      { type: 'expression', priority: pr++, formulae: ['AND($F' + R0 + '<>"",' + lim + '>0,$' + A.Lim + R0 + '>=' + lim + ')'], style: dxf('FFCC0000', { bold: true, color: { argb: C.white } }) },
      { type: 'expression', priority: pr++, formulae: ['AND($F' + R0 + '<>"",' + lim + '>0,$' + A.Lim + R0 + '>=' + lim + '/2)'], style: dxf(C.absent, { bold: true }) },
      { type: 'expression', priority: pr++, formulae: ['AND($F' + R0 + '<>"",$F' + R0 + '>0)'], style: dxf(C.hwHalf) }] });
    ws.addConditionalFormatting({ ref: A.Lim + R0 + ':' + A.Lim + R1, rules: [
      { type: 'expression', priority: pr++, formulae: ['AND(' + A.Lim + R0 + '<>"",' + lim + '>0,' + A.Lim + R0 + '>=' + lim + ')'], style: dxf('FFCC0000', { bold: true, color: { argb: C.white } }) }] });
    ws.addConditionalFormatting({ ref: A.Un + R0 + ':' + A.Un + R1, rules: [
      { type: 'expression', priority: pr++, formulae: ['AND(' + A.Un + R0 + '<>"",' + A.Un + R0 + '>0)'], style: dxf(C.late, { bold: true }) }] });
    var bands = function (ref, tlc) {
      return [[90, C.g90], [80, C.g80], [70, C.g70], [60, C.g60], [-1e9, C.black]].map(function (b, i) {
        return { type: 'expression', priority: pr++, formulae: ['AND(ISNUMBER(' + tlc + '),' + tlc + '>=' + b[0] + ')'], style: dxf(b[1], i === 4 ? { color: { argb: C.white } } : undefined) };
      });
    };
    ws.addConditionalFormatting({ ref: A.Tot + R0 + ':' + A.Tot + R1, rules: bands(A.Tot, A.Tot + R0) });
    ws.addConditionalFormatting({ ref: A.Giv + R0 + ':' + A.Giv + R1, rules: bands(A.Giv, A.Giv + R0) });
    var gref = A.Auto + R0 + ':' + A.Fin + R1, gtl = A.Auto + R0;
    ws.addConditionalFormatting({ ref: gref, rules: [['A', C.g90], ['B', C.g80], ['C', C.g70], ['D', C.g60], ['F', C.black]].map(function (b) {
      return { type: 'expression', priority: pr++, formulae: ['LEFT(' + gtl + ',1)="' + b[0] + '"'], style: dxf(b[1], b[0] === 'F' ? { color: { argb: C.white } } : undefined) };
    }) });

    // ================= Student view =================
    sv.getColumn(1).width = 5; sv.getColumn(2).width = 14; [3, 4, 5, 6, 7, 8].forEach(function (c) { sv.getColumn(c).width = 10; });
    sv.getCell('A1').value = { formula: 'Attendance!A1' }; sv.getCell('A1').font = { name: 'Arial', size: 12, bold: true };
    sv.getCell('A2').value = 'IDs are masked and there are no names. To share: make a new Google Sheet and use =IMPORTRANGE("this file\'s URL","Student view!A1:H' + (3 + o.rows) + '"). Never share this file itself. · 학번 일부만 표시. 이 파일 자체는 공유하지 마세요.';
    sv.getCell('A2').font = small;
    ['No', 'ID 학번', 'Absent 결석', 'Late 지각', 'Excused 공결', 'Abs+late 환산', 'Limit 한도', 'Blank 미표시'].forEach(function (t, i) { var c = sv.getCell(3, i + 1); c.value = t; c.font = HB; c.fill = fill(C.head); });
    for (var r2 = R0; r2 <= R1; r2++) {
      var vr = r2 - R0 + 4, b = 'Attendance!$D' + r2 + '=""';
      sv.getCell('A' + vr).value = { formula: 'IF(' + b + ',"",Attendance!A' + r2 + ')' };
      sv.getCell('B' + vr).value = { formula: 'IF(' + b + ',"",LEFT(Attendance!D' + r2 + ',4)&"****"&RIGHT(Attendance!D' + r2 + ',2))' };
      [['C', A.Ab], ['D', A.Lt], ['E', A.Ex], ['F', A.Lim], ['H', A.Un]].forEach(function (p) { sv.getCell(p[0] + vr).value = { formula: 'IF(' + b + ',"",Attendance!' + p[1] + r2 + ')' }; });
      sv.getCell('G' + vr).value = { formula: 'IF(' + b + ',"",' + SU(S.limitHours) + ')' }; sv.getCell('G' + vr).numFmt = 'General';
    }
    sv.addConditionalFormatting({ ref: 'F4:F' + (3 + o.rows), rules: [{ type: 'expression', priority: 1, formulae: ['AND(F4<>"",G4>0,F4>=G4)'], style: dxf('FFCC0000', { bold: true, color: { argb: C.white } }) },
      { type: 'expression', priority: 2, formulae: ['AND(F4<>"",G4>0,F4>=G4/2)'], style: dxf(C.absent) }] });

    // ================= Form (paste the Google Form responses at A1, header included) =================
    var FROWS = o.rows + 60;
    var FH = ['Timestamp', 'Email Address', 'Student number · 학번', 'Name as on the school roster · 학교 명단 이름', 'Name you want me to use · 불러 줄 이름',
      'GitHub username · 깃허브 아이디', 'Classroom e-mail, if different · 클래스룸 이메일', 'KakaoTalk name in the class chat · 카카오톡 이름', 'Absence rule read · 결석 규정 확인'];
    FH.forEach(function (h, i) { var c = fm.getCell(1, i + 1); c.value = h; c.font = HB; c.fill = fill(C.head); fm.getColumn(i + 1).width = i === 0 ? 17 : i === 8 ? 12 : 22; });
    [['K', 'On roster? · 명단', 20], ['L', 'GitHub check', 18]].forEach(function (h) { var c = fm.getCell(h[0] + '1'); c.value = h[1]; c.font = HB; c.fill = fill(C.exam); fm.getColumn(h[0]).width = h[2]; });
    var IDS = 'Attendance!$D$' + R0 + ':$D$' + R1;
    for (var f = 2; f <= FROWS; f++) {
      fm.getCell('K' + f).value = { formula: 'IF(C' + f + '="","",IF(COUNTIF(' + IDS + ',C' + f + ')=0,"NOT on the roster: check the number","ok"))' };
      fm.getCell('L' + f).value = { formula: 'IF(F' + f + '="","",IF(OR(ISNUMBER(SEARCH("@",F' + f + ')),ISNUMBER(SEARCH("/",F' + f + ')),ISNUMBER(SEARCH(" ",TRIM(F' + f + ')))),"username only, please","ok"))' };
    }
    fm.addConditionalFormatting({ ref: 'K2:L' + FROWS, rules: [{ type: 'expression', priority: 1, formulae: ['AND(K2<>"",K2<>"ok")'], style: dxf(C.absent, { bold: true }) }] });
    fm.getCell('N1').value = 'Paste the form\'s response sheet here, header row included (or put =IMPORTRANGE("response sheet URL","Form Responses 1!A1:I300") in A1; roster_form.gs on ainedu.org makes the form). Columns K–L check each answer. · 설문 응답을 A1부터 붙여넣기.';
    fm.getCell('N1').font = small;

    // ================= Roster (same rows as Attendance) =================
    var RH = [['No', 4], ['ID 학번', 11], ['Name 성명', 16], ['Form', 7], ['Call me', 12], ['GitHub', 15], ['Classroom e-mail', 24], ['KakaoTalk', 13], ['Wk 1', 5], ['Problems · 확인', 34], ['form row', 5]];
    RH.forEach(function (h, i) { var c = ro.getCell(7, i + 1); c.value = h[0]; c.font = HB; c.fill = fill(C.head); ro.getColumn(i + 1).width = h[1]; });
    ro.getColumn(11).hidden = true;
    ro.getCell('A1').value = { formula: 'Attendance!A1' }; ro.getCell('A1').font = H1;
    ro.getCell('A2').value = 'Week-1 roster form: one row per student, in the Attendance order. Paste the form answers into the Form tab; this tab finds each student by student number. · 1주차 명단 설문.';
    ro.getCell('A2').font = small;
    var RE = 'Roster!', IDc = function (r) { return 'Attendance!$D' + r; };
    var wk1 = lay.cols.filter(function (c) { return c.kind === 'A' && c.w === 1; }).map(function (c) { return 'Attendance!' + L(c.c); });
    var PRES = MARKS.present.concat(MARKS.late);
    for (var rr0 = R0; rr0 <= R1; rr0++) {
      var b0 = IDc(rr0) + '=""', K = '$K' + rr0, w0 = function (f) { return { formula: 'IF(' + b0 + ',"",' + f + ')' }; };
      var at = function (col) { return 'IF(' + K + '="","",INDEX(Form!$' + col + ':$' + col + ',' + K + ')&"")'; };
      ro.getCell('A' + rr0).value = w0('Attendance!A' + rr0);
      ro.getCell('B' + rr0).value = w0(IDc(rr0));
      ro.getCell('C' + rr0).value = w0('Attendance!E' + rr0 + '&""');
      ro.getCell('K' + rr0).value = w0('IFERROR(MATCH(' + IDc(rr0) + ',Form!$C:$C,0),IFERROR(MATCH(' + IDc(rr0) + '&"",Form!$C:$C,0),IFERROR(MATCH(VALUE(' + IDc(rr0) + '),Form!$C:$C,0),"")))');
      ro.getCell('D' + rr0).value = w0('IF(' + K + '="","missing","✓")');
      ro.getCell('E' + rr0).value = w0(at('E'));
      ro.getCell('F' + rr0).value = w0('TRIM(' + at('F') + ')');
      ro.getCell('G' + rr0).value = w0('IF(' + K + '="","",IF(INDEX(Form!$G:$G,' + K + ')&""<>"",INDEX(Form!$G:$G,' + K + ')&"",INDEX(Form!$B:$B,' + K + ')&""))');
      ro.getCell('H' + rr0).value = w0(at('H'));
      ro.getCell('I' + rr0).value = wk1.length ? w0('IF(COUNTA(' + wk1.map(function (x) { return x + rr0; }).join(',') + ')=0,"",IF(' +
        wk1.map(function (x) { return '(' + anyOf(x + rr0, PRES) + ')'; }).join('+') + '>0,"yes","no"))') : null;
      var F = '$F' + rr0, n = 'COUNTIF(Form!$C:$C,' + IDc(rr0) + ')';
      ro.getCell('J' + rr0).value = w0('IF(' + K + '="","no form yet; ","")&IF(' + n + '>1,"sent "&' + n + '&" times (the first is used: delete old rows); ","")' +
        '&IF(AND(' + F + '<>"",OR(ISNUMBER(SEARCH("@",' + F + ')),ISNUMBER(SEARCH("/",' + F + ')),ISNUMBER(SEARCH(" ",' + F + ')))),"GitHub: username only; ","")' +
        '&IF(AND(' + F + '<>"",COUNTIF($F$' + R0 + ':$F$' + R1 + ',' + F + ')>1),"same GitHub as another student; ","")' +
        '&IF(AND(' + K + '<>"",' + F + '=""),"no GitHub; ","")');
    }
    ro.getCell('A4').value = { formula: 'SUMPRODUCT(--(D' + R0 + ':D' + R1 + '="✓"))&" of "&SUMPRODUCT(--(B' + R0 + ':B' + R1 + '<>""))&" sent the form · "&COUNTIF(I' + R0 + ':I' + R1 + ',"yes")&" came in week 1 · "&SUMPRODUCT(--(J' + R0 + ':J' + R1 + '<>""))&" to check"' };
    ro.getCell('A4').font = HB;
    ro.getCell('A5').value = { formula: '"Form answers not on the roster: "&COUNTIF(Form!K2:K' + FROWS + ',"NOT*")' };
    ro.getCell('A5').font = small;
    ro.addConditionalFormatting({ ref: 'D' + R0 + ':D' + R1, rules: [{ type: 'cellIs', operator: 'equal', priority: 1, formulae: ['"missing"'], style: dxf(C.absent, { bold: true }) },
      { type: 'cellIs', operator: 'equal', priority: 2, formulae: ['"✓"'], style: dxf(C.present) }] });
    ro.addConditionalFormatting({ ref: 'J' + R0 + ':J' + R1, rules: [{ type: 'expression', priority: 3, formulae: ['J' + R0 + '<>""'], style: dxf(C.hwHalf) }] });
    ro.addConditionalFormatting({ ref: 'I' + R0 + ':I' + R1, rules: [{ type: 'cellIs', operator: 'equal', priority: 4, formulae: ['"yes"'], style: dxf(C.present) }] });

    // ================= Guide =================
    gd.getColumn(1).width = 110;
    var guide = [
      ['Attendance & grade sheet · 출석부 겸 성적표', H1],
      ['From ainedu.org · MIT licence', small],
      [''],
      ['Start of term · 학기 시작', HB],
      ['1. Setup: paste the class info, type the first class date, and add the term\'s holidays. Every date in the sheet follows. · 설정: 수업 정보, 첫 수업일, 휴일 입력.'],
      ['2. Attendance: paste the roster from the school\'s sheet into columns B–E (dept, year, ID, name). · 학교 명단을 B–E열에 붙여넣기.'],
      ['3. A make-up class? In Setup, shift that week by days or type an exact date. A cancelled hour? Change its kind (row 6) to "-". · 보강·휴강 처리.'],
      ['4. Week 1–2: send the roster form (student number, GitHub, Classroom e-mail, KakaoTalk name). Paste the answers into the Form tab; Roster shows who is missing and what to fix, and fills the GitHub column. Setup B45 = bonus for coming in week 1. · 1–2주차 명단 설문.'],
      [''],
      ['Every class · 매 수업', HB],
      ['Marks:  .  present  ·  x  late  ·  /  absent  ·  e  excused (◆ and ♦ also work)  ·  Homework:  o  done  ·  ~  partial  ·  \\  missing'],
      ['Korean keyboard on? ㅌ (x), ㄷ (e) and ㅐ (o) are counted too, and # works as late. · 한글 입력 상태의 ㅌ, ㄷ, ㅐ도 인식합니다.'],
      ['Mark every hour, including present. A blank is "not checked"; the Blank column counts blanks on past dates. · 출석도 꼭 "." 표시.'],
      [''],
      ['End of term · 학기 말', HB],
      ['1. Type exam scores in the Midterm and Final blocks (row 7 holds each part\'s full marks). · 시험 점수 입력 (7행 = 만점).'],
      ['2. Paste the homework-checker points into "HW pts" if you use it, and add any project points and bonus. · 과제 확인 점수, 프로젝트, 보너스.'],
      ['3. Setup → grade table: adjust "Min total" until the counts fit your school\'s limits; use Override for single cases. · 등급 기준 조정.'],
      ['4. "Given" is the score to enter in the school system: the total stretched into the grade\'s band (e.g. A+ 95–100). · 환산점수.'],
      [''],
      ['Rules built in · 내장 규칙', HB],
      ['Attendance score = class hours − absences×cost − lates×cost − excused×cost (costs in Setup). Weighted score = raw ÷ full marks × weight.'],
      ['Absence limit: absences + (lates ÷ "lates per absence") ≥ limit → F, if "F when over the limit" is Y. Most Korean universities use 1/4 of class hours.'],
      ['Row 6 (kind) tells every formula what a column is: A class hour, H homework, MID / FIN exam part, N note, T exam total, - not counted.'],
      [''],
      ['Privacy · 개인정보', HB],
      ['This file holds names and IDs. Keep it private. To let students check absences, share an IMPORTRANGE copy of "Student view" (masked IDs, no names).'],
      ['Before each grading step, name a version (File → Version history → Name current version) so you can go back. · 버전 기록 남기기.']
    ];
    guide.forEach(function (g, i) { var c = gd.getCell('A' + (i + 1)); c.value = g[0]; c.font = g[1] || font; c.alignment = { wrapText: true, vertical: 'top' }; });

    if (o.demo) demo(ws, lay, R0, A, st, o, fm);
    return wb;
  }

  // made-up students and marks, for screenshots and tests
  function demo(ws, lay, R0, A, st, o, fm) {
    var names = ['demo-birch', 'demo-cedar', 'demo-elm', 'demo-fir', 'demo-hazel', 'demo-maple', 'demo-oak', 'demo-pine'];
    var seed = 7, fr = 2; function rnd() { seed = (seed * 9301 + 49297) % 233280; return seed / 233280; }
    st.getCell('B4').value = 'Demo University'; st.getCell('B5').value = 'Computer Science'; st.getCell('B6').value = 'Demo course';
    st.getCell('B7').value = 'DEMO-01'; st.getCell('B9').value = '2026-2'; st.getCell('B10').value = 'Demo teacher';
    st.getCell('B15').value = new Date(Date.UTC(2026, 8, 1)); st.getCell('J4').value = new Date(Date.UTC(2026, 9, 6)); st.getCell('K4').value = 'Chuseok (demo)';
    lay.cols.forEach(function (c) { if (c.w === 6 && (c.kind === 'A' || c.kind === 'H')) ws.getCell(L(c.c) + '6').value = '-'; }); // holiday week, not counted
    names.forEach(function (n, i) {
      var r = R0 + i;
      ws.getCell('B' + r).value = 'CS'; ws.getCell('C' + r).value = 2; ws.getCell('D' + r).value = 20990101 + i; ws.getCell('E' + r).value = n;
      ws.getCell('H' + r).value = 1 + (i % 3);
      var skip = i === 5 ? 0.25 : 0.04; // demo-maple misses a lot
      lay.cols.forEach(function (c) {
        var X = L(c.c) + r;
        if (c.w === 6) return;
        if (i === 2 && c.w === 5 && c.kind === 'A') return; // one forgotten mark, to show the Blank column
        if (c.kind === 'A') { var x = rnd(); ws.getCell(X).value = x < skip ? '/' : x < skip + 0.04 ? 'x' : x < skip + 0.06 ? 'e' : '.'; }
        if (c.kind === 'H') { var y = rnd(); ws.getCell(X).value = y < 0.75 ? 'o' : y < 0.88 ? '~' : '\\'; }
        if (c.kind === 'MID' || c.kind === 'FIN') ws.getCell(X).value = Math.round(c.max * (0.55 + 0.45 * rnd()));
      });
      // roster form answers for six of the eight (one pasted a URL, one picked a classmate's account, one sent it twice)
      if (fm && i !== 3 && i !== 6) {
        var gh = i === 1 ? 'https://github.com/gh-cedar' : i === 7 ? 'gh-birch' : n.replace('demo-', 'gh-');
        var put = function (vals) { vals.forEach(function (v, j) { if (v !== '') fm.getCell(fr, j + 1).value = v; }); fr++; };  // keeps the check formulas in K-L
        put([new Date(Date.UTC(2026, 8, 8 + i)), n.replace('demo-', '') + '@demo.example', String(20990101 + i), n, n.replace('demo-', '').toUpperCase(), gh, '', n.replace('demo-', 'kakao-'), 'Yes']);
        if (i === 4) put([new Date(Date.UTC(2026, 8, 15)), 'hazel@demo.example', String(20990105), n, 'Hazel', 'gh-hazel', '', 'kakao-hazel', 'Yes']);
      }
    });
  }

  return { build: build, DEFAULTS: DEFAULTS, MARKS: MARKS, layout: layout, layoutGrouped: layoutGrouped };
});
