"""Articles under _gen/articles/*.json -> news/<slug>.html, news index cards, sitemap.

To add an article: drop one JSON file in _gen/articles/ (see README.md), then run
    python3 _gen/pages2.py
"""
import re, json, os, glob
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE) + '/'
LINE = 'https://line.me/ti/p/4NoEgf4THl'
ORG = {"@type": "Organization", "name": "上力國際人力資源股份有限公司", "url": "https://slhrtw.com/"}
TAGS = {'blue', 'green', 'amber'}


def cta(h, p):
    """Standard call-to-action box; article bodies may call this text pattern directly."""
    return f'''<div class="cta-box">
      <h2>{h}</h2>
      <p>{p}</p>
      <div class="btn-row">
        <a class="btn btn-amber" href="/contact">免費諮詢</a>
        <a class="btn btn-ghost" href="{LINE}" target="_blank" rel="noopener noreferrer">加 LINE 找顧問</a>
      </div>
    </div>'''


def load():
    arts = [json.load(open(f, encoding='utf-8')) for f in glob.glob(os.path.join(HERE, 'articles', '*.json'))]
    for a in arts:
        for k in ('slug', 'date', 'title', 'h1', 'description', 'crumb', 'card_tag', 'card_text', 'body_html'):
            assert a.get(k), f"{a.get('slug')}: missing {k}"
        assert re.fullmatch(r'[a-z0-9-]+', a['slug']), a['slug']
        assert a.get('card_color', 'blue') in TAGS
    # newest first; same date keeps 'order'
    arts.sort(key=lambda a: (a['date'], -a.get('order', 0)), reverse=True)
    return arts


def build_one(a, tpl):
    url = f"https://slhrtw.com/news/{a['slug']}"
    y, m, d = a['date'].split('-')
    ogt, ogd = a.get('og_title') or a['h1'], a.get('og_description') or a['description']
    s = tpl
    has_cover = os.path.exists(ROOT + f"img/news/{a['slug']}.png")
    img = f"https://slhrtw.com/img/news/{a['slug']}.png" if has_cover else "https://slhrtw.com/img/og-image.jpg"
    s = re.sub(r'<meta property="og:image" content="[^"]*">', lambda _: f'<meta property="og:image" content="{img}">', s)
    s = re.sub(r'<title>.*?</title>', lambda _: f"<title>{a['title']}</title>", s)
    s = re.sub(r'<meta name="description" content="[^"]*">', lambda _: f'<meta name="description" content="{a["description"]}">', s)
    s = re.sub(r'<link rel="canonical" href="[^"]*">', lambda _: f'<link rel="canonical" href="{url}">', s)
    s = re.sub(r'<meta property="og:title" content="[^"]*">', lambda _: f'<meta property="og:title" content="{ogt}">', s)
    s = re.sub(r'<meta property="og:description" content="[^"]*">', lambda _: f'<meta property="og:description" content="{ogd}">', s)
    s = re.sub(r'<meta property="og:url" content="[^"]*">', lambda _: f'<meta property="og:url" content="{url}">', s)
    graph = [
        {"@type": "Article", "headline": a['h1'], "datePublished": a['date'], "dateModified": a.get('modified', a['date']),
         "inLanguage": "zh-Hant-TW", "image": img, "mainEntityOfPage": url, "author": ORG,
         "publisher": {**ORG, "logo": {"@type": "ImageObject", "url": "https://slhrtw.com/img/logo.png"}}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "首頁", "item": "https://slhrtw.com/"},
            {"@type": "ListItem", "position": 2, "name": "移工新制與雇主指南", "item": "https://slhrtw.com/news/"},
            {"@type": "ListItem", "position": 3, "name": a['crumb'], "item": url}]}]
    fig = (f'    <figure class="article-cover"><img src="/img/news/{a["slug"]}.png" alt="{a["h1"]}" width="1200" height="630"></figure>\n') if has_cover else ''
    faq = a.get('faq') or []
    if faq:
        graph.append({"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r'<[^>]+>', '', ans)}} for q, ans in faq]})
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=2)
    s = re.sub(r'<script type="application/ld\+json">.*?</script>', lambda _: f'<script type="application/ld+json">\n{ld}\n</script>', s, count=1, flags=re.S)
    faq_html = ('<h2>常見問題</h2>\n    ' + ''.join(f'<details class="faq-item"><summary>{q}</summary><p>{ans}</p></details>' for q, ans in faq)) if faq else ''
    main = f'''<main id="main" class="section">
  <article class="wrap article">
    <nav class="crumbs" aria-label="麵包屑"><a href="/">首頁</a> › <a href="/news/">移工新制與雇主指南</a> › {a['crumb']}</nav>
    <h1>{a['h1']}</h1>
    <p class="meta">上力國際人力資源｜發布日期：{int(y)} 年 {int(m)} 月 {int(d)} 日</p>
{fig}{a['body_html']}
    {faq_html}
  </article>
</main>'''
    s = re.sub(r'<main id="main".*?</main>', lambda _: main, s, count=1, flags=re.S)
    open(ROOT + f"news/{a['slug']}.html", 'w', encoding='utf-8').write(s)


def build_all():
    tpl = open(ROOT + 'news/manufacturing-raise-quota.html', encoding='utf-8').read()
    arts = load()
    for a in arts:
        build_one(a, tpl)
    return arts


def cards_html(arts):
    return ''.join(
        f'<article class="card"><span class="tag tag-{a.get("card_color", "blue")}">{a["card_tag"]}</span>'
        f'<h3><a class="card-link" href="/news/{a["slug"]}">{a["h1"]}</a></h3><p>{a["card_text"]}</p>'
        f'<span class="read">閱讀全文 →</span></article>' for a in arts)


STATIC = [('', 'weekly', '1.0'), ('about', 'monthly', '0.8'), ('services', 'monthly', '0.9'), ('industries', 'monthly', '0.8'),
          ('countries', 'monthly', '0.8'), ('process', 'monthly', '0.8'), ('cost', 'monthly', '0.8'), ('care', 'monthly', '0.8'),
          ('faq', 'monthly', '0.7'), ('contact', 'monthly', '0.7'), ('news/', 'weekly', '0.8'),
          ('news/manufacturing-raise-quota', 'monthly', '0.8'), ('news/foreign-technical-worker-retention', 'monthly', '0.8'),
          ('news/employer-compliance-2026', 'monthly', '0.8'), ('privacy', 'yearly', '0.3')]


STATIC_DATE = '2026-12-05'  # bump when static pages change


def sitemap(arts, today=STATIC_DATE):
    newest = max([today] + [a['date'] for a in arts])
    rows = [(p, f, pr, newest if p in ('', 'news/') else today) for p, f, pr in STATIC] + [(f"news/{a['slug']}", 'monthly', '0.8', a.get('modified', a['date'])) for a in arts]
    body = ''.join(f'  <url><loc>https://slhrtw.com/{p}</loc><lastmod>{lm}</lastmod><changefreq>{f}</changefreq><priority>{pr}</priority></url>\n' for p, f, pr, lm in rows)
    open(ROOT + 'sitemap.xml', 'w', encoding='utf-8').write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{body}</urlset>\n')
