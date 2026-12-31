"""Check that every tool page has the same content in English and Korean.

    pip install pyyaml
    python scripts/check_languages.py
"""
import re, sys
from pathlib import Path
import yaml

sys.stdout.reconfigure(encoding="utf-8")
bad = 0
pages = sorted((Path(__file__).resolve().parent.parent / "_tools").glob("*.md"))
for page in pages:
    _, front, text = page.read_text(encoding="utf-8").split("---\n", 2)
    en = yaml.safe_load(front)
    ko = en.get("ko") or {}
    notes = [f"no {k}_ko" for k in ("title", "summary") if not en.get(k + "_ko")]
    if not isinstance(en.get("visible"), bool):
        notes.append("visible: must be true or false")
    if en.get("level") not in (1, 2, 3):
        notes.append("level: must be 1, 2 or 3")
    for key in ("needs", "howto_out", "run_note", "link_label", "shot_alt"):
        if bool(en.get(key)) != bool(ko.get(key)):
            notes.append(f"{key}: only in one language")
    for key, ko_key in (("howto_first",) * 2, ("howto",) * 2, ("limits",) * 2, ("run_stats", "run_labels")):
        a, b = len(en.get(key) or []), len(ko.get(ko_key) or [])
        if a != b:
            notes.append(f"{key}: {a} English, {b} Korean")
    parts = {"en": "", "ko": "", "all": ""}
    now = "en"
    for piece in re.split(r"<!-- (ko|en|all) -->", text):
        if piece in parts:
            now = piece
        else:
            parts[now] += piece
    for what, pattern in (("headings", r"^#{2,3} "), ("table rows", r"^\|"), ("code blocks", r"^ *```\w*$")):
        a, b = (len(re.findall(pattern, parts[x], re.M)) for x in ("en", "ko"))
        if a != b:
            notes.append(f"{what}: {a} English, {b} Korean")
    if notes:
        bad += 1
        print(f"{page.stem}: " + "; ".join(notes))
print(f"{len(pages)} pages checked, {bad} to look at")
sys.exit(bad > 0)
