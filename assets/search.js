(function () {
  var idx = JSON.parse(document.getElementById('idx').textContent);
  var box = document.getElementById('results');
  var esc = function (s) {
    return String(s).replace(/[&<>"]/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c];
    });
  };
  document.getElementById('q').addEventListener('input', function (e) {
    var terms = e.target.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
    if (!terms.length) { box.innerHTML = ''; return; }
    var hits = idx.filter(function (r) {
      var x = r.x.toLowerCase();
      return terms.every(function (t) { return x.indexOf(t) >= 0; });
    }).slice(0, 60);
    box.innerHTML = hits.length ? hits.map(function (r) {
      return '<a href="' + esc(r.h) + '"><span class="k">' + esc(r.k) + '</span>' + esc(r.x.slice(0, 140)) +
        '<span class="l">' + esc(r.l) + '</span></a>';
    }).join('') : '<p class="note">沒有符合的結果</p>';
  });
})();
