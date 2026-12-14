#!/usr/bin/env python3
"""평일 작업 1개를 고른다 (v25, 2026-12-02).

    python3 tools/daily_pick.py                         # 오늘 할 작업 1개 + 다음 후보
    python3 tools/daily_pick.py --done T03 --note "글 291 발행"
    python3 tools/daily_pick.py --block T05 --note "원인 미확인, 수정 안 함"
    python3 tools/daily_pick.py --add '{"id":"T20","priority":1,"title":"...","target":186,"ready":[],"do":"..."}'

규칙: status=todo이고 준비 조건(ready)을 모두 만족한 작업 중 priority가 가장 작은 것, 같으면 파일에서 위쪽.
P1·P5 작업의 대상 글(숫자 target)은 enhance-log 마지막 기록 뒤 14일이 지나야 한다(진단만 하는 작업도 같은 글 연속 수정 방지를 위해 적용).
오늘 이미 done 처리한 작업이 있으면 "오늘 작업 완료"를 출력한다(하루 1개).
"""
from __future__ import annotations
import datetime as dt, glob, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
QUEUE = os.path.join(HERE, 'plan-queue.json')
LOG = os.path.join(ROOT, 'enhance-log.json')
MEMOS = os.path.join(ROOT, 'memos')
COOLDOWN = 14
NAMES = {0: 'P0 사고', 1: 'P1 방어', 2: 'P2 검색형', 3: 'P3 전문형', 4: 'P4 외부', 5: 'P5 보강'}


def today() -> dt.date:
    return dt.datetime.now(dt.timezone(dt.timedelta(hours=9))).date()


def load(p, default):
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else default


def save_queue(q):
    json.dump(q, open(QUEUE, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)


def memo_ready(key):
    for f in sorted(glob.glob(os.path.join(MEMOS, f'*{key}*.md'))):
        if f.endswith('-used.md'):
            continue
        lines = open(f, encoding='utf-8').read().splitlines()
        answered = sum(1 for l in lines if l.strip().startswith('답:') and l.strip()[2:].strip())
        if answered >= 2:
            return True, os.path.basename(f)
    return False, None


def last_enhance(pid):
    dates = [x.get('date') for x in load(LOG, {'log': []})['log'] if x.get('id') == pid and x.get('date')]
    return dt.date.fromisoformat(max(dates)) if dates else None


def blockers(t):
    out, extra = [], {}
    for r in t.get('ready', []):
        kind, _, val = r.partition(':')
        if kind == 'memo':
            ok, f = memo_ready(val)
            if ok:
                extra['memo'] = f
            else:
                out.append(f'메모 답 없음({val})')
        elif kind == 'after':
            if today() < dt.date.fromisoformat(val):
                out.append(f'{val} 이후')
        elif kind == 'cooldown':
            d = last_enhance(int(val))
            if d and (today() - d).days < COOLDOWN:
                out.append(f'{val} 수정 후 {COOLDOWN}일 대기({d})')
    if t.get('priority') in (1, 5) and isinstance(t.get('target'), int):
        d = last_enhance(t['target'])
        if d and (today() - d).days < COOLDOWN:
            out.append(f"글 {t['target']} 최근 수정 {d}")
    return out, extra


def main():
    q = load(QUEUE, {'tasks': []})
    args = sys.argv[1:]
    note = args[args.index('--note') + 1] if '--note' in args else ''
    for flag, status in (('--done', 'done'), ('--block', 'blocked')):
        if flag in args:
            tid = args[args.index(flag) + 1]
            for t in q['tasks']:
                if t['id'] == tid:
                    t['status'] = status
                    t['closed'] = today().isoformat()
                    if note:
                        t['result'] = note
                    save_queue(q)
                    print(f'{tid} → {status}')
                    return
            sys.exit(f'{tid} 없음')
    if '--add' in args:
        t = json.loads(args[args.index('--add') + 1])
        t.setdefault('status', 'todo'); t.setdefault('ready', [])
        q['tasks'].append(t); save_queue(q); print('추가', t['id']); return

    done_today = [t for t in q['tasks'] if t.get('status') == 'done' and t.get('closed') == today().isoformat() and not t.get('light')]
    if done_today and '--force' not in args:
        print('오늘 작업 완료:', ', '.join(f"{t['id']} {t['title']}" for t in done_today))
        return
    ready, waiting = [], []
    for i, t in enumerate(q['tasks']):
        if t.get('status') != 'todo':
            continue
        b, extra = blockers(t)
        (waiting if b else ready).append((t.get('priority', 9), i, t, b, extra))
    ready.sort(key=lambda x: (x[0], x[1]))
    main_ = [r for r in ready if not r[2].get('light')]
    light = [r for r in ready if r[2].get('light')]
    if not main_:
        print('▶ 오늘의 주 작업 없음 → 발행하지 않고 데이터 수집·질문지만 한다')
    else:
        p, _, t, _, extra = main_[0]
        print(f"▶ 오늘의 작업: {t['id']} [{NAMES.get(p, p)}] {t['title']}")
        print(f"   대상: {t.get('target')}  {('메모: ' + extra['memo']) if extra.get('memo') else ''}")
        print(f"   할 일: {t.get('do', '')}")
    if light:
        p, _, t, _, _ = light[0]
        print(f"▶ 함께 할 가벼운 작업(진단만): {t['id']} [{NAMES.get(p, p)}] {t['title']}")
        print(f"   할 일: {t.get('do', '')}")
    for p, _, t, _, extra in (main_[1:3] + light[1:3]):
        print(f"   다음 후보: {t['id']} [{NAMES.get(p, p)}] {t['title']}")
    for p, _, t, b, _ in sorted(waiting, key=lambda x: (x[0], x[1]))[:6]:
        print(f"   대기: {t['id']} [{NAMES.get(p, p)}] {t['title']} - {', '.join(b)}")


if __name__ == '__main__':
    main()
