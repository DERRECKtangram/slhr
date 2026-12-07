import sys, re, json
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site2 import *

def write(path, html):
    f = ROOT + (path.strip('/') or 'index') + ('index.html' if path.endswith('/') and path != '/' else '.html')
    if path.endswith('/') and path != '/':
        f = ROOT + path.strip('/') + '/index.html'
    open(f, 'w', encoding='utf-8').write(html)

def old_main(fname):
    s = open(ROOT + fname, encoding='utf-8').read()
    return re.search(r'<main[^>]*>(.*)</main>', s, re.S).group(1)

US = 'https://images.unsplash.com/photo-{}?w=800&amp;q=70&amp;auto=format&amp;fit=crop'
IMG_LINE = US.format('1589793463357-5fb813435467')
IMG_METAL = US.format('1598302936625-6075fbd98dd7')
IMG_FLOOR = US.format('1748944079305-8d2a86e7ad32')
IMG_DORM = US.format('1709805619372-40de3f158e83')

def sec_head(eyebrow, title, sub='', center=False):
    return f'<div class="sec-head{" center" if center else ""}"><span class="eyebrow">{eyebrow}</span><h2>{title}</h2>{f"<p>{sub}</p>" if sub else ""}</div>'

STEPS = [
 ('需求與名額評估', '到廠了解作業與需求，依 3K 級別、員工數評估可聘名額', '第 1 步'),
 ('國內求才', '依規定先辦理國內招募，確認本國人力不足', '法定程序'),
 ('申請招募許可', '備齊公司、工廠、勞健保文件向勞動部申請', '文件代備'),
 ('海外選工面試', '依產線需求篩選人選，視訊或實地面試', '您來挑人'),
 ('入境與報到', '接機、入國健檢，申請聘僱許可與居留證', '全程陪同'),
 ('在台管理', '定期關懷、雙語協助，期滿前提醒續聘', '長期服務'),
]
def steps_html():
    return '<ol class="steps">' + ''.join(f'<li><strong>{t}</strong><span>{d}</span><em>{e}</em></li>' for t, d, e in STEPS) + '</ol>'

LOCAL = f'''<section class="section local">
  <div class="wrap">
    <span class="eyebrow">為什麼選上力</span>
    <p class="local-quote">工廠最怕的，是簽完約就找不到仲介。<br>上力在台中大肚經營 10 年以上，<em>有事一通電話，人就在附近。</em></p>
    <div class="promise-grid">
      <div class="promise">{ic("pin")}<b>台中在地，就近到廠</b><p>公司就在大肚，台中、彰化、南投、苗栗的工廠都能安排到廠，出狀況不用等。</p></div>
      <div class="promise">{ic("phone")}<b>專人窗口，找得到人</b><p>同一位顧問從評估負責到在台管理，電話、LINE 都直接找得到，不用轉來轉去。</p></div>
      <div class="promise">{ic("award")}<b>經營 10 年以上</b><p>經歷多次政策調整，熟悉申請與管理的眉角，新制一上路就能幫您判斷怎麼做最划算。</p></div>
      <div class="promise">{ic("shield")}<b>讓您不用擔心</b><p>期限、文件、突發狀況我們先想到、先提醒；收費依報備明細，事前書面報價。</p></div>
    </div>
  </div>
</section>'''

def contact_block():
    return f'''<div class="contact-row">
    <div class="contact-info">
      <span class="eyebrow">聯絡上力</span>
      <h2>有問題，直接找得到人</h2>
      <p class="sub">來電或加 LINE，專屬窗口直接回覆；需要的話可安排到廠評估。</p>
      <div class="agent">
        <div><span class="agent-label">專屬聯繫窗口</span><span class="agent-name">賴姮宇</span></div>
        <a class="agent-tel" href="{TEL_HREF}">{TEL}</a>
      </div>
      <dl class="info">
        <div><dt>E-mail：</dt><dd><a href="mailto:service@slhrtw.com">service@slhrtw.com</a></dd></div>
        <div><dt>地址：</dt><dd>432 臺中市大肚區遊園路一段103巷59號</dd></div>
        <div><dt>服務區域：</dt><dd>台中、彰化、南投、苗栗為主，其他地區歡迎洽詢</dd></div>
      </dl>
      <div class="btn-row">
        <a class="btn btn-blue" href="{TEL_HREF}">{ic("phone")}立即來電</a>
        <a class="btn btn-line" href="{LINE}" target="_blank" rel="noopener noreferrer">{ic("line")}加 LINE 官方帳號</a>
        <a class="btn btn-fb" href="{FB}" target="_blank" rel="noopener noreferrer">{ic("fb")}追蹤 FB 粉專</a>
      </div>
    </div>
    <div class="contact-media">
      <figure class="qr"><img src="/img/line-qr.webp" alt="上力國際 LINE QR code" width="180" height="180" loading="lazy"><figcaption>掃描加入 LINE</figcaption></figure>
      <iframe class="map" title="上力國際人力資源位置地圖" src="https://www.google.com/maps?q=%E8%87%BA%E4%B8%AD%E5%B8%82%E5%A4%A7%E8%82%9A%E5%8D%80%E9%81%8A%E5%9C%92%E8%B7%AF%E4%B8%80%E6%AE%B5103%E5%B7%B759%E8%99%9F&amp;output=embed" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe>
    </div>
  </div>'''

