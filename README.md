# claude-code-blog-ops

1인 블로그 운영을 Claude Code로 굴리는 폴더 구조 예시입니다.
글을 대신 써 주는 도구가 아니라, "오늘 무엇을 할지 고르고, 규칙을 지키게 하고, 기록을 남기는" 틀입니다.

실제로 쓰는 운영 폴더에서 로그인 정보, 회사 정보, 블로그 원고를 빼고 구조만 옮겼습니다.
자세한 사용기는 블로그에 정리하고 있습니다.

- Claude Code 10개월 실사용 기록: https://mashroom.tistory.com/272?utm_source=github&utm_medium=community&utm_campaign=post272
- 클로드 코드 처음 하루 순서: https://mashroom.tistory.com/291?utm_source=github&utm_medium=community&utm_campaign=post291
- CLAUDE.md 작성법 (60줄짜리 실제 파일): https://mashroom.tistory.com/292?utm_source=github&utm_medium=community&utm_campaign=post292
- 클로드 코드 설치 방법: https://mashroom.tistory.com/275?utm_source=github&utm_medium=community&utm_campaign=post275

## 왜 이런 구조인가

블로그 작업을 AI에게 맡기면 두 가지가 자주 생깁니다.

1. 매일 "오늘 뭐 하지"를 새로 정하다 보니 하루에 두 편을 쓰거나, 같은 글을 며칠 연속 고칩니다.
2. 대화가 바뀌면 지난번에 정한 규칙을 잊습니다.

그래서 판단을 대화가 아니라 파일에 둡니다.

| 무엇을 | 어디에 |
|---|---|
| 지켜야 할 규칙, 먼저 읽을 문서 | `CLAUDE.md` |
| 오늘 할 작업 1개 | `tools/plan-queue.json` + `tools/daily_pick.py` |
| 반복 절차 | `.claude/commands/daily.md`, `.claude/skills/` |
| 운영자 경험 | `memos/` (운영자가 `답:`을 채운 것만 글에 씀) |

## 폴더 구조

```
.
├── CLAUDE.md                     # 규칙과 "먼저 읽을 것" 목록
├── .claude/
│   ├── commands/daily.md         # /daily : 평일 작업 1개
│   └── skills/blog-publish/      # 발행 절차 스킬
├── tools/
│   ├── daily_pick.py             # 대기열에서 오늘 작업 1개 고르기
│   ├── plan-queue.json           # 작업 대기열 (우선순위, 준비 조건)
│   └── defense-list.json         # 검색 유입을 지켜야 할 글과 규칙
├── memos/                        # 운영자 질문지 (Q / 답:)
├── project-docs/                 # 월간 운영 계획, 주간 리포트
└── blog-YYYY-MM-DD/              # 그날 쓴 글 원본, 이미지, 경쟁 분석
```

이 저장소의 `examples/`에는 위 파일 중 공개해도 되는 것만 들어 있습니다.

## 하루 흐름

```
예약 작업(평일 아침)
  → CLAUDE.md 읽기
  → /daily 절차 실행
      → python3 tools/daily_pick.py      # 오늘 작업 1개
      → 작업 유형별 처리 (방어 / 신규 / 보강 / 외부 원고)
      → python3 tools/daily_pick.py --done T07 --note "결과 한 줄"
  → 다음 글에 쓸 질문지를 memos/에 1개 만들기
  → 최종 보고
```

`daily_pick.py`의 규칙은 단순합니다.

- `status`가 `todo`이고 준비 조건(`ready`)을 다 만족한 작업 중 `priority`가 가장 작은 것 1개
- 오늘 이미 끝낸 작업이 있으면 "오늘 작업 완료"만 출력 (하루 2편 방지)
- 기존 글을 고치는 작업은 그 글의 마지막 수정 뒤 14일이 지나야 고름

준비 조건 예시:

| 조건 | 뜻 |
|---|---|
| `memo:cc-pricing` | `memos/`에 그 주제 질문지의 `답:`이 2개 이상 채워짐 |
| `after:2026-12-14` | 그 날짜 이후 |
| `cooldown:286` | 글 286의 마지막 수정 뒤 14일 지남 |

## 규칙 몇 가지 (CLAUDE.md에서)

- 수치와 경험을 지어내지 않는다. 체험담은 `memos/`의 운영자 답만, 말한 그대로 쓴다.
- 검색 유입이 있는 글은 근거 있는 수정만, 한 번에 1편 1가지, 같은 글 14일 재수정 금지.
- 로그인, 비밀번호, 인증 코드가 나오면 입력하지 않고 멈춘 뒤 보고한다.
- 커뮤니티 게시, 저장소 푸시, 이메일 발송은 운영자 승인 뒤에만 한다.

## examples/ 쓰는 법

```bash
cp -r examples/.claude examples/CLAUDE.md examples/tools examples/memos 내-블로그-폴더/
cd 내-블로그-폴더
cp tools/plan-queue.example.json tools/plan-queue.json   # 예시 대기열을 실제 이름으로
python3 tools/daily_pick.py
```

- `tools/plan-queue.example.json`을 `tools/plan-queue.json`으로 바꾸고 작업을 채웁니다.
- `CLAUDE.md`의 블로그 주소, 카테고리, 금지 규칙을 자기 것으로 바꿉니다.
- 발행 단계(블로그 에디터 조작)는 블로그 플랫폼마다 달라 이 저장소에 넣지 않았습니다.

## 넣지 않은 것

- 블로그 계정, API 키, `.env`
- 블로그 원고와 방문 수치
- 플랫폼 에디터를 직접 조작하는 스크립트

## 라이선스

MIT. `LICENSE` 파일 참고.
