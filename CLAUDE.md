# Room8 心寓官方網站：給 Claude 的維護說明

正式網址：https://room8houseofficewebsite.vercel.app
claude.ai 預覽（需同步）：https://claude.ai/artifact/7FmZT1HXaV2HUdwtHq585s
推到 `main` 後 Vercel 約 1 分鐘自動上線。整個網站是 `index.html`（加上 photos/、圖示、og/ 分享縮圖、各板塊分享頁資料夾），沒有建置步驟。

## 跟使用者溝通
- 一律用繁體中文，口吻簡潔，說清楚改了什麼、在網站哪裡看得到。
- 使用者不是工程師：不要叫他自己改檔案、進 GitHub 或 Vercel。

## 新增一份資訊清單（最常見的工作）
清單資料在 `index.html` `<script>` 裡的 `ALL_LISTS` 陣列。照現有項目的格式新增一筆，放在第一個 `off:true` 項目之前：

```js
{id:'英文代號',kw:['主要關鍵字','別名'],cat:'房東'|'租屋'|'工作室',title:'短標題',desc:'卡片上一句話說明',
 intro:'開頭一段（可省略）', lead:[['粗體小標','內容']], tip:'小提醒內容（可省略）',
 groups:[{h:'段落標題',p:'說明',table:[[表頭...],[列...]],items:['勾選項目' 或 ['粗體','說明']],after:'段落後補充'}],
 upd:'2026 年 11 月', src:[{t:'來源名稱',u:'https://…'}]}
```
- 只有簡單條列時可以用 `items:[...]` 取代 `groups`。
- 表格格子要放連結就寫 `{t:'文字',u:'網址'}`。
- `id` 會變成清單網址：`https://room8houseofficewebsite.vercel.app/id`（不要給 `/#id`，那樣分享縮圖會是首頁的），回覆時給使用者這個網址。
- **新增或改名清單時，也要做分享縮圖**：在 `tools/og.py` 的 `PAGES` 加一筆（type `'list'`），在 `index.html` 的 `SHARE` 加上 id，然後執行 `python3 tools/og.py`，會產生 `og/id.jpg` 與 `id/index.html`。下架清單時把兩邊都拿掉，並刪掉對應資料夾與縮圖。
- `kw[0]` 會出現在首頁熱門關鍵字按鈕，請用影片裡請觀眾留言的那個詞。
- `cat:'房東'` 的清單，「加 LINE 問細節」會連房東 LINE；`'工作室'` 連商辦；其他連房客。

## 內容規則
- 來源是使用者在其他專案做好的文件（Claude Docs 連結）時，照原文放，但：
  - 刪掉寫給內部看的話（例如「私訊給觀眾時建議…」）。
  - 手機上沒有「左欄／右欄」，提到欄位改用欄位名稱。
  - 牽涉法規、補助、稅務的數字或文號，有疑慮就查證，並在回覆裡提醒使用者核對，不要默默改。
- 使用者不喜歡長句與冗詞；說明文字盡量短。
- 不放未經查證的承諾或推銷句（例如「歡迎私訊我們幫你試算」）。

## 改完要檢查
1. `node -e` 解析 `<script>` 確認沒有語法錯誤。
2. 用 headless Chrome 分別截 375px（手機）與 1280px（電腦）寬度，確認版面；清單頁用 `index.html#id` 開。
3. commit 訊息寫清楚改了什麼，推到 `main`。
4. **同步 claude.ai 預覽網站**：使用者要求兩邊同步。推完後，若有 claude-artifacts 工具，用 `publish_files` 把改過的檔案（通常是 `index.html`；有換照片或圖示也一起）發布到 artifact `32a6b49a-4d51-411b-bd7a-357d7c1d7276`（https://claude.ai/artifact/7FmZT1HXaV2HUdwtHq585s），`mode:"patch"`，先 `get_artifact` 取得 `base_version` 與標題，並帶 `shared_live:"public"`、`artifact_title`。沒有該工具時，在回覆裡告訴使用者這次只更新了正式網站。

## 分享網址與縮圖
- **使用者說要某個板塊的網址（例如「出租網址」），直接給下面的網址**，不要給 `/#xxx`：
  - 首頁 https://room8houseofficewebsite.vercel.app
  - 資訊清單 https://room8houseofficewebsite.vercel.app/lists
  - 出租／空間出租／物件 https://room8houseofficewebsite.vercel.app/rooms
  - 預約看房 https://room8houseofficewebsite.vercel.app/book
  - 聯絡我們 https://room8houseofficewebsite.vercel.app/contact
  - 租約 https://room8houseofficewebsite.vercel.app/contract、租補 /subsidy、查稅 /tax、契約 /newcontract