# ================= HOME =================
def home():
    old = open(ROOT + 'index.html', encoding='utf-8').read()
    ld_m = re.search(r'<script type="application/ld\+json">\s*(.*?)\s*</script>', old, re.S)
    ld = json.loads(ld_m.group(1))
    def add_same(o):
        if isinstance(o, dict):
            if o.get('@type') in ('Organization','LocalBusiness','EmploymentAgency') or (isinstance(o.get('@type'),list)):
                sa=o.setdefault('sameAs',[]); sa=[sa] if isinstance(sa,str) else sa
                if FB not in sa: sa.append(FB)
                o['sameAs']=sa
            for v in o.values(): add_same(v)
        elif isinstance(o, list):
            for v in o: add_same(v)
    add_same(ld)
    i0 = old.index('2026 移工新制，雇主必看')
    news_cards = re.search(r'<div class="card-grid three">.*?</article>\s*</div>', old[i0:], re.S).group(0)
    faq = re.search(r'聘僱外籍勞工常見問題.*?(<details>.*?</details>\s*<details>.*?</details>\s*<details>.*?</details>)', old, re.S).group(1)
    title = '台中外籍移工仲介・人力仲介｜在地 10 年以上、找得到人－上力國際（勞動部許可 3595）'
    desc = '上力國際人力資源是台中大肚在地 10 年以上的外籍移工仲介、人力仲介，勞動部許可證號 3595。專人窗口、找得到人，協助台中、彰化、南投、苗栗工廠申請外籍移工、承接遞補、外國技術人力留用與在台管理。'
    body = f'''
<section class="hero">
  <div class="hero-bg"><img src="/img/hero.webp" alt="台中工廠主管與外籍員工在產線討論工作" width="1942" height="809" fetchpriority="high"></div>
  <div class="wrap">
    <div class="hero-inner reveal">
      <span class="eyebrow">台中大肚・在地經營 10 年以上</span>
      <h1>台中在地外籍移工仲介<br>找得到人，<em>讓您不用擔心</em></h1>
      <p class="hero-lead">勞動部許可的外籍勞工仲介。從外籍移工名額評估、申請引進到在台管理，同一位專屬顧問負責到底。工廠有事，一通電話就找得到人。</p>
      <ul class="hero-points">
        <li>{ic("pin")}台中在地就近服務</li>
        <li>{ic("user")}專人窗口找得到人</li>
        <li>{ic("shield")}勞動部許可 3595</li>
      </ul>
      <div class="btn-row">
        <a class="btn btn-amber" href="/contact#calc">免費評估可聘名額</a>
        <a class="btn btn-ghost" href="{LINE}" target="_blank" rel="noopener noreferrer">加 LINE 找顧問</a>
      </div>
    </div>
  </div>
  <div class="hero-badge">{ic("phone")}<div><strong>專屬窗口 賴姮宇</strong><span>有事打這支，找得到人<br><a href="{TEL_HREF}">{TEL}</a></span></div></div>
</section>

<section class="stats" aria-label="上力國際數據">
  <div class="wrap">
    <div class="stats-grid">
      <div class="stat"><b>10<small>+ 年</small></b><span>台中在地經營</span></div>
      <div class="stat"><b>100<small>+ 家</small></b><span>服務過的工廠</span></div>
      <div class="stat"><b>98<small>%</small></b><span>移工留任率</span></div>
      <div class="stat"><b>3595</b><span>勞動部許可證號</span></div>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap split">
    <div class="split-text">
      <span class="eyebrow">關於上力國際</span>
      <h2>不只把人找來，<br>更要讓人留得住</h2>
      <p>上力國際人力資源位於台中大肚，是勞動部許可的私立就業服務機構（許可證號 3595），專門協助製造業工廠聘僱外籍勞工。</p>
      <p>我們在地經營 10 年以上，服務過 100 多家工廠。我們相信仲介的價值不只是「把人找來」，而是讓移工穩定工作、工廠安心生產。</p>
      <ul class="checks">
        <li>同一位顧問負責到底，不必換人重新說明</li>
        <li>流程、時程、費用事先講清楚，進度主動回報</li>
        <li>收費依主管機關報備明細，簽約前提供書面報價</li>
      </ul>
      <a class="text-link" href="/about">認識上力國際</a>
    </div>
    <figure class="split-media deco"><img src="/img/team-discussion.webp" alt="上力顧問與工廠主管討論人力規劃" width="1000" height="633" loading="lazy"><figcaption class="media-tag"><b>10+ 年</b>台中在地經營</figcaption></figure>
  </div>
</section>

{LOCAL}

<section class="section alt">
  <div class="wrap">
    <div class="sec-head-row">{sec_head("服務項目", "依工廠狀況，選對用人方案", "從第一次申請到資深移工留用，每個階段都有對應的服務。")}<a class="text-link" href="/services">看完整服務</a></div>
    <div class="grid g4">
      <a class="card" href="/services#first">{ibox("factory")}<h3>第一次申請移工</h3><p>3K 級別與名額評估、文件代備、海外選工到入境，一次講清楚。</p><span class="card-more">了解更多 →</span></a>
      <a class="card" href="/services#refill">{ibox("refresh")}<h3>補人・遞補・承接</h3><p>期滿、轉換或離職時協助遞補與承接，縮短產線空窗。</p><span class="card-more">了解更多 →</span></a>
      <a class="card" href="/services#retain">{ibox("award")}<h3>外國技術人力留用</h3><p>資深移工轉任技術人力，2026 年起製造業可全數留用。</p><span class="card-more">了解更多 →</span></a>
      <a class="card" href="/care">{ibox("heart")}<h3>在台生活與管理</h3><p>定期關懷、雙語溝通、證件期限提醒與突發狀況處理。</p><span class="card-more">了解更多 →</span></a>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="sec-head-row">{sec_head("聘僱流程", "六個步驟，從評估到移工到廠", "一般製造業新申請約需 3～6 個月，每個階段都由專屬顧問陪您走。")}<a class="text-link" href="/process">看詳細流程</a></div>
    {steps_html()}
  </div>
</section>

<section class="section alt">
  <div class="wrap">
    <div class="sec-head-row">{sec_head("服務產業", "熟悉中部製造業的現場", "金屬、機械、塑膠、食品、電子⋯每種產線的人力需求與管理重點都不同。")}<a class="text-link" href="/industries">看產業別方案</a></div>
    <div class="tiles">
      <a class="tile" href="/industries#metal"><img src="{IMG_METAL}" alt="技術人員進行金屬研磨" width="800" height="1000" loading="lazy"><span class="tile-cap"><b>金屬製品・機械</b><span>加工、研磨、組裝</span></span></a>
      <a class="tile" href="/industries#electronics"><img src="{IMG_LINE}" alt="工廠組裝產線上的作業員" width="800" height="1000" loading="lazy"><span class="tile-cap"><b>電子零組件</b><span>組裝、檢驗、包裝</span></span></a>
      <a class="tile" href="/industries#plastic"><img src="{IMG_FLOOR}" alt="工廠產線上的作業員" width="800" height="1000" loading="lazy"><span class="tile-cap"><b>塑膠・橡膠製品</b><span>射出、成型、修邊</span></span></a>
      <a class="tile" href="/industries#food"><img src="/img/tablet-check.webp" alt="工廠主管以平板確認生產狀況" width="540" height="589" loading="lazy"><span class="tile-cap"><b>食品製造</b><span>加工、包裝、輪班</span></span></a>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap split rev">
    <div class="split-text">
      <span class="eyebrow">在台管理</span>
      <h2>移工到廠後，<br>才是管理的開始</h2>
      <p>移工能不能穩定工作，關鍵在到廠後的照顧與溝通。我們把在台管理當成服務的核心，讓雇主少操心、移工也安心。</p>
      <div class="grid g2" style="margin:22px 0">
        <div>{ibox("calendar")}<h3>定期到廠關懷</h3><p class="note">問題在變大前就處理</p></div>
        <div>{ibox("chat")}<h3>雙語溝通協助</h3><p class="note">工作指示、誤會與糾紛協調</p></div>
        <div>{ibox("bell")}<h3>證件期限提醒</h3><p class="note">居留證、聘僱許可、健檢</p></div>
        <div>{ibox("alert", True)}<h3>突發狀況處理</h3><p class="note">就醫、通報、遞補一起處理</p></div>
      </div>
      <a class="text-link" href="/care">看完整在台管理服務</a>
    </div>
    <figure class="split-media deco"><img src="{IMG_DORM}" alt="整潔的員工宿舍房間" width="800" height="533" loading="lazy"></figure>
  </div>
</section>

<section class="section alt">
  <div class="wrap">
    <div class="sec-head-row">{sec_head("2026 移工新制", "法規一直在變，我們幫您整理重點", "加薪換名額、技術人力留用、勞退提撥⋯新制對工廠的影響一次看懂。")}<a class="text-link" href="/news/">看全部新制文章</a></div>
    {news_cards}
  </div>
</section>

<section class="section">
  <div class="wrap narrow">
    {sec_head("常見問題", "雇主最常問的問題", "", True)}
    {faq}
    <p class="more-link" style="text-align:center"><a class="text-link" href="/faq">看全部常見問題</a></p>
  </div>
</section>

<section class="section alt" id="contact">
  <div class="wrap">{contact_block()}</div>
</section>
'''
    html = f'''{head('/', title, desc, ld)}
<body>
<a class="skip" href="#main">跳到主要內容</a>
{header('/')}
<main id="main">
{body}
{cta()}
</main>
{FOOTER}
</body>
</html>
'''
    write('/', html)

