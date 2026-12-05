import re, json
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
LINE = 'https://line.me/ti/p/4NoEgf4THl'
TEL = '0975-813-085'
FB = 'https://www.facebook.com/profile.php?id=61596877546088'
TEL_HREF = 'tel:+886975813085'

# ---------- icons (24x24 stroke) ----------
P = {
 'shield': '<path d="M12 3l8 3v6c0 4.5-3.4 8.3-8 9-4.6-.7-8-4.5-8-9V6z"/><path d="M8.5 12l2.5 2.5 4.5-5"/>',
 'user': '<circle cx="12" cy="8" r="4"/><path d="M4 21c1.5-4 4.5-6 8-6s6.5 2 8 6"/>',
 'pin': '<path d="M12 21s-7-6.2-7-11.5A7 7 0 0 1 19 9.5C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>',
 'chat': '<path d="M4 5h16v11H9l-5 4z"/><path d="M8 9.5h8M8 12.5h5"/>',
 'doc': '<path d="M7 3h7l5 5v13H7z"/><path d="M14 3v5h5M10 13h6M10 17h6"/>',
 'calendar': '<rect x="3.5" y="5" width="17" height="15" rx="2"/><path d="M3.5 10h17M8 3v4M16 3v4"/>',
 'home': '<path d="M3 11l9-7 9 7"/><path d="M5 10v10h14V10M10 20v-6h4v6"/>',
 'alert': '<path d="M12 3l9.5 17h-19z"/><path d="M12 10v4M12 17.5v.01"/>',
 'bell': '<path d="M6 16V11a6 6 0 0 1 12 0v5l2 2H4z"/><path d="M10 20a2 2 0 0 0 4 0"/>',
 'factory': '<path d="M3 21V10l5 3V10l5 3V10l5 3V4h3v17z"/><path d="M7 17h2M12 17h2M17 17h2"/>',
 'users': '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c1-3.5 3.5-5.5 6.5-5.5s5.5 2 6.5 5.5"/><circle cx="17" cy="9" r="2.5"/><path d="M17 14.5c2.4 0 4 1.6 4.8 4"/>',
 'phone': '<path d="M5 3h4l2 5-2.5 1.5a11 11 0 0 0 6 6L16 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 5a2 2 0 0 1 2-2z"/>',
 'clock': '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
 'globe': '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.7 3.8 5.7 3.8 9s-1.3 6.3-3.8 9c-2.5-2.7-3.8-5.7-3.8-9S9.5 5.7 12 3z"/>',
 'coins': '<ellipse cx="9" cy="7" rx="6" ry="3"/><path d="M3 7v5c0 1.7 2.7 3 6 3s6-1.3 6-3V7"/><path d="M9 15v2c0 1.7 2.7 3 6 3s6-1.3 6-3v-5c0-1.7-2.7-3-6-3"/>',
 'award': '<circle cx="12" cy="9" r="6"/><path d="M8.5 14l-1.5 7 5-3 5 3-1.5-7"/>',
 'refresh': '<path d="M20 11a8 8 0 0 0-14.5-4.5L4 8M4 4v4h4"/><path d="M4 13a8 8 0 0 0 14.5 4.5L20 16M20 20v-4h-4"/>',
 'heart': '<path d="M12 20s-7.5-4.6-9-9.5C2 7 4.5 4.5 7.5 4.5c2 0 3.5 1 4.5 2.5 1-1.5 2.5-2.5 4.5-2.5 3 0 5.5 2.5 4.5 6-1.5 4.9-9 9.5-9 9.5z"/>',
 'check': '<circle cx="12" cy="12" r="9"/><path d="M8 12.5l3 3 5-6"/>',
 'scale': '<path d="M12 3v18M6 21h12M4 7h16"/><path d="M7 7l-3 7a3 3 0 0 0 6 0zM17 7l-3 7a3 3 0 0 0 6 0z"/>',
 'search': '<circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/>',
 'plane': '<path d="M10.5 13.5L3 11l1.5-1.5 7.5 1 4.5-4.5c1-1 2.8-1.3 3.5-.5s.5 2.5-.5 3.5L15 13.5l1 7.5-1.5 1.5-2.5-7.5-3.5 3.5.5 2.5-1.5 1-1.5-3-3-1.5 1-1.5 2.5.5z"/>',
 'line': '<path d="M12 4C6.5 4 2.5 7.4 2.5 11.5c0 3.6 3.1 6.6 7.4 7.3.3.1.7.2.8.5.1.2 0 .6 0 .9l-.1.8c0 .2-.2.9.8.5s5.3-3.1 7.2-5.3c1.4-1.5 2-3 2-4.7C20.6 7.4 17.2 4 12 4z"/>',
 'calc': '<rect x="5" y="3" width="14" height="18" rx="2"/><path d="M8 7h8M8 11h.01M12 11h.01M16 11h.01M8 15h.01M12 15h.01M16 15h.01M8 18.5h8"/>',
 'fb': '<path d="M14.5 8H16V4.5h-2.3C11 4.5 9.8 6.1 9.8 8.7V11H7.5v3.4h2.3V21h3.4v-6.6h2.5l.5-3.4h-3V9.1c0-.7.4-1.1 1.3-1.1z"/>',
 'gear': '<circle cx="12" cy="12" r="3"/><path d="M12 2.5v3M12 18.5v3M2.5 12h3M18.5 12h3M5.3 5.3l2.1 2.1M16.6 16.6l2.1 2.1M5.3 18.7l2.1-2.1M16.6 7.4l2.1-2.1"/>',
}
def ic(name, cls='icon'):
    return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true">{P[name]}</svg>'
