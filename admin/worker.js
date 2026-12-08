// admin.slhrtw.com：上力國際瀏覽紀錄後台（自建登入，不依賴 Zero Trust）
// 登入 = 單一密碼（PBKDF2 雜湊保存，錯 5 次鎖 15 分鐘）
// 首次設定 / 重設：用一次性設定連結 /setup?t=...（存於 admin_setup，雜湊、限時、用過即失效）
// D1 綁定：DB（slhr-analytics）

const HEADERS = {
  'X-Content-Type-Options': 'nosniff',
  'X-Frame-Options': 'DENY',
  'Referrer-Policy': 'same-origin',
  'Strict-Transport-Security': 'max-age=31536000; includeSubDomains',
  'Cache-Control': 'no-store',
  // 問題回報（匯準客服）：允許 support.huz-tech.com 的按鈕程式與回報視窗、jsDelivr 的截圖程式；回報視窗用行內樣式
  'Content-Security-Policy': "default-src 'none'; script-src 'self' https://support.huz-tech.com https://cdn.jsdelivr.net; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; connect-src 'self'; frame-src https://support.huz-tech.com; frame-ancestors 'none'; base-uri 'none'; form-action 'self'",
  'X-Robots-Tag': 'noindex, nofollow',
  'Permissions-Policy': 'camera=(), microphone=(), geolocation=()',
};
const COOKIE = '__Host-slhr_s';
const SESSION_HOURS = 12;
const MAX_FAIL = 5, FAIL_WINDOW = 15 * 60e3;
const enc = new TextEncoder();

const SCHEMA = [
  'CREATE TABLE IF NOT EXISTS admin_users (email TEXT PRIMARY KEY, pw_salt TEXT NOT NULL, pw_hash TEXT NOT NULL, totp_secret TEXT NOT NULL, last_step INTEGER NOT NULL DEFAULT 0, created_ts INTEGER NOT NULL)',
  'CREATE TABLE IF NOT EXISTS admin_sessions (id_hash TEXT PRIMARY KEY, email TEXT NOT NULL, exp INTEGER NOT NULL)',
  'CREATE TABLE IF NOT EXISTS admin_fail (k TEXT NOT NULL, ts INTEGER NOT NULL)',
  'CREATE INDEX IF NOT EXISTS admin_fail_k ON admin_fail (k, ts)',
  'CREATE TABLE IF NOT EXISTS admin_setup (token_hash TEXT PRIMARY KEY, email TEXT NOT NULL, exp INTEGER NOT NULL, totp_secret TEXT NOT NULL DEFAULT \'\')',
];
let schemaReady = false;
async function ensureSchema(env) {
  if (schemaReady) return;
  await env.DB.batch(SCHEMA.map(s => env.DB.prepare(s)));
  schemaReady = true;
}

const hex = buf => [...new Uint8Array(buf)].map(b => b.toString(16).padStart(2, '0')).join('');
const rand = n => crypto.getRandomValues(new Uint8Array(n));
const sha256 = async s => hex(await crypto.subtle.digest('SHA-256', enc.encode(s)));
function eqStr(a, b) { if (a.length !== b.length) return false; let r = 0; for (let i = 0; i < a.length; i++) r |= a.charCodeAt(i) ^ b.charCodeAt(i); return r === 0; }

async function pbkdf2(password, saltHex) {
  const key = await crypto.subtle.importKey('raw', enc.encode(password), 'PBKDF2', false, ['deriveBits']);
  const salt = Uint8Array.from(saltHex.match(/../g).map(h => parseInt(h, 16)));
  return hex(await crypto.subtle.deriveBits({ name: 'PBKDF2', hash: 'SHA-256', salt, iterations: 100000 }, key, 256));
}

function clientKey(request) { return request.headers.get('CF-Connecting-IP') || 'unknown'; }
async function tooMany(env, keys) { // 設定頁用

  const since = Date.now() - FAIL_WINDOW;
  for (const k of keys) {
    const r = await env.DB.prepare('SELECT COUNT(*) AS n FROM admin_fail WHERE k = ? AND ts > ?').bind(k, since).first();
    if (r && r.n >= MAX_FAIL) return true;
  }
  return false;
}
async function recordFail(env, keys) {
  const now = Date.now();
  await env.DB.batch([env.DB.prepare('DELETE FROM admin_fail WHERE ts < ?').bind(now - 864e5), ...keys.map(k => env.DB.prepare('INSERT INTO admin_fail (k, ts) VALUES (?, ?)').bind(k, now))]);
}

