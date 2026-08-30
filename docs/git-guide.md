# claude_cloud 저장소 활용 가이드

이 저장소(`JSShin0331/claude_cloud`)를 Claude Code와 함께 쓰는 방법을 정리한 문서입니다.

---

## 1. 지금 상태

| 항목 | 값 |
|---|---|
| 저장소 | `JSShin0331/claude_cloud` |
| 공개 범위 | **Public (공개)** |
| 기본 브랜치 설정 | `main` |
| 커밋 수 | 0 (이 가이드가 첫 커밋) |

> **먼저 확인할 것**
> 이 저장소는 현재 **공개(public)** 상태입니다. 개인 메모, 업무 자료, API 키가 들어갈 예정이라면
> GitHub → Settings → General → 맨 아래 Danger Zone → **Change visibility** 에서 private으로 바꾸세요.

`main` 브랜치는 저장소 설정상 기본값이지만, 커밋이 하나도 없어서 **아직 실제로 존재하지 않습니다.**
첫 커밋이 어딘가에 올라가야 브랜치가 생깁니다.

---

## 2. 큰 그림 — 저장소는 세 군데에 있다

```
   ┌──────────────────────┐
   │   GitHub (원격)       │  ← 진짜 원본. 여기 있는 것만 영구히 남음
   │  origin              │
   └───────┬──────────────┘
           │ clone / push / pull
     ┌─────┴─────┬──────────────┐
     │           │              │
┌────▼─────┐ ┌───▼──────────┐  ...
│ 내 PC     │ │ Claude 클라우드│
│ (로컬)    │ │ 컨테이너       │
│ 계속 유지 │ │ 세션 끝나면 삭제│
└──────────┘ └───────────────┘
```

핵심 규칙은 하나입니다. **GitHub에 push 된 것만 진짜다.**

Claude 클라우드 세션의 컨테이너는 임시입니다. Claude가 파일을 100개 만들어도
push 하지 않으면 세션이 끝나는 순간 전부 사라집니다.

---

## 3. 작업 흐름 A — Claude에게 시키기 (주 사용법)

claude.ai/code 또는 모바일 앱에서 이 저장소를 골라 세션을 시작하고, 그냥 한국어로 요청하면 됩니다.

**요청 → Claude가 하는 일**

1. 컨테이너에 저장소를 clone
2. `claude/...` 형태의 작업 브랜치를 생성
3. 파일을 만들고 고침
4. 커밋 후 그 브랜치로 push
5. (요청하면) Pull Request 생성

**프롬프트 예시**

```
파이썬으로 CSV를 읽어서 월별 매출 그래프를 그리는 스크립트 만들어줘.
scripts/ 폴더에 넣고 README에 사용법도 써줘.
```

```
docs/ 에 있는 회의록들을 주제별로 정리해서 요약 문서 하나 만들어줘.
```

```
방금 작업한 내용으로 PR 올려줘.
```

> **중요:** Claude는 PR을 **명시적으로 요청할 때만** 만듭니다.
> push까지는 알아서 하지만, "PR 올려줘"라고 해야 PR이 생깁니다.

**세션이 끝나기 전에 항상 물어볼 것**

```
지금까지 작업한 거 커밋하고 push 했어? 안 했으면 해줘.
```

---

## 4. 설치 — 내 컴퓨터에 준비하기 (아주 쉽게)

앞의 3장은 브라우저만 있으면 됩니다. **아무것도 설치할 필요가 없습니다.**
아래는 내 컴퓨터에서도 직접 만지고 싶을 때만 하면 되는 준비 과정입니다.

### 뭘 까는 건지부터

- **git** = 내 컴퓨터에 설치하는 프로그램. 파일이 바뀐 역사를 기록해주는 "저장 버튼 달린 타임머신"
- **GitHub** = 인터넷 창고. 설치하는 게 아니라 그냥 웹사이트 (이미 계정 있음)
- **저장소(repository)** = 창고에 들어 있는 내 상자 하나. 지금은 `claude_cloud`

즉 **설치할 건 git 하나**입니다. 나머지는 이미 있습니다.

### 0단계 — 이미 깔려 있는지 확인

터미널(Windows는 PowerShell, Mac은 터미널 앱)을 열고:

```bash
git --version
```

`git version 2.x.x` 처럼 숫자가 나오면 → **이미 설치됨.** 1단계는 건너뛰세요.
`command not found` / `인식할 수 없는` 이 나오면 → 1단계로.

### 1단계 — git 설치

| 운영체제 | 방법 |
|---|---|
| **Windows** | https://git-scm.com/download/win 접속 → 다운로드된 파일 실행 → 옵션 건드리지 말고 "Next"만 계속 누르기 |
| **Mac** | 터미널에 `git --version` 입력 → 설치 안내 창이 뜨면 "설치" 클릭. (Homebrew 쓰면 `brew install git`) |
| **Ubuntu / Linux** | `sudo apt update && sudo apt install git` |

