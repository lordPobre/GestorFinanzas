# Lote 301: la fecha arriba del saludo

Aplícalo después del 299 (y del 300 si lo tienes). Trae `dashboard_2c.html` sobre la versión del 299.

## Qué cambia
En Inicio, en el computador, la fecha iba al lado de «Buenas noches, clopez». Ahora va en dos líneas:

```
☾  Sábado 5 de diciembre
   Buenas noches, clopez
```

- La fecha queda arriba, en 13 px y gris. El saludo queda abajo, en 21 px, pegado a la cifra.
- El ícono del sol, la nube o la luna sube a 42 px y queda centrado en el alto de las dos líneas.
- Un nombre largo ya no empuja la fecha a otra línea.
- En el teléfono no cambia: el saludo va solo, sin ícono ni fecha, como en el prototipo.
- `saludo-hora.js` sigue cambiando el saludo y el ícono según la hora; no se tocó.

## Archivos
- `finanzas/templates/finanzas/dashboard_2c.html`: la fecha y el saludo dentro de `span.i2c-saludo-txt`.
- `static/css/vida-2c.css`: reglas de `.i2c-saludo`.
- `finanzas/tests/test_fecha_saludo.py` (nuevo).
- `RUTA.md` con los lotes 300 y 301.
- `aplicar.ps1` sube en uno la versión de `static/js/sw.js`.

## Aplicar (en staging)

```bash
git switch staging
git pull
powershell -ExecutionPolicy Bypass -File ./entrega-lote301-fecha-saludo/aplicar.ps1
python manage.py test finanzas.tests.test_fecha_saludo finanzas.tests.test_vida_2c finanzas.tests.test_restos_2c finanzas.tests.test_capas_css
git add -A
git commit -m "Lote 301: la fecha arriba del saludo"
git subir
```

## Revisar en staging
1. Inicio en el computador: la fecha arriba, el saludo abajo y el ícono centrado.
2. Inicio en el teléfono: igual que antes.
