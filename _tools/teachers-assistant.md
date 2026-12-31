---
title: "Teacher's Assistant for Claude Code"
title_ko: "Claude Code용 조교(TA)"
summary: "A folder of plain-text rules, checklists and routines that turns Claude Code into your teaching assistant: weekly gradebook, term end, grade complaints."
summary_ko: "채점 기준, 체크리스트, 정해진 일과를 일반 텍스트로 담아 Claude Code를 조교로 쓰게 해 주는 폴더입니다. 매주 성적부 정리, 학기 말 마감, 성적 이의 처리를 돕습니다."
order: 10
visible: false
level: 3
group: routine
when: [start, weekly, end]
uses: [ai, github]
status: testing
link: "https://github.com/aaron-kr/teachers-assistant"
link_label: "Open the template on GitHub"
needs: |
  A GitHub account and [Claude Code](https://claude.com/claude-code) (a paid plan).
howto:
  - |
    On GitHub choose **Use this template** and make a **private** copy. It will hold your rules, never student data.
  - |
    Clone it, open the folder in Claude Code and run `/ta-setup`. It interviews you about your schools, courses, grading rules and folders.
  - |
    Turn on the privacy check once: `git config core.hooksPath .githooks`. It blocks commits that look like student data.
  - |
    Every Saturday run `/saturday`. For the first term, use only this one.
  - |
    Later: `/complaint` for a grade question and `/term-end` for the last weeks.
howto_out: |
  Your rules and habits stay in `knowledge/`, one topic per file. Student files stay in your class folders.
limits:
  - "It reads your class files on your computer, but what it reads is sent to the AI service. Check what your school allows before pointing it at student data."
  - "It follows the rules you wrote. If a rule is missing or wrong, so is its advice."
  - "It prepares and checks. You decide every grade."
ko:
  link_label: "GitHub에서 템플릿 열기"
  needs: |
    GitHub 계정과 [Claude Code](https://claude.com/claude-code)(유료 요금제).
  howto:
    - |
      GitHub에서 **Use this template**을 눌러 **비공개** 사본을 만드세요. 채점 기준만 담고 학생 자료는 넣지 않습니다.
    - |
      저장소를 복제해 Claude Code에서 폴더를 열고 `/ta-setup`을 실행하세요. 학교, 과목, 채점 기준, 폴더 위치를 차례로 물어봅니다.
    - |
      개인정보 검사를 한 번 켜 두세요: `git config core.hooksPath .githooks`. 학생 자료로 보이는 커밋을 막습니다.
    - |
      매주 토요일에 `/saturday`를 실행하세요. 첫 학기에는 이것만 쓰면 됩니다.
    - |
      익숙해지면 성적 문의에는 `/complaint`, 학기 마지막 몇 주에는 `/term-end`를 쓰세요.
  howto_out: |
    기준과 습관은 `knowledge/`에 주제별 파일로 남습니다. 학생 파일은 원래 수업 폴더에 그대로 있습니다.
  limits:
    - |
      내 컴퓨터에 있는 수업 파일을 읽지만, 읽은 내용은 AI 서비스로 전송됩니다. 학생 자료에 쓰기 전에 학교 규정을 확인하세요.
    - |
      교사가 적은 기준을 따를 뿐입니다. 기준이 없거나 틀리면 조언도 틀립니다.
    - |
      준비하고 점검하는 역할입니다. 성적은 모두 교사가 결정합니다.
---
## Use it when

You explain the same grading rule to yourself every term: how a make-up test is scored, what counts as late, when the homework deadline is final. Written down once, the rule gives the same answer in December as it did in June.

## What is inside

| Part | What it holds |
|---|---|
| `config/` | Your schools, courses, terms and folders |
| `knowledge/` | Your rules, one topic per file |
| `checklists/` | Term start, every Saturday, term end |

<!-- ko -->

## 이럴 때 쓰세요

보충 시험은 어떻게 채점하는지, 지각 제출은 어디까지인지, 과제 최종 마감은 언제인지, 학기마다 같은 기준을 다시 떠올려야 할 때 쓰세요. 한 번 적어 두면 6월에도 12월에도 같은 답이 나옵니다.

## 들어 있는 것

| 부분 | 내용 |
|---|---|
| `config/` | 학교, 과목, 학기, 폴더 위치 |
| `knowledge/` | 주제별로 나눈 채점 기준 |
| `checklists/` | 학기 초, 매주 토요일, 학기 말 점검표 |