설치가 끝나면 **터미널을 껐다 새로 열고** `git --version` 을 다시 쳐서 숫자가 나오는지 확인합니다.

### 2단계 — 내 이름표 붙이기 (딱 한 번)

```bash
git config --global user.name "내이름"
git config --global user.email "깃허브에_쓰는_이메일@example.com"
```

**왜 하나요?** 저장할 때마다 "누가 저장했는지" 이름표가 자동으로 붙습니다.
그 이름표를 미리 정해두는 것이고, 안 해두면 나중에 저장이 막힙니다.

이메일은 **GitHub 계정에 등록된 것과 같게** 쓰세요. 그래야 GitHub이 "아 이거 내 커밋이구나" 하고 알아봅니다.

### 3단계 — 저장소 내려받기

```bash
git clone https://github.com/JSShin0331/claude_cloud.git
cd claude_cloud
```

`clone`은 "창고에 있는 상자를 통째로 복사해오기"입니다.
실행하면 `claude_cloud` 폴더가 생기고, 그 안에 파일들이 들어 있습니다.
이제 평소처럼 파일을 만들고 고치면 됩니다.

> 처음 `push` 할 때 GitHub 로그인 창이 뜹니다. 브라우저가 열리면 그대로 로그인하면 됩니다.

### 4단계 (선택) — Claude Code를 내 컴퓨터에서 쓰기

브라우저 대신 내 터미널에서 Claude를 쓰고 싶을 때만 하세요.

1. **Node.js 설치** — https://nodejs.org 에서 **LTS** 버튼 눌러 받고 설치
2. **Claude Code 설치**
   ```bash
   npm install -g @anthropic-ai/claude-code
   ```
3. **실행** — `claude_cloud` 폴더 안에서
   ```bash
   claude
   ```

설치 방법이 바뀌었을 수 있으니, 안 되면 공식 문서를 확인하세요: https://code.claude.com/docs/en/quickstart

### 정리

```
git 설치  →  이름표 설정  →  clone  →  끝
 (1번만)     (1번만)      (저장소마다 1번)
```

앞의 세 개는 **평생 한 번**이면 됩니다. 그 다음부터는 `add` → `commit` → `push` 반복뿐입니다.

---

## 5. 작업 흐름 B — 내 PC에서 직접

