/* ==========================================================================
   合同練習 会場利用ガイド（/pool-guide/ だけで使う）
   【緊急時の折りたたみ】ふだんは閉じておき、読まなくても済むようにする。
   ただし「緊急時」のリンクや #emergency で来たときは開く。
   【印刷】閉じたままだと中身が紙に出ないので、印刷の間だけ開く。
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
    var a = e.target.closest('a[href="#emergency"]');
    if (a && sos) sos.open = true;
    var b = e.target.closest('[data-print]');
    if (b) { e.preventDefault(); window.print(); }
  });

  var wasOpen = null;
  window.addEventListener('beforeprint', function () {
    if (!sos) return;
    wasOpen = sos.open;
    sos.open = true;
  });
  window.addEventListener('afterprint', function () {
    if (sos && wasOpen !== null) sos.open = wasOpen;
    wasOpen = null;
  });
})();
