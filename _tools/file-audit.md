---
title: "File audit"
title_ko: "파일 점검"
summary: "Find duplicate files in any folder, set the extra copies aside, and check that a backup is complete before you delete the original. It never deletes anything."
summary_ko: "폴더에서 중복 파일을 찾아 여분을 따로 옮기고, 원본을 지우기 전에 백업이 빠짐없는지 확인합니다. 파일을 삭제하지 않습니다."
order: 400
visible: false
level: 3
group: archive
when: [end, anytime]
uses: [files]
status: ready
shot: file-audit
shot_alt: "Terminal output for a made-up teaching folder: the biggest file types, clutter such as node_modules, and the number and size of duplicate copies."
file: file_audit.py
limits:
  - "Only exact duplicates count. The same slides saved twice, or a photo in two sizes, are different files."
  - "On Google Drive and other cloud drives it compares names and sizes only, unless you add `--read-cloud`, which downloads the files."
  - "Google Docs, Sheets and Slides are only small link files on your computer. `compare` cannot tell whether the documents themselves were copied."
  - "Moving a file breaks shortcuts and programs that point to its old place. `undo` puts everything back."
  - "The lists hold file paths, which can include student names. Keep them on your computer."
needs: |
  Python 3.10 or newer. No extra packages.
howto:
  - |
    Download `file_audit.py` (button above).
  - |
    **Scan** one or more folders. Nothing is changed:

    ```
    python file_audit.py scan "D:/Teaching"
    ```
  - |
    **Open `duplicates.csv`** in Excel (the scan prints its folder). Each group is one file and its copies. In the *action* column, type `move` for a copy you don't need and `keep` for one you do.
  - |
    **Move,** first as a trial run, then for real:

    ```
    python file_audit.py move "path/to/duplicates.csv"
    python file_audit.py move "path/to/duplicates.csv" --yes
    ```

    The copies go to a `_duplicates` folder inside the folder you scanned. Delete it when you are sure. To put them back, run the `undo` line it prints.
howto_out: |
  `duplicates.csv` and `largest-files.csv` in `ainedu-private/out/file-audit/`, in your user folder.
ko:
  shot_alt: |-
    가상 강의 폴더의 터미널 출력. 용량이 큰 파일 종류, node_modules 같은 불필요한 폴더, 중복 사본의 개수와 크기가 나옵니다.
  needs: |
    Python 3.10 이상. 추가 패키지는 없습니다.
  howto_out: |
    사용자 폴더의 `ainedu-private/out/file-audit/` 안에 있는 `duplicates.csv`와 `largest-files.csv`.
  howto:
    - |
      `file_audit.py`를 내려받으세요(위 버튼).
    - |
      폴더 하나 또는 여러 개를 **검사(scan)** 하세요. 아무것도 바뀌지 않습니다.

      ```
      python file_audit.py scan "D:/Teaching"
      ```
    - |
      **`duplicates.csv`를 엑셀에서 여세요**(저장된 폴더는 검사 끝에 나옵니다). 묶음 하나가 파일 하나와 그 사본들입니다. *action* 열에 필요 없는 사본은 `move`, 둘 것은 `keep`이라고 적으세요.
    - |
      **옮기기(move).** 먼저 시험 실행을 하고, 그다음 실제로 옮기세요.

      ```
      python file_audit.py move "path/to/duplicates.csv"
      python file_audit.py move "path/to/duplicates.csv" --yes
      ```

      사본은 검사한 폴더 안의 `_duplicates` 폴더로 갑니다. 확신이 들면 그 폴더를 지우세요. 되돌리려면 화면에 나온 `undo` 명령을 실행하세요.
  limits:
    - |
      완전히 같은 파일만 중복으로 봅니다. 두 번 저장한 같은 슬라이드나 크기가 다른 같은 사진은 서로 다른 파일입니다.
    - |
      구글 드라이브 같은 클라우드 드라이브에서는 이름과 크기만 비교합니다. `--read-cloud`를 붙이면 파일을 내려받아 내용까지 비교합니다.
    - |
      구글 문서, 시트, 슬라이드는 컴퓨터에 작은 링크 파일로만 있습니다. `compare`는 문서 자체가 복사되었는지 알 수 없습니다.
    - |
      파일을 옮기면 예전 위치를 가리키는 바로가기와 프로그램이 끊깁니다. `undo`로 모두 되돌릴 수 있습니다.
    - |
      목록에는 파일 경로가 있고, 경로에 학생 이름이 있을 수 있습니다. 내 컴퓨터에만 두세요.