function getCookie(request, name) {
  const c = request.headers.get('Cookie') || '';
  for (const part of c.split(/;\s*/)) { const i = part.indexOf('='); if (i > 0 && part.slice(0, i) === name) return part.slice(i + 1); }
  return '';
}
async function currentUser(request, env) {
  const tok = getCookie(request, COOKIE);
  if (!/^[0-9a-f]{64}$/.test(tok)) return null;
  const row = await env.DB.prepare('SELECT email, exp FROM admin_sessions WHERE id_hash = ?').bind(await sha256(tok)).first();
  if (!row || row.exp < Date.now()) return null;
  return row.email;
}
async function newSession(env, email) {
  const tok = hex(rand(32));
  const now = Date.now();
  await env.DB.batch([
    env.DB.prepare('DELETE FROM admin_sessions WHERE exp < ?').bind(now),
    env.DB.prepare('INSERT INTO admin_sessions (id_hash, email, exp) VALUES (?, ?, ?)').bind(await sha256(tok), email, now + SESSION_HOURS * 3600e3),
  ]);
  return `${COOKIE}=${tok}; Path=/; Secure; HttpOnly; SameSite=Strict; Max-Age=${SESSION_HOURS * 3600}`;
}

function respond(body, type, status = 200, extra = {}) {
  return new Response(body, { status, headers: { ...HEADERS, 'Content-Type': type, ...extra } });
}
const redirect = (to, extra = {}) => new Response(null, { status: 303, headers: { ...HEADERS, Location: to, ...extra } });
const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
function page(title, inner, status = 200) {
  return respond(`<!doctype html><html lang="zh-Hant-TW"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex, nofollow"><title>${esc(title)}｜上力國際後台</title><link rel="apple-touch-icon" href="https://slhrtw.com/img/admin-touch-icon.png"><meta name="apple-mobile-web-app-title" content="上力流量後台"><link rel="stylesheet" href="/app.css"></head><body><header class="top"><div class="wrap"><strong>上力國際</strong> 網站瀏覽後台</div></header><main class="wrap"><div class="auth">${inner}</div></main></body></html>`, 'text/html; charset=utf-8', status);
}
function sameOrigin(request) {
  const sfs = request.headers.get('Sec-Fetch-Site');
  if (sfs) return sfs === 'same-origin';
  const o = request.headers.get('Origin');
  return !!o && o === new URL(request.url).origin;
}

function loginPage(msg = '', status = 200) {
  return page('登入', `<h1>登入後台</h1>${msg ? `<div class="err">${esc(msg)}</div>` : ''}
<form method="post" action="/login" autocomplete="on">
<input type="text" name="u" value="admin" autocomplete="username" hidden>
<label for="p">密碼</label><input id="p" name="password" type="password" autocomplete="current-password" autofocus required>
<button type="submit">登入</button></form>`, status);
}

async function handleLogin(request, env) {
  if (!sameOrigin(request)) return loginPage('請重新整理頁面後再試一次。', 400);
  const f = await request.formData();
  const password = String(f.get('password') || '').slice(0, 200);
  const keys = ['ip:' + await sha256(clientKey(request)), 'all'];
  const since = Date.now() - FAIL_WINDOW;
  const ipFails = await env.DB.prepare('SELECT COUNT(*) AS n FROM admin_fail WHERE k = ? AND ts > ?').bind(keys[0], since).first();
  const allFails = await env.DB.prepare('SELECT COUNT(*) AS n FROM admin_fail WHERE k = ? AND ts > ?').bind('all', since).first();
  if ((ipFails && ipFails.n >= MAX_FAIL) || (allFails && allFails.n >= 50)) return loginPage('錯誤次數太多，請 15 分鐘後再試。', 429);
  const u = await env.DB.prepare('SELECT * FROM admin_users ORDER BY created_ts LIMIT 1').first();
  const h = await pbkdf2(password, u ? u.pw_salt : '00'.repeat(16));
  if (!u || !eqStr(h, u.pw_hash)) { await recordFail(env, keys); return loginPage('密碼不正確。', 401); }
  return redirect('/', { 'Set-Cookie': await newSession(env, u.email) });
}

