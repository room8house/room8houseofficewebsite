#!/usr/bin/env python3
"""產生各板塊的分享縮圖（og/*.jpg）與分享網址頁（/<id>/index.html）。
用法：在 repo 根目錄執行 python3 tools/og.py（需要 google-chrome 與 Pillow）。
新增清單時：在 PAGES 加一筆，type 用 'list'，再執行一次。"""
import html, os, shutil, subprocess, tempfile
from PIL import Image

SITE = 'https://room8houseofficewebsite.vercel.app'
# id, 樣式(photo/list), 縮圖大標(<br> 換行), 縮圖小字, 照片或關鍵字, 分享標題, 分享說明
PAGES = [
 ('home','photo','看完影片<br>輸入關鍵字<br>領清單','租屋・房東・辦公空間，一站找到','01.jpg',
  'Room8心寓官方網站','輸入影片留言關鍵字領清單、預約看房、委託我們管理你的房子。'),
 ('lists','list','影片提到的<br>資訊清單','租約、租補、查稅、契約，照著勾就不漏','租約・租補・查稅・契約',
  '影片提到的資訊清單｜Room8 心寓','租約、租補、房東查稅、最新版契約，照著清單一項項確認。'),
 ('rooms','photo','空間出租','套房・雅房・府中商務中心辦公室','04.jpg',
  '空間出租｜Room8 心寓','台北、新北、桃園套房與雅房，板橋府中商務中心辦公室出租。'),
 ('book','photo','預約看房','填好資料，LINE 一鍵送出','02.jpg',
  '預約看房｜Room8 心寓','一次填好看房資料，產生預約訊息貼到 LINE，我們幫你安排。'),
 ('contact','photo','聯絡我們','房客・商辦・房東，找對窗口回覆更快','10.jpg',
  '聯絡我們｜Room8 心寓','房客、商辦、房東各有專屬 LINE，找對窗口回覆更快。'),
 ('contract','list','簽約前<br>確認清單','押金、修繕、電費，簽名前對一遍','租約',
  '簽約前確認清單｜Room8 心寓','簽名前花 10 分鐘對一遍，押金、修繕、電費依法規整理。'),
 ('subsidy','list','租金補貼<br>申請重點','資格、文件與注意事項','租補',
  '租金補貼申請重點｜Room8 心寓','中央 300 億元擴大租金補貼的資格、文件與注意事項。'),
 ('tax','list','房東合規<br>自查清單','稅務、租約、押金電費、修繕、優惠 5 大類','查稅',
  '房東合規自查清單｜Room8 心寓','財政部房東查稅開跑，花 10 分鐘把 5 大類勾完。'),
 ('newcontract','list','最新版<br>住宅契約','怎麼認、去哪下載、欄位怎麼填','契約',
  '最新版住宅契約｜Room8 心寓','新版契約怎麼認、去哪免費下載、每個欄位怎麼填才不吃虧。'),
]

CSS = '''*{margin:0;box-sizing:border-box}body{width:1200px;height:630px;overflow:hidden;font-family:"Noto Sans CJK TC","PingFang TC",sans-serif}
.w{display:flex;width:1200px;height:630px;background:#2a2a2c}
.l{width:580px;padding:56px 56px 52px;display:flex;flex-direction:column;color:#fff}
.l img{height:72px;width:auto;align-self:flex-start}
h1{margin-top:auto;font-size:76px;line-height:1.15;font-weight:900;color:#fff453;letter-spacing:1px}
p{margin-top:22px;font-size:30px;line-height:1.4;color:#eee;font-weight:500}
.r{flex:1;background-size:cover;background-position:center}
.y{width:1200px;height:630px;background:#fff453;padding:48px;display:flex}
.card{flex:1;background:#fff;border-radius:36px;padding:54px 60px;display:flex;flex-direction:column;box-shadow:0 18px 40px rgba(0,0,0,.12);position:relative}
.tag{font-size:26px;font-weight:700;color:#555}
.y h1{color:#2a2a2c;font-size:84px;margin-top:18px}
.y p{color:#444;font-size:32px;margin-top:20px}
.kw{margin-top:auto;display:inline-flex;align-self:flex-start;background:#fff6c2;border-radius:999px;padding:12px 30px;font-size:30px;font-weight:700;color:#2a2a2c}
.badge{position:absolute;right:52px;bottom:46px;background:#2a2a2c;border-radius:22px;padding:14px 22px}.badge img{height:58px;display:block}
.chk{position:absolute;right:70px;top:60px;width:150px;height:150px;border-radius:30px;background:#fff453;display:flex;align-items:center;justify-content:center}'''
CHK = '<svg width="96" height="96" viewBox="0 0 24 24"><path d="M4 12.5l5 5L20 6.5" fill="none" stroke="#2a2a2c" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/></svg>'

def card(pid, kind, h, s, x, root):
    if kind == 'photo':
        return (f'<div class="w"><div class="l"><img src="file://{root}/logo-h.png"><h1>{h}</h1><p>{s}</p></div>'
                f'<div class="r" style="background-image:url(file://{root}/photos/{x})"></div></div>')
    lab = x if pid == 'lists' else '留言關鍵字：' + x
    return (f'<div class="y"><div class="card"><div class="tag">Room8 心寓・資訊清單</div><h1>{h}</h1><p>{s}</p>'
            f'<div class="kw">{lab}</div><div class="chk">{CHK}</div><div class="badge"><img src="file://{root}/logo-h.png"></div></div></div>')

def share_page(pid, title, desc):
    t, d = html.escape(title), html.escape(desc)
    url, img = f'{SITE}/{pid}', f'{SITE}/og/{pid}.jpg'
    return f'''<!doctype html>
<html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{t}</title>
<meta name="description" content="{d}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Room8 心寓">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{d}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{img}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.png">
<script>location.replace('/#{pid}')</script>
</head><body style="font-family:sans-serif;padding:24px"><a href="/#{pid}">{t}</a></body></html>
'''

def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    os.makedirs(f'{root}/og', exist_ok=True)
    tmp = tempfile.mkdtemp()
    for pid, kind, h, s, x, title, desc in PAGES:
        src = f'{tmp}/{pid}.html'
        open(src, 'w').write(f'<!doctype html><meta charset=utf-8><style>{CSS}</style>' + card(pid, kind, h, s, x, root))
        png = f'{tmp}/{pid}.png'
        subprocess.run(['google-chrome', '--headless=new', '--no-sandbox', '--disable-gpu', '--hide-scrollbars',
                        '--allow-file-access-from-files', '--window-size=1200,630', '--virtual-time-budget=1500',
                        '--screenshot=' + png, 'file://' + src], capture_output=True, check=True)
        Image.open(png).convert('RGB').save(f'{root}/og/{pid}.jpg', quality=86, optimize=True)
        if pid != 'home':
            os.makedirs(f'{root}/{pid}', exist_ok=True)
            open(f'{root}/{pid}/index.html', 'w').write(share_page(pid, title, desc))
    shutil.rmtree(tmp)
    print('ok:', ', '.join(p[0] for p in PAGES))

if __name__ == '__main__':
    main()
