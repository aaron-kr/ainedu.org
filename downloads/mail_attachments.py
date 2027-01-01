"""Save every large e-mail of one Gmail account, then find which attachments you already have elsewhere.

    python mail_attachments.py download --address me@gmail.com --to "N:/Gmail large mail"
    python mail_attachments.py compare  --to "N:/Gmail large mail" --disks T: N: O: --cloud

download   every conversation with a message over --min-mb (default 10). For each message: the whole mail as an .eml
           file (text, people and attachments; opens in a mail program) and each attachment as a normal file.
           Can be stopped and started again: finished mails are skipped.
compare    looks for each attachment by CONTENT (size, then MD5), never by name alone.
           --disks   folders or drive letters to read (local disks)
           --cloud   Google Drive for desktop: uses the checksums Drive keeps on this PC, downloads nothing
           --weak    places that do not count as a safe copy, e.g. L: for a school account you may lose
           Writes report.csv and tick-these.txt (conversations whose attachments ALL have a safe copy and whose newest
           mail is older than --recent-months). Paste that list into the Inbox cleaner: "Large mail: tick from a list".

This script only reads Gmail (read-only permission) and your disks. It never deletes, sends or uploads anything.
Needs the same Google set-up as gmail_fetch.py (keep both files in one folder) (credentials.json, Gmail API on, address = test user).
"""
from __future__ import annotations

import argparse
import base64
import csv
import email
import email.policy
import glob
import hashlib
import json
import os
import re
import sqlite3
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "attendance"))

SMALL = 20_000                      # pictures below this are signatures and icons
MD5_FIELD = re.compile(rb"\x82\x03\x20([0-9a-f]{32})")   # field 48 in Drive's own index
SKIP_DIRS = {"$recycle.bin", "system volume information", "windows", "program files", "program files (x86)",
             "node_modules", ".git", "programdata", ".tmp.driveupload"}


def safe_name(s: str, n: int = 80) -> str:
    s = re.sub(r'[\\/:*?"<>|\x00-\x1f]', "_", s or "").strip(" .")
    stem, ext = os.path.splitext(s)
    return (stem[:n].strip(" .") + ext[:12]) or "file"


def md5_file(p) -> str:
    h = hashlib.md5()
    with open(p, "rb") as f:
        while b := f.read(1 << 20):
            h.update(b)
    return h.hexdigest()


def write_whole(path: Path, data: bytes):
    """Write, then put in place: a stop half-way never leaves a broken file under the real name."""
    tmp = path.with_name(path.name + ".part")
    tmp.write_bytes(data)
    if tmp.stat().st_size != len(data):
        raise OSError(f"not fully written: {path}")
    os.replace(tmp, path)


def retry(call):
    for attempt in range(8):
        try:
            return call()
        except Exception as e:          # the limit is per minute: wait long enough to get past it
            if attempt == 7 or getattr(getattr(e, "resp", None), "status", 0) in (400, 401, 404):
                raise
            time.sleep(min(60, 2 ** attempt))


def read_manifest(to: Path) -> list[dict]:
    p = to / "manifest.jsonl"
    rows = []
    for line in (p.read_text(encoding="utf-8").splitlines() if p.exists() else []):
        try:
            rows.append(json.loads(line))
        except ValueError:          # last line cut off by a stop: that mail is fetched again
            pass
    return rows


# ---------------------------------------------------------------- download ---

def download(gm, address: str, to: Path, min_mb: float, query: str):
    me = gm.users().getProfile(userId="me").execute()["emailAddress"].lower()
    if me != address.lower():
        sys.exit("Stopped: the browser sign-in was for a different account than --address. "
                 "Delete the token file for this address in ainedu-private and try again.")
    to.mkdir(parents=True, exist_ok=True)
    threads, page = [], None
    while True:
        r = retry(lambda: gm.users().threads().list(userId="me", q=f"larger:{int(min_mb * 1024)}K {query}".strip(),
                                                    maxResults=500, pageToken=page).execute())
        threads += [t["id"] for t in r.get("threads", [])]
        page = r.get("nextPageToken")
        if not page:
            break
    done = {r["msg"] for r in read_manifest(to)}
    print(f"  conversations: {len(threads)}")
    new = files = size = 0
    man = to / "manifest.jsonl"
    if man.exists() and not man.read_bytes().endswith(b"\n"):
        with open(man, "a", encoding="utf-8") as fh:
            fh.write("\n")
    with open(man, "a", encoding="utf-8") as fh:
        for n, tid in enumerate(threads, 1):
            t = retry(lambda: gm.users().threads().get(userId="me", id=tid, format="minimal").execute())
            for m in t["messages"]:             # the WHOLE conversation: trashing acts on all of it
                if m["id"] in done:
                    continue
                raw = retry(lambda: gm.users().messages().get(userId="me", id=m["id"], format="raw").execute())["raw"]
                row = save_mail(base64.urlsafe_b64decode(raw + "==="), tid, m, to, me)
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")
                fh.flush()
                new += 1
                files += len(row["files"])
                size += sum(f["size"] for f in row["files"])
            if n % 10 == 0 or n == len(threads):
                print(f"  {n}/{len(threads)} conversations · {files} attachments · {size / 2**20:.0f} MB")
    print(f"  done: {new} new mails saved in {to}")


