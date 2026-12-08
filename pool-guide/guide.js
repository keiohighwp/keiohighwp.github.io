/* ==========================================================================
   合同練習 会場利用ガイド（/pool-guide/ だけで使う）
   【印刷】折りたたんだ「運営・施設の方へ」も紙に出るよう、印刷の間だけ全部開く。
   ========================================================================== */
(function () {
  'use strict';
  document.addEventListener('click', function (e) {
    if (e.target.closest('[data-print]')) { e.preventDefault(); window.print(); }
  });

  var saved = [];
  window.addEventListener('beforeprint', function () {
    saved = [];
    document.querySelectorAll('details').forEach(function (d) { saved.push([d, d.open]); d.open = true; });
  });
  window.addEventListener('afterprint', function () {
    saved.forEach(function (x) { x[0].open = x[1]; });
    saved = [];
  });
})();