# ================= ABOUT =================
def about():
    body = f'''
<section class="section">
  <div class="wrap split">
    <div class="split-text">
      <span class="eyebrow">我們是誰</span>
      <h2>台中大肚在地經營 10 年以上的跨國人力夥伴</h2>
      <p>上力國際人力資源股份有限公司位於台中大肚，是勞動部許可的私立就業服務機構（許可證號 3595），專門協助製造業工廠聘僱外籍勞工。</p>
      <p>我們在地經營 10 年以上，服務過 100 多家工廠。這些年移工政策改了很多次，從名額核配、仲介收費到 2026 年的跨國勞動力精進方案，我們一路陪著工廠調整。</p>
      <p>我們相信，仲介的價值不只是「把人找來」，而是讓移工穩定工作、工廠安心生產。所以從名額評估、申請引進到到廠後的管理，都由同一位顧問負責到底。</p>
    </div>
    <figure class="split-media deco"><img src="/img/supervisor.webp" alt="工廠主管在產線與同仁討論作業" width="500" height="769" loading="lazy" style="max-height:560px"><figcaption class="media-tag"><b>100+ 家</b>服務過的中部工廠</figcaption></figure>
  </div>
</section>

{LOCAL}

<section class="section">
  <div class="wrap">
    {sec_head("服務區域", "以中部為核心，就近服務", "公司在台中大肚，往台中市區、彰化、南投、苗栗都方便，需要時可安排到廠。不論找台中人力仲介，或彰化、南投、苗栗外籍移工仲介，都能就近服務。", True)}
    <div class="grid g4">
      <div class="card">{ibox("pin")}<h3>台中市</h3><p>大肚、龍井、沙鹿、梧棲、大雅、神岡、太平、大里、烏日等工業區與廠區。</p></div>
      <div class="card">{ibox("pin")}<h3>彰化縣</h3><p>和美、彰濱、鹿港、員林、芬園等金屬與機械產業聚落。</p></div>
      <div class="card">{ibox("pin")}<h3>南投縣</h3><p>南崗、竹山等工業區，食品與製造業工廠。</p></div>
      <div class="card">{ibox("pin")}<h3>苗栗縣</h3><p>竹南、頭份、銅鑼等工業區。其他地區也歡迎來電洽詢。</p></div>
    </div>
  </div>
</section>

<section class="section alt">
  <div class="wrap">
    {sec_head("我們的承諾", "四個不變的原則", "", True)}
    <div class="grid g4">
      <div class="card">{ibox("shield")}<h3>合法立案</h3><p>勞動部許可證號 3595，所有收費依報備的收費明細表辦理，簽約前提供書面報價。</p></div>
      <div class="card">{ibox("user")}<h3>單一窗口</h3><p>從評估、申請、引進到在台管理，同一位顧問負責到底。</p></div>
      <div class="card">{ibox("chat")}<h3>透明溝通</h3><p>流程、時程、費用事先講清楚，每個階段的進度主動回報。</p></div>
      <div class="card">{ibox("heart")}<h3>雙方都照顧</h3><p>重視移工的生活與權益，移工穩定，工廠的生產才會穩定。</p></div>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap split">
    <figure class="split-media"><img src="/img/team-discussion.webp" alt="主管與技術人員在工廠討論生產狀況" width="1000" height="633" loading="lazy"></figure>
    <div class="split-text">
      <span class="eyebrow">公司資料</span>
      <h2>公開透明，資料可查</h2>
      <div class="table-wrap">
      <table>
        <tbody>
          <tr><th>公司名稱</th><td>上力國際人力資源股份有限公司</td></tr>
          <tr><th>許可證號</th><td>勞動部私立就業服務機構許可證 第 3595 號</td></tr>
          <tr><th>統一編號</th><td>93768127</td></tr>
          <tr><th>負責人</th><td>周奕圻</td></tr>
          <tr><th>地址</th><td>432 臺中市大肚區遊園路一段103巷59號</td></tr>
          <tr><th>聯繫窗口</th><td>賴姮宇 <a href="{TEL_HREF}">{TEL}</a></td></tr>
          <tr><th>Email</th><td><a href="mailto:service@slhrtw.com">service@slhrtw.com</a></td></tr>
        </tbody>
      </table>
      </div>
      <p class="note">收費項目及金額明細表、私立就業服務機構許可證、就業服務專業人員證書揭示於本公司營業處所，亦可向聯繫窗口索取。</p>
    </div>
  </div>
</section>
'''
    write('/about', page('/about', '關於上力國際｜台中人力仲介・外籍移工仲介，在地 10 年以上（許可證號 3595）',
        '上力國際人力資源位於台中大肚，在地經營 10 年以上，勞動部許可證號 3595，服務 100 多家中部工廠。專人窗口、找得到人，從名額評估到在台管理單一窗口負責到底。',
        '關於上力國際：台中在地人力仲介', '台中大肚在地經營 10 年以上，專人窗口、找得到人，讓工廠不用擔心人力', 'about', body, crumb='關於上力'))

