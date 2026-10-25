# GitHub 작업 명령

2단계(원본 확보)와 9단계(반영)에서 쓴다. 명령은 bash 기준이다. PowerShell에서는 `$(...)` 대신 변수에 담아 쓴다.

## 1. 계정

`gh`에 계정이 여러 개 로그인되어 있을 수 있다. 개인 계정과 회사 계정이 함께 있으면, 원본은 회사 계정으로만 보이고 새 repo는 개인 계정에 만들어야 할 수 있다.

```bash
gh auth status                       # 로그인된 계정과 활성 계정
gh api user --jq '.login, .name, .email'   # 활성 계정 정보 (본인 커밋 식별에도 쓴다)
```

- **읽기**: 활성 계정으로 `gh repo view <owner>/<repo>`가 실패하면, 다른 로그인 계정에서 보이는지 확인한다. 계정을 바꿔야 하면 사용자에게 먼저 알린다.
- **쓰기**: push와 repo 생성은 활성 계정으로 실행된다. git의 자격 증명도 `gh auth git-credential`을 거치므로 활성 계정을 따른다. 쓰기 직전에 활성 계정이 의도한 계정인지 다시 확인한다.
- **전환과 복귀**:
  ```bash
  gh auth switch --hostname github.com --user <login>
  # ... 작업 ...
  gh auth switch --hostname github.com --user <원래 login>
  ```
  전환은 이 컴퓨터의 다른 작업에도 영향을 준다. 그래서 바꾸기 전에 알리고, 끝나면 되돌리고, 되돌린 사실을 보고한다.
- **회사 org에 공개 repo가 생기는 사고를 막는다.** `gh repo create`에는 항상 `<owner>/<name>`을 명시한다. owner가 사용자가 고른 계정과 같은지 실행 전에 확인한다.

## 2. 원본 확보

```bash
gh repo clone <owner>/<repo> <작업 폴더>/source     # 전체 이력 (shallow 금지)
git -C <작업 폴더>/source rev-parse HEAD           # analyzed_commit
gh repo view <owner>/<repo> --json visibility,defaultBranchRef \
  --jq '.visibility, .defaultBranchRef.name'
```

비공개 모드에서는 clone 직후 push 주소를 막는다.

```bash
git -C <작업 폴더>/source remote set-url --push origin no-push
git -C <작업 폴더>/source remote -v    # (push) 줄이 no-push인지 확인
```

공개 모드에서는 push 권한을 확인한다.

```bash
gh api repos/<owner>/<repo> --jq .permissions.push    # true여야 진행
```

`false`면 멈추고 묻는다. 선택지는 두 가지다. 소유자에게 권한을 받거나, 비공개 모드처럼 문서 전용 새 repo를 만들고 원본 링크를 다는 것이다. 이 결정은 사용자가 한다.

## 3. 공개 모드 반영

```bash
cd <작업 폴더>/source
git status --short                       # 바뀐 파일 확인 (README.md, docs/...)
git add README.md docs/
git commit -m "docs: 포트폴리오 README와 마크맵 추가"
git push origin <기본 브랜치>
```

- `git add -A`를 쓰지 않는다. 이 스킬이 만든 파일만 올린다.
- push가 거부되면(원격에 새 커밋이 있음) `git pull --rebase`로 맞춘 뒤 다시 push한다. 충돌이 나면 멈추고 알린다.

## 4. 비공개 모드: 새 repo 만들기

```bash
gh repo view <계정>/<새 이름> --json name 2>/dev/null && echo "이미 있음"   # 있으면 멈추고 묻는다
cd <작업 폴더>/showcase
git init -b main
git add README.md docs/
git commit -m "docs: 프로젝트 소개 문서와 마크맵"
gh repo create <계정>/<새 이름> --public --description "<한 줄 소개>" --source . --remote origin --push
```

- `showcase/`는 빈 폴더에서 시작한다. 원본을 clone하거나 fork해서 파일을 지우는 방식은 쓰지 않는다. 지운 파일도 커밋 이력에 남기 때문이다.
- 기본은 `--public`이다. 사용자가 private을 원한다고 말한 경우만 바꾼다. 다만 무료 플랜에서는 private repo의 Pages를 켤 수 없다고 알린다.

