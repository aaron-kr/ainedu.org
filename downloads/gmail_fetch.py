"""Download one term's personal email (not newsletters) from a Gmail account, read-only.

    python gmail_fetch.py --account teaching --since 2026-09-01
    python excuse_finder.py --gmail ainedu-private/out/messages/gmail-teaching.jsonl --since 2026-09-01

The first run for an account opens a browser: sign in to that account and allow
"Read your email". The sign-in is saved as ainedu-private/token-gmail-<account>.json;
use a different --account name for each Gmail address.

What is kept: every thread in the term that has at least one message from a
person (not a mailing list, not a no-reply address), with your own replies, as
plain text, one message per line in ainedu-private/out/messages/gmail-<account>.jsonl.
Attachment names are listed; add --save-attachments to download them.

Needs: credentials.json (an OAuth client of type "Desktop app") in ainedu-private,
the Gmail API switched on in that Google Cloud project, and your address listed
as a test user while the app is in Testing. Google ends Testing sign-ins after
7 days; then delete the token file and sign in again.

Read-only scope: this script cannot change, send or delete anything.
"""
from __future__ import annotations

import argparse
import base64
import html
import json
import os
import re
import sys
import time
from datetime import datetime, timedelta
from email.utils import getaddresses, parseaddr, parsedate_to_datetime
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

SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]
NOT_A_PERSON = re.compile(r"no-?reply|do-?not-?reply|mailer-daemon|postmaster|notification|alerts?@|newsletter|"
                          r"bounce|calendar-|drive-shares|classroom\.google|@(.*\.)?(github|google|facebook|linkedin)\.com$", re.I)


def private() -> Path:
    return Path(os.environ.get("AINEDU_PRIVATE", Path.home() / "ainedu-private"))


def service(account: str):
    try:
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build
    except ImportError:
        sys.exit("The Google libraries are not installed for this Python. Run:\n"
                 f'  "{sys.executable}" -m pip install google-api-python-client google-auth google-auth-oauthlib')
    cred_file = private() / "credentials.json"
    token_file = private() / f"token-gmail-{account}.json"
    if not cred_file.exists():
        sys.exit(f"credentials.json not found in {private()}")
    creds = Credentials.from_authorized_user_file(token_file, SCOPES) if token_file.exists() else None
    if creds and creds.expired and creds.refresh_token:
        try:
            creds.refresh(Request())
        except Exception:
            creds = None
    if not creds or not creds.valid:
        flow = InstalledAppFlow.from_client_secrets_file(cred_file, SCOPES)
        print(f"A browser window opens: sign in to the Gmail account for '{account}'.")
        creds = flow.run_local_server(port=0, timeout_seconds=600, prompt="select_account")
        token_file.write_text(creds.to_json(), encoding="utf-8")
    return build("gmail", "v1", credentials=creds, cache_discovery=False)


