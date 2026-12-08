/* ==========================================================================
   合同練習 会場利用ガイド（/pool-guide/ だけで使う）
   【印刷】「印刷・PDFにする」ボタン
   ========================================================================== */
(function () {
  'use strict';
  document.addEventListener('click', function (e) {
    if (e.target.closest('[data-print]')) { e.preventDefault(); window.print(); }
  });
})();
