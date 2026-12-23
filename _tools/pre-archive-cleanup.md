---
title: "Pre-archive clean-up"
title_ko: "보관 전 정리"
summary: "Before you keep a term's files for years: find node_modules, caches, build folders, oversized photos and already-unzipped ZIPs, let you edit the list, then clean up and ZIP each class."
summary_ko: "한 학기 파일을 여러 해 보관하기 전에 node_modules, 캐시, 빌드 폴더, 너무 큰 사진, 이미 압축을 푼 ZIP을 찾고, 목록을 고친 뒤 정리하고 수업별로 압축합니다."
order: 19
group: archive
when: [end]
uses: [files]
status: ready
shot: pre-archive-cleanup
shot_alt: "Terminal output for a made-up semester of three classes: 147 MB now, about 6 MB after removing node_modules, Visual Studio build folders, a ZIP already unzipped and shrinking six homework photos."
file: pre_archive_cleanup.py
limits:
  - "Deleted files do not go to the Recycle Bin. Keep a copy until you have checked the ZIPs, or work on a copy."
  - "A photo is resized to 2000 px on its longest side by default. That is plenty for reading handwriting, but not for zooming into fine print; change `--max-edge` if you need more."
  - "Videos, PDFs, Word files and HEIC photos are counted, not changed."
  - "`GITLOG` keeps the dates and messages of every commit but not the old versions of files. Use it only once grades and appeals are settled."
  - "The plan and the log list every path, which usually means student names. Keep them on your computer."
needs: |
  Python 3 and `pip install pillow`.
howto:
  - |
    Download `pre_archive_cleanup.py` (button above). Make a copy of the term folder the first time, to see what it does.
  - |
    **Scan.** Nothing is changed:

    ```
    python pre_archive_cleanup.py scan "D:/Teaching/Spring-2026"
    ```
  - |
    **Edit the plan file** in any text editor. Delete a line to keep that item; remove the `#` from a *(review)* line to include it.
  - |
    **Apply,** first as a dry run, then for real. Give the plan path the scan printed on its last line (it is in your private folder, not next to the tool):

    ```
    python pre_archive_cleanup.py apply "D:/Teaching/Spring-2026" ~/ainedu-private/out/archive/Spring-2026-plan.txt
    python pre_archive_cleanup.py apply "D:/Teaching/Spring-2026" ~/ainedu-private/out/archive/Spring-2026-plan.txt --yes
    ```

    In PowerShell write `$HOME/ainedu-private/...` instead of `~/ainedu-private/...`. Nothing to clean (the scan says it saves 0 MB)? Skip to the next step.
  - |
    **Archive:** one ZIP per class, each read back and checked:

    ```
    python pre_archive_cleanup.py archive "D:/Teaching/Spring-2026" --dest "E:/Archive"
    ```
howto_out: |
  The plan file next to the term folder; the ZIPs, `ARCHIVE-SUMMARY.md` and `checksums.sha256` in `DEST/<term>/`.
run_stats:
  - { n: "2.77 GB", label: "before" }
  - { n: "1.36 GB", label: "after" }
  - { n: "51%", label: "smaller" }
run_note: "One real term folder, December 2026 (after one large course had been moved out by hand)."
---
## Use it when

Grades are in and the term's folder is going to sit on an external drive for years. Student repos arrive with `node_modules` because someone forgot a `.gitignore`; Visual Studio leaves hundreds of megabytes of build files; photos of homework downloaded from Google Drive are 4–10 MB each when 300 KB would do. A ZIP of the folder keeps all of it.

Every step is started by you, and the scan changes nothing. Prefer cells to a terminal? [`pre_archive_cleanup.ipynb`]({{ '/downloads/pre_archive_cleanup.ipynb' | relative_url }}) runs the same steps; keep it next to `pre_archive_cleanup.py`.

## What it finds

| Line | What | Default |
|---|---|---|
| `DELETE` | `node_modules`, Python virtual environments and caches, `.next` and other web build caches, `.vs` and `.idea` | in the plan |
| `DELETE` | Visual Studio `Debug`, `Release`, `x64` folders that hold `.pdb`, `.obj`, `.ilk` files | in the plan |
| `DELETE` | `.DS_Store`, `Thumbs.db`, Office lock files (`~$…`) | in the plan |
| `DELETE` | A ZIP whose files (95% or more, same sizes) are already unzipped beside it | in the plan |
| `SHRINK` | JPEG photos over 500 KB, resized to 2000 px; a photo is replaced only if this saves 20% or more | in the plan |
| `TOJPG` | BMP and TIFF files, and photo-like PNGs outside code projects, saved as JPEG | in the plan |
| `DELETE` | `build`, `dist`, `out`, `_site`, `bin`, `obj` folders inside code projects; `.exe`, `.o`, `.class` files | *review* |
| `DELETE` | Exact copies of a file over 1 MB inside one repo (the one with the shortest path is kept) | *review* |
| `GITLOG` | A repo's `.git` over 5 MB: the commit history is written to `GIT_HISTORY.txt`, then `.git` is removed | *review* |

The savings for photos are estimated by shrinking a sample of each class in memory.

The same file in *different* students' folders, or in two snapshots of a class (midterm and final), is never offered for deletion: it is part of each submission, and identical work from two students is something you may want to see. The scan counts these as "same file, several folders (kept)". It also counts sign-in files (`credentials.json`, `token.json`, `.env`), which should be moved out before you ZIP anything.

## Archive

`archive` writes one ZIP per class into `DEST/<term>/`, for a department office or a shared drive. `--only "ClassA"` makes just one; `--whole` adds a single ZIP of the term. Photos, videos and other already-compressed files are stored as they are, and every ZIP is read back and its file count checked before it is kept.

Each ZIP gets an `ARCHIVE-README.md` inside (folders, file types, what the clean-up removed, and a keep-until date), so a ZIP sent to an office explains itself. Beside the ZIPs go `ARCHIVE-SUMMARY.md` (one row per class), `checksums.sha256` to prove years later that a copy is intact, and a copy of any loose files at the top of the term folder. For ZIPs made before this, `summarize "<term folder>" --dest "<archive folder>"` adds the same.

## The picture

The picture above is a made-up term of three classes: six web repos with `node_modules`, four Visual Studio projects, and a week of homework photos with the Google Drive ZIP still beside them.