function pwPage(msg = '', ok = false, status = 200) {
  return page('修改密碼', `<h1>修改密碼</h1>${msg ? `<div class="${ok ? 'okmsg' : 'err'}">${esc(msg)}</div>` : ''}
<form method="post" action="/password">
<input type="text" name="u" value="admin" autocomplete="username" hidden>
<label for="p0">目前密碼</label><input id="p0" name="p0" type="password" autocomplete="current-password" required>
<label for="p1">新密碼（至少 8 個字）</label><input id="p1" name="p1" type="password" autocomplete="new-password" minlength="8" required>
<label for="p2">再輸入一次新密碼</label><input id="p2" name="p2" type="password" autocomplete="new-password" minlength="8" required>
<button type="submit">儲存新密碼</button></form><p class="steps"><a href="/">← 回到後台</a></p>`, status);
}
async function handlePassword(request, env, email) {
  if (request.method !== 'POST') return pwPage();
  if (!sameOrigin(request)) return pwPage('請重新整理頁面後再試一次。', false, 400);
  const f = await request.formData();
  const p0 = String(f.get('p0') || '').slice(0, 200), p1 = String(f.get('p1') || ''), p2 = String(f.get('p2') || '');
  const keys = ['ip:' + await sha256(clientKey(request))];
  if (await tooMany(env, keys)) return pwPage('錯誤次數太多，請 15 分鐘後再試。', false, 429);
  const u = await env.DB.prepare('SELECT * FROM admin_users WHERE email = ?').bind(email).first();
  if (!u || !eqStr(await pbkdf2(p0, u.pw_salt), u.pw_hash)) { await recordFail(env, keys); return pwPage('目前密碼不正確。', false, 401); }
  if (p1.length < 8 || p1.length > 200) return pwPage('新密碼至少要 8 個字。', false, 400);
  if (p1 !== p2) return pwPage('兩次輸入的新密碼不一樣。', false, 400);
  const salt = hex(rand(16));
  const tok = getCookie(request, COOKIE);
  await env.DB.batch([
    env.DB.prepare('UPDATE admin_users SET pw_salt = ?, pw_hash = ? WHERE email = ?').bind(salt, await pbkdf2(p1, salt), email),
    env.DB.prepare('DELETE FROM admin_sessions WHERE email = ? AND id_hash <> ?').bind(email, await sha256(tok)),
  ]);
  return pwPage('密碼已更新，下次登入請用新密碼。', true);
}

async function setupRow(env, t) {
  if (!/^[0-9a-f]{48}$/.test(t)) return null;
  const row = await env.DB.prepare('SELECT * FROM admin_setup WHERE token_hash = ?').bind(await sha256(t)).first();
  return row && row.exp > Date.now() ? row : null;
}
function setupPage(t, row, msg = '', status = 200) {
  return page('設定密碼', `<h1>設定後台密碼</h1>${msg ? `<div class="err">${esc(msg)}</div>` : ''}
<p class="steps">設定完成後，之後打開 admin.slhrtw.com 輸入這個密碼就能進入。</p>
<form method="post" action="/setup">
<input type="hidden" name="t" value="${esc(t)}">
<input type="text" name="u" value="admin" autocomplete="username" hidden>
<label for="p1">設定密碼（至少 8 個字）</label><input id="p1" name="p1" type="password" autocomplete="new-password" minlength="8" required>
<label for="p2">再輸入一次</label><input id="p2" name="p2" type="password" autocomplete="new-password" minlength="8" required>
<button type="submit">完成設定</button></form>`, status);
}
async function handleSetup(request, env, url) {
  const invalid = () => page('連結無效', '<h1>設定連結無效</h1><p>這個設定連結已經用過或過期了。需要重設請聯絡網站管理人員。</p>', 410);
  if (request.method === 'GET') {
    const t = url.searchParams.get('t') || '';
    const row = await setupRow(env, t);
    if (!row) return invalid();
    return setupPage(t, row);
  }
  if (!sameOrigin(request)) return invalid();
  const f = await request.formData();
  const t = String(f.get('t') || '');
  const keys = ['ip:' + await sha256(clientKey(request))];
  if (await tooMany(env, keys)) return page('請稍候', '<h1>錯誤次數太多</h1><p>請 15 分鐘後再試。</p>', 429);
  const row = await setupRow(env, t);
  if (!row) return invalid();
  const p1 = String(f.get('p1') || ''), p2 = String(f.get('p2') || '');
  if (p1.length < 8 || p1.length > 200) return setupPage(t, row, '密碼至少要 8 個字。', 400);
  if (p1 !== p2) return setupPage(t, row, '兩次輸入的密碼不一樣。', 400);
  const salt = hex(rand(16));
  const hash = await pbkdf2(p1, salt);
  await env.DB.batch([
    env.DB.prepare('INSERT INTO admin_users (email, pw_salt, pw_hash, totp_secret, last_step, created_ts) VALUES (?, ?, ?, ?, ?, ?) ON CONFLICT(email) DO UPDATE SET pw_salt = excluded.pw_salt, pw_hash = excluded.pw_hash, totp_secret = excluded.totp_secret, last_step = excluded.last_step').bind(row.email, salt, hash, '', 0, Date.now()),
    env.DB.prepare('DELETE FROM admin_setup WHERE token_hash = ?').bind(row.token_hash),
    env.DB.prepare('DELETE FROM admin_sessions WHERE email = ?').bind(row.email),
  ]);
  return redirect('/', { 'Set-Cookie': await newSession(env, row.email) });
}