# ================= SERVICES =================
def services():
    def svc(id_, eyebrow, title, lead, who, what, image, rev=False, extra=''):
        src, alt, w, h = image
        return f'''<div class="svc{" rev" if rev else ""}" id="{id_}">
      <div>
        <span class="eyebrow">{eyebrow}</span>
        <h2>{title}</h2>
        <p>{lead}</p>
        <div class="svc-box">
          <div><h4>適合誰</h4><ul>{"".join(f"<li>{x}</li>" for x in who)}</ul></div>
          <div><h4>上力幫您做</h4><ul>{"".join(f"<li>{x}</li>" for x in what)}</ul></div>
        </div>
        {extra}
      </div>
      <figure class="split-media"><img src="{src}" alt="{alt}" width="{w}" height="{h}" loading="lazy"></figure>
    </div>'''
    body = f'''
<nav class="subnav" aria-label="服務項目"><div class="wrap">
  <a href="#first">第一次申請</a><a href="#refill">補人・遞補・承接</a><a href="#retain">外國技術人力留用</a><a href="#care">在台管理</a><a href="#scope">來源國與產業</a>
</div></nav>
<section class="section tight">
  <div class="wrap">
    {svc("first", "SERVICE 01", "第一次申請移工", "第一次聘移工，最常卡在不知道能聘幾名、要準備什麼、要等多久。我們先到廠了解需求，再把名額、流程、時程和費用一次講清楚。",
        ["從沒聘過移工的製造業工廠", "國內招工困難、產線長期缺人", "想先了解成本再決定的雇主"],
        ["依 3K 級別與員工數評估可聘名額", "說明 EXTRA 制與加薪換名額的選擇", "提供文件清單，代辦國內求才與招募許可", "海外選工、面試、入境與報到全程安排"],
        (IMG_LINE, "工廠組裝產線上的作業員", 800, 533), extra=f'<p style="margin-top:18px"><a class="text-link" href="/process">看完整聘僱流程</a></p>')}
    {svc("refill", "SERVICE 02", "移工補人・遞補・承接", "移工期滿、轉換或離職，產線不能等。我們提前掌握每位移工的期限，該續聘、該遞補還是承接在台移工，提早規劃，縮短空窗期。",
        ["移工即將期滿或要轉換雇主", "有移工行蹤不明需要遞補", "想承接在台轉換中的移工，快速補人"],
        ["期滿前提醒，規劃續聘或遞補", "協助遞補申請與在台承接媒合", "處理失聯通報、轉換與相關文件", "確認名額與就業安定費的變動"],
        ("/img/precision-parts.webp", "精密金屬零件加工", 800, 354), rev=True)}
    {svc("retain", "SERVICE 03", "外國技術人力留用", "資深移工是工廠最寶貴的熟手。2026 年起製造業技術人力核配上限放寬到 100%，符合條件的資深移工可全數留用，而且沒有在台工作年限限制。",
        ["有在台工作滿 6 年、表現穩定的移工", "想降低重新招募與訓練成本", "想了解薪資門檻、勞退與就安費變化"],
        ["盤點可轉任人員並評估資格", "試算薪資、就業安定費與勞退提撥成本", "代辦轉任申請與後續續聘"],
        ("/img/supervisor.webp", "資深員工在產線指導作業", 500, 769), extra=f'<p style="margin-top:18px"><a class="text-link" href="/news/foreign-technical-worker-retention">看外國技術人力新制說明</a></p>')}
    {svc("care", "SERVICE 04", "移工在台生活與管理", "移工到廠後才是管理的開始。我們定期關懷、協助溝通、提醒期限，讓雇主少操心，也讓移工安心工作。",
        ["不想自己處理移工生活與溝通問題", "常為證件期限、續聘手續煩惱", "希望降低移工流失與糾紛"],
        ["定期到廠關懷、訪視宿舍", "雙語溝通協助與糾紛協調", "居留證、聘僱許可、健檢期限提醒與代辦", "法規新制主動通知"],
        (IMG_DORM, "整潔的員工宿舍房間", 800, 533), rev=True, extra=f'<p style="margin-top:18px"><a class="text-link" href="/care">看完整在台管理服務</a></p>')}
  </div>
</section>
<section class="section alt" id="scope">
  <div class="wrap">
    {sec_head("來源國與產業", "可引進的來源國與適用產業", "實際可引進國家依政策與工作類別而定，評估時會依您的產線需求建議。", True)}
    <div class="grid g2">
      <a class="card" href="/countries">{ibox("globe")}<h3>可引進來源國</h3><ul class="chips" style="margin:10px 0 14px"><li>印尼</li><li>越南</li><li>泰國</li><li>菲律賓</li></ul><p>各國語言、宗教飲食與生活管理重點不同，怎麼選比較適合您的工廠？</p><span class="card-more">看來源國介紹 →</span></a>
      <a class="card" href="/industries">{ibox("factory")}<h3>適用產業</h3><ul class="chips" style="margin:10px 0 14px"><li>金屬製品</li><li>機械設備</li><li>塑膠・橡膠</li><li>食品製造</li><li>電子零組件</li><li>紡織</li></ul><p>可聘人數依行業 3K 級別核配，2026 年起為本勞加薪也能增加名額。</p><span class="card-more">看產業別方案 →</span></a>
    </div>
  </div>
</section>
'''
    write('/services', page('/services', '外籍勞工仲介服務｜工廠申請外籍移工、承接遞補、中階技術人力留用－上力國際',
        '上力國際外籍勞工仲介服務：製造業工廠第一次申請外籍移工、補人遞補與承接、外國技術人力留用、在台生活管理等服務。台中在地 10 年以上，專人窗口找得到人。',
        '外籍勞工仲介服務項目', '第一次申請、承接遞補、技術人力留用，依您工廠現在的狀況選對方案', 'services', body))

# ================= INDUSTRIES =================
def industries():
    inds = [
      ('metal', '金屬製品・機械設備', 'factory', ['車床、銑床輔助與上下料', '研磨、拋光、去毛邊', '焊接輔助、組裝、搬運'], ['機台安全訓練與防護具配戴', '粉塵、噪音作業的健康檢查追蹤', '多語安全標示與作業 SOP']),
      ('plastic', '塑膠・橡膠製品', 'gear', ['射出成型機台操作與取件', '修邊、檢驗、包裝', '原料備料與搬運'], ['高溫機台與夾傷預防', '三班輪班的作息與宿舍安排', '品質標準的圖示化說明']),
      ('food', '食品製造', 'heart', ['原料前處理、加工', '包裝、裝箱、冷藏庫作業', '清潔與衛生維護'], ['食品衛生與個人衛生教育', '宗教飲食需求（如清真）的了解', '低溫作業的保暖與休息安排']),
      ('electronics', '電子零組件', 'search', ['組裝、插件、焊接', '外觀檢驗、測試', '包裝與出貨'], ['細部作業的視力與手部檢查', '靜電、無塵作業規範', '高科技業加薪換名額的評估']),
      ('textile', '紡織・染整', 'refresh', ['織布、整經機台照看', '染整、定型、檢布', '捲布、包裝、搬運'], ['高溫高濕環境的防暑', '化學品標示與防護', '輪班與休假安排']),
      ('other', '其他製造業', 'doc', ['紙製品、印刷、木製品', '汽機車零件、五金', '其他經核定的製造工作'], ['先確認行業別與 3K 級別', '評估最適合的名額組合', '依產線特性安排訓練']),
    ]
    cards = ''.join(f'''<div class="card feature" id="{i}" style="scroll-margin-top:120px">{ibox(icn)}<h3>{t}</h3>
      <p><strong>常見移工職務</strong></p><ul>{"".join(f"<li>{x}</li>" for x in jobs)}</ul>
      <p><strong>上力的管理重點</strong></p><ul class="checks" style="margin:0">{"".join(f"<li>{x}</li>" for x in focus)}</ul></div>''' for i, t, icn, jobs, focus in inds)
    body = f'''
<section class="section">
  <div class="wrap split">
    <div class="split-text">
      <span class="eyebrow">產業別方案</span>
      <h2>每種產線，需要的人和管法都不同</h2>
      <p>中部是台灣製造業最密集的地區之一。上力在台中大肚經營 10 年以上，熟悉金屬、機械、塑膠、食品、電子等產線的工作內容與人力需求。</p>
      <p>評估名額時，我們會先看您的行業別屬於哪一個 3K 級別，再一起評估要不要用 EXTRA 制或 2026 年新的加薪換名額，找出成本最划算的組合。</p>
    </div>
    <figure class="split-media deco"><img src="{IMG_METAL}" alt="技術人員進行金屬研磨" width="800" height="533" loading="lazy"></figure>
  </div>
</section>
<section class="section alt">
  <div class="wrap">
    {sec_head("適用產業", "六大類製造業的人力重點", "以下為常見的職務與管理重點，實際工作內容依各廠申請核准的項目為準。")}
    <div class="grid g3">{cards}</div>
  </div>
</section>
<section class="section">
  <div class="wrap">
    {sec_head("名額怎麼算", "製造業移工名額的三種方式", "可聘人數以「勞保投保人數 × 核配比率」計算，再扣掉現有移工與已取得的名額。")}
    <div class="grid g3">
      <div class="card"><span class="card-num">01</span>{ibox("factory")}<h3>3K5 級制</h3><p>依行業的工作環境（辛苦、骯髒、危險）分為五級，核配比率分別為 <strong>10%、15%、20%、25%、35%</strong>。一般製造業就業安定費每人每月 2,000 元。</p></div>
      <div class="card"><span class="card-num">02</span>{ibox("coins", True)}<h3>EXTRA 附加制</h3><p>在 3K 級別之外再多聘，需繳較高的就業安定費，3K5 級制加上 EXTRA 合計上限 <strong>40%</strong>。</p></div>
      <div class="card"><span class="card-num">03</span>{ibox("users")}<h3>本勞加薪換名額</h3><p>2026 年起，為全時本國勞工加薪至少 2,000 元，每加薪 1 人可多聘 1 名移工，最多增加投保人數的 10%，總上限提高到 <strong>45%</strong>。</p></div>
    </div>
    <h3 style="margin-top:48px">一般製造業 EXTRA 附加就業安定費</h3>
    <div class="table-wrap">
      <table>
        <thead><tr><th>提高的核配比率</th><th class="num">每人每月就業安定費</th></tr></thead>
        <tbody>
          <tr><td>未提高（3K5 級制本身）</td><td class="num">2,000 元</td></tr>
          <tr><td>提高 5% 以下</td><td class="num">5,000 元</td></tr>
          <tr><td>提高超過 5% 至 10% 以下</td><td class="num">7,000 元</td></tr>
          <tr><td>提高超過 10% 至 15% 以下</td><td class="num">9,000 元</td></tr>
          <tr><td>提高超過 15%</td><td class="num">11,000 元</td></tr>
        </tbody>
      </table>
    </div>
    <p class="note">資料來源：勞動部「雇主聘僱外國人從事就業服務法第四十六條第一項第八款至第十款規定之工作應繳納就業安定費數額表」、跨國勞動力精進方案。高科技、特定製程等類別金額不同，實際以勞動部核定為準。</p>
    <div class="callout amber"><p><strong>加薪換名額可能比 EXTRA 更划算：</strong>已經在用 EXTRA 的工廠，改用加薪換名額，就業安定費可回到每月 2,000 元。哪一種組合最省，要看您的投保人數與現有移工數。<a href="/news/manufacturing-raise-quota">看加薪換名額試算 →</a></p></div>
  </div>
</section>
'''
    write('/industries', page('/industries', '產業別外籍移工仲介方案｜金屬、機械、塑膠、食品、電子製造業移工－上力國際',
        '上力國際熟悉中部製造業：金屬製品、機械設備、塑膠橡膠、食品、電子零組件、紡織。說明 3K5 級制、EXTRA 附加就業安定費與 2026 加薪換名額，幫工廠找出最划算的移工名額組合。',
        '產業別方案', '熟悉中部製造業現場，依產線找對人、管得好', 'industries', body))

