(function () {
  'use strict';
  try {
    var data = JSON.stringify({ p: location.pathname, s: location.search, r: document.referrer });
    if (navigator.sendBeacon) {
      navigator.sendBeacon('/api/t', new Blob([data], { type: 'application/json' }));
    } else {
      fetch('/api/t', { method: 'POST', body: data, headers: { 'Content-Type': 'application/json' }, keepalive: true });
    }
  } catch (e) {}
})();
