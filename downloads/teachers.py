"""Teacher accounts: never counted as students, used only as the reference ("teacher sample") when asked.

Set them once in ~/ainedu-private/config.json:
    "teachers": {"accounts": ["your-username", "your-other-username"], "pattern": "your-?name"}
"accounts" are exact GitHub / Classroom accounts, "pattern" a regular expression for spellings you also use.
A repo folder counts as the teacher's when its name ends with one of them (classroom folders are <prefix><account>).
"""
import json, re
from pathlib import Path

def _load():
    p = Path.home() / 'ainedu-private' / 'config.json'
    try: t = json.loads(p.read_text(encoding='utf-8')).get('teachers', {})
    except (OSError, ValueError): t = {}
    old = []                                                  # older per-tool "teacher_github" entries count too
    try:
        for v in json.loads(p.read_text(encoding='utf-8')).values():
            if isinstance(v, dict) and v.get('teacher_github') not in (None, '', 'your-username'): old.append(v['teacher_github'])
    except (OSError, ValueError, AttributeError): pass
    return [a.lower() for a in list(t.get('accounts', [])) + old if a], t.get('pattern') or ''

ACCOUNTS, PATTERN = _load()

def is_teacher(name):
    """name: an account or a repo folder name ('db-files-someone')."""
    n = str(name or '').strip().lower()
    if not n: return False
    if any(n == a or n.endswith('-' + a) for a in ACCOUNTS): return True
    return bool(PATTERN and re.search(PATTERN, n, re.I))

def split(folders):
    """(student folders, teacher folders)"""
    st, te = [], []
    for f in folders: (te if is_teacher(Path(f).name) else st).append(f)
    return st, te
