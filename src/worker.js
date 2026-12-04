// slhrtw.com：靜態網站 + 匿名瀏覽紀錄
// /api/t           記錄一次頁面瀏覽（由 /js/t.js 送出）
// /api/lead-event  記錄試算表單送出方式（只存方式與行業別，不存任何個資）
// 其餘請求交給靜態檔案。

const BOT = /bot|crawl|spider|slurp|headless|lighthouse|preview|facebookexternalhit|curl|wget|python|monitor/i;
const SEC_HEADERS = {
  'X-Content-Type-Options': 'nosniff',
  'Referrer-Policy': 'strict-origin-when-cross-origin',
  'Cache-Control': 'no-store',
};

function taipeiDay(ts) {
  return new Date(ts + 8 * 3600e3).toISOString().slice(0, 10);
}

async function dailySalt(env, day) {
  const row = await env.DB.prepare('SELECT salt FROM salts WHERE day = ?').bind(day).first();
  if (row) return row.salt;
  const bytes = crypto.getRandomValues(new Uint8Array(16));
  const salt = [...bytes].map(b => b.toString(16).padStart(2, '0')).join('');
  await env.DB.prepare('INSERT OR IGNORE INTO salts (day, salt) VALUES (?, ?)').bind(day, salt).run();
  const again = await env.DB.prepare('SELECT salt FROM salts WHERE day = ?').bind(day).first();
  // 舊的 salt 只留 2 天，之後無法反推任何人
  await env.DB.prepare("DELETE FROM salts WHERE day < date(?, '-2 day')").bind(day).run();
  return again.salt;
}

async function visitorId(env, day, request) {
  const ip = request.headers.get('CF-Connecting-IP') || '';
  const ua = request.headers.get('User-Agent') || '';
  const salt = await dailySalt(env, day);
  const data = new TextEncoder().encode(salt + '|' + ip + '|' + ua);
  const hash = new Uint8Array(await crypto.subtle.digest('SHA-256', data));
  return [...hash.slice(0, 8)].map(b => b.toString(16).padStart(2, '0')).join('');
}

function device(ua) {
  if (/iPad|Tablet/i.test(ua)) return 'tablet';
  if (/Mobi|Android|iPhone/i.test(ua)) return 'mobile';
  return 'desktop';
}

function clip(v, n) {
  return typeof v === 'string' ? v.slice(0, n) : '';
}

async function readJson(request) {
  const text = await request.text();
  if (text.length > 2048) return null;
  try { return JSON.parse(text); } catch { return null; }
}

function sameSite(request) {
  const origin = request.headers.get('Origin');
  if (!origin) return true; // sendBeacon 在部分瀏覽器不帶 Origin
  try { return new URL(origin).hostname === new URL(request.url).hostname; } catch { return false; }
}

async function track(request, env) {
  const ua = request.headers.get('User-Agent') || '';
  if (BOT.test(ua) || !sameSite(request)) return new Response(null, { status: 204, headers: SEC_HEADERS });
  const body = await readJson(request);
  if (!body) return new Response(null, { status: 400, headers: SEC_HEADERS });
  const path = clip(body.p, 200);
  if (!path.startsWith('/') || path.startsWith('/api/')) return new Response(null, { status: 400, headers: SEC_HEADERS });

  const host = new URL(request.url).hostname;
  let ref = '(直接輸入)';
  try {
    const r = clip(body.r, 500);
    if (r) {
      const h = new URL(r).hostname.replace(/^www\./, '');
      ref = h === host.replace(/^www\./, '') ? '(站內)' : h;
    }
  } catch { ref = '(未知)'; }
  let utm = '';
  try { utm = clip(new URLSearchParams(clip(body.s, 300)).get('utm_source') || '', 60); } catch {}

  const ts = Date.now();
  const day = taipeiDay(ts);
  const vid = await visitorId(env, day, request);
  const country = clip((request.cf && request.cf.country) || '', 4);
  await env.DB.prepare(
    'INSERT INTO pageviews (ts, day, path, ref_host, utm_source, device, country, visitor) VALUES (?, ?, ?, ?, ?, ?, ?, ?)'
  ).bind(ts, day, path, ref, utm, device(ua), country, vid).run();
  return new Response(null, { status: 204, headers: SEC_HEADERS });
}

async function leadEvent(request, env) {
  const ua = request.headers.get('User-Agent') || '';
  if (BOT.test(ua) || !sameSite(request)) return new Response(null, { status: 204, headers: SEC_HEADERS });
  const body = await readJson(request);
  if (!body) return new Response(null, { status: 400, headers: SEC_HEADERS });
  const method = ['line', 'mail', 'tel'].includes(body.m) ? body.m : 'other';
  const industry = clip(body.i, 30);
  const ts = Date.now();
  await env.DB.prepare('INSERT INTO leads (ts, day, method, industry) VALUES (?, ?, ?, ?)')
    .bind(ts, taipeiDay(ts), method, industry).run();
  return new Response(null, { status: 204, headers: SEC_HEADERS });
}

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    if (url.pathname === '/api/t' && request.method === 'POST') {
      try { return await track(request, env); } catch { return new Response(null, { status: 204, headers: SEC_HEADERS }); }
    }
    if (url.pathname === '/api/lead-event' && request.method === 'POST') {
      try { return await leadEvent(request, env); } catch { return new Response(null, { status: 204, headers: SEC_HEADERS }); }
    }
    if (url.pathname.startsWith('/api/')) {
      return new Response('Not found', { status: 404, headers: SEC_HEADERS });
    }
    return env.ASSETS.fetch(request);
  },
};