function taipeiDay(ts) {
  return new Date(ts + 8 * 3600e3).toISOString().slice(0, 10);
}

async function stats(env, days) {
  const now = Date.now();
  const today = taipeiDay(now);
  const since = taipeiDay(now - (days - 1) * 864e5);
  const q = (sql, ...args) => env.DB.prepare(sql).bind(...args).all().then(r => r.results);
  const [daily, pages, refs, devices, countries, journeys, leadsDaily, leadsMethod] = await Promise.all([
    q('SELECT day, COUNT(*) AS views, COUNT(DISTINCT visitor) AS visitors FROM pageviews WHERE day >= ? GROUP BY day ORDER BY day', since),
    q('SELECT path, COUNT(*) AS views, COUNT(DISTINCT day || visitor) AS visitors FROM pageviews WHERE day >= ? GROUP BY path ORDER BY views DESC LIMIT 20', since),
    q("SELECT CASE WHEN utm_source <> '' THEN utm_source || '（廣告標記）' ELSE ref_host END AS source, COUNT(*) AS views FROM pageviews WHERE day >= ? AND ref_host <> '(站內)' GROUP BY source ORDER BY views DESC LIMIT 12", since),
    q('SELECT device, COUNT(*) AS views FROM pageviews WHERE day >= ? GROUP BY device ORDER BY views DESC', since),
    q('SELECT country, COUNT(*) AS views FROM pageviews WHERE day >= ? GROUP BY country ORDER BY views DESC LIMIT 10', since),
    q("SELECT day, visitor, (SELECT num FROM visitors v WHERE v.vid = t.visitor) AS num, (SELECT first_ts FROM visitors v WHERE v.vid = t.visitor) AS first_ts, MAX(ts) AS last_ts, COUNT(*) AS views, MAX(device) AS device, MAX(country) AS country, MAX(ip) AS ip, GROUP_CONCAT(path, ' → ') AS paths, MAX(CASE WHEN ref_host NOT IN ('(站內)') THEN ref_host END) AS source FROM (SELECT * FROM pageviews WHERE day >= ? ORDER BY ts) t GROUP BY day, visitor ORDER BY last_ts DESC LIMIT 80", taipeiDay(now - 6 * 864e5)),
    q('SELECT day, COUNT(*) AS leads FROM leads WHERE day >= ? GROUP BY day ORDER BY day', since),
    q('SELECT method, COUNT(*) AS leads FROM leads WHERE day >= ? GROUP BY method ORDER BY leads DESC', since),
  ]);
  for (const j of journeys) {
    const dayStart = Date.parse(j.day + 'T00:00:00+08:00');
    j.vlabel = j.num ? '#' + String(j.num).padStart(4, '0') + (j.first_ts && j.first_ts < dayStart ? '（回訪）' : '') : '—';
    j.ip = j.ip || '—';
  }
  return { today, since, days, daily, pages, refs, devices, countries, journeys, leadsDaily, leadsMethod };
}


