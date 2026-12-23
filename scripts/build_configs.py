"""Write one small sample settings file per tool into downloads/config/ (run after editing a tool page).

    python scripts/build_configs.py

Notebook tools: the page's `config:` section plus the shared "teachers" block, saved as a whole,
valid config.json (the site links it with download="config.json"). Script tools that read
attendance_classes.json: the first ```json block under the page's settings heading.
downloads/config.example.json (every tool at once) stays as the optional big file.
"""
import json, re
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent
OUT = SITE / "downloads" / "config"
OUT.mkdir(parents=True, exist_ok=True)
TEACHERS = json.load(open(SITE / "downloads" / "config.example.json", encoding="utf-8"))["teachers"]
# page -> (heading that holds the json block, output file stem, how to wrap a single class)
FROM_BODY = {"attendance-compare": ("## Settings file", "attendance_compare"),
             "final-sheet": ("## Settings for the final sheet", "final_sheet")}


def front(text):
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    return m.group(1) if m else ""


def block(fm, key):
    m = re.search(rf"^{key}: \|\n((?:  .*\n|\n)+)", fm + "\n", re.M)
    return "\n".join(l[2:] for l in m.group(1).splitlines()) if m else None


made = []
for page in sorted((SITE / "_tools").glob("*.md")):
    text = page.read_text(encoding="utf-8")
    fm = front(text)
    file_m = re.search(r"^file: (\S+)", fm, re.M)
    cfg = block(fm, "config")
    if cfg and file_m:
        data = json.loads("{" + cfg + "}")
        out = {"teachers": TEACHERS, **data}
        name = Path(file_m.group(1)).stem + ".json"
    elif page.stem in FROM_BODY:
        head, stem = FROM_BODY[page.stem]
        body = text.split(head, 1)[1]
        js = re.search(r"```json\n(.*?)```", body, re.S).group(1)
        data = json.loads(js)
        out = data if "classes" in data else {"year": 2026, "classes": [data]}
        name = stem + ".json"
    else:
        continue
    (OUT / name).write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    made.append(name)
print(len(made), "sample settings files:", ", ".join(made))
