#!/usr/bin/env python3
"""重排語感練功坊手冊（gokan/）的行事曆。

語感的行事曆跟起步系列不同：沒有固定班別，而是「按月預約」。

規則（2027 版，Eli 2026-12-18 改成每月 20 號公告班表並開放選課；原本是 15 號 20:00）
------------------------------------------------------
- 每個月 20 號公告下個月的班表，並開放「下一個月」整個月的選課。
  例：1/20 開放 2 月的課。2027 年 1 月例外：沿用舊制，2026/12/21 開放。
- 停課整段不上課，月曆上標紅底。
- 每週五 10:00 公開下一週的預告與預習影片（寫在頁面說明，月曆不標）。

怎麼跑
------
    python3 tools/build_gokan_calendar.py

會改寫 gokan/ 和 gokan-original/ 兩份 index.html 裡兩段標記之間的內容：
    <!-- GOKAN-CAL:START --> ... <!-- GOKAN-CAL:END -->        全年月曆（12 個月一頁列完）
    <!-- GOKAN-KEY:START --> ... <!-- GOKAN-KEY:END -->        「重要日期」頁的停課日期
跑幾次結果都一樣，不會疊加。跑完會印出每個選課日與停課，並自動驗證。

新年度要改哪裡
--------------
只動下面「年度設定」這一區。
"""
import datetime as dt
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# 兩個版本共用同一份年度設定：自由週新制版、原方案適用版
HTMLS = [ROOT / 'gokan' / 'index.html', ROOT / 'gokan-original' / 'index.html']

# ── 年度設定 ────────────────────────────────────────────
YEAR = 2027
SELECT_DAY = 20          # 每月幾號公告班表並開放選課
SELECT_TIME = ''         # 開放時間；Eli 2026-12-18 沒有指定幾點，留空就不顯示（要顯示就填 '20:00'）
TIME_SP = f' {SELECT_TIME} ' if SELECT_TIME else ''
# 開放 1 月選課的日子：2027 是交接年，沿用舊制的 2026/12/21（Eli 2026-11-17）
JAN_SELECT = dt.date(2026, 12, 21)
# 停課日顯示的字（Eli 2026-12-23 指定，不寫「休假」）
CLOSED = '泥日停課'
# 停課（含頭含尾）。名稱和日期列在「重要日期」頁
# 來源：Drive「課程_日文讀書會_工作時程」→「課程時程表」分頁，標紅色的停課日
#（Eli 2026-11-17 指定）。端午、中秋、國慶等單日國定假日照常上課。
HOLIDAYS = [
    (dt.date(2026, 12, 28), dt.date(2027, 1, 3), '2026–2027 跨年'),
    (dt.date(2027, 2, 4), dt.date(2027, 2, 10), '春節'),
    (dt.date(2027, 4, 1), dt.date(2027, 4, 7), '清明'),
    (dt.date(2027, 12, 27), dt.date(2028, 1, 2), '2027–2028 跨年'),
]
# ────────────────────────────────────────────────────────

WD_ZH = '一二三四五六日'


def holiday_of(d):
    for a, b, name in HOLIDAYS:
        if a <= d <= b:
            return name
    return None


def next_month(d):
    return (d.month % 12) + 1


def select_days():
    """回傳選課日清單：前一年 12 月那次（開放 1 月）＋今年 1～12 月。"""
    days = [JAN_SELECT]
    days += [dt.date(YEAR, m, SELECT_DAY) for m in range(1, 13)]
    return days


def mini_month(month):
    """全年一頁用的小月曆：停課日標紅底，開放選課日標橘黃底。"""
    first = dt.date(YEAR, month, 1)
    out = [f'<i>{w}</i>' for w in WD_ZH]
    d = first
    while d.month == month:
        cls = 'sel' if d.day == SELECT_DAY else 'off' if holiday_of(d) else ''
        col = f' style="grid-column:{d.weekday() + 1}"' if d.day == 1 else ''
        out.append(f'<span{" class=" + chr(34) + cls + chr(34) if cls else ""}{col}>{d.day}</span>')
        d += dt.timedelta(days=1)
    return f'<section class="mo"><h3>{month} 月</h3><div>{"".join(out)}</div></section>'


def fmt(d):
    return (f'{d.year}/' if d.year != YEAR else '') + f'{d.month}/{d.day}（{WD_ZH[d.weekday()]}）'


def key_block():
    def short(d, cross):  # 跨年度的兩天都寫年份，其他只寫月日
        return (f'{d.year}/' if cross else '') + f'{d.month}/{d.day}'
    cards = '\n'.join(
        f'<div class="card r"><h3>{name}停課</h3><span class="big" style="font-size:clamp(1em,5.2vw,1.7em)">{short(a, a.year != b.year)} – {short(b, a.year != b.year)}</span>'
        f'<p>週{WD_ZH[a.weekday()]}到週{WD_ZH[b.weekday()]}，{(b - a).days + 1} 天不上課</p></div>'
        for a, b, name in HOLIDAYS)
    return (f'<div class="cards two">\n{cards}\n</div>\n'
            f'<p class="tip">{TIME_SP.strip()}例：1/{SELECT_DAY} 開放 2 月的課。{YEAR} 年 1 月的課比較早，{fmt(JAN_SELECT)}就開放了。</p>')


def replace(src, tag, body):
    pat = re.compile(rf'(<!-- {tag}:START -->\n).*?(<!-- {tag}:END -->)', re.S)
    if not pat.search(src):
        sys.exit(f'❌ 找不到 <!-- {tag}:START/END --> 標記')
    return pat.sub(lambda m: m.group(1) + body + '\n' + m.group(2), src)


def verify(src):
    errs = []
    if src.count('class="mo"') != 12:
        errs.append('月曆不是 12 個月')
    if len(re.findall('<span class="sel"', src)) != 13:   # 12 個月＋圖例
        errs.append('開放選課日不是每月一天')
    days = {a + dt.timedelta(days=i) for a, b, _ in HOLIDAYS for i in range((b - a).days + 1)}
    want = sum(d.year == YEAR and d.day != SELECT_DAY for d in days) + 1   # ＋圖例
    got = len(re.findall(r'<span class="off"', src))
    if got != want:
        errs.append(f'停課日應有 {want} 格，實際 {got}')
    return errs


def main():
    sel = select_days()
    months = '<div class="year">\n' + '\n'.join(mini_month(m) for m in range(1, 13)) + '\n</div>'
    errs = []
    for html in HTMLS:
        src = replace(html.read_text(encoding='utf-8'), 'GOKAN-CAL', months)
        src = replace(src, 'GOKAN-KEY', key_block())
        html.write_text(src, encoding='utf-8')
        errs += [f'{html.parent.name}：{e}' for e in verify(src)]

    print(f'{YEAR} 語感練功坊行事曆｜每月 {SELECT_DAY} 號{TIME_SP}公告班表並開放下個月選課')
    for d in sel:
        warn = f'　⚠️ 落在{holiday_of(d)}' if holiday_of(d) else ''
        print(f'  選課　{d}（{WD_ZH[d.weekday()]}）→ {next_month(d)} 月{warn}')
    for a, b, name in HOLIDAYS:
        print(f'  停課　{name}　{a} – {b}')
    if errs:
        print('\n'.join('❌ ' + e for e in errs))
        sys.exit(1)
    print('🎉 全部驗證通過')


if __name__ == '__main__':
    main()
