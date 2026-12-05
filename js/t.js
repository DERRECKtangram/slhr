(function () {
  'use strict';
  try {
    var v = '';
    try {
      v = localStorage.getItem('sl_vid') || '';
      if (!/^[0-9a-f]{16}$/.test(v)) {
        var b = new Uint8Array(8);
        crypto.getRandomValues(b);
        v = Array.prototype.map.call(b, function (x) { return ('0' + x.toString(16)).slice(-2); }).join('');
        localStorage.setItem('sl_vid', v);
      }
    } catch (e) { v = ''; }
    var data = JSON.stringify({ p: location.pathname, s: location.search, r: document.referrer, v: v });
    if (navigator.sendBeacon) {
      navigator.sendBeacon('/api/t', new Blob([data], { type: 'application/json' }));
    } else {
      fetch('/api/t', { method: 'POST', body: data, headers: { 'Content-Type': 'application/json' }, keepalive: true });
    }
  } catch (e) {}
})();
