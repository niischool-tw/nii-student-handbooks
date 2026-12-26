# tools

## build_calendar.py — 重排三份手冊的行事曆

新學期要換行事曆時用這支。它會重新產生 `walking/` `running/` `flying/`
三份手冊裡的**行事曆頁**與**「📆 口說課時段」表**，跑完自動驗證每一格。

### 怎麼跑

在專案根目錄執行：

```
python3 tools/build_calendar.py
```

輸出長這樣：

```
學期 2026-09-14 – 2026-12-20｜停課 2 段｜上課 12 週｜月曆 4 頁

✅ walking: 147 格｜文法課週一｜口說每週 12 堂 × 12 = 144 堂
✅ running: 147 格｜文法課週二｜口說每週 9 堂 × 12 = 108 堂
✅ flying: 147 格｜文法課週二｜口說每週 9 堂 × 12 = 108 堂

🎉 全部驗證通過
```

看到「🎉 全部驗證通過」就完成了。跑幾次結果都一樣，不會疊加。

### 新學期要改哪裡

打開 `build_calendar.py`，只需要動最上面兩區：

**學期設定**

```python
START  = dt.date(2026, 9, 14)     # 學期第一天
END    = dt.date(2026, 12, 20)    # 學期最後一天
BREAKS = [                        # 停課區間（含頭含尾）
    (dt.date(2026, 9, 21),  dt.date(2026, 9, 27)),
    (dt.date(2026, 10, 5),  dt.date(2026, 10, 11)),
]
```

**各班設定**

```python
'walking': dict(
    grammar=MON,      # 文法課星期
    week0=0,          # 週次從 W1 開始（起跑班填 12＝W13，起飛班填 24＝W25）
    pre={dt.date(2026, 9, 7): (True, '⭐ 20:00 開課說明直播')},   # 開學前日程
    speak={THU: [EVE],                    # 口說課時段
           FRI: [AM, NOON, PM, EVE],
           SAT: [AM, NOON, EVE],
           SUN: [AM, NOON, PM, EVE]},
),
```

`AM / NOON / PM / EVE` 分別是午前班、正午班、午後班、晚間班，時間定義在
同一份檔案上方，要改上課時間也是改那裡。

### 它會自己處理的事

- 每天是星期幾（不會出現日期與星期對不上的錯誤）
- 週次編號，**自動跳過停課週**往下接
- 每頁月曆要 5 列還是 6 列
- 前後鄰月的日期（例如十月頁會帶出 9/28–9/30 與 11/1），淡化顯示並附上該天的課
- 跨年（十二月頁尾會正確接到隔年一月）
- 月曆頁數依學期橫跨的月份自動決定

### 常見狀況

**跑出「手冊有 N 頁行事曆，但學期橫跨 M 個月」**
新學期橫跨的月份數跟手冊現有的行事曆頁數不一樣。先在三份 `index.html`
裡手動增加或刪除行事曆 `<section>`，讓數量對上，再重跑。

**口說課時段還沒確定**
把該班的 `speak` 留成 `{}`，時段表會顯示紅字待填提示，行事曆也不會排
口說課。資料到齊後填上再跑一次即可。

**跑出 ❌**
訊息會指出是哪一天、哪裡對不上（例如「2026-10-03（週六）口說 [...] ≠ [...]」）。
此時檔案已經寫入，修正設定後重跑就會覆蓋回正確內容。

---

## build_gokan_calendar.py — 重排語感練功坊（gokan/）的行事曆

語感沒有固定班別，是「按月預約」：每月 20 號公告下個月班表並開放選課（2026-12-18 起；原本是 15 號 20:00）。
這支會同時重寫 `gokan/index.html`（自由週新制版）和 `gokan-original/index.html`（原方案適用版）的「重要日期」頁（停課日期）和「月曆」頁（12 個月一頁列完）。

```
python3 tools/build_gokan_calendar.py
```

新年度只改檔案最上面的「年度設定」：`YEAR`、選課日 `SELECT_DAY`、開放時間
`SELECT_TIME`、停課 `HOLIDAYS`。選課日落在停課中，跑完會印出 ⚠️ 提醒。

---

## build_for_teachify.py — 產生開課快手部署版

手冊在 repo 裡用相對路徑引用圖片（`assets/xxx.png`），本機預覽與 Cloudflare
Pages 靠這個。但**開課快手上沒有 assets 目錄**，直接把 repo 的檔案丟上去，
12 個圖片影片會全破。

