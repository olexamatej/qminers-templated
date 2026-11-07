document.addEventListener('keydown', function (event) {
  if (event.key === 'Escape' && document.querySelector('.detail')) {
    const close = document.querySelector('.detail .section-heading a');
    if (close) { close.click(); }
  }
});