export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.protocol !== 'https:') return respond('HTTPS only', 'text/plain', 400);
    await ensureSchema(env);
    if (url.pathname === '/app.css') return respond(APP_CSS, 'text/css; charset=utf-8');
    if (url.pathname === '/setup') return handleSetup(request, env, url);
    if (url.pathname === '/login') return request.method === 'POST' ? handleLogin(request, env) : loginPage();
    if (url.pathname === '/logout') {
      const tok = getCookie(request, COOKIE);
      if (/^[0-9a-f]{64}$/.test(tok)) await env.DB.prepare('DELETE FROM admin_sessions WHERE id_hash = ?').bind(await sha256(tok)).run();
      return redirect('/login', { 'Set-Cookie': `${COOKIE}=; Path=/; Secure; HttpOnly; SameSite=Strict; Max-Age=0` });
    }
    const user = await currentUser(request, env);
    if (!user) {
      if (url.pathname.startsWith('/api/')) return respond('{"error":"login"}', 'application/json', 401);
      return redirect('/login');
    }
    if (url.pathname === '/password') return handlePassword(request, env, user);
    if (url.pathname === '/api/stats') {
      const d = parseInt(url.searchParams.get('days') || '30', 10);
      const days = [1, 7, 30, 90].includes(d) ? d : 30;
      return respond(JSON.stringify({ user, ...(await stats(env, days)) }), 'application/json; charset=utf-8');
    }
    if (url.pathname === '/app.js') return respond(APP_JS, 'text/javascript; charset=utf-8');
    if (url.pathname === '/' || url.pathname === '/index.html') return respond(INDEX_HTML, 'text/html; charset=utf-8');
    return respond('Not found', 'text/plain; charset=utf-8', 404);
  },
};

const INDEX_HTML = `<!doctype html>
<html lang="zh-Hant-TW">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>上力國際｜網站瀏覽後台</title>
<link rel="apple-touch-icon" href="https://slhrtw.com/img/admin-touch-icon.png"><meta name="apple-mobile-web-app-title" content="上力流量後台">
<link rel="stylesheet" href="/app.css">
</head>
<body>
<header class="top">
  <div class="wrap row">
    <div><strong>上力國際</strong> 網站瀏覽後台</div>
    <div class="who"><span id="who"></span>　<a href="#" id="report">問題回報</a>　<a href="/password">修改密碼</a>　<a href="/logout">登出</a></div>
  </div>
</header>
<main class="wrap">
  <div class="row head">
    <h1>客戶瀏覽情況</h1>
    <div class="ranges" role="group" aria-label="時間範圍">
      <button type="button" data-days="1">今天</button>
      <button type="button" data-days="7">近 7 天</button>
      <button type="button" data-days="30" class="on">近 30 天</button>
      <button type="button" data-days="90">近 90 天</button>
    </div>
  </div>
  <p class="lede" id="lede">載入中…</p>
  <section class="kpis">
    <div class="card"><span class="label">今天訪客</span><span class="num" id="k-today">—</span><span class="note" id="k-today-pv"></span></div>
    <div class="card"><span class="label">期間訪客人次</span><span class="num" id="k-visitors">—</span><span class="note">每日不重複訪客加總</span></div>
    <div class="card"><span class="label">期間瀏覽頁數</span><span class="num" id="k-views">—</span><span class="note" id="k-ppv"></span></div>
    <div class="card"><span class="label">試算表單送出</span><span class="num" id="k-leads">—</span><span class="note" id="k-leads-note"></span></div>
  </section>
  <section class="panel">
    <h2>每日訪客與瀏覽頁數</h2>
    <div class="legend"><span><i class="c1"></i>訪客</span><span><i class="c2"></i>瀏覽頁數</span></div>
    <div id="chart" class="chart"></div>
  </section>
  <section class="grid">
    <div class="panel"><h2>熱門頁面</h2><table><thead><tr><th>頁面</th><th class="n">瀏覽</th><th class="n">訪客</th></tr></thead><tbody id="t-pages"></tbody></table></div>
    <div class="panel"><h2>客戶從哪裡來</h2><table><thead><tr><th>來源</th><th class="n">瀏覽</th></tr></thead><tbody id="t-refs"></tbody></table></div>
    <div class="panel"><h2>使用裝置</h2><table><thead><tr><th>裝置</th><th class="n">瀏覽</th></tr></thead><tbody id="t-dev"></tbody></table></div>
    <div class="panel"><h2>國家</h2><table><thead><tr><th>國家</th><th class="n">瀏覽</th></tr></thead><tbody id="t-ctry"></tbody></table></div>
  </section>
  <section class="panel">
    <h2>最近的訪客（近 7 天）</h2>
    <p class="sub">每一列是一位訪客當天看過的頁面，依時間先後排列。同一個瀏覽器固定使用同一個訪客編號，標示「回訪」代表之前來過。</p>
    <div class="scroll"><table><thead><tr><th>最後瀏覽</th><th>訪客編號</th><th>IP 位址</th><th>來源</th><th>裝置</th><th class="n">頁數</th><th>看過的頁面</th></tr></thead><tbody id="t-journeys"></tbody></table></div>
  </section>
  <p class="foot">記錄網頁路徑、來源網站、裝置、國家與 IP 位址（IP 保存 180 天）；已排除常見搜尋引擎爬蟲。時間為台灣時間。</p>
</main>
<script src="https://support.huz-tech.com/widget.js" data-key="nkxqnjxe35d7" data-button="none" defer></script>
<script src="/app.js"></script>
</body>
</html>`;