def ibox(name, amber=False):
    return f'<div class="ico{" amber" if amber else ""}">{ic(name)}</div>'

NAV = [
  ('/about', '關於上力', None),
  ('/services', '服務項目', [
     ('/services', '服務總覽', '第一次申請、遞補承接、技術人力留用'),
     ('/industries', '產業別方案', '金屬、機械、塑膠、食品、電子等製造業'),
     ('/countries', '來源國介紹', '印尼、越南、泰國、菲律賓'),
     ('/care', '在台管理', '定期關懷、雙語協助、期限提醒'),
  ]),
  ('/process', '聘僱流程', None),
  ('/cost', '費用與法規', None),
  ('/news/', '2026 新制', None),
  ('/faq', '常見問題', None),
]
FLAT = [('/', '首頁'), ('/about', '關於上力'), ('/services', '服務項目'), ('/industries', '產業別方案'),
        ('/countries', '來源國介紹'), ('/process', '聘僱流程'), ('/care', '在台管理'), ('/cost', '費用與法規'),
        ('/news/', '2026 新制'), ('/faq', '常見問題'), ('/contact', '聯絡我們')]

def header(active=''):
    items = []
    for u, t, sub in NAV:
        if sub:
            cur = any(active == s[0] for s in sub)
            links = ''.join(f'<a href="{su}">{st}<small>{sd}</small></a>' for su, st, sd in sub)
            items.append(f'<div class="dd"><button type="button" aria-haspopup="true"{" aria-current=\"page\"" if cur else ""}>{t}</button><div class="dd-menu">{links}</div></div>')
        else:
            items.append(f'<a href="{u}"{" aria-current=\"page\"" if u == active else ""}>{t}</a>')
    mlinks = ''.join(f'<a href="{u}">{t}</a>' for u, t in FLAT)
    return f'''<div class="topbar"><div class="wrap">
  <div class="topbar-l"><span>{ic("pin")}台中大肚在地經營 10 年以上</span><span>{ic("shield")}勞動部許可證號 3595</span><span>{ic("user")}專人窗口・找得到人</span></div>
  <div><a href="{FB}" target="_blank" rel="noopener noreferrer" style="margin-right:16px">FB 粉絲專頁</a>專人窗口 <a href="{TEL_HREF}">{TEL}</a></div>
</div></div>
<header class="site-header">
  <div class="wrap header-row">
    <a href="/" class="brand"><img src="/img/logo.webp" alt="上力國際人力資源股份有限公司" width="880" height="295"></a>
    <nav aria-label="主選單" class="nav">
      {"".join(items)}
    </nav>
    <div class="header-cta">
      <a class="tel" href="{TEL_HREF}"><small>找得到人的專線</small>{TEL}</a>
      <a class="btn btn-amber btn-sm" href="/contact">免費評估</a>
    </div>
    <details class="mnav">
      <summary aria-label="開啟選單">選單</summary>
      <nav aria-label="手機選單" class="mnav-list">{mlinks}<a class="m-cta" href="/contact#calc">免費評估可聘名額</a></nav>
    </details>
  </div>
</header>'''

FOOTER = f'''<footer class="site-footer">
  <div class="wrap footer-top">
    <div class="f-brand">
      <img src="/img/logo.webp" alt="上力國際人力資源" width="880" height="295" loading="lazy">
      <p>台中大肚在地經營 10 年以上的跨國人力仲介。專人窗口、找得到人，從名額評估、引進到在台管理一路負責，讓工廠不用擔心人力。</p>
    </div>
    <div>
      <h3>服務</h3>
      <ul class="f-links">
        <li><a href="/services">服務總覽</a></li><li><a href="/industries">產業別方案</a></li>
        <li><a href="/countries">來源國介紹</a></li><li><a href="/process">聘僱流程</a></li>
        <li><a href="/care">在台管理</a></li><li><a href="/cost">費用與法規</a></li>
      </ul>
    </div>
    <div>
      <h3>資訊</h3>
      <ul class="f-links">
        <li><a href="/about">關於上力</a></li><li><a href="/news/">2026 移工新制</a></li>
        <li><a href="/faq">常見問題</a></li><li><a href="/contact">聯絡我們</a></li>
        <li><a href="/privacy">隱私權政策</a></li>
      </ul>
    </div>
    <address class="f-contact">
      <h3>聯絡上力</h3>
      專屬窗口 賴姮宇
      <a class="big" href="{TEL_HREF}">{TEL}</a>
      <a href="mailto:service@slhrtw.com">service@slhrtw.com</a><br>
      432 臺中市大肚區遊園路一段103巷59號<br>
      <a href="{LINE}" target="_blank" rel="noopener noreferrer">LINE 官方帳號 →</a><br>
      <a href="{FB}" target="_blank" rel="noopener noreferrer">Facebook 粉絲專頁 →</a>
    </address>
  </div>
  <div class="wrap footer-legal">
    <span>上力國際人力資源股份有限公司｜勞動部私立就業服務機構許可證 第 3595 號｜統一編號 93768127｜負責人 周奕圻<br>收費項目及金額明細表、許可證、就業服務專業人員證書揭示於本公司營業處所，亦可向聯繫窗口索取。</span>
    <p class="copy">© 2026 上力國際人力資源股份有限公司</p>
  </div>
</footer>
<nav class="mobile-bar" aria-label="快速聯絡">
  <a href="{TEL_HREF}">{ic("phone")}撥打電話</a>
  <a href="{LINE}" target="_blank" rel="noopener noreferrer" class="m-line">{ic("line")}LINE 諮詢</a>
  <a href="/contact#calc" class="m-calc">{ic("calc")}免費評估</a>
</nav>
<script src="/js/t.js" defer></script>'''