## 5. GitHub Pages

마크맵은 기본 브랜치의 `/docs` 폴더를 Pages로 서빙한다. `docs/`가 사이트 루트이므로 마크맵 URL은 `<Pages URL>markmap/process.html`과 `structure.html`이다(`/docs`는 URL에 들어가지 않는다). 예전 실행으로 만든 repo는 `interviewer.html`, `onboarding.html`을 쓴다. 이름을 바꾸면 공개된 링크가 끊기므로 사용자에게 먼저 묻고, 바꿀 때는 README 링크와 `docs/markmap/`의 파일을 함께 바꾼다.

**예상 URL** (README에 먼저 쓰는 값): `https://<owner 소문자>.github.io/<repo>/`. repo 이름이 `<owner>.github.io`이면 `https://<owner>.github.io/`다.

### 상태 확인

```bash
gh api repos/<owner>/<repo>/pages --jq '.html_url, .source.branch, .source.path, .build_type'
```

| 결과 | 처리 |
|---|---|
| 404 (Pages 꺼짐) | push 뒤에 켠다 |
| 기본 브랜치 + `/docs` | 그대로 쓴다. `docs/markmap/`만 추가한다 |
| 다른 브랜치, `/`, 또는 `build_type: workflow` | 기존 사이트가 있다. 바꾸지 말고, 어디에 두면 될지 사용자에게 묻는다 |

### 켜기 (push 뒤)

```bash
echo '{"source":{"branch":"<기본 브랜치>","path":"/docs"}}' \
  | gh api -X POST repos/<owner>/<repo>/pages --input -
gh api repos/<owner>/<repo>/pages --jq .html_url    # 실제 URL
```

- 실패하면 메시지를 그대로 보고한다. private repo에서 요금제 때문에 실패했다면 공개 설정을 바꾸지 말고 선택지를 알린다. 선택지는 공개로 전환하기, 유료 플랜 쓰기, 마크맵 없이 두기다. 마크맵 없이 두기로 하면 README의 `maps` 섹션은 마커만 남기고 비운다. 동작하지 않는 링크를 남기지 않기 위해서다.
- 실제 URL이 예상 URL과 다르면(커스텀 도메인 등) README의 마크맵 링크를 고쳐 다시 커밋하고 push한다.

### 빌드와 응답 확인

```bash
gh api repos/<owner>/<repo>/pages/builds/latest --jq '.status, .error.message'
# built가 될 때까지 수십 초 간격으로 다시 확인한다. errored면 메시지를 보고한다.
curl -s -o /dev/null -w "%{http_code}\n" <Pages URL>markmap/process.html
curl -s -o /dev/null -w "%{http_code}\n" <Pages URL>markmap/structure.html
```

두 URL 모두 200이어야 완료다. 처음 켠 직후에는 몇 분 동안 404일 수 있다. 빌드가 `built`인데도 404가 계속되면 보고한다.

## 6. 영상 관련 GitHub 제약 (반영 모드 참고)

영상을 어떻게 넣을지는 반영하는 에이전트가 판단한다. 판단 재료는 다음과 같다.

| 방식 | 제약 |
|---|---|
| README 편집기에 끌어다 놓기(첨부) | 웹 화면에서만 가능하다. CLI로는 못 한다. `.mp4`·`.mov`·`.webm`을 지원한다. 영상 크기는 무료 플랜 repo 10MB, 유료 플랜 repo 100MB까지다 |
| repo에 영상 파일 커밋 | 50MB를 넘으면 경고가 나고, 100MB를 넘으면 push가 거부된다 |
| YouTube 등 외부 링크 | 크기 제약은 없다. README 안에서는 썸네일 이미지와 링크로만 보인다 |

실행 영상의 썸네일이나 스크린샷은 마크맵 사본이 아니므로 1번 규칙과 충돌하지 않는다.
