"""Find absence and excuse messages in KakaoTalk exports and Gmail, for one term.

    python excuse_finder.py --kakao "D:/Teaching/Fall-2026/KakaoTalk chats" --since 2026-09-01
    python excuse_finder.py --kakao ... --gmail ainedu-private/out/messages/gmail-teaching.jsonl

Reads:
  --kakao   a folder of KakaoTalk PC exports (*.txt, one per chat: room menu >
            대화 내용 내보내기 / Export chat).
  --gmail   JSONL written by gmail_fetch.py (one message per line).

Writes to ainedu-private/out/excuses/:
  excuses.xlsx   one row per request: who, when they wrote, which class day(s)
                 they mean, the reason, whether evidence was sent, their words,
                 your reply, and empty Decision / Class / Student no. columns.
  all_messages   (sheet) every message in the term, for checking what was missed.

The screen shows counts only. The workbook holds names and messages: keep it private.
It suggests; you decide. Dates written as weekdays ("Monday", "내일") are resolved
from the message date and marked as guessed.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path

# ---- run statistics (the same block in every ainedu tool) -------------------
# Each run adds one line (tool, date, seconds, counts; never names) to a stats file:
# $AINEDU_STATS, else the nearest _tool_stats.jsonl in the data folder or above it,
# else ainedu-private/run_stats.jsonl. Set AINEDU_STATS=off to turn it off.
import os as _os, time as _time, json as _json, datetime as _dt
from pathlib import Path as _Path
_T0 = _time.time()
def record_run(tool, near=None, **counts):
    where = _os.environ.get("AINEDU_STATS", "")
    if where.lower() == "off":
        return None
    path = _Path(where) if where else None
    try:
        near = str(near) if near else None
    except Exception:
        near = None
    if path is None and near:
        for d in [_Path(near).resolve(), *_Path(near).resolve().parents]:
            if (d / "_tool_stats.jsonl").exists():
                path = d / "_tool_stats.jsonl"; break
    if path is None:
        path = _Path(_os.environ.get("AINEDU_PRIVATE", _Path.home() / "ainedu-private")) / "run_stats.jsonl"
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        line = {"tool": tool, "when": _dt.datetime.now().isoformat(timespec="seconds"),
                "seconds": round(_time.time() - _T0, 1), "folder": _Path(near).name if near else "", **counts}
        with open(path, "a", encoding="utf-8") as f:
            f.write(_json.dumps(line, ensure_ascii=False) + "\n")
        return path
    except OSError:
        return None
# -----------------------------------------------------------------------------

# ------------------------------------------------------------ keywords ----

REASONS = [  # (category, pattern) — first match wins; checked on lower-cased text
    ("military (예비군/민방위)", r"예비군|민방위|reserve forces|military training|army"),
    ("hospital / sick", r"병원|아파|아프|아팠|몸살|감기|독감|코로나|covid|열이|입원|수술|진료|응급|병결|진단서|소견서|"
                        r"sick|illness|fever|flu\b|hospital|clinic|doctor|medical|surgery|injur|headache|stomach|ankle|therapy"),
    ("family / funeral", r"장례|조문|부고|상을 당|돌아가|가족|wedding|결혼식|funeral|passed away|family"),
    ("official / school event (공결)", r"공결|공가|대회|학회|현장실습|교육 참가|교육과정|official|conference|competition|"
                                      r"field trip|ministry|education program|certificate of completion"),
    ("job / interview", r"면접|취업|interview|job fair|internship"),
    ("visa / immigration", r"비자|출입국|외국인등록|arc\b|visa|immigration|passport|embassy"),
    ("transport", r"버스|기차|지하철|교통|traffic|bus\b|train|subway"),
    ("left early", r"조퇴|먼저 나|left early|leav(e|ing) early|leaving in a hurry|had to (leave|run|go)|went out"),
    ("late", r"지각|늦(?!은\s?시간)|\blate\b|be late|running late"),
    ("attendance record question", r"\blms\b|\bapp\b|showing|출석.{0,6}(확인|체크|반영|수정|처리)|attendance (record|check)|"
                                   r"(update|check)( my)? attendance|missing hours|attendance (is )?enough"),
]
ABSENCE = re.compile(
    r"결석|결강|출석|출결|병결|공결|지각|조퇴|못\s?가|못\s?갈|못\s?와|못\s?나|참석\s?못|수업.{0,6}(못|빠|안)|빠지|빠졌|늦(?!은\s?시간)|"
    r"아파|아프|병원|진단서|소견서|입원|예비군|장례|면접|비자|출입국|"
    r"absent|absence|attend|\bmiss(ed|ing)?\b|\blate\b|sick|illness|fever|hospital|doctor|clinic|medical|"
    r"didn'?t come|did not come|couldn'?t come|(go|come|make it) to (the )?class|skip (the )?class|"
    r"left early|leav(e|ing) early|leaving in a hurry|had to (leave|run)|"
    r"certificate|excuse|funeral|interview|visa|immigration|emergency|"
    r"can'?t (come|make|attend|join)|cannot (come|attend|join)|won'?t be able|not able to (come|attend)|unable to (come|attend)",
    re.I)
EVIDENCE = re.compile(r"^((\d+ )?(사진|photos?|동영상|videos?)|사진 \d+장|파일:|file:)|진단서|소견서|확인서|certificate|"
                      r"receipt|영수증|ticket|itinerary|\.(pdf|jpe?g|png|heic|hwp|docx?)\b|attach", re.I | re.M)
PAST_HINT = re.compile(r"yesterday|missed|was (sick|ill|absent)|couldn'?t|could not|didn'?t|어제|지난|했어|했습니다|못했|못 했|갔었", re.I)

WEEKDAYS = {
    "monday": 0, "tuesday": 1, "wednesday": 2, "thursday": 3, "friday": 4, "saturday": 5, "sunday": 6,
    "월요일": 0, "화요일": 1, "수요일": 2, "목요일": 3, "금요일": 4, "토요일": 5, "일요일": 6,
}

# -------------------------------------------------------------- reading ----

DAY_LINE = re.compile(r"^-{3,}\s*(\d{4})년 (\d{1,2})월 (\d{1,2})일 \S+\s*-{3,}$")
DAY_LINE_EN = re.compile(r"^-{3,}\s*\w+, (\w+) (\d{1,2}), (\d{4})\s*-{3,}$")
MSG = re.compile(r"^\[(.+?)\] \[(오전|오후|AM|PM) (\d{1,2}):(\d{2})\] ?(.*)$")
MONTHS = {m: i for i, m in enumerate(["january", "february", "march", "april", "may", "june", "july",
                                      "august", "september", "october", "november", "december"], 1)}


def read_kakao(path: Path) -> list[dict]:
    msgs, day = [], None
    for line in path.read_text(encoding="utf-8-sig", errors="replace").splitlines():
        m = DAY_LINE.match(line)
        if m:
            day = date(int(m[1]), int(m[2]), int(m[3]))
            continue
        m = DAY_LINE_EN.match(line)
        if m and m[1].lower() in MONTHS:
            day = date(int(m[3]), MONTHS[m[1].lower()], int(m[2]))
            continue
        m = MSG.match(line)
        if m and day:
            h = int(m[3]) % 12 + (12 if m[2] in ("오후", "PM") else 0)
            msgs.append({"when": datetime(day.year, day.month, day.day, h, int(m[4])),
                         "sender": m[1], "text": m[5]})
        elif msgs and day and line.strip():
            msgs[-1]["text"] += "\n" + line
    return msgs


def read_gmail(path: Path) -> list[dict]:
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        d = json.loads(line)
        out.append({"when": datetime.fromisoformat(d["date"]).replace(tzinfo=None), "sender": d["from_name"] or d["from"],
                    "address": d["from"], "text": (d.get("subject", "") + "\n" + d.get("body", "")).strip(),
                    "thread": d["thread"], "from_me": d["from_me"], "attachments": d.get("attachments", []),
                    "link": d.get("link", "")})
    return out

# ---------------------------------------------------------------- dates ----


def dates_in(text: str, sent: datetime) -> tuple[list[date], str]:
    """Class days a message refers to, and how they were found."""
    t = text.lower()
    found, how = [], set()
    year = sent.year
    for m in re.finditer(r"(?<![\d.:])(\d{1,2})\s*월\s*(\d{1,2})\s*일", t):
        found.append((int(m[1]), int(m[2]))); how.add("written")
    for m in re.finditer(r"(?<![\d.:/])(\d{1,2})[/.](\d{1,2})(?![\d:]|\s*(am|pm|시|분))", t):
        mo, d = int(m[1]), int(m[2])
        if 1 <= mo <= 12 and 1 <= d <= 31 and abs(mo - sent.month) <= 2:
            found.append((mo, d)); how.add("written")
    for m in re.finditer(r"(january|february|march|april|may|june|july|august|september|october|november|december|"
                         r"jan|feb|mar|apr|jun|jul|aug|sep|sept|oct|nov|dec)\.?\s+(\d{1,2})(st|nd|rd|th)?\b", t):
        key = next(k for k in MONTHS if k.startswith(m[1][:3]))
        found.append((MONTHS[key], int(m[2]))); how.add("written")
        for d2 in re.findall(r"^\s*(?:and|&|,|-|~|to)\s*(?:the\s+)?(\d{1,2})(?:st|nd|rd|th)?\b", t[m.end():m.end() + 15]):
            found.append((MONTHS[key], int(d2)))
    for m in re.finditer(r"\b(\d{1,2})(st|nd|rd|th)?\s+(of\s+)?(january|february|march|april|may|june|july|august|"
                         r"september|october|november|december|jan|feb|mar|apr|jun|jul|aug|sep|sept|oct|nov|dec)\b", t):
        key = next(k for k in MONTHS if k.startswith(m[4][:3]))
        found.append((MONTHS[key], int(m[1]))); how.add("written")
        # "on 17th November and on 24": a bare day right after takes the same month
        tail = t[m.end():m.end() + 25]
        for d2 in re.findall(r"(?:and|&|,)\s*(?:on\s+)?(?:the\s+)?(\d{1,2})(?:st|nd|rd|th)?\b", tail):
            found.append((MONTHS[key], int(d2)))
    out = []
    for mo, d in found:
        try:
            dt = date(year if not (sent.month == 1 and mo == 12) else year - 1, mo, d)
            out.append(dt)
        except ValueError:
            pass
    base = sent.date()
    rel = [("오늘", 0), ("today", 0), ("tonight", 0), ("내일", 1), ("tomorrow", 1), ("모레", 2),
           ("어제", -1), ("yesterday", -1)]
    for word, off in rel:
        if word in t:
            out.append(base + timedelta(days=off)); how.add("relative")
    past = bool(PAST_HINT.search(t))
    for word, wd in (WEEKDAYS.items() if "written" not in how else []):
        if re.search(rf"\b{word}\b" if word.isascii() else word, t):
            delta = (wd - base.weekday()) % 7
            if past:
                delta = delta - 7 if delta else 0
            elif "next" in t or "다음 주" in t or "다음주" in t:
                delta += 7 if delta < 7 and ("next week" in t or "다음 주" in t or "다음주" in t) else 0
            out.append(base + timedelta(days=delta)); how.add("weekday (guessed)")
    out = sorted(set(out))
    return out, ", ".join(sorted(how)) if out else ""


def reason_of(text: str) -> str:
    t = text.lower()
    hits = [cat for cat, pat in REASONS if re.search(pat, t)]
    return " + ".join(hits[:2]) if hits else "unclear"

# -------------------------------------------------------------- finding ----


def find_me(convs: dict[str, list[dict]]) -> str:
    seen = Counter()
    for msgs in convs.values():
        for s in {m["sender"] for m in msgs}:
            seen[s] += 1
    return seen.most_common(1)[0][0] if seen else ""


def requests_in(conv: list[dict], is_me) -> list[dict]:
    """Group a student's consecutive messages (within 3 h) into one request if any mentions absence."""
    rows, i = [], 0
    while i < len(conv):
        m = conv[i]
        if is_me(m):
            i += 1
            continue
        burst = [m]
        j = i + 1
        while j < len(conv) and not is_me(conv[j]) and conv[j]["when"] - burst[-1]["when"] <= timedelta(hours=3):
            burst.append(conv[j]); j += 1
        text = "\n".join(b["text"] for b in burst)
        if ABSENCE.search(text):
            # The request is the whole exchange that follows, both sides, for up to 3 days
            # (dates and photos often come after your first reply).
            replies, theirs = [], list(burst)
            k = j
            while k < len(conv) and conv[k]["when"] - burst[0]["when"] <= timedelta(days=3):
                (replies.append(conv[k]["text"]) if is_me(conv[k]) else theirs.append(conv[k]))
                k += 1
            j = k
            text = "\n".join(b["text"] for b in theirs)
            # Dates: anything in the first message; else dates written later in the
            # exchange; else the day it was sent. Later weekday words are chatter.
            days, how = dates_in("\n".join(b["text"] for b in burst), burst[0]["when"])
            if not days:
                later, later_how = dates_in(text, burst[0]["when"])
                if "written" in later_how:
                    days, how = later, "written (later in the chat)"
            if not days:
                days, how = [burst[0]["when"].date()], "day sent (check)"
            evid = bool(EVIDENCE.search(text)) or any(b.get("attachments") for b in theirs)
            rows.append({"sent": burst[0]["when"], "text": text, "reply": "\n".join(replies),
                         "days": days, "how": how, "reason": reason_of(text), "evidence": evid,
                         "attachments": ", ".join(a for b in theirs for a in b.get("attachments", [])),
                         "link": burst[0].get("link", "")})
        i = j
    return rows

