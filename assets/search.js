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

  // Questions the reader marked "再看一次" in any lecture's practice tab.
  var titles = {};
  idx.forEach(function (r) { if (r.k === '課程' || r.k === '書章' || r.k === '文獻') titles[r.h] = r.l; });
  var rows = [];
  Object.keys(titles).forEach(function (href) {
    var marks = {};
    try { marks = JSON.parse(localStorage.getItem('breast-teach:' + href.replace(/^c\//, '')) || '{}'); } catch (e) { return; }
    var again = Object.keys(marks).filter(function (k) { return marks[k] === 'again'; }).length;
    if (again) rows.push('<a class="row" href="' + esc(href) + '#tab-quiz"><span class="no">' + again + ' 題</span><span>' + esc(titles[href]) + '</span></a>');
  });
  if (rows.length) {
    document.getElementById('review-list').innerHTML = rows.join('');
    document.getElementById('review').hidden = false;
  }
})();