def body_text(payload) -> tuple[str, list[str]]:
    """Plain text of a message (text/plain preferred, else stripped HTML) and attachment names."""
    plain, htm, files = [], [], []

    def walk(p):
        mime = p.get("mimeType", "")
        if p.get("filename"):
            files.append(p["filename"])
        data = p.get("body", {}).get("data")
        if data and not p.get("filename"):
            text = base64.urlsafe_b64decode(data + "===").decode("utf-8", errors="replace")
            (plain if mime == "text/plain" else htm if mime == "text/html" else []).append(text)
        for c in p.get("parts", []) or []:
            walk(c)
    walk(payload)
    if plain:
        text = "\n".join(plain)
    else:
        text = re.sub(r"(?is)<(script|style).*?</\1>", " ", "\n".join(htm))
        text = re.sub(r"(?i)<br\s*/?>|</p>|</div>", "\n", text)
        text = html.unescape(re.sub(r"<[^>]+>", " ", text))
    # drop the quoted history of replies ("On ... wrote:" / "2026년 ... 작성:")
    text = re.split(r"\n\s*(On .{5,80}wrote:|20\d\d년 .{0,60}작성:|-----Original Message-----|보낸 사람:|From: .+\nSent: )", text)[0]
    text = "\n".join(l for l in text.splitlines() if not l.startswith(">"))
    return re.sub(r"\n{3,}", "\n\n", text).strip(), files


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--account", required=True, help="a short name for this Gmail address, e.g. teaching")
    ap.add_argument("--since", required=True, help="YYYY-MM-DD")
    ap.add_argument("--until", help="YYYY-MM-DD (default: today)")
    ap.add_argument("--query", default="", help="extra Gmail search terms, e.g. 'from:(ac.kr)'")
    ap.add_argument("--save-attachments", action="store_true")
    ap.add_argument("--max-threads", type=int, default=5000)
    args = ap.parse_args(argv)

    gm = service(args.account)
    me = gm.users().getProfile(userId="me").execute()["emailAddress"].lower()
    since = datetime.fromisoformat(args.since)
    until = datetime.fromisoformat(args.until) if args.until else datetime.now()
    q = (f"after:{since:%Y/%m/%d} before:{until + timedelta(days=1):%Y/%m/%d} "
         "-category:promotions -category:social -category:forums -in:chats -in:spam -in:trash " + args.query).strip()

    thread_ids, page = [], None
    while True:
        res = gm.users().threads().list(userId="me", q=q, pageToken=page, maxResults=500).execute()
        thread_ids += [t["id"] for t in res.get("threads", [])]
        page = res.get("nextPageToken")
        if not page or len(thread_ids) >= args.max_threads:
            break
    print(f"  threads matching the term: {len(thread_ids)}")

    out_dir = private() / "out" / "messages"
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / f"gmail-{args.account}.jsonl"
    kept = skipped = msgs_written = 0
    with open(out, "w", encoding="utf-8") as fh:
        for n, tid in enumerate(thread_ids, 1):
            for attempt in range(5):
                try:
                    t = gm.users().threads().get(userId="me", id=tid, format="full").execute()
                    break
                except Exception as e:  # rate limits: back off and retry
                    if attempt == 4:
                        raise
                    time.sleep(2 ** attempt)
            rows, person = [], False
            for m in t.get("messages", []):
                h = {x["name"].lower(): x["value"] for x in m["payload"].get("headers", [])}
                name, addr = parseaddr(h.get("from", ""))
                addr = addr.lower()
                from_me = addr == me
                listy = "list-id" in h or "list-unsubscribe" in h or h.get("precedence", "").lower() in ("bulk", "list")
                if not from_me and not listy and not NOT_A_PERSON.search(addr):
                    person = True
                try:
                    when = parsedate_to_datetime(h.get("date")).astimezone().replace(tzinfo=None)
                except Exception:
                    when = datetime.fromtimestamp(int(m["internalDate"]) / 1000)
                text, files = body_text(m["payload"])
                if args.save_attachments and files and not from_me:
                    save_attachments(gm, m, out_dir / "attachments" / tid)
                rows.append({"thread": tid, "id": m["id"], "date": when.isoformat(), "from": addr, "from_name": name,
                             "to": [a.lower() for _, a in getaddresses([h.get("to", ""), h.get("cc", "")])],
                             "from_me": from_me, "subject": h.get("subject", ""), "body": text[:20000],
                             "attachments": files, "link": f"https://mail.google.com/mail/?authuser={me}#all/{tid}"})
            if person:
                kept += 1
                for r in rows:
                    fh.write(json.dumps(r, ensure_ascii=False) + "\n"); msgs_written += 1
            else:
                skipped += 1
            if n % 200 == 0:
                print(f"  … {n}/{len(thread_ids)}")
    print(f"  kept {kept} threads with a person in them ({msgs_written} messages); skipped {skipped} lists/no-reply")
    print(f"  saved (private): {out}")
    record_run("gmail_fetch", threads_kept=kept, messages=msgs_written, skipped=skipped)


def save_attachments(gm, m, folder: Path):
    folder.mkdir(parents=True, exist_ok=True)

    def walk(p):
        if p.get("filename") and p.get("body", {}).get("attachmentId"):
            a = gm.users().messages().attachments().get(userId="me", messageId=m["id"],
                                                        id=p["body"]["attachmentId"]).execute()
            safe = re.sub(r'[\\/:*?"<>|]', "_", p["filename"])
            (folder / f"{m['id']}_{safe}").write_bytes(base64.urlsafe_b64decode(a["data"] + "==="))
        for c in p.get("parts", []) or []:
            walk(c)
    walk(m["payload"])


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