# ---------------------------------------------------------------- write ----


def private_out() -> Path:
    base = Path(os.environ.get("AINEDU_PRIVATE", Path.home() / "ainedu-private"))
    out = base / "out" / "excuses"
    out.mkdir(parents=True, exist_ok=True)
    return out


def write_xlsx(rows: list[dict], allmsgs: list[dict], path: Path):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.worksheet.datavalidation import DataValidation
    wb = Workbook()
    ws = wb.active
    ws.title = "requests"
    head = ["#", "Source", "Chat / sender", "Address", "Sent", "Class day(s) meant", "How dated", "Reason",
            "Evidence?", "Attachments", "Their message", "Your reply", "Class", "Student no.", "Decision", "Note", "Link"]
    ws.append(head)
    for i, r in enumerate(rows, 1):
        ws.append([i, r["source"], r["who"], r.get("address", ""), r["sent"], ", ".join(d.isoformat() for d in r["days"]),
                   r["how"], r["reason"], "yes" if r["evidence"] else "", r["attachments"], r["text"], r["reply"],
                   "", "", "", "", r["link"]])
    widths = [4, 8, 18, 22, 16, 18, 14, 22, 9, 18, 60, 40, 10, 12, 12, 24, 10]
    for col, w in zip("ABCDEFGHIJKLMNOPQ", widths):
        ws.column_dimensions[col].width = w
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
        row[4].number_format = "yyyy-mm-dd hh:mm"
        if row[7].value == "unclear":
            row[7].fill = PatternFill("solid", fgColor="FFF2CC")
        if "guessed" in (row[6].value or "") or "check" in (row[6].value or "") or not row[5].value:
            row[5].fill = PatternFill("solid", fgColor="FFF2CC")
    for c in ws[1]:
        c.font = Font(bold=True)
        c.fill = PatternFill("solid", fgColor="FCE4D6")
    ws.freeze_panes = "D2"
    ws.auto_filter.ref = ws.dimensions
    dv = DataValidation(type="list", formula1='"excused,not excused,late only,ask for evidence,not an absence"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(f"O2:O{len(rows) + 1}")

    wa = wb.create_sheet("all_messages")
    wa.append(["Source", "Chat / sender", "Sent", "From", "Message"])
    for m in allmsgs:
        wa.append([m["source"], m["who"], m["when"], m["sender"], m["text"]])
    for col, w in zip("ABCDE", [8, 18, 16, 18, 90]):
        wa.column_dimensions[col].width = w
    for row in wa.iter_rows(min_row=2):
        row[2].number_format = "yyyy-mm-dd hh:mm"
        row[4].alignment = Alignment(wrap_text=True, vertical="top")
    wa.freeze_panes = "A2"
    wa.auto_filter.ref = wa.dimensions
    wb.save(path)

# ----------------------------------------------------------------- main ----


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--kakao", help="folder of KakaoTalk .txt exports")
    ap.add_argument("--gmail", nargs="*", default=[], help="JSONL file(s) from gmail_fetch.py")
    ap.add_argument("--since", default=None, help="first day of term, YYYY-MM-DD")
    ap.add_argument("--until", default=None, help="last day, YYYY-MM-DD (default: today)")
    ap.add_argument("--me", help="your KakaoTalk name (default: the name found in most chats)")
    ap.add_argument("--out", help="workbook path (default: ainedu-private/out/excuses/excuses.xlsx)")
    args = ap.parse_args(argv)
    since = datetime.fromisoformat(args.since) if args.since else datetime(1900, 1, 1)
    until = datetime.fromisoformat(args.until) + timedelta(days=1) if args.until else datetime.now() + timedelta(days=1)

    rows, allmsgs, stats = [], [], Counter()
    if args.kakao:
        files = sorted(Path(args.kakao).glob("*.txt"))
        convs = {f.name: read_kakao(f) for f in files}
        me = args.me or find_me(convs)
        for n, (name, msgs) in enumerate(convs.items(), 1):
            stats["kakao chats"] += 1
            stats["kakao messages (all dates)"] += len(msgs)
            msgs = [m for m in msgs if since <= m["when"] < until]
            stats["kakao messages in term"] += len(msgs)
            others = Counter(m["sender"] for m in msgs if m["sender"] != me)
            who = others.most_common(1)[0][0] if others else re.sub(r"^KakaoTalk_[\d_]+_", "", Path(name).stem)
            if not msgs:
                stats["kakao chats with nothing in term"] += 1
            for m in msgs:
                allmsgs.append({**m, "source": "kakao", "who": who})
            for r in requests_in(msgs, lambda m: m["sender"] == me):
                rows.append({**r, "source": "kakao", "who": who})
    for g in args.gmail:
        msgs = [m for m in read_gmail(Path(g)) if since <= m["when"] < until]
        stats["gmail messages in term"] += len(msgs)
        threads = defaultdict(list)
        for m in msgs:
            threads[m["thread"]].append(m)
        for t in threads.values():
            t.sort(key=lambda m: m["when"])
            student = next((m for m in t if not m["from_me"]), None)
            if not student:
                continue
            for m in t:
                allmsgs.append({**m, "source": "gmail", "who": student["sender"]})
            for r in requests_in(t, lambda m: m["from_me"]):
                rows.append({**r, "source": "gmail", "who": student["sender"], "address": student["address"]})
        stats["gmail threads"] += len(threads)

    rows.sort(key=lambda r: (r["who"].lower(), r["sent"]))
    allmsgs.sort(key=lambda m: (m["source"], m["who"].lower(), m["when"]))
    out = Path(args.out) if args.out else private_out() / "excuses.xlsx"
    write_xlsx(rows, allmsgs, out)

    for k, v in stats.items():
        print(f"  {k:<34} {v}")
    print(f"  {'requests found':<34} {len(rows)}  from {len({r['who'] for r in rows})} people")
    print(f"  {'  with a written date':<34} {sum(1 for r in rows if 'written' in r['how'])}")
    print(f"  {'  date guessed or day sent':<34} {sum(1 for r in rows if 'written' not in r['how'])}")
    print(f"  {'  evidence mentioned or attached':<34} {sum(r['evidence'] for r in rows)}")
    for k, v in Counter(r["reason"] for r in rows).most_common():
        print(f"     {k:<32} {v}")
    print(f"\nWorkbook (names and messages, keep private): {out}")
    rec = record_run("excuse_finder", near=args.kakao or None, requests=len(rows),
                     **{k.replace(" ", "_"): v for k, v in stats.items()})
    if rec:
        print(f"Run statistics added to {rec}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