HEAD_COMMON = '''<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="apple-touch-icon" href="/img/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@400;500;700&amp;family=Noto+Serif+TC:wght@600;700&amp;display=swap">
<link rel="stylesheet" href="/css/style.css?v=2">'''

def cta(title='想知道您的工廠能聘幾名移工？', text='告訴我們行業別與員工數，在地顧問免費幫您評估名額、時程與費用。台中、彰化、南投、苗栗可安排到廠。'):
    return f'''<section class="band">
  <div class="wrap cta-strip">
    <div><h2>{title}</h2><p>{text}</p></div>
    <div class="btn-row">
      <a class="btn btn-amber" href="/contact#calc">免費評估可聘名額</a>
      <a class="btn btn-ghost" href="{LINE}" target="_blank" rel="noopener noreferrer">加 LINE 找顧問</a>
    </div>
  </div>
</section>'''

def head(path, title, desc, ld, extra_head=''):
    url = 'https://slhrtw.com' + path
    return f'''<!doctype html>
<html lang="zh-Hant-TW">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="theme-color" content="#0A2342">
<meta property="og:type" content="website">
<meta property="og:locale" content="zh_TW">
<meta property="og:site_name" content="上力國際人力資源">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="https://slhrtw.com/img/og-image.jpg">
<meta name="twitter:card" content="summary_large_image">
{HEAD_COMMON}{extra_head}
<script type="application/ld+json">
{json.dumps(ld, ensure_ascii=False, indent=1)}
</script>
</head>'''

def page(path, title, desc, h1, sub, banner, body, ld_extra=None, scripts='', with_cta=True, crumb=None):
    url = 'https://slhrtw.com' + path
    crumb = crumb or h1
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "name": title, "url": url, "inLanguage": "zh-Hant-TW",
         "isPartOf": {"@id": "https://slhrtw.com/#website"}, "about": {"@id": "https://slhrtw.com/#org"}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "首頁", "item": "https://slhrtw.com/"},
            {"@type": "ListItem", "position": 2, "name": crumb, "item": url}]}]}
    if ld_extra:
        ld["@graph"].append(ld_extra)
    return f'''{head(path, title, desc, ld)}
<body>
<a class="skip" href="#main">跳到主要內容</a>
{header(path)}
<main id="main">
<section class="page-hero page-hero--{banner}">
  <div class="wrap">
    <nav class="crumbs crumbs--light" aria-label="麵包屑"><a href="/">首頁</a> › {crumb}</nav>
    <h1>{h1}</h1>
    <p>{sub}</p>
  </div>
</section>
{body}
{cta() if with_cta else ''}
</main>
{FOOTER}
{scripts}</body>
</html>
'''

def reshell(fname, active=''):
    """Swap header/footer of an existing page to the new shell."""
    p = ROOT + fname
    s = open(p, encoding='utf-8').read()
    s = re.sub(r'(<div class="topbar">.*?</div></div>\s*)?<header class="site-header">.*?</header>', lambda m: header(active), s, count=1, flags=re.S)
    s = re.sub(r'<footer class="site-footer">.*?</footer>\s*<nav class="mobile-bar".*?</nav>', lambda m: FOOTER, s, count=1, flags=re.S)
    s = re.sub(r'<link rel="preconnect" href="https://fonts.googleapis.com">.*?<link rel="stylesheet" href="/css/style.css[^"]*">', lambda m: HEAD_COMMON.split('\n',2)[2], s, count=1, flags=re.S)
    s = s.replace('content="#0070C1"', 'content="#0A2342"')
    first = s.find('<script src="/js/t.js"')
    s = s[:first + 1] + re.sub(r'\s*<script src="/js/t.js"[^>]*></script>', '', s[first + 1:])
    open(p, 'w', encoding='utf-8').write(s)
