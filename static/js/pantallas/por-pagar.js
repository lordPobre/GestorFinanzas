(function () {
  var barra = document.querySelector('[data-pp-filtros]');
  var vacio = document.querySelector('[data-pp-vacio]');

  function aplicar(filtro) {
    var visibles = 0;
    document.querySelectorAll('[data-pp-tipo]').forEach(function (fila) {
      var ver = filtro === 'todo' || fila.getAttribute('data-pp-tipo') === filtro;
      fila.hidden = !ver;
      if (ver && !fila.classList.contains('pagada')) visibles++;
    });
    document.querySelectorAll('[data-pp-grupo]').forEach(function (grupo) {
      grupo.hidden = !grupo.querySelector('[data-pp-tipo]:not([hidden])');
    });
    barra.querySelectorAll('[data-pp-filtro]').forEach(function (b) {
      var on = b.getAttribute('data-pp-filtro') === filtro;
      b.classList.toggle('on', on);
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
    });
    if (vacio) vacio.hidden = visibles > 0 || filtro === 'todo';
  }

  if (barra) {
    barra.addEventListener('click', function (e) {
      var b = e.target.closest('[data-pp-filtro]');
      if (b) aplicar(b.getAttribute('data-pp-filtro'));
    });
  }

  var total = document.querySelector('[data-pp-total]');
  if (!total) return;
  var boton = total.querySelector('.p2c-total');
  var partes = total.querySelector('.p2c-desglose-partes');

  function marcar() {
    boton.setAttribute('aria-expanded', getComputedStyle(partes).display === 'none' ? 'false' : 'true');
  }

  boton.addEventListener('click', function () {
    total.classList.toggle('invertido');
    marcar();
  });
  if (window.matchMedia) {
    var ancho = window.matchMedia('(min-width: 721px)');
    if (ancho.addEventListener) ancho.addEventListener('change', marcar);
  }
  marcar();
})();