- 貼到 LINE／FB／Threads 的預覽讀不到 `#` 後面，所以每個板塊有自己的分享頁：`/lists`、`/rooms`、`/book`、`/contact` 和各清單 `/id`。分享頁只放該板塊的 og 標題、說明、縮圖，打開後立刻轉到 `/#id`。
- 在正式網站上，`route()` 會把網址列換成乾淨網址（`cleanUrl`），使用者直接複製網址列就有對的縮圖；claude.ai 預覽版不換。
- 縮圖與分享頁都由 `tools/og.py` 產生（1200×630，photo／list 兩種樣式），改文字或照片後重新執行即可。改完要同步 claude.ai 預覽時，`og/` 與分享頁資料夾也一起上傳。
- 預覽平台會快取舊縮圖；改了縮圖後 FB 可用「分享偵錯工具」重新抓。

## 頁面結構
單一 `index.html`，用網址 `#` 切換頁面（`route()`）：首頁（`#top` 或空白：搜尋框、照片牆）、`#lists` 資訊清單、`#rooms` 空間出租（府中商務中心＋所有刊登物件）、`#book` 預約看房、`#contact` 聯絡我們、`#privacy` 隱私權政策（頁尾連結；內容在 `<script>` 的 `PRIVACY`，中英越三語、中文為準；網站若新增收集資料的功能或第三方服務，要一起更新並改「最後更新」日期）、`#清單id` 單一清單頁。首次造訪底部有 Cookie 提示（`#ck`，按「知道了」記在 localStorage `r8ck`）。區塊用 `data-pg` 標記屬於哪一頁。

## 591 物件（`LISTINGS`）
「空間出租」頁的「所有刊登物件」。一筆一張卡片，依 `cat`（住宅／辦公／商用）分組：
`{cat,tag,title,meta,price,url,rb}`；`rb:true` 會在卡片多一個藍色「可租補」標籤（不能租補就不寫）。住宅網址 `https://rent.591.com.tw/編號`，商用 `https://business.591.com.tw/rent/編號`。
使用者授權可用 Claude in Chrome 讀取自家 591 會員中心更新清單；只讀不改。要看齊三處：開啟中的物件、租屋(住宅)套餐物件（有多個「普通套餐」分頁，每個都要點）、租屋(商用)套餐物件。總數應等於會員中心首頁的「開啟中的物件」數量。不寫限時優惠文字（會過期）。

## 多語（中文／English／Tiếng Việt）
- 右上角切換，選擇記在瀏覽器。中文寫在 HTML；英文、越南文在 `<script>` 的 `I18N`（文字，以 `data-t` 對應）、`VOCAB`（選單、標籤、分組、LINE 卡片、頁尾欄位名）、`LTR`（物件名稱與地點，以 591 編號對應）。
- **新增 591 物件時，也要在 `LTR` 補英文、越南文名稱與地點**；新增物件類型標籤時在 `VOCAB` 補翻譯。
- 新增要翻譯的固定文字：元素加 `data-t="key"`（輸入框提示用 `data-tp`），再到 `I18N.en`、`I18N.vi` 補同名 key。
- 資訊清單內容不翻譯（切成英文／越南文時會顯示「此清單只有中文」）。
- 預約表單：欄位標題、選項、提示文字、按鈕、時段、警告都隨語言切換（`<option value>`、`data-q`、`data-p` 維持中文，所以訊息不受影響）。提示顧客只能用中文或英文填寫；產生的 LINE 訊息維持中文。

## 其他常改設定（都在 `<script>` 裡）
- `LINES`：房客、商辦、房東三個 LINE 連結
- `SOCIAL`：FB、IG、YouTube；`LINK591` 留空不顯示
- `PHOTOS`：首頁照片（photos/ 內 3:2、1200×800 JPG）；`GALLERY_MODE='reel'`
- `COMPANY`：頁尾公司資訊
- 預約表單：住宅租屋（12 題）、商務／辦公空間（行業、租借內容）、房東委託（包租／代管／代租）。電話須 10 碼數字、年齡未滿 18 不能送出；看房時段必選（平日、週末或指定日期至少一個）；紅色 * 欄位沒填都不會產生訊息，沒填或填錯的欄位會變紅框（`.bad`），修改後自動消失；非中文介面多一題選填「來自哪裡」，訊息會加「來自：○○」。
