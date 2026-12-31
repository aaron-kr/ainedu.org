---
title: "Pre-archive clean-up"
title_ko: "보관 전 정리"
summary: "Before you keep a term's files for years: find node_modules, caches, build folders, oversized photos and already-unzipped ZIPs, let you edit the list, then clean up and ZIP each class."
summary_ko: "한 학기 파일을 여러 해 보관하기 전에 node_modules, 캐시, 빌드 폴더, 너무 큰 사진, 이미 압축을 푼 ZIP을 찾고, 목록을 고친 뒤 정리하고 수업별로 압축합니다."
order: 390
visible: false
level: 3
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
  The plan file in `out/archive/` of your private folder; the ZIPs, `ARCHIVE-SUMMARY.md` and `checksums.sha256` in `DEST/<term>/`.
run_stats:
  - { n: "2.77 GB", label: "before" }
  - { n: "1.36 GB", label: "after" }
  - { n: "51%", label: "smaller" }
run_note: "One real term folder, December 2026 (after one large course had been moved out by hand)."
ko:
  shot_alt: |-
    수업 3개가 있는 가상 학기의 터미널 출력. 지금은 147 MB이고, node_modules, Visual Studio 빌드 폴더, 이미 압축을 푼 ZIP을 지우고 과제 사진 6장을 줄이면 약 6 MB가 됩니다.
  run_note: |-
    2026년 12월, 실제 학기 폴더 하나(큰 과목 하나는 미리 손으로 옮긴 뒤).
  run_labels:
    - "정리 전"
    - "정리 후"
    - "감소"
  needs: |
    Python 3와 `pip install pillow`.
  howto_out: |
    계획 파일은 비공개 폴더의 `out/archive/`에, ZIP과 `ARCHIVE-SUMMARY.md`, `checksums.sha256`은 `DEST/<학기>/`에 있습니다.
  howto:
    - |
      `pre_archive_cleanup.py`를 내려받으세요(위 버튼). 처음에는 학기 폴더의 사본을 만들어 어떻게 되는지 보세요.
    - |
      **검사(scan).** 아무것도 바뀌지 않습니다.

      ```
      python pre_archive_cleanup.py scan "D:/Teaching/Spring-2026"
      ```
    - |
      아무 편집기로 **계획 파일을 고치세요.** 남길 항목은 줄을 지우고, *(review)* 줄을 포함하려면 `#`을 지우세요.
    - |
      **적용(apply).** 먼저 시험 실행을 하고, 그다음 실제로 실행하세요. 계획 파일 경로는 검사 결과의 마지막 줄에 있습니다(도구 옆이 아니라 비공개 폴더에 있습니다).

      ```
      python pre_archive_cleanup.py apply "D:/Teaching/Spring-2026" ~/ainedu-private/out/archive/Spring-2026-plan.txt
      python pre_archive_cleanup.py apply "D:/Teaching/Spring-2026" ~/ainedu-private/out/archive/Spring-2026-plan.txt --yes
      ```

      PowerShell에서는 `~/ainedu-private/...` 대신 `$HOME/ainedu-private/...`로 쓰세요. 정리할 것이 없으면(0 MB 절약이라고 나오면) 다음 단계로 가세요.
    - |
      **보관(archive).** 수업마다 ZIP 하나를 만들고, 각각 다시 읽어 확인합니다.

      ```
      python pre_archive_cleanup.py archive "D:/Teaching/Spring-2026" --dest "E:/Archive"
      ```
  limits:
    - |
      지운 파일은 휴지통으로 가지 않습니다. ZIP을 확인할 때까지 사본을 두거나, 사본에서 작업하세요.
    - |
      사진은 기본으로 긴 변 2000 px로 줄입니다. 손글씨를 읽기에는 충분하지만 작은 글자를 확대하기에는 부족합니다. 더 필요하면 `--max-edge`를 바꾸세요.
    - |
      동영상, PDF, 워드 파일, HEIC 사진은 세기만 하고 바꾸지 않습니다.
    - |
      `GITLOG`는 모든 커밋의 날짜와 메시지는 남기지만 파일의 옛 버전은 남기지 않습니다. 성적과 이의 신청이 끝난 뒤에만 쓰세요.
    - |
      계획과 기록에는 모든 경로가 있고, 대개 학생 이름이 들어 있습니다. 내 컴퓨터에만 두세요.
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

<!-- ko -->

## 이럴 때 쓰세요

