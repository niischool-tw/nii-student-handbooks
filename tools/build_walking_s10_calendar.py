#!/usr/bin/env python3
"""重排新版型手冊（walking-s10/、running-s9/、flying-s8/）的月曆：四個月一頁列完。

    python3 tools/build_walking_s10_calendar.py

改寫各手冊 index.html 裡 …-CAL:START ～ …-CAL:END 之間的內容，重跑結果一樣。
每種課各上 12 次；停課以「天」計算，哪一天停課，那天的課就順延到下一個同星期的日子。
新學期只要改下面「學期設定」。
"""
import calendar
import datetime as dt
import re
import sys
from pathlib import Path

# ── 學期設定 ──
START, END = dt.date(2026, 12, 21), dt.date(2027, 3, 28)
BREAKS = [(dt.date(2026, 12, 28), dt.date(2027, 1, 3)),
          (dt.date(2027, 2, 4), dt.date(2027, 2, 10))]
MONTHS = [(2026, 12), (2027, 1), (2027, 2), (2027, 3)]
WEEKS = 12

ROOT = Path(__file__).resolve().parent.parent
# 資料夾 → (標記, 第一週的週次, {星期幾: 種類})；星期一是 0，沒列到的星期沒有課
BOOKS = {
    'walking-s10': ('S10', 1, {0: 'gr', 1: 'hw', 2: 'sp', 3: 'sp', 4: 'sp', 5: 'sp', 6: 'sp'}),
    'running-s9': ('S9', 13, {0: 'gr', 2: 'hw', 3: 'sp', 4: 'sp', 5: 'sp', 6: 'sp'}),
    'flying-s8': ('S8', 25, {1: 'gr', 3: 'sp', 4: 'sp', 5: 'sp', 6: 'sp'}),
}
LABEL = {'gr': '文法課', 'hw': '作業時間', 'sp': '口說課', 'off': '停課'}


def off(d):
    return any(a <= d <= b for a, b in BREAKS)


def schedule(first, kinds):
    """每一天 → (種類, 第幾週)；每個星期幾各自往下數，停課日不佔週次。"""
    out, count = {}, dict.fromkeys(kinds, 0)
    d = START
    while d <= END:
        w = d.weekday()
        if off(d):
            out[d] = ('off', None)
        elif w in kinds:
            count[w] += 1
            out[d] = (kinds[w], first + count[w] - 1)
        d += dt.timedelta(1)
    if set(count.values()) != {WEEKS}:
        sys.exit(f'每個星期幾應該各上 {WEEKS} 次，實際 {count}，請檢查學期設定')
    return out


def month(y, m, sch):
    rows = []
    for week in calendar.Calendar().monthdatescalendar(y, m):
        days = [d for d in week if d.month == m]
        nos = sorted({sch[d][1] for d in days if d in sch and sch[d][1]})
        if len(nos) > 1:
            sys.exit(f'{days[0]} 那一週出現兩個週次 {nos}')
        cells = [f'<b>{"W%d" % nos[0] if nos else ""}</b>']
        for d in week:
            if d.month != m:
                cells.append('<span></span>')
            elif d in sch:
                k = sch[d][0]
                cells.append(f'<span class="{k}" title="{LABEL[k]}">{d.day}</span>')
            else:
                cells.append(f'<span>{d.day}</span>')
        rows.append(''.join(cells))
    head = '<b></b>' + ''.join(f'<i>{c}</i>' for c in '一二三四五六日')
    return f'<section class="mo"><h3>{y} 年 {m} 月</h3><div>{head}{"".join(rows)}</div></section>'


for folder, (tag, first, kinds) in BOOKS.items():
    file = ROOT / folder / 'index.html'
    sch = schedule(first, kinds)
    html = '<div class="year">\n' + '\n'.join(month(y, m, sch) for y, m in MONTHS) + '\n</div>'
    new, n = re.subn(rf'(<!-- {tag}-CAL:START -->).*?(<!-- {tag}-CAL:END -->)',
                     lambda x: f'{x[1]}\n{html}\n{x[2]}', file.read_text(encoding='utf-8'), flags=re.S)
    if n != 1:
        sys.exit(f'{folder}：找不到 {tag}-CAL 標記')
    file.write_text(new, encoding='utf-8')
    print(f'✅ {folder}：{START}～{END}，每種課 {WEEKS} 次；停課 {sum(off(d) for d in sch)} 天')