這支腳本把 `assets/...` 換成 GitHub Pages 絕對網址，輸出到 `dist/teachify/`，
repo 本身不會被改到。

```
python3 tools/build_for_teachify.py --check
```

`--check` 會實際連線確認每個圖片影片都取得得到，**換過圖之後一定要加這個參數跑**。

### ⚠️ 圖片來源的依賴

圖片是 hot-link **`main` 分支**的 GitHub Pages，因為 Teachify MCP 目前缺
`storage:write` scope，圖片傳不進 Teachify 自己的 CDN。

換圖時**必須先讓新圖進 `main`**，只放在功能分支上，線上手冊會抓不到。

## build_walking_s10_calendar.py — 新版型手冊的月曆

`walking-s10/`、`running-s9/`、`flying-s8/` 三本共用。改檔案裡的「學期設定」（日期、停課、每本的上課星期與起始週次）後重跑。

## 部署到開課快手

頁面都已經建好，日後更新只要重新部署，不用再 create_page。

| 班別 | slug | 正式網址 | page_id |
|---|---|---|---|
| 起步班 | `walking-s9` | https://nii.school/walking-s9/ | `3715f11b-763b-4997-a92e-945f7be5377d` |
| 起步班 S10（`walking-s10/`） | `walking-s10` | https://nii.school/walking-s10/ | `a58bc7a0-abdb-45fb-a246-236e55ed3639` |
| 起跑班 S9（`running-s9/`） | `running-s9` | https://nii.school/running-s9/ | `f5eb9914-3c59-4e4a-8457-45ca9f8aa8ae` |
| 起飛班 S8（`flying-s8/`） | `flying-s8` | https://nii.school/flying-s8/ | `144d57a5-1dec-488a-98e3-304c5dca5235` |
| 起跑班 | `running-s8` | https://nii.school/running-s8/ | `4e8f346a-96a3-49f3-ba6e-fc8a33ebb5c2` |
| 起飛班 | `flying-s7` | https://nii.school/flying-s7/ | `ab131e0f-9730-4458-b485-ee40aa6dce76` |
| 語感練功坊（`gokan/`） | `liangong-2027` | https://nii.school/liangong-2027/ | `4fe81c09-1686-4285-9734-b6ca60893dc5` |

### 步驟（透過 Teachify MCP）

HTML 約 95KB，超過單次工具呼叫的 40KB 上限，所以要走多階段上傳：

1. `prepare_deployment(page_id, [{path:"index.html", size}], is_preview:true, routing_mode:"static")`
   → 拿到 `deployment_id`（30 分鐘內要完成）
2. `request_asset_upload(deployment_id, "index.html")` → 拿到 PUT 網址與 headers
3. 用 curl 直傳位元組，不要塞進工具參數：
   ```
   curl -X PUT "<upload_url>" -H "Authorization: Bearer <token>" \
        -H "Content-Type: text/html" --data-binary @dist/teachify/walking.html
   ```
4. `complete_deployment(deployment_id)` → 拿到 `preview_url_loopwise_origin`
5. **先開 preview 網址確認內容與圖片都正常**
6. `promote_deployment(deployment_id)` → 切成正式版
7. 等 Cloudflare KV 傳播（實測約 75 秒，偶爾要好幾分鐘），再驗證正式網址

出問題用 `rollback_page(page_id, to_deployment_id)` 退回上一版。

### ⚠️ 網址要帶尾斜線

`https://nii.school/walking-s9/` 才會回 200，**不帶尾斜線會 404**。這是這套
路由的既有行為。發連結給學生時記得帶上。

### 驗證方式

確認線上內容真的是你送出去的那份。**不要比 hash**：開課快手送出 HTML 時會自動塞入
`<link rel="canonical">` 與一段 WebMCP `<script>`（2026-09 起），所以線上檔永遠比
本機大約 10KB，shasum 一定對不上。改用 diff 比對，只允許那兩處差異：

```
curl -s https://nii.school/walking-s9/ | diff - dist/teachify/walking.html
```

只看到 `<head>` 那行多了 canonical、以及 `</html>` 後面多出一段 `<form>` + `<script data-webmcp>`
就對了。出現其他差異代表線上還是舊版（KV 尚未傳播）或送錯檔。
