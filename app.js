/* Conference Census — renders data/conferences.json (no build step). */
(function () {
  'use strict';
  var MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
  var MON = MONTHS.map(function (m) { return m.slice(0, 3); });
  var dark = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches;
  var state = { q: '', view: 'months', hideTba: false, off: {} };
  var data, fieldOf = {};

  function store(k, v) { try { localStorage.setItem('cc.' + k, JSON.stringify(v)); } catch (e) { /* no storage */ } }
  function recall(k, d) { try { var v = localStorage.getItem('cc.' + k); return v === null ? d : JSON.parse(v); } catch (e) { return d; } }
  function el(tag, attrs, text) {
    var n = document.createElement(tag);
    if (attrs) Object.keys(attrs).forEach(function (a) { if (a === 'style') n.style.cssText = attrs[a]; else n.setAttribute(a, attrs[a]); });
    if (text !== undefined) n.textContent = text;
    return n;
  }
  function color(key) { var f = fieldOf[key]; return f ? (dark ? f.dark : f.color) : 'var(--muted)'; }
  function parse(s) { var p = s.split('-'); return new Date(Date.UTC(+p[0], +p[1] - 1, +p[2])); }
  function dates(c) {
    if (!c.start) return 'TBA';
    var s = parse(c.start), sm = MON[s.getUTCMonth()], sd = s.getUTCDate();
    if (!c.end) return sm + ' ' + sd + '–';
    var e = parse(c.end), em = MON[e.getUTCMonth()], ed = e.getUTCDate();
    if (c.start === c.end) return sm + ' ' + sd;
    return sm === em ? sm + ' ' + sd + '–' + ed : sm + ' ' + sd + '–' + em + ' ' + ed;
  }
  function venue(c) { return c.venue || (c.status === 'tba' ? 'Venue TBA' : 'Venue TBA'); }

  function visible() {
    var q = state.q.trim().toLowerCase();
    return data.conferences.filter(function (c) {
      if (state.off[c.field]) return false;
      if (state.hideTba && c.status === 'tba') return false;
      if (!q) return true;
      return (c.id + ' ' + c.name + ' ' + c.venue + ' ' + c.country + ' ' + (fieldOf[c.field] || {}).label).toLowerCase().indexOf(q) >= 0;
    });
  }

  function idNode(c) {
    var n = c.url ? el('a', { class: 'id', href: c.url, target: '_blank', rel: 'noopener' }, c.id) : el('span', { class: 'id' }, c.id);
    n.title = c.name;
    return n;
  }

  function item(c, showMonth) {
    var it = el('div', { class: 'item' + (c.status === 'tba' ? ' tba' : ''), style: '--k:' + color(c.field) });
    it.appendChild(idNode(c));
    it.appendChild(el('span', { class: 'd' }, c.status === 'tba' ? (showMonth ? MON[c.month - 1] + ' (TBA)' : 'Dates TBA') : dates(c)));
    it.appendChild(el('span', { class: 'v' }, venue(c)));
    if (c.name !== c.id) it.appendChild(el('span', { class: 'nm' }, c.name));
    return it;
  }

  function card(title, items, showMonth) {
    var sec = el('section', { class: 'month', 'aria-label': title });
    var h = el('h2', null, title);
    h.appendChild(el('small', null, items.length ? items.length + (items.length === 1 ? ' conference' : ' conferences') : ''));
    sec.appendChild(h);
    if (!items.length) sec.appendChild(el('div', { class: 'empty' }, 'Nothing matches the filters.'));
    items.forEach(function (c) { sec.appendChild(item(c, showMonth)); });
    return sec;
  }

  function renderMonths(list) {
    var box = document.getElementById('view-months');
    box.textContent = '';
    for (var m = 1; m <= 12; m++) {
      box.appendChild(card(MONTHS[m - 1] + ' ' + data.year, list.filter(function (c) { return c.month === m; }), false));
    }
  }

  function renderCountries(list) {
    var box = document.getElementById('view-countries');
    box.textContent = '';
    var groups = {};
    list.forEach(function (c) { var k = c.country || ''; (groups[k] = groups[k] || []).push(c); });
    Object.keys(groups).sort(function (a, b) {
      if (!a) return 1; if (!b) return -1;
      return groups[b].length - groups[a].length || a.localeCompare(b);
    }).forEach(function (k) { box.appendChild(card(k || 'Venue TBA', groups[k], true)); });
    if (!list.length) box.appendChild(el('p', { class: 'empty' }, 'Nothing matches the filters.'));
  }

  function renderList(list) {
    var body = document.getElementById('rows');
    body.textContent = '';
    list.forEach(function (c) {
      var tr = el('tr', { class: c.status === 'tba' ? 'tba' : '', style: '--k:' + color(c.field) });
      tr.appendChild(el('td', { class: 'd' }, c.status === 'tba' ? MONTHS[c.month - 1] + ' (TBA)' : dates(c)));
      var td = el('td');
      td.appendChild(idNode(c));
      if (c.name !== c.id) td.appendChild(el('span', { class: 'nm' }, c.name));
      tr.appendChild(td);
      tr.appendChild(el('td', null, venue(c)));
      var f = el('td'); f.appendChild(el('span', { class: 'fld' }, (fieldOf[c.field] || {}).label || c.field));
      tr.appendChild(f);
      body.appendChild(tr);
    });
  }

  function render() {
    var list = visible();
    var dated = list.filter(function (c) { return c.status !== 'tba'; }).length;
    document.getElementById('count').textContent = list.length + ' of ' + data.conferences.length + ' conferences shown, ' + dated + ' with announced dates.';
    document.getElementById('view-months').hidden = state.view !== 'months';
    document.getElementById('view-countries').hidden = state.view !== 'countries';
    document.getElementById('view-list').hidden = state.view !== 'list';
    if (state.view === 'months') renderMonths(list);
    else if (state.view === 'countries') renderCountries(list);
    else renderList(list);
    document.querySelectorAll('.seg-btn').forEach(function (b) { b.setAttribute('aria-pressed', String(b.dataset.view === state.view)); });
    document.querySelectorAll('.chip[data-field]').forEach(function (b) { b.setAttribute('aria-pressed', String(!state.off[b.dataset.field])); });
  }

  function chips() {
    var box = document.getElementById('chips');
    var all = el('button', { type: 'button', class: 'chip all' }, 'All fields');
    all.addEventListener('click', function () {
      var anyOff = Object.keys(state.off).some(function (k) { return state.off[k]; });
      data.fields.forEach(function (f) { state.off[f.key] = !anyOff; });
      store('off', state.off); render();
    });
    box.appendChild(all);
    data.fields.forEach(function (f) {
      var n = data.conferences.filter(function (c) { return c.field === f.key; }).length;
      var b = el('button', { type: 'button', class: 'chip', 'data-field': f.key, style: '--k:' + (dark ? f.dark : f.color), title: 'Click to show or hide; double-click to show only this field' }, f.label + ' · ' + n);
      b.addEventListener('click', function () { state.off[f.key] = !state.off[f.key]; store('off', state.off); render(); });
      b.addEventListener('dblclick', function () { data.fields.forEach(function (g) { state.off[g.key] = g.key !== f.key; }); store('off', state.off); render(); });
      box.appendChild(b);
    });
  }

  function ics() {
    var list = visible().filter(function (c) { return c.start; });
    var stamp = new Date().toISOString().replace(/[-:]/g, '').replace(/\.\d+Z$/, 'Z');
    var lines = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//MCAS Lab//Conference Census//EN', 'CALSCALE:GREGORIAN'];
    list.forEach(function (c) {
      var end = parse(c.end || c.start); end.setUTCDate(end.getUTCDate() + 1);
      var esc = function (s) { return String(s).replace(/[\\,;]/g, function (m) { return '\\' + m; }); };
      lines.push('BEGIN:VEVENT', 'UID:' + c.id.replace(/\W/g, '') + '-' + data.year + '@conference-census',
        'DTSTAMP:' + stamp, 'DTSTART;VALUE=DATE:' + c.start.replace(/-/g, ''),
        'DTEND;VALUE=DATE:' + end.toISOString().slice(0, 10).replace(/-/g, ''),
        'SUMMARY:' + esc(c.id + ' ' + data.year), 'LOCATION:' + esc(c.venue || 'TBA'),
        'DESCRIPTION:' + esc(c.name + (c.url ? ' — ' + c.url : '')), 'END:VEVENT');
    });
    lines.push('END:VCALENDAR');
    var a = el('a', { href: URL.createObjectURL(new Blob([lines.join('\r\n')], { type: 'text/calendar' })), download: 'conferences-' + data.year + '.ics' });
    document.body.appendChild(a); a.click(); a.remove();
  }

  function init(d) {
    data = d;
    d.fields.forEach(function (f) { fieldOf[f.key] = f; });
    state.view = recall('view', 'months');
    var hv = location.hash.slice(1);
    if (['months', 'countries', 'list'].indexOf(hv) >= 0) state.view = hv;
    if (['months', 'countries', 'list'].indexOf(state.view) < 0) state.view = 'months';
    state.hideTba = recall('hideTba', false);
    state.off = recall('off', {});
    var n = d.conferences.length, dated = d.conferences.filter(function (c) { return c.status !== 'tba'; }).length;
    var lede = document.getElementById('lede');
    lede.textContent = '';
    lede.appendChild(document.createTextNode('Dates and host cities of '));
    lede.appendChild(el('strong', null, n + ' conferences in ' + d.year));
    lede.appendChild(document.createTextNode(' across circuits, EDA, computer architecture and the main IEEE and ACM fields. ' + dated + ' have announced dates. Updated ' + d.updated + '.'));
    chips();
    var hide = document.getElementById('hide-tba');
    hide.checked = state.hideTba;
    hide.addEventListener('change', function () { state.hideTba = hide.checked; store('hideTba', state.hideTba); render(); });
    document.getElementById('q').addEventListener('input', function (e) { state.q = e.target.value; render(); });
    document.querySelectorAll('.seg-btn').forEach(function (b) {
      b.addEventListener('click', function () { state.view = b.dataset.view; store('view', state.view); history.replaceState(null, '', '#' + state.view); render(); });
    });
    document.getElementById('ics').addEventListener('click', ics);
    render();
  }

  fetch('data/conferences.json', { cache: 'no-cache' })
    .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then(init)
    .catch(function () { document.getElementById('lede').textContent = 'Could not load data/conferences.json.'; });
})();
