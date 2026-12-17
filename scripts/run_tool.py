"""Run one downloaded notebook on the made-up class and save what it prints, cell by cell.

    AINEDU_PRIVATE=<demo>/private python scripts/run_tool.py downloads/NAME.ipynb OUT.json
"""
import contextlib, io, json, sys
from pathlib import Path
import pandas as pd
pd.set_option("display.width", 160); pd.set_option("display.max_columns", 20)
sys.stdout.reconfigure(encoding="utf-8")
cells = [c for c in json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))["cells"] if c["cell_type"] == "code"]
g, out = {"__name__": "__main__", "display": lambda x: print(x.to_string() if hasattr(x, "to_string") else x)}, []
import IPython.display; IPython.display.display = g["display"]
for c in cells:
    src, buf = "".join(c["source"]), io.StringIO()
    with contextlib.redirect_stdout(buf):
        exec(compile(src, "cell", "exec"), g)
        last = src.strip().split("\n")[-1].strip()
        if last.isidentifier() and hasattr(g.get(last), "to_string"):
            print(g[last].to_string())
    out.append(buf.getvalue())
Path(sys.argv[2]).write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
