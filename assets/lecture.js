(function () {
  var root = document.querySelector('[data-lecture]');
  if (!root) return;
  var key = 'breast-teach:' + root.getAttribute('data-lecture');
  var tabs = root.querySelectorAll('[data-tab]');
  var panels = root.querySelectorAll('[data-panel]');
  root.classList.add('tabbed');

  function show(name) {
    tabs.forEach(function (t) { t.setAttribute('aria-selected', t.getAttribute('data-tab') === name ? 'true' : 'false'); });
    panels.forEach(function (p) { p.hidden = p.getAttribute('data-panel') !== name; });
  }
  function panelOf(id) {
    var el = id && document.getElementById(id);
    var panel = el && el.closest('[data-panel]');
    return panel ? panel.getAttribute('data-panel') : null;
  }
  tabs.forEach(function (t) {
    t.addEventListener('click', function () { show(t.getAttribute('data-tab')); });
  });
  // A link to a section inside another tab opens that tab first.
  function follow() {
    var name = panelOf(decodeURIComponent(location.hash.slice(1)));
    if (name) { show(name); document.getElementById(decodeURIComponent(location.hash.slice(1))).scrollIntoView(); }
  }
  window.addEventListener('hashchange', follow);
  show(panelOf(decodeURIComponent(location.hash.slice(1))) || tabs[0].getAttribute('data-tab'));
  if (location.hash) follow();

  // Practice tab: remember which questions the reader marked as known.
  var marks = {};
  try { marks = JSON.parse(localStorage.getItem(key) || '{}'); } catch (e) { marks = {}; }
  var progress = root.querySelector('.progress');
  function paint() {
    var ok = 0;
    root.querySelectorAll('.qcard').forEach(function (card) {
      var m = marks[card.getAttribute('data-q')];
      card.setAttribute('data-state', m || '');
      if (m === 'ok') ok += 1;
    });
    if (progress) progress.textContent = '已會 ' + ok + '／' + progress.getAttribute('data-total') + ' 題';
  }
  root.querySelectorAll('[data-mark]').forEach(function (b) {
    b.addEventListener('click', function () {
      var card = b.closest('.qcard');
      marks[card.getAttribute('data-q')] = b.getAttribute('data-mark');
      try { localStorage.setItem(key, JSON.stringify(marks)); } catch (e) { /* private mode: keep in memory */ }
      card.querySelector('details').open = false;
      paint();
    });
  });
  if (progress && Object.keys(marks).length) paint();
})();