# ================= COUNTRIES =================
def countries():
    cs = [
      ('印尼', '印尼語', '多數信仰伊斯蘭教', ['飲食以清真（Halal）為主，不食豬肉', '尊重每日禮拜時間，齋戒月期間調整作息與工作量', '宿舍可規劃簡單的禮拜空間']),
      ('越南', '越南語', '以佛教與民間信仰為主', ['目前製造業移工約有 4 成來自越南', '飲食以米食為主，宿舍廚房設備很重要', '農曆新年（Tết）是最重要的節日']),
      ('泰國', '泰語', '多數信仰佛教', ['重視人際和諧，溝通時語氣與態度很重要', '飲食偏好酸辣口味', '4 月潑水節（宋干節）是重要節日']),
      ('菲律賓', '菲律賓語、英語', '多數信仰天主教', ['多數能以英語溝通，作業指示較容易傳達', '重視週日宗教活動與家庭聯繫', '聖誕節是最重要的節日']),
    ]
    cards = ''.join(f'''<div class="card country">{ibox("globe")}<h3>{n}外籍移工</h3>
      <dl><dt>主要語言</dt><dd>{lang}</dd><dt>宗教</dt><dd>{rel}</dd></dl>
      <p style="margin-top:14px"><strong>生活管理重點</strong></p><ul class="checks" style="margin:0">{"".join(f"<li>{x}</li>" for x in tips)}</ul></div>''' for n, lang, rel, tips in cs)
    body = f'''
<section class="section">
  <div class="wrap">
    {sec_head("來源國介紹", "目前可引進的四個來源國", "台灣的移工主要來自印尼、越南、泰國與菲律賓。每個國家的語言、宗教與生活習慣不同，了解這些，管理才會順。")}
    <div class="stats-grid" style="box-shadow:var(--shadow);margin-bottom:48px">
      <div class="stat"><b>87.3<small>萬</small></b><span>在台移工總數（2026 年 3 月底）</span></div>
      <div class="stat"><b>37.3<small>%</small></b><span>印尼籍，人數最多</span></div>
      <div class="stat"><b>33.7<small>%</small></b><span>越南籍，次多</span></div>
      <div class="stat"><b>4<small>成</small></b><span>製造業移工來自越南</span></div>
    </div>
    <div class="grid g2">{cards}</div>
    <p class="note" style="margin-top:20px">資料來源：勞動部統計，自由時報 2026 年 4 月報導。以上為一般性的文化背景介紹，每位移工都是不同的個人，實際狀況以面試與相處為準。</p>
  </div>
</section>
<section class="section alt">
  <div class="wrap split">
    <div class="split-text">
      <span class="eyebrow">怎麼選</span>
      <h2>選國籍，先看這四件事</h2>
      <ul class="checks">
        <li><strong>廠內現有移工的國籍：</strong>同國籍的資深移工可以帶新人，溝通與適應都比較快。</li>
        <li><strong>產線的溝通需求：</strong>作業指示複雜、需要大量口頭溝通的工作，語言能力是重要考量。</li>
        <li><strong>宿舍與飲食安排：</strong>不同國籍混住時，要事先規劃廚房、飲食與作息。</li>
        <li><strong>來源國的作業時程：</strong>各國出國手續與時程不同，急著補人時要一併考量。</li>
      </ul>
      <p>我們會依您的產線與現況建議，不會只推薦單一國籍。</p>
    </div>
    <figure class="split-media deco"><img src="/img/team-discussion.webp" alt="主管與外籍員工討論工作" width="1000" height="633" loading="lazy"></figure>
  </div>
</section>
<section class="section tight">
  <div class="wrap narrow">
    <div class="callout"><p><strong>新來源國動態：</strong>勞動部已與印度簽署勞工合作備忘錄，規劃以製造業為主、小規模試辦引進。實際開放時程與申請方式，以勞動部公告為準，我們會在第一時間通知合作雇主。</p></div>
  </div>
</section>
'''
    write('/countries', page('/countries', '越南外籍移工、印尼外籍移工怎麼選？泰國、菲律賓移工特色與管理重點－上力國際',
        '越南外籍移工、印尼外籍移工、泰國與菲律賓外籍移工怎麼選？各國語言、宗教、飲食與生活管理重點，以及工廠選擇移工國籍要考慮的四件事。台中外籍移工仲介上力國際整理。',
        '越南外籍移工、印尼外籍移工怎麼選？', '印尼、越南、泰國、菲律賓外籍移工的語言、宗教與生活習慣，了解了管理才會順', 'countries', body))