def save_mail(data: bytes, tid: str, m: dict, to: Path, me: str) -> dict:
    msg = email.message_from_bytes(data, policy=email.policy.default)

    def head(n):
        try:
            return str(msg[n] or "")
        except Exception:
            return ""
    when = datetime.fromtimestamp(int(m["internalDate"]) / 1000)
    folder = to / f"{when:%Y}" / tid
    folder.mkdir(parents=True, exist_ok=True)
    write_whole(folder / f"{when:%Y-%m-%d} {safe_name(head('subject'), 50)} {m['id']}.eml", data)
    files = []
    for k, part in enumerate(msg.walk()):
        try:
            name = part.get_filename()
        except Exception:
            name = f"attachment-{k}"
        if not name or part.is_multipart():
            continue
        body = part.get_payload(decode=True) or b""
        p = folder / f"{m['id']}-{k} {safe_name(name)}"
        write_whole(p, body)
        files.append({"name": name, "size": len(body), "md5": hashlib.md5(body).hexdigest(),
                      "path": p.relative_to(to).as_posix(),
                      "small": len(body) < SMALL and part.get_content_maintype() == "image"})
    return {"msg": m["id"], "thread": tid, "date": when.isoformat(timespec="seconds"), "from": head("from"),
            "to": head("to"), "subject": head("subject"), "from_me": me in head("from").lower(), "files": files}


# ----------------------------------------------------------------- compare ---

def find_on_disk(root: str, want: dict, skip: Path) -> dict:
    """want: {size: {md5, …}} -> {md5: [path, …]}. Only files with a matching size are read."""
    root = root + "/" if re.fullmatch(r"[A-Za-z]:", root) else root
    found, seen, skip_s = {}, 0, os.path.normcase(os.path.abspath(skip))
    if not os.path.isdir(root):
        print(f"  {root}: not connected, skipped")
        return found
    unread = []
    for d, dirs, names in os.walk(root, onerror=lambda e: unread.append(e)):
        dirs[:] = [x for x in dirs if x.lower() not in SKIP_DIRS
                   and os.path.normcase(os.path.abspath(os.path.join(d, x))) != skip_s]
        for n in names:
            seen += 1
            p = os.path.join(d, n)
            try:
                s = os.path.getsize(p)
                if s in want and (h := md5_file(p)) in want[s]:
                    found.setdefault(h, []).append(p)
            except OSError as e:
                unread.append(e)
    print(f"  {root}: {seen:,} files looked at, {len(found)} attachments found" +
          (f", {len(unread)} could not be read" if unread else ""))
    return found


def find_in_cloud(base: str, want: dict, letters: list[str]) -> dict:
    found = {}
    for db in glob.glob(os.path.join(base, "*", "metadata_sqlite_db")):
        try:
            c = sqlite3.connect("file:" + db.replace("\\", "/") + "?mode=ro", uri=True)
            c.text_factory = bytes
            hits, letter = {}, drive_letter(c, letters)
            c.execute("create temp table want(size integer primary key)")
            c.executemany("insert into want values(?)", [(s,) for s in want])
            for sid, size, proto in c.execute("select stable_id, file_size, proto from items where trashed=0 and is_folder=0 "
                                              "and file_size in (select size from want)"):
                hit = next((x.decode() for x in MD5_FIELD.findall(proto or b"") if x.decode() in want[size]), None)
                if hit:
                    hits.setdefault(hit, []).append(cloud_path(c, sid, letter))
            c.close()
        except sqlite3.Error as e:
            print(f"  one Drive account could not be read ({e}); skipped")
            continue
        print(f"  Google Drive account {os.path.basename(os.path.dirname(db))[:4]}…: {len(hits)} attachments found")
        for h, ps in hits.items():
            found.setdefault(h, []).extend(ps)
    return found


def drive_letter(c, letters) -> str:
    """Which drive letter shows this account? The one where its folders exist. Two accounts can hold the same path,
    so an unclear answer gives "" and its copies do not count as safe."""
    rels = [cloud_path(c, sid, "").split("/", 1)[1] for (sid,) in
            c.execute("select stable_id from items where trashed=0 and is_folder=1 order by stable_id desc limit 300").fetchall()]
    rels = [r for r in rels if "/" in r][:60]
    score = sorted(((sum(os.path.isdir(f"{x}/{r}") for r in rels), x) for x in letters), reverse=True)
    if not rels or not score or score[0][0] * 2 < len(rels) or (len(score) > 1 and score[1][0] == score[0][0]):
        return ""
    return score[0][1]


