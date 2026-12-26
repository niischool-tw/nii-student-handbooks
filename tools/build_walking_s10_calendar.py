#!/usr/bin/env python3
"""重排 S10 起步班手冊（walking-s10/）的月曆：四個月一頁列完。

    python3 tools/build_walking_s10_calendar.py

改寫 walking-s10/index.html 裡 S10-CAL:START ～ S10-CAL:END 之間的內容，重跑結果一樣。
規則：每週一文法課、週二作業時間、週三～週日口說課，每種課各上 12 次；
停課以「天」計算，哪一天停課，那天的課就順延到下一個同星期的日子。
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

FILE = Path(__file__).resolve().parent.parent / 'walking-s10' / 'index.html'
KIND = {0: 'gr', 1: 'hw'}   # 其餘星期是口說課 sp
LABEL = {'gr': '文法課', 'hw': '作業時間', 'sp': '口說課', 'off': '停課'}


def off(d):
    return any(a <= d <= b for a, b in BREAKS)


def schedule():
    """每一天 → (種類, 第幾週)；每個星期幾各自往下數，停課日不佔週次。"""
    out, count = {}, [0] * 7
    d = START
    while d <= END:
        if off(d):
            out[d] = ('off', None)
        else:
            w = d.weekday()
            count[w] += 1
            out[d] = (KIND.get(w, 'sp'), count[w])
        d += dt.timedelta(1)
    if count != [WEEKS] * 7:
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


sch = schedule()
html = '<div class="year">\n' + '\n'.join(month(y, m, sch) for y, m in MONTHS) + '\n</div>'
src = FILE.read_text(encoding='utf-8')
new, n = re.subn(r'(<!-- S10-CAL:START -->).*?(<!-- S10-CAL:END -->)',
                 lambda x: f'{x[1]}\n{html}\n{x[2]}', src, flags=re.S)
if n != 1:
    sys.exit('找不到 S10-CAL 標記')
FILE.write_text(new, encoding='utf-8')
print(f'✅ {START}～{END}，每種課 {WEEKS} 次；停課 {sum(off(d) for d in sch)} 天')