# ================= COST =================
def cost():
    body = f'''
<section class="section">
  <div class="wrap narrow">
    {sec_head("費用與法規", "聘一位移工，雇主要負擔哪些費用？", "以下整理一般製造業聘僱移工常見的費用項目。實際金額依投保級距、名額方式與契約內容而定，評估時我們會提供您工廠的書面試算與報價。")}
    <h3>每月固定成本</h3>
    <div class="table-wrap">
      <table>
        <thead><tr><th>項目</th><th>說明</th></tr></thead>
        <tbody>
          <tr><th>薪資</th><td>不得低於最低工資。2026 年起月薪 <strong>29,500 元</strong>、時薪 196 元；加班費依勞基法計算。</td></tr>
          <tr><th>就業安定費</th><td>一般製造業每人每月 <strong>2,000 元</strong>；使用 EXTRA 附加名額為 5,000～11,000 元。<a href="/news/employment-stabilization-fee">看級距表</a></td></tr>
          <tr><th>勞保・健保・職災保險</th><td>雇主負擔部分，依投保薪資級距計算。</td></tr>
          <tr><th>勞退提撥</th><td>藍領移工適用勞退舊制。2026 年 4 月 1 日起，在同一事業單位滿 10 年者，雇主須按月提撥薪資總額 2%～15% 至準備金專戶。<a href="/news/employer-compliance-2026">看說明</a></td></tr>
          <tr><th>膳宿</th><td>由雇主提供或依勞動契約事先約定，需符合生活照顧服務計畫書與相關規定。</td></tr>
        </tbody>
      </table>
    </div>
    <h3>仲介服務費（依法定上限）</h3>
    <div class="table-wrap">
      <table>
        <thead><tr><th>對象</th><th>項目</th><th>法定上限</th></tr></thead>
        <tbody>
          <tr><td>向雇主收取</td><td>登記費及介紹費</td><td>合計不超過該員工第一個月薪資</td></tr>
          <tr><td>向雇主收取</td><td>服務費</td><td>每一員工每年不超過 2,000 元</td></tr>
          <tr><td>向移工收取</td><td>服務費</td><td>第一年每月 1,800 元、第二年 1,700 元、第三年起 1,500 元；不得預先收取</td></tr>
        </tbody>
      </table>
    </div>
    <p class="note">依據：勞動部《私立就業服務機構收費項目及金額標準》。上力國際所有收費依向主管機關報備的「收費項目及金額明細表」辦理，簽約前提供書面報價，不收明細表以外的費用。</p>

    <h3 style="margin-top:44px">一次性與其他費用</h3>
    <ul class="checks">
      <li>招募許可、聘僱許可等申請規費</li>
      <li>入國後健康檢查及定期健康檢查費用</li>
      <li>居留證申辦等行政費用</li>
      <li>移工來台機票等相關費用（依契約約定）</li>
    </ul>
    <div class="callout amber"><p><strong>未來成本變化：</strong>依台美對等貿易協定（ART）的承諾，勞動部規劃在 3 年內推動製造業雇主負擔移工的海外招募費；相關《就業服務法》修正仍在立法院審議中，最終內容以三讀結果與勞動部公告為準。</p></div>
  </div>
</section>
<section class="section alt">
  <div class="wrap narrow">
    {sec_head("法定期限", "雇主一定要記住的期限", "逾期可能被罰款或影響名額。這些期限上力都會事先提醒、協助辦理。")}
    <ol class="timeline">
      <li><span class="t-num">3日</span><div class="t-card"><h3>入國後 3 個工作日內</h3><p>安排移工到指定醫院做入國健康檢查，並完成入國通報。</p></div></li>
      <li><span class="t-num">15日</span><div class="t-card"><h3>入國後 15 日內</h3><p>向勞動部申請聘僱許可，並辦理居留證。</p></div></li>
      <li><span class="t-num">6月</span><div class="t-card"><h3>工作滿 6、18、30 個月</h3><p>前後 30 日內安排定期健康檢查。</p></div></li>
      <li><span class="t-num">3日</span><div class="t-card"><h3>移工連續曠職 3 日失聯</h3><p>雇主須於 3 日內以書面通報當地主管機關、移民署及警察機關。</p></div></li>
      <li><span class="t-num">3年</span><div class="t-card"><h3>聘僱許可期滿前</h3><p>聘僱許可最長 3 年，期滿前要決定續聘、轉換或遞補。製造業移工在台累計工作最長 12 年，資深者可評估轉任外國技術人力。</p></div></li>
    </ol>
    <p class="note" style="margin-top:24px">資料來源：《就業服務法》、《受聘僱外國人健康檢查管理辦法》、疾病管制署〈移工健康檢查問答輯〉。法規細節以主管機關最新公告為準。</p>
  </div>
</section>
'''
    write('/cost', page('/cost', '外籍移工費用怎麼算？2026 外籍移工薪水、就業安定費、外籍移工仲介費上限－上力國際',
        '聘請外籍移工要多少錢？外籍移工費用每月包含哪些？2026 最低工資 29,500 元、製造業就業安定費 2,000 元起、仲介服務費法定上限，以及入國健檢、聘僱許可、失聯通報等法定期限一次看懂。',
        '外籍移工費用與法規', '外籍移工薪水、就業安定費、仲介費上限一次看懂；費用事先講清楚，期限我們幫您記', 'cost', body))

