"""Make a 1200x630 branded cover image for an article (website og:image, article top image, FB post image).

    python3 _gen/cover.py <slug>          # one article
    python3 _gen/cover.py --all           # every article missing a cover

Reads _gen/articles/<slug>.json. Optional JSON field "cover": {"kicker": "...", "title": "...", "points": ["...", "..."]}
(title may contain <br>). Without it, kicker = card_tag, title = h1, points = none.
Optional "bg": path (relative to repo root) of a background photo, e.g. "_gen/bg/<drive-file-id>.jpg".
Without it the default img/hero.webp is used. See _gen/README.md 「封面背景照片」.
Output: img/news/<slug>.png
"""
import sys, os, json, glob, base64, asyncio, html
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, 'img', 'news')

LOGO = base64.b64encode(open(os.path.join(ROOT, 'img', 'logo.png'), 'rb').read()).decode()
BG = base64.b64encode(open(os.path.join(ROOT, 'img', 'hero.webp'), 'rb').read()).decode()

TPL = '''<!doctype html><html><head><meta charset="utf-8"><style>
*{{margin:0;box-sizing:border-box}}
body{{width:1200px;height:630px;font-family:"Noto Sans CJK TC","Noto Sans TC",sans-serif;color:#fff;overflow:hidden;
 background:linear-gradient(100deg,rgba(10,35,66,.97) 0%,rgba(10,35,66,.93) 52%,rgba(10,35,66,.55) 100%),url(data:{bgmime};base64,{bg}) center/cover}}
.wrap{{position:absolute;inset:0;padding:64px 72px 0;display:flex;flex-direction:column}}
.kicker{{display:inline-flex;align-self:flex-start;align-items:center;gap:10px;background:#E39A2D;color:#0A2342;font-weight:700;
 font-size:26px;padding:8px 20px;border-radius:999px;letter-spacing:.04em}}
h1{{font-family:"Noto Serif CJK TC",serif;font-weight:700;font-size:{fs}px;line-height:1.28;margin-top:30px;max-width:1020px;letter-spacing:.01em}}
ul{{list-style:none;padding:0;margin-top:26px;display:flex;flex-wrap:wrap;gap:12px 14px;max-width:1040px}}
li{{font-size:25px;font-weight:500;background:rgba(255,255,255,.12);border:1px solid rgba(255,255,255,.25);padding:8px 18px;border-radius:10px}}
li::before{{content:"✓";color:#E39A2D;font-weight:700;margin-right:10px}}
.bar{{position:absolute;left:0;right:0;bottom:0;height:104px;background:#fff;display:flex;align-items:center;padding:0 72px;gap:28px;color:#0A2342}}
.bar img{{height:62px}}
.bar .t{{font-size:24px;font-weight:700;border-left:2px solid #dfe5ee;padding-left:26px;line-height:1.35}}
.bar .t small{{display:block;font-size:19px;font-weight:500;color:#4a5b72}}
.bar .tel{{margin-left:auto;text-align:right;font-size:34px;font-weight:700;color:#0070C1;line-height:1.1}}
.bar .tel small{{display:block;font-size:18px;color:#4a5b72;font-weight:500}}
</style></head><body><div class="wrap">
<span class="kicker">{kicker}</span>
<h1>{title}</h1>
{points}
</div>
<div class="bar"><img src="data:image/png;base64,{logo}" alt=""><div class="t">台中在地外籍移工仲介・10 年以上<small>勞動部許可證號 3595｜專人窗口找得到人</small></div>
<div class="tel"><small>專人窗口 賴姮宇</small>0975-813-085</div></div>
</body></html>'''


def page_for(a):
    c = a.get('cover') or {}
    title = c.get('title') or html.escape(a['h1'])
    plain = len(title.replace('<br>', ''))
    fs = 64 if plain <= 22 else 56 if plain <= 30 else 50
    pts = c.get('points') or []
    points = ('<ul>' + ''.join(f'<li>{html.escape(p)}</li>' for p in pts[:4]) + '</ul>') if pts else ''
    bg, bgmime = BG, 'image/webp'
    if c.get('bg'):
        path = os.path.join(ROOT, c['bg'])
        ext = os.path.splitext(path)[1].lower().lstrip('.')
        bgmime = {'jpg': 'image/jpeg', 'jpeg': 'image/jpeg', 'png': 'image/png', 'webp': 'image/webp'}[ext]
        bg = base64.b64encode(open(path, 'rb').read()).decode()
    return TPL.format(bg=bg, bgmime=bgmime, logo=LOGO, kicker=html.escape(c.get('kicker') or a['card_tag']), title=title, fs=fs, points=points)


async def render(slugs):
    from playwright.async_api import async_playwright
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={'width': 1200, 'height': 630})
        for slug in slugs:
            a = json.load(open(os.path.join(HERE, 'articles', slug + '.json'), encoding='utf-8'))
            await pg.set_content(page_for(a), wait_until='load')
            await pg.wait_for_timeout(200)
            out = os.path.join(OUT, slug + '.png')
            await pg.screenshot(path=out)
            print('cover', out)
        await b.close()


if __name__ == '__main__':
    if sys.argv[1:] == ['--all']:
        slugs = [os.path.basename(f)[:-5] for f in glob.glob(os.path.join(HERE, 'articles', '*.json'))
                 if not os.path.exists(os.path.join(OUT, os.path.basename(f)[:-5] + '.png'))]
    else:
        slugs = sys.argv[1:]
    asyncio.run(render(slugs))