> git이 아직 없다면 [4장 설치](#4-설치--내-컴퓨터에-준비하기-아주-쉽게)를 먼저 끝내세요.

```bash
# 처음 한 번
git clone https://github.com/JSShin0331/claude_cloud.git
cd claude_cloud

# 매번 작업 시작할 때: 최신 상태로 맞추기
git switch main
git pull origin main

# 작업용 브랜치 파기
git switch -c feature/analysis-script

# ... 파일 편집 ...

# 뭐가 바뀌었는지 확인
git status
git diff

# 저장
git add .
git commit -m "매출 분석 스크립트 추가"

# GitHub로 올리기
git push -u origin feature/analysis-script
```

`-u` 옵션은 처음 한 번만 필요합니다. 이후로는 그 브랜치에서 `git push` 만 쳐도 됩니다.

Claude가 만든 브랜치를 내 PC로 가져오려면:

```bash
git fetch origin
git switch claude/git-usage-guide-hsjcvr
```

---

## 6. 브랜치 규칙

| 브랜치 | 용도 |
|---|---|
| `main` | 완성된 것만. 항상 정상 동작하는 상태 유지 |
| `claude/...` | Claude 세션이 자동으로 만드는 작업 브랜치 |
| `feature/...` | 내가 직접 만드는 기능 작업 브랜치 |
| `docs/...` | 문서만 고칠 때 |

**`main`에 직접 커밋하지 않기.** 브랜치를 파고 → PR로 합치는 습관이 좋습니다.
혼자 쓰는 저장소라도, 나중에 "이 변경이 왜 들어왔지?"를 PR 하나로 되짚을 수 있습니다.

**PR을 합치는 법**

1. GitHub 저장소 페이지 상단 → **Pull requests** → **New pull request**
2. base: `main` ← compare: 작업 브랜치
3. Create pull request → 내용 확인 → **Merge pull request**
4. 합친 뒤 브랜치는 **Delete branch** 로 정리

> 이미 머지된 PR에는 새 커밋을 얹지 않습니다. 후속 작업은 `main`에서 새 브랜치를 파서 새 PR로 올리세요.

---

## 7. 자주 쓰는 명령어

```bash
git status                    # 지금 뭐가 바뀌었나
git diff                      # 아직 add 안 한 변경 내용
git diff --staged             # add 했지만 커밋 안 한 변경 내용
git log --oneline -10         # 최근 커밋 10개
git log --oneline --graph --all  # 브랜치 갈래를 그림으로

git switch main               # 브랜치 이동
git switch -c 새브랜치         # 만들면서 이동
git branch -a                 # 브랜치 목록 (원격 포함)

git add 파일명                 # 특정 파일만 담기
git add .                     # 전부 담기
git commit -m "메시지"
git commit --amend            # 방금 커밋 메시지/내용 수정 (push 전에만)

git push -u origin 브랜치명
git pull origin main
git fetch origin              # 원격 정보만 가져오기 (내 파일은 안 건드림)

git restore 파일명             # 파일 변경 취소 (커밋 전)
git restore --staged 파일명    # add 취소
git reset --soft HEAD~1       # 마지막 커밋 취소 (변경 내용은 유지)
```

**커밋 메시지 쓰는 법**

```
좋음:  매출 데이터 결측치 처리 로직 추가
좋음:  README에 설치 방법 보강
나쁨:  수정
나쁨:  ㅇㅇ
```

무엇을 바꿨는지 한 줄로. 필요하면 빈 줄 다음에 왜 그랬는지를 덧붙입니다.

---

## 8. 이 저장소를 더 잘 쓰는 설정

### `.gitignore`

커밋하면 안 되는 것들을 걸러줍니다. 이미 기본 규칙이 들어가 있습니다.
**`.env`, API 키, 비밀번호는 절대 커밋하지 마세요.** 한 번 push 되면 히스토리에 남아
파일을 지워도 과거 커밋에서 그대로 조회됩니다.

### `CLAUDE.md` (설정 완료)

저장소 최상위의 [`CLAUDE.md`](../CLAUDE.md)는 Claude가 세션을 시작할 때마다 자동으로 읽는 규칙 문서입니다.
클라우드 세션은 매번 기억이 초기화되므로, 매번 반복해서 말해야 하는 것은 여기에 적어둡니다.

현재 적혀 있는 것:

- **비전공자 기준으로 설명할 것** (전문용어 풀어쓰기, 비유 먼저, 단계로 끊기)
- 커밋 메시지는 한국어로
- 작업했으면 반드시 커밋 · push
- 공개 저장소이므로 개인정보를 파일에 넣지 않기

바꾸고 싶으면 파일을 직접 고치거나, Claude에게 `CLAUDE.md에 ~ 규칙 추가해줘` 라고 하면 됩니다.

### SessionStart 훅

클라우드 세션이 시작될 때 의존성 설치 같은 준비 작업을 자동 실행시킬 수 있습니다.
파이썬/노드 프로젝트를 올릴 계획이라면 유용합니다.

```
Claude에게: "이 저장소에 SessionStart 훅 설정해줘"
```

### Issues

GitHub 저장소의 **Issues** 탭을 할 일 목록으로 쓸 수 있습니다.
이슈를 적어두고 Claude에게 "3번 이슈 처리해줘"라고 시키는 흐름이 편합니다.

---

## 9. 문제가 생겼을 때

**푸시했는데 GitHub 첫 화면이 여전히 비어 보인다**
기본 브랜치인 `main`에 아직 커밋이 없어서 그렇습니다. 작업 브랜치를 PR로 `main`에 머지하거나,
Settings → Branches 에서 기본 브랜치를 그 브랜치로 바꾸면 됩니다.

**`Updates were rejected` (푸시 거부)**
원격에 내가 모르는 커밋이 있다는 뜻입니다.

```bash
git pull origin 브랜치명   # 합치고 나서
git push
```

**충돌(conflict)이 났다**
파일을 열면 `<<<<<<<`, `=======`, `>>>>>>>` 표시가 있습니다.
남길 내용만 남기고 표시를 지운 뒤:

```bash
git add 충돌난파일
git commit
```

혼자 판단이 어려우면 Claude에게 "충돌 해결해줘"라고 하면 됩니다.

**커밋을 잘못했다**

```bash
git reset --soft HEAD~1    # push 전이면 이걸로 되돌리기
git revert <커밋해시>       # 이미 push 했다면 되돌리는 커밋을 새로 쌓기
```

이미 push 한 커밋에는 `git reset --hard` + 강제 푸시를 쓰지 마세요.
같은 브랜치를 보고 있던 다른 작업본이 깨집니다.

**실수로 비밀번호/키를 커밋했다**
파일만 지우는 걸로는 부족합니다. **먼저 그 키를 발급처에서 폐기(revoke)** 하고 새로 발급받으세요.
그 다음 히스토리 정리를 하면 됩니다. 순서가 반대면 의미가 없습니다.

---

## 10. 활용 아이디어

- **문서 저장소** — 회의록, 학습 노트, 리서치 결과를 markdown으로 쌓아두고 Claude에게 정리·요약 요청
- **스크립트 창고** — 자주 쓰는 자동화 스크립트를 모아두고 어디서든 clone해서 사용
- **실험실** — 프로젝트별로 폴더를 나눠 아이디어를 빠르게 시험
- **작업 인수인계** — 클라우드 세션이 끝나도 브랜치에 남아 있으니, 다음 세션이 이어받아 작업

---

## 참고

- Claude Code on the web 공식 문서: https://code.claude.com/docs/en/claude-code-on-the-web
- 저장소: https://github.com/JSShin0331/claude_cloud