const APP_CSS = `:root{--blue:#0070C1;--ink:#1F2933;--muted:#52606D;--line:#E4E7EB;--bg:#F5F7FA;--ok:#00873C;--amber:#F2A33A}
*{box-sizing:border-box}body{margin:0;font-family:"Noto Sans TC",system-ui,-apple-system,"Microsoft JhengHei",sans-serif;color:var(--ink);background:var(--bg);font-size:15px;line-height:1.6}
.wrap{max-width:1200px;margin:0 auto;padding:0 20px}.row{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:12px}
.top{background:#0B2340;color:#fff;padding:12px 0}.who{font-size:13px;color:#C9D8E8}.who a{color:#fff}
.auth{max-width:420px;margin:48px auto;background:#fff;border:1px solid var(--line);border-radius:12px;padding:24px}.auth h1{font-size:22px;margin-bottom:8px}.auth label{display:block;margin:14px 0 4px;font-weight:600;font-size:14px}.auth input{width:100%;font:inherit;padding:10px;border:1px solid #CBD2D9;border-radius:8px}.auth button{margin-top:18px;width:100%;font:inherit;font-weight:700;padding:12px;border:0;border-radius:8px;background:var(--blue);color:#fff;cursor:pointer}.err{background:#FDECEC;color:#A61B1B;padding:8px 12px;border-radius:8px;margin:10px 0}.okmsg{background:#E6F4EA;color:#0B5D2A;padding:8px 12px;border-radius:8px;margin:10px 0}.key{font-family:ui-monospace,Menlo,monospace;font-size:18px;letter-spacing:1px;background:var(--bg);padding:10px;border-radius:8px;text-align:center;word-break:break-all}.steps{padding-left:20px;color:var(--muted);font-size:14px}
.head{margin:24px 0 4px}h1{margin:0;font-size:26px;color:var(--blue)}h2{margin:0 0 10px;font-size:17px}
.ranges{display:flex;gap:6px;flex-wrap:wrap}.ranges button{font:inherit;border:1px solid var(--line);background:#fff;padding:6px 12px;border-radius:999px;cursor:pointer}.ranges button.on{background:var(--blue);color:#fff;border-color:var(--blue)}
.lede{color:var(--muted);margin:4px 0 20px}.lede b{color:var(--ink)}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:12px;margin-bottom:16px}
.card,.panel{background:#fff;border:1px solid var(--line);border-radius:12px;padding:16px}.card{display:flex;flex-direction:column;gap:2px}
.label{font-size:13px;color:var(--muted)}.num{font-size:30px;font-weight:700;font-variant-numeric:tabular-nums}.note{font-size:12px;color:var(--muted)}
.panel{margin-bottom:16px}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:16px}.grid .panel{margin:0}.grid{margin-bottom:16px}
table{width:100%;border-collapse:collapse}th,td{text-align:left;padding:6px 4px;border-bottom:1px solid var(--line);vertical-align:top}th{font-size:12px;color:var(--muted);font-weight:600}
.n{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}td.path{word-break:break-all}.bar{display:block;height:4px;border-radius:2px;background:var(--blue);margin-top:3px}
.scroll{overflow-x:auto}.sub{margin:-4px 0 10px;color:var(--muted);font-size:13px}.muted{color:var(--muted)}
.chart{position:relative;min-height:220px}.chart svg{display:block;width:100%}.legend{display:flex;gap:16px;font-size:12px;color:var(--muted);margin-bottom:4px}.legend i{display:inline-block;width:12px;height:4px;border-radius:2px;margin-right:6px;vertical-align:middle}
.c1{background:var(--blue)}.c2{background:var(--amber)}.tip{position:absolute;top:0;background:#fff;border:1px solid var(--line);box-shadow:0 4px 12px rgba(0,0,0,.12);border-radius:8px;padding:4px 8px;font-size:12px;pointer-events:none;white-space:nowrap}
.foot{color:var(--muted);font-size:12px;margin:8px 0 40px}`;

