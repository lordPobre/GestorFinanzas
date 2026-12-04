document.addEventListener('click', function (e) {
  var boton = e.target.closest('[data-swatches] > button, [data-icons] > button');
  if (!boton) return;
  e.preventDefault();
  var grupo = boton.parentElement;
  var campo = document.querySelector(grupo.dataset.swatches || grupo.dataset.icons);
  grupo.querySelectorAll('button').forEach(function (b) { b.classList.toggle('on', b === boton); });
  if (campo) campo.value = boton.dataset.value;
});
