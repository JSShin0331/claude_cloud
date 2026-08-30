# claude_cloud

Claude Code(웹 · 클라우드 세션)와 연결해서 쓰는 개인 작업 저장소입니다.
브라우저나 모바일에서 Claude에게 일을 시키면, 그 결과물이 이 저장소의 브랜치로 올라옵니다.

## 이 저장소가 필요한 이유

Claude Code 클라우드 세션은 **일회용 컨테이너**에서 돌아갑니다.

- 세션이 시작될 때 이 저장소를 새로 `clone` 합니다.
- 세션이 끝나거나 일정 시간 놀고 있으면 컨테이너는 회수됩니다.
- 그래서 **`push` 한 것만 남습니다.** 커밋하지 않은 파일은 전부 사라집니다.

이 저장소는 그 "남기는 곳"입니다. 작업 공간이자, 결과물 보관소이고, 다음 세션이 이어받는 기억 장치입니다.

## 빠른 시작

> git을 처음 쓴다면 [설치 안내](docs/git-guide.md#4-설치--내-컴퓨터에-준비하기-아주-쉽게)부터 보세요. 브라우저로만 쓸 거면 설치할 게 없습니다.

```bash
# 1. 내 PC로 가져오기
git clone https://github.com/JSShin0331/claude_cloud.git
cd claude_cloud

# 2. 작업용 브랜치 만들기
git switch -c feature/my-work

# 3. 작업하고 저장
git add .
git commit -m "무엇을 왜 바꿨는지"
git push -u origin feature/my-work
```

## 문서

- [docs/git-guide.md](docs/git-guide.md) — 이 저장소 활용법 전체 가이드 (설치, 작업 흐름, 브랜치 규칙, 명령어, 문제 해결)
- [CLAUDE.md](CLAUDE.md) — Claude에게 적용되는 규칙. 설명 방식이 마음에 안 들면 여기를 고치세요

## 구조

```
claude_cloud/
├── README.md          # 지금 보는 문서
├── CLAUDE.md          # Claude가 매번 읽는 규칙 (설명 방식, 작업 방식)
├── .gitignore         # 커밋에서 제외할 파일 규칙
└── docs/
    └── git-guide.md   # 상세 활용 가이드
```

프로젝트가 늘어나면 최상위에 폴더를 하나씩 파서 나눠 쓰면 됩니다.