const APP_JS = `(function(){
'use strict';
var fmt=function(n){return Number(n||0).toLocaleString('zh-TW');};
var tz={timeZone:'Asia/Taipei'};
function el(tag,text,cls){var e=document.createElement(tag);if(text!=null)e.textContent=text;if(cls)e.className=cls;return e;}
function rows(id,list,cols,empty){var tb=document.getElementById(id);tb.replaceChildren();if(!list.length){var tr=el('tr');var td=el('td',empty||'尚無資料','muted');td.colSpan=cols.length;tr.append(td);tb.append(tr);return;}
 var max=Math.max.apply(null,list.map(function(r){return r[cols[1].k]||0;}))||1;
 list.forEach(function(r){var tr=el('tr');cols.forEach(function(c,i){var td=el('td',c.f?c.f(r[c.k],r):String(r[c.k]==null?'':r[c.k]),c.n?'n':(c.cls||''));if(i===0&&c.bar){var b=el('span',null,'bar');b.style.width=((r[cols[1].k]||0)/max*100)+'%';td.append(b);}tr.append(td);});tb.append(tr);});}
var DEV={desktop:'電腦',mobile:'手機',tablet:'平板'};
var PAGE={'/':'首頁','/about':'關於我們','/services':'服務項目','/process':'聘僱流程','/care':'在台管理','/faq':'常見問題','/contact':'聯絡我們','/privacy':'隱私權政策','/news/':'新制專區','/news/manufacturing-raise-quota':'文章：加薪換名額','/news/foreign-technical-worker-retention':'文章：外國技術人力','/news/employer-compliance-2026':'文章：勞退與就服法'};
function pname(p){return PAGE[p]||p;}
function chart(daily,since,days){var box=document.getElementById('chart');box.replaceChildren();
 var map={};daily.forEach(function(d){map[d.day]=d;});var pts=[];var start=new Date(since+'T00:00:00Z');
 for(var i=0;i<days;i++){var d=new Date(start.getTime()+i*864e5).toISOString().slice(0,10);var r=map[d]||{visitors:0,views:0};pts.push({day:d,v:r.visitors,p:r.views});}
 var W=Math.max(300,box.clientWidth),H=220,m={t:10,r:10,b:24,l:36};var max=Math.max(1,Math.max.apply(null,pts.map(function(x){return Math.max(x.v,x.p);})));
 var ns='http://www.w3.org/2000/svg';var svg=document.createElementNS(ns,'svg');svg.setAttribute('viewBox','0 0 '+W+' '+H);svg.setAttribute('role','img');svg.setAttribute('aria-label','每日訪客與瀏覽頁數');
 var bw=(W-m.l-m.r)/pts.length;var y=function(v){return H-m.b-(v/max)*(H-m.t-m.b);};
 for(var g=0;g<=4;g++){var gv=Math.round(max*g/4);var ln=document.createElementNS(ns,'line');ln.setAttribute('x1',m.l);ln.setAttribute('x2',W-m.r);ln.setAttribute('y1',y(gv));ln.setAttribute('y2',y(gv));ln.setAttribute('stroke','#E4E7EB');svg.append(ln);var tx=document.createElementNS(ns,'text');tx.setAttribute('x',m.l-6);tx.setAttribute('y',y(gv)+4);tx.setAttribute('text-anchor','end');tx.setAttribute('font-size','11');tx.setAttribute('fill','#52606D');tx.textContent=gv;svg.append(tx);}
 var tip=el('div',null,'tip');tip.hidden=true;
 pts.forEach(function(p,i){var x=m.l+i*bw;var w=Math.max(1,bw*0.38);
  [[p.v,'#0070C1',0],[p.p,'#F2A33A',w]].forEach(function(s){var r=document.createElementNS(ns,'rect');r.setAttribute('x',x+bw*0.1+s[2]);r.setAttribute('y',y(s[0]));r.setAttribute('width',w);r.setAttribute('height',H-m.b-y(s[0]));r.setAttribute('fill',s[1]);svg.append(r);});
  var hit=document.createElementNS(ns,'rect');hit.setAttribute('x',x);hit.setAttribute('y',m.t);hit.setAttribute('width',bw);hit.setAttribute('height',H-m.t-m.b);hit.setAttribute('fill','transparent');
  hit.addEventListener('pointerenter',function(){tip.hidden=false;tip.textContent=p.day+'　訪客 '+fmt(p.v)+'　瀏覽 '+fmt(p.p);var sx=box.clientWidth/W;tip.style.left=Math.max(0,Math.min(box.clientWidth-tip.offsetWidth,(x+bw/2)*sx-70))+'px';});
  hit.addEventListener('pointerleave',function(){tip.hidden=true;});svg.append(hit);
  var every=Math.ceil(pts.length/8);if(i%every===0){var t=document.createElementNS(ns,'text');t.setAttribute('x',x+bw/2);t.setAttribute('y',H-6);t.setAttribute('text-anchor','middle');t.setAttribute('font-size','11');t.setAttribute('fill','#52606D');t.textContent=p.day.slice(5).replace('-','/');svg.append(t);}
 });
 box.append(svg,tip);}
var days=30;
function load(){document.getElementById('lede').textContent='載入中…';
 fetch('/api/stats?days='+days,{credentials:'same-origin'}).then(function(r){if(r.status===401){location.href='/login';throw new Error('請重新登入');}if(!r.ok)throw new Error(r.status);return r.json();}).then(function(d){
  document.getElementById('who').textContent='登入：'+d.user;
  var t=d.daily.filter(function(x){return x.day===d.today;})[0]||{visitors:0,views:0};
  var V=d.daily.reduce(function(s,x){return s+x.visitors;},0),P=d.daily.reduce(function(s,x){return s+x.views;},0),L=d.leadsDaily.reduce(function(s,x){return s+x.leads;},0);
  document.getElementById('k-today').textContent=fmt(t.visitors);document.getElementById('k-today-pv').textContent='今天瀏覽 '+fmt(t.views)+' 頁';
  document.getElementById('k-visitors').textContent=fmt(V);document.getElementById('k-views').textContent=fmt(P);
  document.getElementById('k-ppv').textContent=V?('平均每位看 '+(P/V).toFixed(1)+' 頁'):'';
  document.getElementById('k-leads').textContent=fmt(L);
  document.getElementById('k-leads-note').textContent=d.leadsMethod.map(function(x){return ({line:'LINE',mail:'Email',tel:'電話'}[x.method]||'其他')+' '+x.leads;}).join('、')||'期間內尚無';
  var top=d.pages[0];var lede=document.getElementById('lede');lede.replaceChildren();
  lede.append(document.createTextNode((days===1?'今天':'近 '+days+' 天')+'共有 '),el('b',fmt(V)),document.createTextNode(' 人次造訪、瀏覽 '),el('b',fmt(P)),document.createTextNode(' 頁'+(top?'，最多人看的是「':'。')));
  if(top){lede.append(el('b',pname(top.path)),document.createTextNode('」。'));}
  chart(d.daily,d.since,d.days);
  rows('t-pages',d.pages,[{k:'path',f:function(v){return pname(v);},bar:true,cls:'path'},{k:'views',n:1,f:fmt},{k:'visitors',n:1,f:fmt}]);
  rows('t-refs',d.refs,[{k:'source',bar:true},{k:'views',n:1,f:fmt}]);
  rows('t-dev',d.devices,[{k:'device',f:function(v){return DEV[v]||v;},bar:true},{k:'views',n:1,f:fmt}]);
  rows('t-ctry',d.countries,[{k:'country',f:function(v){return v||'未知';},bar:true},{k:'views',n:1,f:fmt}]);
  rows('t-journeys',d.journeys,[{k:'last_ts',f:function(v){return new Date(v).toLocaleString('zh-TW',Object.assign({month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit'},tz));}},{k:'vlabel'},{k:'ip'},{k:'source',f:function(v){return v||'(站內)';}},{k:'device',f:function(v){return DEV[v]||v;}},{k:'views',n:1,f:fmt},{k:'paths',cls:'path',f:function(v){return String(v||'').split(' → ').map(pname).join(' → ');}}],'近 7 天還沒有訪客紀錄');
 }).catch(function(e){document.getElementById('lede').textContent='資料載入失敗（'+e.message+'），請重新整理。';});}
document.querySelectorAll('.ranges button').forEach(function(b){b.addEventListener('click',function(){document.querySelectorAll('.ranges button').forEach(function(x){x.classList.toggle('on',x===b);});days=parseInt(b.getAttribute('data-days'),10);load();});});
window.addEventListener('resize',function(){clearTimeout(window.__rt);window.__rt=setTimeout(load,400);});
var rp=document.getElementById('report');if(rp)rp.addEventListener('click',function(e){e.preventDefault();if(window.HuzSupport)window.HuzSupport.open('網站瀏覽後台');else window.open('https://support.huz-tech.com/r/nkxqnjxe35d7','_blank','noopener');});
load();
})();`;
