// slhrtw.com：靜態網站 + 瀏覽紀錄（含 IP，保存 180 天；訪客編號固定）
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

// 同一個瀏覽器固定用同一組訪客編號（由 /js/t.js 存在瀏覽器）；
// 瀏覽器不允許儲存時，改用 IP + 瀏覽器資訊的雜湊。
async function visitorId(body, request) {
  if (typeof body.v === 'string' && /^[0-9a-f]{16}$/.test(body.v)) return body.v;
  const ip = request.headers.get('CF-Connecting-IP') || '';
  const ua = request.headers.get('User-Agent') || '';
  const hash = new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(ip + '|' + ua)));
  return [...hash.slice(0, 8)].map(b => b.toString(16).padStart(2, '0')).join('');
}

const IP_KEEP_MS = 180 * 864e5; // IP 保存 180 天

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
  const vid = await visitorId(body, request);
  const ip = clip(request.headers.get('CF-Connecting-IP') || '', 45);
  const country = clip((request.cf && request.cf.country) || '', 4);
  const ops = [
    env.DB.prepare('INSERT INTO visitors (vid, first_ts, last_ts) VALUES (?, ?, ?) ON CONFLICT(vid) DO UPDATE SET last_ts = excluded.last_ts').bind(vid, ts, ts),
    env.DB.prepare(
      'INSERT INTO pageviews (ts, day, path, ref_host, utm_source, device, country, visitor, ip) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)'
    ).bind(ts, day, path, ref, utm, device(ua), country, vid, ip),
  ];
  if (Math.random() < 0.02) ops.push(env.DB.prepare('UPDATE pageviews SET ip = NULL WHERE ip IS NOT NULL AND ts < ?').bind(ts - IP_KEEP_MS));
  await env.DB.batch(ops);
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