성적 입력이 끝났고, 학기 폴더를 외장 드라이브에 몇 년 동안 둘 참입니다. 누군가 `.gitignore`를 빠뜨려 학생 저장소에 `node_modules`가 들어 있고, Visual Studio는 빌드 파일을 수백 MB 남기고, 구글 드라이브에서 받은 과제 사진은 300 KB면 충분한데 4–10 MB씩입니다. 폴더를 그냥 압축하면 이것이 모두 남습니다.

모든 단계는 직접 시작하며, 검사는 아무것도 바꾸지 않습니다. 터미널보다 셀이 편한가요? [`pre_archive_cleanup.ipynb`]({{ '/downloads/pre_archive_cleanup.ipynb' | relative_url }})가 같은 단계를 실행합니다. `pre_archive_cleanup.py` 옆에 두세요.

## 찾는 것

| 줄 | 대상 | 기본 |
|---|---|---|
| `DELETE` | `node_modules`, 파이썬 가상 환경과 캐시, `.next` 등 웹 빌드 캐시, `.vs`와 `.idea` | 계획에 포함 |
| `DELETE` | `.pdb`, `.obj`, `.ilk` 파일이 있는 Visual Studio의 `Debug`, `Release`, `x64` 폴더 | 계획에 포함 |
| `DELETE` | `.DS_Store`, `Thumbs.db`, 오피스 잠금 파일(`~$…`) | 계획에 포함 |
| `DELETE` | 파일의 95% 이상이 같은 크기로 옆에 이미 풀려 있는 ZIP | 계획에 포함 |
| `SHRINK` | 500 KB가 넘는 JPEG 사진을 2000 px로 줄임. 20% 이상 줄 때만 바꿈 | 계획에 포함 |
| `TOJPG` | BMP와 TIFF 파일, 코드 프로젝트 밖의 사진 같은 PNG를 JPEG로 저장 | 계획에 포함 |
| `DELETE` | 코드 프로젝트 안의 `build`, `dist`, `out`, `_site`, `bin`, `obj` 폴더와 `.exe`, `.o`, `.class` 파일 | *review* |
| `DELETE` | 한 저장소 안에 있는 1 MB 넘는 파일의 똑같은 사본(경로가 가장 짧은 것을 남김) | *review* |
| `GITLOG` | 5 MB가 넘는 `.git`: 커밋 기록을 `GIT_HISTORY.txt`에 쓰고 `.git`을 지움 | *review* |

사진의 절약량은 수업마다 몇 장을 메모리에서 줄여 보고 추정합니다.

*서로 다른* 학생 폴더에 있거나 같은 수업의 두 시점(중간, 기말)에 있는 같은 파일은 절대 삭제 대상으로 제안하지 않습니다. 각각 제출물의 일부이고, 두 학생의 똑같은 과제는 확인해야 할 수도 있기 때문입니다. 검사 결과에는 "same file, several folders (kept)"로 셉니다. 로그인 파일(`credentials.json`, `token.json`, `.env`)도 세어 알려 주니, 압축하기 전에 옮기세요.

## 보관

`archive`는 학과 사무실이나 공유 드라이브에 낼 수 있도록 수업마다 ZIP 하나를 `DEST/<학기>/`에 만듭니다. `--only "ClassA"`는 하나만, `--whole`은 학기 전체 ZIP도 만듭니다. 사진, 동영상처럼 이미 압축된 파일은 그대로 넣고, 모든 ZIP을 다시 읽어 파일 수를 확인한 뒤에 남깁니다.

ZIP마다 `ARCHIVE-README.md`(폴더, 파일 종류, 정리하면서 지운 것, 보관 기한)가 들어 있어 사무실에 보낸 ZIP만 봐도 내용을 알 수 있습니다. ZIP 옆에는 `ARCHIVE-SUMMARY.md`(수업마다 한 줄), 몇 년 뒤에도 사본이 온전한지 확인할 수 있는 `checksums.sha256`, 학기 폴더 맨 위에 있던 파일의 사본이 있습니다. 예전에 만든 ZIP에는 `summarize "<학기 폴더>" --dest "<보관 폴더>"`로 같은 것을 더할 수 있습니다.

## 그림 설명

위 그림은 수업 3개가 있는 가상 학기입니다. `node_modules`가 있는 웹 저장소 6개, Visual Studio 프로젝트 4개, 한 주의 과제 사진과 그 옆에 남은 구글 드라이브 ZIP이 있습니다.