# ================= PROCESS =================
def process():
    rows = [
      ('需求與名額評估', '可到廠評估', '到廠了解作業環境、工作內容與住宿條件，依行業 3K 級別、勞保投保人數與現有移工數評估可聘名額，並比較 EXTRA 與加薪換名額的成本。',
        ['到廠評估與名額試算', '提供書面報價與時程表'], ['公司與工廠登記資料', '近一年勞保投保人數']),
      ('國內求才', '依法定期間', '依規定先在國內刊登求才、辦理招募，確認國內求才不足後，才能申請引進移工。',
        ['代辦求才登記與刊登', '提醒求才期間與文件'], ['配合面試前來應徵的本國求職者', '保留招募紀錄']),
      ('申請招募許可', '依勞動部審查', '取得求才證明後，向勞動部申請招募許可，核准後取得可引進的名額。',
        ['備齊並送件申請', '追蹤審查進度'], ['用印與相關證明文件', '繳納相關規費']),
      ('海外選工面試', '依來源國作業', '依您的產線需求與條件篩選人選，安排視訊或實地面試，由您決定錄取人選。',
        ['條件篩選與面試安排', '說明工作內容與待遇'], ['提供工作條件與需求', '參與面試並決定人選']),
      ('入境與報到', '入國後 15 日內完成', '協助移工辦理出國手續，入境當天接機，安排入國健康檢查，申請聘僱許可與居留證，並說明在台生活與工作規範。',
        ['接機與報到說明', '入國健檢、聘僱許可、居留證代辦'], ['宿舍與生活用品準備', '新人教育訓練']),
      ('在台管理', '聘僱期間', '到廠後定期關懷、協助溝通，並提醒居留證、聘僱許可、定期健檢等期限，期滿前一起規劃續聘或遞補。',
        ['定期關懷與雙語協助', '期限提醒與續聘、轉換代辦'], ['依約給付薪資與保險', '有狀況隨時聯絡窗口']),
    ]
    tl = ''.join(f'''<li><span class="t-num">{i:02d}</span><div class="t-card"><h3>{t}<span class="t-time">{tm}</span></h3><p>{d}</p>
      <div class="cols"><div><h4>上力幫您做</h4><ul>{"".join(f"<li>{x}</li>" for x in us)}</ul></div><div><h4>雇主要準備</h4><ul>{"".join(f"<li>{x}</li>" for x in you)}</ul></div></div></div></li>''' for i, (t, tm, d, us, you) in enumerate(rows, 1))
    body = f'''
<section class="section">
  <div class="wrap">
    {sec_head("流程總覽", "六個步驟，從評估到移工到廠", "一般製造業新申請，從評估到移工到廠約需 3～6 個月。實際時程依來源國作業、文件準備與當期申請量而定。", True)}
    {steps_html()}
  </div>
</section>
<section class="section alt">
  <div class="wrap narrow">
    {sec_head("詳細流程", "每一步，誰做什麼一目了然", "專屬顧問會在每個階段主動回報進度，您只要專心顧生產。")}
    <ol class="timeline">{tl}</ol>
  </div>
</section>
<section class="section">
  <div class="wrap split">
    <div class="split-text">
      <span class="eyebrow">第一次申請</span>
      <h2>第一次申請要準備什麼？</h2>
      <ul class="checks">
        <li>公司登記與工廠登記相關文件</li>
        <li>近一年勞保、健保投保資料</li>
        <li>移工住宿規劃（自有宿舍或租屋）</li>
        <li>預計聘僱人數與工作內容說明</li>
      </ul>
      <p>每家工廠狀況不同，我們到廠評估後會提供完整的文件清單與準備時程，第一次申請也能順利上手。</p>
      <a class="btn btn-amber" href="/contact#calc">預約免費評估</a>
    </div>
    <figure class="split-media deco"><img src="/img/tablet-check.webp" alt="顧問以平板確認申請文件" width="540" height="589" loading="lazy" style="max-height:520px"></figure>
  </div>
</section>
'''
    write('/process', page('/process', '外籍移工申請流程｜工廠申請外籍移工 6 步驟、資格與時程－上力國際',
        '工廠申請外籍移工流程與資格：需求與名額評估、國內求才、申請招募許可、海外選工面試、入境與報到、在台管理。一般約 3～6 個月，每一步上力幫您做什麼、雇主要準備什麼一次看懂。',
        '工廠申請外籍移工流程', '六個步驟，一步一步陪您走，進度主動回報', 'process', body))

# ================= CARE =================
def care():
    items = [('calendar', '定期到廠關懷', '定期到工廠與移工面談，了解工作與生活狀況，問題在變大之前就處理。'),
             ('home', '宿舍與生活輔導', '協助安排與訪視宿舍，入境時說明在台生活規範、工作守則與相關法規。'),
             ('chat', '雙語溝通協助', '雇主與移工之間的工作指示、溝通誤會與糾紛，由雙語人員協助翻譯與協調。'),
             ('bell', '證件與期限提醒', '居留證、聘僱許可、定期健康檢查等期限事先提醒，並代辦展延、續聘與轉換。'),
             ('alert', '突發狀況處理', '移工受傷、生病或行蹤不明時，協助就醫、通報與後續申請，雇主不必自己摸索。'),
             ('doc', '法規異動通知', '移工政策有新制時主動通知，說明對您工廠的影響與應對方式。')]
    cards = ''.join(f'<div class="card">{ibox(i)}<h3>{t}</h3><p>{d}</p></div>' for i, t, d in items)
    body = f'''
<section class="section">
  <div class="wrap split">
    <div class="split-text">
      <span class="eyebrow">在台管理</span>
      <h2>工廠最怕「人來了就沒人管」</h2>
      <p>移工能不能穩定工作，關鍵在到廠後的照顧與溝通。上力國際把在台管理當成服務的核心：定期關懷、及早發現問題、清楚提醒期限。</p>
      <p>公司就在台中大肚，中部工廠有狀況時，我們能就近處理。您只要記得一支電話，<strong>找得到人，就不用擔心</strong>。</p>
    </div>
    <figure class="split-media deco"><img src="{IMG_DORM}" alt="整潔的員工宿舍房間" width="800" height="533" loading="lazy"><figcaption class="media-tag"><b>98%</b>移工留任率</figcaption></figure>
  </div>
</section>
<section class="section alt">
  <div class="wrap">
    {sec_head("六項管理服務", "從生活到法規，一路顧好", "", True)}
    <div class="grid g3">{cards}</div>
  </div>
</section>
<section class="section">
  <div class="wrap narrow">
    {sec_head("期限管理", "移工在台的重要時間點", "這些期限錯過可能被罰款，上力會事先提醒並協助辦理。")}
    <ol class="timeline">
      <li><span class="t-num">D+3</span><div class="t-card"><h3>入國健檢與入國通報</h3><p>入國後 3 個工作日內到指定醫院健檢，並完成入國通報。</p></div></li>
      <li><span class="t-num">D+15</span><div class="t-card"><h3>聘僱許可與居留證</h3><p>入國後 15 日內申請聘僱許可，並辦理居留證。</p></div></li>
      <li><span class="t-num">6/18/30</span><div class="t-card"><h3>定期健康檢查</h3><p>工作滿 6、18、30 個月的前後 30 日內，安排定期健檢。</p></div></li>
      <li><span class="t-num">期滿</span><div class="t-card"><h3>續聘、轉換或遞補</h3><p>聘僱許可最長 3 年，期滿前一起決定續聘、轉換或遞補，資深移工可評估轉任外國技術人力。</p></div></li>
      <li><span class="t-num">10年</span><div class="t-card"><h3>勞退提撥</h3><p>同一事業單位工作滿 10 年的移工，雇主須設立勞退準備金專戶按月提撥（2026 年 4 月 1 日起）。</p></div></li>
    </ol>
    <div class="callout amber" style="margin-top:32px"><p><strong>2026 年特別注意：</strong>《就業服務法》修正草案擬禁止雇主與仲介代管證件，即使移工同意也不行。現在就可以開始調整為由移工自行保管。<a href="/news/employer-compliance-2026">看完整說明 →</a></p></div>
  </div>
</section>
'''
    write('/care', page('/care', '移工在台管理服務｜定期關懷、雙語協助、期限提醒－上力國際',
        '上力國際移工在台管理：定期到廠關懷、宿舍與生活輔導、雙語溝通協助、居留證與聘僱許可期限提醒、突發狀況處理、法規異動通知。台中在地就近服務，找得到人。',
        '在台管理', '移工到廠後才是管理的開始，有事找得到人', 'care', body, crumb='在台管理'))

