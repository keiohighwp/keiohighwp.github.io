/* ==========================================================================
   案内メールの下書き（主催者用。mail.html だけで使う）
   data.json の利用日から、件名と本文を作る。guide.js の道具を使う。
   【宛先と署名を入れない理由】宛先は回ごとに違い、利用責任者の連絡先は
   ページに載せない（いつもの署名で伝える）と決めたため。
   ========================================================================== */
(function () {
  'use strict';
  var G = window.PoolGuide;
  if (!G) return;

  var pick = document.getElementById('pick');
  var subj = document.getElementById('subj');
  var body = document.getElementById('body');
  var hint = document.getElementById('send-hint');
  var warn = document.getElementById('warn');
  var mailto = document.getElementById('mailto');
  var copied = document.getElementById('copied');
  var guideUrl = new URL('./', location.href).href;
  var days = [];

  function v(x) { return G.shown(x); }

  function compose(d) {
    var schools = d.schools.length ? d.schools.join('、') : G.TBC;
    var lines = [
      '参加校 引率責任者 各位',
      '',
      'いつもお世話になっております。',
      '慶應義塾高等学校水泳部（水球部門）の相澤です。',
      G.fmtShort(d.p) + 'の合同練習について、ご案内します。',
      '',
      '■ 日時：' + G.fmtLong(d.p) + ' ' + v(d.time),
      '■ 会場：慶應義塾日吉協生館プール（体育施設入口から入館）',
      '■ 他校の更衣室：' + v(d.locker),
      '■ 当日の現場責任者：' + v(d.lead),
      '■ 参加校：' + schools
    ];
    if (d.note) lines.push('■ メモ：' + d.note);
    lines.push(
      '',
      '会場のルールと当日の流れは、こちらのページにまとめています。',
      '選手・保護者の皆さまにも共有をお願いします。',
      guideUrl,
      '',
      '特に、次の3つをお守りください。',
      '1. 着替えは指定の更衣室のみ（観客席・通路・プールサイドでは着替えない）',
      '2. 引率責任者は、自校の全員が退館するまで会場に残る',
      '3. SNSでの公開と三脚の使用は不可（私的な撮影は可）',
      '',
      'ご不明な点は、このメールにご返信ください。',
      'よろしくお願いいたします。'
    );
    return {
      subject: '【合同練習のご案内】' + G.fmtShort(d.p) + ' 慶應義塾日吉協生館プール',
      body: lines.join('\n')
    };
  }

  function problems(d) {
    var out = [];
    if (d.sample) out.push('この利用日は「見本」です。data.json で実際の利用日に書き換えてください。');
    var miss = [];
    if (G.isTbc(d.time)) miss.push('時間');
    if (G.isTbc(d.locker)) miss.push('他校の更衣室');
    if (G.isTbc(d.lead)) miss.push('現場責任者');
    if (!d.schools.length) miss.push('参加校');
    if (miss.length) out.push('【要確認】が残っています：' + miss.join('・'));
    return out;
  }

  function show() {
    var d = days[+pick.value];
    if (!d) return;
    var m = compose(d);
    subj.value = m.subject;
    body.value = m.body;
    hint.textContent = '送る目安：' + G.fmtShort(G.addDays(d.p, -7)) + '（利用日の1週間前）';
    var probs = problems(d);
    warn.textContent = '';
    probs.forEach(function (t) { var p = document.createElement('p'); p.textContent = t; warn.appendChild(p); });
    warn.hidden = !probs.length;
    updateMailto();
    copied.textContent = '';
  }

  function updateMailto() {
    mailto.href = 'mailto:?subject=' + encodeURIComponent(subj.value) + '&body=' + encodeURIComponent(body.value);
  }

  function copy(text) {
    if (navigator.clipboard && window.isSecureContext) return navigator.clipboard.writeText(text);
    return new Promise(function (ok, ng) {
      var t = document.createElement('textarea');
      t.value = text; t.setAttribute('readonly', ''); t.style.position = 'fixed'; t.style.opacity = '0';
      document.body.appendChild(t); t.select();
      try { document.execCommand('copy') ? ok() : ng(new Error('copy')); } catch (e) { ng(e); }
      document.body.removeChild(t);
    });
  }

  document.addEventListener('click', function (e) {
    var b = e.target.closest('[data-copy]');
    if (!b) return;
    var target = document.getElementById(b.getAttribute('data-copy'));
    copy(target.value).then(function () {
      copied.textContent = (b.getAttribute('data-copy') === 'subj' ? '件名' : '本文') + 'をコピーしました';
    }, function () {
      copied.textContent = 'コピーできませんでした。文面を長押しして選んでください。';
    });
  });
  subj.addEventListener('input', updateMailto);
  body.addEventListener('input', updateMailto);
  pick.addEventListener('change', show);

  G.load().then(function (data) {
    days = data.days;
    pick.textContent = '';
    if (!days.length) {
      pick.appendChild(new Option('data.json に利用日がありません', ''));
      return;
    }
    var today = G.todayJST(), first = -1;
    days.forEach(function (d, i) {
      var past = d.p.iso < today;
      if (!past && first < 0) first = i;
      pick.appendChild(new Option(G.fmtLong(d.p) + (d.sample ? '（見本）' : '') + (past ? '（済み）' : ''), String(i)));
    });
    pick.value = String(first >= 0 ? first : days.length - 1);
    pick.disabled = false;
    show();
  }).catch(function (err) {
    pick.textContent = '';
    pick.appendChild(new Option('読み込めませんでした', ''));
    warn.textContent = String(err && err.message || err);
    warn.hidden = false;
  });
})();