def cloud_path(c, sid, letter) -> str:
    parts = []
    while sid is not None and len(parts) < 40:
        r = c.execute("select local_title from items where stable_id=?", (sid,)).fetchone()
        if not r:
            break
        parts.append((r[0] or b"?").decode("utf-8", "replace"))
        up = c.execute("select parent_stable_id from stable_parents where item_stable_id=?", (sid,)).fetchone()
        sid = up[0] if up else None
    rel = "/".join(reversed(parts))
    if letter and os.path.exists(f"{letter}/{rel}"):
        return f"{letter}/{rel}"
    return "Drive?/" + rel              # letter unknown (for example "shared with me"): not a safe copy


def compare(to: Path, disks, cloud: bool, weak, recent_months: int, base: str, letters, now=None):
    rows = read_manifest(to)
    if not rows:
        sys.exit("No manifest here. Run download first.")
    want = {}
    for r in rows:
        for f in r["files"]:
            if not f["small"] and f["size"]:
                want.setdefault(f["size"], set()).add(f["md5"])
    print(f"  attachments to look for: {sum(map(len, want.values()))}")
    found = {}
    for src in ([find_in_cloud(base, want, letters)] if cloud else []) + [find_on_disk(d, want, to) for d in disks]:
        for h, ps in src.items():
            found.setdefault(h, []).extend(ps)
    weak = tuple(w.lower() for w in weak) + ("drive?",)
    good = {h: [p for p in ps if not p.lower().startswith(weak)] for h, ps in found.items()}
    threads = {}
    for r in rows:
        threads.setdefault(r["thread"], []).append(r)
    limit = ((now or datetime.now()) - timedelta(days=30.5 * recent_months)).isoformat()
    out, ticks, mb_tick = [], [], 0.0
    for tid, ms in threads.items():
        ms.sort(key=lambda r: r["date"])
        real = [f for m in ms for f in m["files"] if not f["small"]]
        have = [f for f in real if good.get(f["md5"])]
        mb = sum(f["size"] for f in real) / 2**20
        missing = [f["name"] for f in real if not good.get(f["md5"])]
        status = ("no attachments" if not real else "ALL have a safe copy" if not missing else
                  "SOME missing" if have else "NONE found")
        recent = ms[-1]["date"] > limit
        tick = status.startswith("ALL") and not recent
        if tick:
            ticks.append(tid)
            mb_tick += mb
        out.append({"suggest": "trash" if tick else "keep (recent)" if recent else "look", "status": status, "mb": f"{mb:.1f}",
                    "newest": ms[-1]["date"][:10], "you_sent": "yes" if any(m["from_me"] for m in ms) else "",
                    "from": ms[0]["from"], "to": ms[0]["to"], "subject": ms[0]["subject"],
                    "not_found_elsewhere": "; ".join(missing),
                    "copy_at": "; ".join(sorted({good[f["md5"]][0] for f in have})),
                    "saved_in": f"{ms[0]['date'][:4]}/{tid}", "thread": "id " + tid})
    out.sort(key=lambda r: (r["suggest"], -float(r["mb"])))
    with open(to / "report.csv", "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]))
        w.writeheader()
        for r in out:                   # a subject that starts with = + - @ must not run as a formula in Excel
            w.writerow({k: "'" + v if v[:1] in tuple("=+-@") else v for k, v in r.items()})
    (to / "tick-these.txt").write_text(" ".join(ticks), encoding="utf-8")
    for s in ("ALL have a safe copy", "SOME missing", "NONE found", "no attachments"):
        print(f"  {s}: {sum(r['status'] == s for r in out)} conversations")
    print(f"  suggested for Trash: {len(ticks)} conversations, {mb_tick:.0f} MB")
    print(f"  {to / 'report.csv'}\n  {to / 'tick-these.txt'}")
    return out, ticks


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("download")
    d.add_argument("--address", required=True)
    d.add_argument("--to", required=True, type=Path)
    d.add_argument("--min-mb", type=float, default=10)
    d.add_argument("--query", default="", help='more Gmail search terms, e.g. "has:attachment older_than:1y"')
    c = sub.add_parser("compare")
    c.add_argument("--to", required=True, type=Path)
    c.add_argument("--disks", nargs="*", default=[])
    c.add_argument("--cloud", action="store_true")
    c.add_argument("--cloud-letters", nargs="*", default=[f"{x}:" for x in "DEFGHIJKLMNOPQRSTUVWXYZ"])
    c.add_argument("--weak", nargs="*", default=[])
    c.add_argument("--recent-months", type=int, default=12)
    a = ap.parse_args(argv)
    if a.cmd == "download":
        from gmail_fetch import service
        download(service(re.sub(r"[^a-z0-9]+", "-", a.address.lower().split("@")[0])), a.address, a.to, a.min_mb, a.query)
    else:
        compare(a.to, a.disks, a.cloud, a.weak, a.recent_months, os.path.expandvars(r"%LOCALAPPDATA%\Google\DriveFS"), a.cloud_letters)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