# ================= FAQ =================
def faq():
    old = old_main('faq.html')
    dets = ''.join(re.findall(r'<details>.*?</details>', old, re.S))
    extra = '''<details><summary>可以指定移工的國籍嗎？</summary>
      <p>可以。目前可引進的來源國為印尼、越南、泰國與菲律賓，雇主可依需求選擇。</p>
      <p>我們會依您廠內現有移工的國籍、產線溝通需求與宿舍安排給您建議。<a href="/countries">看來源國介紹</a></p></details>
    <details><summary>就業安定費每個月要繳多少？</summary>
      <p>一般製造業每人每月 2,000 元；如果使用 EXTRA 附加名額，依提高的比率為每月 5,000 到 11,000 元。</p>
      <p>2026 年起改用「本勞加薪換名額」的工廠，增加的名額就業安定費維持 2,000 元，可能比 EXTRA 更划算。<a href="/cost">看費用說明</a></p></details>
    <details><summary>移工最多可以在台灣工作幾年？</summary>
      <p>製造業移工在台累計工作最長 12 年，每次聘僱許可最長 3 年。</p>
      <p>在台工作滿 6 年、符合薪資與技術條件的移工，可以轉任「外國技術人力」，沒有工作年限限制，2026 年起製造業可全數留用。</p></details>
    <details><summary>2026 年外籍移工薪水是多少？</summary>
      <p>外籍移工薪水不得低於基本工資。2026 年起月薪最低 29,500 元、時薪 196 元，加班費依勞基法另計。</p>
      <p>雇主另需負擔就業安定費、勞健保等費用。<a href="/cost">看外籍移工費用總整理</a></p></details>
    <details><summary>外籍移工申請資格：工廠需要符合哪些條件？</summary>
      <p>一般需為依法登記的工廠，行業屬勞動部核定可聘僱外籍移工的製造業類別，並先辦理國內招募、確認本國人力不足；可聘名額依行業 3K5 級別與勞保投保人數計算。</p>
      <p>另外不能有違反勞動法令而被限制申請的情形。每家工廠狀況不同，可以先請顧問免費評估。<a href="/process">看外籍移工申請流程</a></p></details>
    <details><summary>你們服務哪些地區？</summary>
      <p>上力國際在台中大肚，是台中在地的外籍移工仲介，服務以台中、彰化、南投、苗栗等中部地區為主，可安排到廠評估與服務。彰化外籍移工仲介、南投外籍移工仲介、苗栗外籍移工仲介需求也都能就近處理，其他地區歡迎來電洽詢。</p></details>
    <details><summary>簽約後如果有問題，找得到人嗎？</summary>
      <p>找得到。每家工廠都有固定的專屬窗口，電話與 LINE 都能直接聯絡，不會簽完約就換人或找不到人。</p>
      <p>公司在台中大肚在地經營 10 年以上，中部工廠有狀況時能就近處理。</p></details>'''
    qa = re.findall(r'<details><summary>(.*?)</summary>(.*?)</details>', dets + extra, re.S)
    ld_extra = {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', a)).strip()}} for q, a in qa]}
    body = f'''
<section class="section">
  <div class="wrap narrow">
    <div class="faq-group"><h2>{ic("doc")}申請與費用</h2>{dets}</div>
    <div class="faq-group"><h2>{ic("users")}移工與服務</h2>{extra}</div>
    <p class="more-link">還有其他問題？<a class="text-link" href="/contact">直接聯絡顧問</a></p>
  </div>
</section>'''
    write('/faq', page('/faq', '外籍移工仲介常見問題｜申請資格、外籍移工薪水、費用、名額、失聯處理－上力國際',
        '工廠申請外籍移工常見問題：申請資格、外籍移工薪水、申請要多久、費用怎麼算、可聘幾名、移工失聯怎麼處理、可否指定國籍、就業安定費多少、移工可工作幾年。台中外籍移工仲介上力國際一次回答。',
        '外籍移工仲介常見問題', '雇主最常問的問題，我們一次回答', 'faq', body, ld_extra=ld_extra))

# ================= CONTACT =================
def contact():
    old = old_main('contact.html')
    calc = re.search(r'<section id="calc".*?</section>', old, re.S).group(0)
    body = f'''
<section class="section"><div class="wrap">{contact_block()}</div></section>
{calc}
<section class="section">
  <div class="wrap">
    {sec_head("聯絡之後", "我們會這樣跟您聯繫", "", True)}
    <div class="grid g3">
      <div class="card"><span class="card-num">01</span>{ibox("phone")}<h3>專屬窗口回覆</h3><p>收到訊息後由專屬窗口賴姮宇直接回覆，了解您的行業別、員工數與需求。</p></div>
      <div class="card"><span class="card-num">02</span>{ibox("pin")}<h3>到廠評估</h3><p>中部工廠可安排到廠看作業環境與宿舍，評估可聘名額與最適方案。</p></div>
      <div class="card"><span class="card-num">03</span>{ibox("doc")}<h3>書面報價與時程</h3><p>提供書面報價、文件清單與預估時程，確認後再簽約，沒有隱藏費用。</p></div>
    </div>
  </div>
</section>'''
    write('/contact', page('/contact', '聯絡上力國際｜台中・彰化・南投・苗栗外籍移工仲介，免費評估可聘名額',
        '聯絡上力國際人力資源：專屬窗口賴姮宇 0975-813-085、LINE 官方帳號、service@slhrtw.com。台中大肚在地，可安排到廠免費評估可聘移工名額。',
        '聯絡我們', '有問題直接找得到人：來電、LINE 或填寫評估表', 'contact', body, scripts='<script src="/js/lead.js" defer></script>\n', with_cta=False))

# ================= PRIVACY / NEWS INDEX =================
def privacy():
    old = old_main('privacy.html')
    inner = re.sub(r'<section class="page-hero.*?</section>', '', old, flags=re.S)
    inner = re.sub(r'<nav class="crumbs".*?</nav>\s*<h1[^>]*>.*?</h1>', '', inner, flags=re.S)
    write('/privacy', page('/privacy', '隱私權政策｜上力國際人力資源', '上力國際人力資源網站隱私權政策與個人資料蒐集告知。', '隱私權政策', '我們如何蒐集、使用與保護您的個人資料', 'faq', inner, with_cta=False))

def news_index(arts=()):
    old = old_main('news/index.html')
    grid = re.search(r'<div class="card-grid three">.*</div>', old, re.S).group(0)
    grid = grid[:grid.rfind('</div>')]
    import articles
    grid = grid.replace('<div class="card-grid three">', '<div class="card-grid three">' + articles.cards_html(arts), 1)
    body = f'<section class="section"><div class="wrap">{grid}</div></section>'
    s = page('/news/', '移工新制與雇主指南｜就業安定費、失聯處理、2026 新制整理－上力國際',
        '2026 移工新制重點整理：製造業本勞加薪換移工名額、外國技術人力留用、移工勞退提撥與就業服務法修法。台中外籍移工仲介上力國際幫雇主整理看得懂的重點。',
        '移工新制與雇主指南', '法規、費用、突發狀況，雇主最需要知道的重點整理成看得懂的文章', 'faq', body, crumb='移工新制與雇主指南')
    write('/news/', s)

if __name__ == '__main__':
    import shutil, os
    B=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'orig') + '/'
    files=['index.html','about.html','services.html','process.html','care.html','faq.html','contact.html','privacy.html','news/index.html','news/manufacturing-raise-quota.html','news/foreign-technical-worker-retention.html','news/employer-compliance-2026.html']
    if not os.path.exists(B):
        os.makedirs(B)
        for f in files: shutil.copy(ROOT+f, B+f.replace('/','_'))
    for f in files: shutil.copy(B+f.replace('/','_'), ROOT+f)
    home(); about(); services(); industries(); countries(); cost(); process(); care(); faq(); contact(); privacy()
    for f in ['news/manufacturing-raise-quota.html', 'news/foreign-technical-worker-retention.html', 'news/employer-compliance-2026.html']:
        reshell(f, '/news/')
    import articles
    arts = articles.build_all()
    news_index(arts)
    articles.sitemap(arts)
    print('ok')