---
## Use it when

Your disk is full, the same syllabus sits in four folders, and you no longer know which copy is safe to delete.

## Is my backup complete?

Before you delete a folder that you copied somewhere else, ask whether everything in it is really there:

```
python file_audit.py compare "D:/Teaching/Spring-2026" "E:/Backup"
```

It looks for each file of the first folder anywhere in the second, by contents, so renamed and moved files are found too. It ends with one plain answer: every file has an identical copy, or *do not delete the first folder yet* and a list of what is missing. It does not look inside ZIP files.

## What is marked for you

| In `duplicates.csv` | Starts as |
|---|---|
| A copy in the same folder as its original, such as `report (1).docx` | `move` |
| The same file in two different folders | `keep`: you decide |
| Same name and size on a cloud drive, not opened | `keep`, and never moved |

The same file in two folders is left to you on purpose. It may be two students handing in the same work, and that is something you want to see.

`move` checks every file again first. A file that changed since the scan stays where it is, and one unchanged copy always stays, even if you mark the whole group.

## Which archive tool?

Use this one for any folder: your Desktop, an old laptop backup, an external drive. To shrink and ZIP a finished term, use the [pre-archive clean-up]({{ '/tools/pre-archive-cleanup/' | relative_url }}).

<!-- ko -->

## 이럴 때 쓰세요

디스크가 가득 찼고, 같은 강의계획서가 폴더 네 곳에 있고, 어느 것을 지워도 되는지 더는 모르겠을 때 씁니다.

## 백업이 빠짐없는지 확인하기

다른 곳에 복사해 둔 폴더를 지우기 전에, 정말 다 있는지 확인하세요.

```
python file_audit.py compare "D:/Teaching/Spring-2026" "E:/Backup"
```

첫 번째 폴더의 파일을 두 번째 폴더 전체에서 내용으로 찾으므로, 이름이나 위치가 바뀐 파일도 찾습니다. 마지막에 답을 하나로 알려 줍니다. 모든 파일에 똑같은 사본이 있다고 하거나, *아직 첫 번째 폴더를 지우지 말라*며 빠진 목록을 보여 줍니다. ZIP 파일 안은 보지 않습니다.

## 미리 표시해 주는 것

| `duplicates.csv`의 항목 | 처음 값 |
|---|---|
| `report (1).docx`처럼 원본과 같은 폴더에 있는 사본 | `move` |
| 서로 다른 두 폴더에 있는 같은 파일 | `keep`: 직접 결정 |
| 클라우드 드라이브에서 이름과 크기가 같지만 열어 보지 않은 파일 | `keep`, 절대 옮기지 않음 |

두 폴더에 있는 같은 파일은 일부러 교사의 판단에 맡깁니다. 두 학생이 같은 과제를 낸 것일 수 있고, 그렇다면 알아야 하기 때문입니다.

`move`는 옮기기 전에 모든 파일을 다시 확인합니다. 검사 뒤에 바뀐 파일은 그대로 두고, 묶음 전체에 표시해도 바뀌지 않은 사본 하나는 항상 남깁니다.

## 어떤 보관 도구를 쓸까요?

바탕 화면, 옛 노트북 백업, 외장 드라이브 등 어떤 폴더에든 이 도구를 쓰세요. 끝난 학기를 줄여서 압축하려면 [보관 전 정리]({{ '/tools/pre-archive-cleanup/' | relative_url }})를 쓰세요.
