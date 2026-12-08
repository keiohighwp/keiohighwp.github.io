/* ==========================================================================
   合同練習 会場利用ガイド（/pool-guide/ だけで使う）
   【折りたたみ】緊急対応と当日の動きは、ふだんは閉じておく。
   「緊急対応」のリンクや #emergency で来たときは開く。
   【印刷】閉じたままだと中身が紙に出ないので、印刷の間だけ全部開く。
   ========================================================================== */
(function () {
  'use strict';
  var sos = document.getElementById('emergency');

  function openIfHash() {
    if (sos && location.hash === '#emergency') sos.open = true;
  }
  openIfHash();
  window.addEventListener('hashchange', openIfHash);

  document.addEventListener('click', function (e) {
    if (e.target.closest('a[href="#emergency"]') && sos) sos.open = true;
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
