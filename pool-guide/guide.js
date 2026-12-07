/* ==========================================================================
   合同練習 会場利用ガイド（/pool-guide/ だけで使う）
   data.json を読んで、利用日・最終更新日・AEDの場所をページに差し込む。

   【なぜ data.json か】日付ごとに変わる情報を1つのファイルにまとめ、
   そこだけ直せば済むようにするため。JSONなら部のBOT（GAS）からも読める。
   【空欄の扱い】空欄や「要確認」を含む値は【要確認】として赤字で出す。
   決まっていないことを、決まっているように見せないため。
   ========================================================================== */
(function () {
  'use strict';

  var WD = ['日', '月', '火', '水', '木', '金', '土'];
  var TBC = '【要確認】';

  /* ---------- 日付 ---------- */
  function pad(n) { return (n < 10 ? '0' : '') + n; }

  // 「2027-02-20」→ 日付の部品。ありえない日付（2/30 など）は null
  function parseDate(s) {
    var m = /^\s*(\d{4})-(\d{1,2})-(\d{1,2})\s*$/.exec(String(s == null ? '' : s));
    if (!m) return null;
    var y = +m[1], mo = +m[2], d = +m[3];
    var t = new Date(Date.UTC(y, mo - 1, d));
    if (t.getUTCFullYear() !== y || t.getUTCMonth() !== mo - 1 || t.getUTCDate() !== d) return null;
    return { y: y, m: mo, d: d, wd: WD[t.getUTCDay()], iso: y + '-' + pad(mo) + '-' + pad(d), ms: t.getTime() };
  }
  function addDays(p, n) {
    var t = new Date(p.ms + n * 86400000);
    return parseDate(t.getUTCFullYear() + '-' + (t.getUTCMonth() + 1) + '-' + t.getUTCDate());
  }
  function fmtShort(p) { return p.m + '/' + p.d + '(' + p.wd + ')'; }
  function fmtLong(p) { return p.y + '年' + p.m + '月' + p.d + '日(' + p.wd + ')'; }

  // 【日本時間で今日】見る人の端末の時刻帯に関係なく、日本の日付で「過ぎた日」を決める
  function todayJST() {
    var o = {};
    new Intl.DateTimeFormat('en-US', { timeZone: 'Asia/Tokyo', year: 'numeric', month: '2-digit', day: '2-digit' })
      .formatToParts(new Date()).forEach(function (x) { o[x.type] = x.value; });
    return o.year + '-' + o.month + '-' + o.day;
  }

  /* ---------- 値 ---------- */
  function str(v) { return v == null ? '' : String(v).trim(); }
  function isTbc(v) { var s = str(v); return s === '' || s.indexOf('要確認') >= 0; }
  function shown(v) { var s = str(v); return s === '' ? TBC : s; }
  function schoolsOf(v) {
    if (Array.isArray(v)) return v.map(str).filter(Boolean);
    return str(v) ? str(v).split(/[、,，]\s*/).filter(Boolean) : [];
  }

  /* ---------- 読み込み ---------- */
  function load() {
    return fetch('data.json', { cache: 'no-cache' }).then(function (r) {
      if (!r.ok) throw new Error('data.json を開けませんでした（' + r.status + '）');
      return r.text();
    }).then(function (text) {
      try { return JSON.parse(text); }
      catch (e) { throw new Error('data.json の書き方に誤りがあります（' + e.message + '）'); }
    }).then(normalize);
  }

  function normalize(raw) {
    var out = { updated: parseDate(raw['最終更新日']), aed: raw['AEDの場所'], days: [], bad: [] };
    (Array.isArray(raw['利用日']) ? raw['利用日'] : []).forEach(function (r, i) {
      var p = parseDate(r && r['日付']);
      if (!p) {
        out.bad.push((i + 1) + '件目の「日付」が読めません：' + str(r && r['日付']) + '（例 2027-02-20）');
        return;
      }
      out.days.push({
        p: p,
        sample: r['見本'] === true,
        time: r['時間'],
        locker: r['他校の更衣室'],
        lead: r['現場責任者'],
        schools: schoolsOf(r['参加校']),
        note: str(r['メモ'])
      });
    });
    out.days.sort(function (a, b) { return a.p.ms - b.p.ms; });
    return out;
  }

  /* ---------- 描画の道具 ---------- */
  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }
  function valueEl(v) {
    var e = el('span', isTbc(v) ? 'tbc' : null, shown(v));
    return e;
  }
  function row(dl, label, node, cls) {
    var d = el('div', cls || null);
    d.appendChild(el('dt', null, label));
    var dd = el('dd');
    dd.appendChild(node);
    d.appendChild(dd);
    dl.appendChild(d);
  }

  function dayCard(day) {
    var a = el('article', 'day' + (day.sample ? ' is-sample' : ''));
    var h = el('h3', 'day-head');
    h.appendChild(el('span', 'day-year', day.p.y + '年'));
    h.appendChild(el('span', 'day-date', fmtShort(day.p)));
    if (day.sample) h.appendChild(el('span', 'badge', '見本'));
    a.appendChild(h);

    var dl = el('dl', 'day-spec');
    row(dl, '時間', valueEl(day.time));
    row(dl, '他校の更衣室', valueEl(day.locker), 'day-locker');
    row(dl, '現場責任者', valueEl(day.lead));
    if (day.schools.length) {
      var ul = el('ul', 'day-schools');
      day.schools.forEach(function (s) { ul.appendChild(el('li', null, s)); });
      row(dl, '参加校', ul);
    } else {
      row(dl, '参加校', valueEl(''));
    }
    if (day.note) row(dl, 'メモ', el('span', null, day.note));
    a.appendChild(dl);
    return a;
  }

  function setUpdated(p) {
    document.querySelectorAll('[data-updated]').forEach(function (e) {
      e.textContent = p ? (p.y + '年' + p.m + '月' + p.d + '日') : '';
    });
  }

  /* ---------- ガイド本体 ---------- */
  function renderGuide(data) {
    setUpdated(data.updated);
    document.querySelectorAll('[data-v="aed"]').forEach(function (e) {
      e.replaceWith(valueEl(data.aed));
    });

    var box = document.getElementById('days');
    box.textContent = '';
    var today = todayJST();
    var upcoming = data.days.filter(function (d) { return d.p.iso >= today; });
    if (!upcoming.length) {
      box.appendChild(el('p', 'days-empty', '次の利用日は、決まりしだいここに載せます。'));
    }
    upcoming.forEach(function (d) { box.appendChild(dayCard(d)); });
    data.bad.forEach(function (msg) { box.appendChild(el('p', 'pg-error', msg)); });
  }

  function failGuide(err) {
    var box = document.getElementById('days');
    if (!box) return;
    box.textContent = '';
    box.appendChild(el('p', 'pg-error', '日程を読み込めませんでした。案内メールの日程をご覧ください。'));
    box.appendChild(el('p', 'small', String(err && err.message || err)));
    if (window.console) console.error(err);
  }

  /* ---------- 印刷ボタン ---------- */
  document.addEventListener('click', function (e) {
    var b = e.target.closest('[data-print]');
    if (b) { e.preventDefault(); window.print(); }
  });

  window.PoolGuide = {
    load: load, parseDate: parseDate, addDays: addDays, fmtShort: fmtShort, fmtLong: fmtLong,
    todayJST: todayJST, isTbc: isTbc, shown: shown, setUpdated: setUpdated, TBC: TBC
  };

  if (document.getElementById('days')) {
    load().then(renderGuide).catch(failGuide);
  }
})();
