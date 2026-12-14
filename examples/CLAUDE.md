# 블로그 운영 폴더 (Claude Code용)

이 폴더는 블로그 운영 작업 폴더다. 한국어로 작업하고 한국어로 보고한다. 결론 먼저, 짧게.

## 블로그
| 블로그 | 주소 | 스킬 |
|---|---|---|
| (내 블로그 이름) | https://example.tistory.com | `.claude/skills/blog-publish` |

## 먼저 읽을 것
1. `project-docs/operation-plan.md` - 이번 달 운영 전략, KPI, 주차 계획. **가장 최신 기준**
2. `project-docs/topic-direction.md` - 주제 방향, 검색 수요
3. `README.md` - 폴더 구조와 위치·이름 변경 금지 파일

규칙이 서로 다르면 우선순위: 운영자의 최신 지시 > `.claude/commands/daily.md` > `project-docs/operation-plan.md` > 스킬 본문.

## 자주 하는 일 (슬래시 명령)
- `/daily` - 평일 작업 1개. `python3 tools/daily_pick.py`가 오늘 작업을 고른다
- `/weekly` - 주간 성과 평가와 대기열 수정 (금요일)

## 핵심 파일
| 파일 | 역할 |
|---|---|
| `tools/plan-queue.json` + `tools/daily_pick.py` | 작업 대기열과 오늘 작업 선택 (`--done ID --note` / `--block` / `--add`) |
| `tools/defense-list.json` | 검색 유입을 지킬 글, 기준값, 판정일 |
| `blog-topic-history.json` | 발행·보강 기록 (수정 전 `_backup/`에 사본) |
| `memos/` | 운영자 경험 질문지. `답:`이 채워진 것만 글에 쓴다 |

## 우선순위
P0 사고 > P1 방어 > P2 신규 검색 유입형 > P3 신규 실사용 전문형 > P4 외부 유입 원고 > P5 기존 글 보강.

## 절대 규칙
- 수치·경험을 지어내지 않는다. 체험담은 `memos/`의 운영자 답만, 말한 그대로. AI가 써 본 것처럼 쓰지 않는다.
- 방어 글: 근거 있는 수정만, 한 번에 1편 1가지, 같은 글 14일 재수정 금지, 이미 노출되는 검색어를 제목에서 빼지 않는다.
- 회사 이름·서비스 분야·내부 구성은 글에 쓰지 않는다.
- 비밀번호·인증 코드는 대신 입력하지 않는다. 로그인이 필요하면 멈추고 운영자에게 알린다.
- `.env`, 키, 비밀번호 파일은 읽거나 커밋하지 않는다.
- 커뮤니티 게시, 저장소 생성·푸시, 이메일 발송은 운영자 승인 뒤에만.
- `README.md`의 "위치·이름 변경 금지" 파일은 옮기거나 이름을 바꾸지 않는다.
