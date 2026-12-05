# 08 · Frontend: HTML, CSS, JavaScript y PWA

## Principios

- **HTML desde el servidor.** Cada pantalla es una plantilla de Django. No hay SPA, *bundler* ni paso de compilación: lo que está en `static/` es lo que se sirve.
- **JavaScript por pantalla.** Cada plantilla carga su archivo de `static/js/pantallas/`, con `nonce`. Los datos que el script necesita viajan en atributos `data-*` o en `{{ valor|json_script }}`, nunca armando código JavaScript con plantillas.
- **Sin terceros.** Chart.js, Font Awesome, Manrope y JetBrains Mono están en `static/vendor/`. La CSP no permite otro origen.
- **Funciona sin JavaScript** en lo esencial: los formularios hacen POST normal y las vistas redirigen. El JavaScript agrega el panel deslizable, los pagos sin recargar, los gráficos y el recorrido guiado.

## Plantillas

| Base | Quién la usa | Qué trae |
| --- | --- | --- |
| `finanzas/base_2c.html` | Todas las pantallas con sesión | Barra lateral de 248 px con la tarjeta de salud, encabezado con el título, el mes y la campana, barra de abajo flotante con «Anotar» en el teléfono, hoja Anotar, avisos, confirmación de acciones destructivas, franja de *staging*, *meta tags* de app instalable y registro del *service worker* |
| `registration/auth_base_2c.html` y `registration/login_2c.html` | Entrar, crear cuenta, recuperar, restablecer y verificar | La marca arriba y la tarjeta con el formulario; Entrar con huella o Face ID en el teléfono |
| `finanzas/legal_base_2c.html` | Privacidad, términos y seguridad | Cabecera con versión, pestañas Privacidad / Términos / Seguridad, índice fijo y tarjeta de contacto |
| `finanzas/landing_2c.html` | La página pública | Autónoma, con el teléfono de ejemplo, la esfera, preguntas frecuentes, ayuda y chat |
| `error_base.html` | `400`, `403`, `403_csrf`, `404` y `500` | Papel crema con la esfera del color del problema, sin depender de la sesión ni de la base |
| `finanzas/onboarding_2c.html` | Bienvenida | Autónoma, por pasos |

Las vistas piden los nombres de siempre (`finanzas/base.html`, `finanzas/perfil.html`, `registration/login.html`…) y `plantillas_2c.Cargador` los cambia por su versión `_2c` según `plantillas_2c.PLANTILLAS`.

Parciales que usan varias pantallas: `_navegacion.html` (el menú, con `{% menu %}`), `_campana.html`, `_mes_topbar.html`, `_mes_elegir.html` y `_mes_modal.html` (elegir el mes), `_pagos_pestanas.html`, `_marca.html` (logo de un comercio), `_esfera_preguntas.html` (la conversación con la esfera), `_consentimiento.html` (aviso de cookies) y `_evento.html` (evento de registro).

Hay además los correos (`correo_*.html` y `.txt`): HTML con estilos en línea y tablas, pensado para clientes de correo, siempre acompañado de su versión en texto plano. Usan el papel crema del 2c, 480 px de ancho y una cabecera que es una sola imagen (`static/img/correo-cabecera.png`) adjunta en línea con CID de Resend, así se ve igual en Gmail. Los enlaces se arman con `{% url_sitio %}` (`templatetags/correo_marca.py`).

Filtros de plantilla (`templatetags/moneda.py`): `money` (con símbolo y los decimales de la moneda del usuario), `money_signed`, `money_corto` (“$1,2 M”), `pct` y `a_json`. Los del 2c están en `templatetags/f2c.py`.

## CSS

Cada hoja propia va entera dentro de `@layer app` (lo revisa `test_capas_css.py`). `capas.css` declara el orden `vendor, app, ajustes` y mete la letra y Font Awesome en `vendor`, así una regla gana por especificidad y no por el orden de carga. Con CSP no hay estilos en línea: todo va en clases.

| Archivo | Dónde se carga | Qué trae |
| --- | --- | --- |
| `capas.css` | Primero, en todas las bases | Orden de las capas, Familjen Grotesk y Font Awesome, servidas localmente |
| `fintora-2c.css` | Todas las bases | Tokens, base, barra lateral, encabezado, barra de abajo, hojas, avisos y transiciones entre pantallas |
| `heredadas-2c.css` | `base_2c.html` | Piezas compartidas que vienen de antes del 2c (`.sec-*`, filas deslizables, modales, códigos de respaldo) vestidas en 2c |
| `franja-2c.css` | `base_2c.html`, acceso, legales y landing | La franja de la barra de estado (ver abajo) |
| `formularios-2c.css`, `dialogos-2c.css`, `anotar-2c.css`, `revisar-2c.css`, `tour-2c.css`, `borrar-mes-2c.css`, `vida-2c.css` | `base_2c.html` | Formularios en tarjeta, diálogos, la hoja Anotar, Revisar cartola, el recorrido, borrar el mes y el computador |
| `esfera-preguntas.css` | `base_2c.html`, solo con la IA activada | La conversación con la esfera |
| `inicio-2c.css`, `pagos-2c.css`, `cuotas-2c.css`, `suscripciones-2c.css`, `prestamos-2c.css`, `ingresos-2c.css`, `plan-2c.css`, `secciones-2c.css`, `indicadores-2c.css`, `repetidos-2c.css`, `mes-elegir.css`, `cartola.css`, `plan-proyeccion.css`, `saldo-futuro.css` | En el `extra_head` de su plantilla | Una pantalla o una pieza de varias |
| `landing-2c.css`, `legal-2c.css`, `acceso-2c.css`, `bienvenida-2c.css`, `errores.css`, `consentimiento.css` | Las páginas que no usan `base_2c.html` | La portada, las legales, el acceso, la bienvenida, los errores y el aviso de cookies |

`test_limpieza_2c.py` revisa que cada hoja de `static/css/` se cargue en alguna plantilla y que cada hoja pedida exista.

**No tocar:** la franja de la barra de estado. En `franja-2c.css`, dentro de `@media (max-width: 900px)`, `html.f2c body::after` (fija, de alto `env(safe-area-inset-top)`, con `opacity: 0` y transición) y `html.f2c.con-scroll body::after { opacity: 1; }`: la franja aparece solo al hacer scroll, para que arriba del todo el fondo se vea completo (desde el lote 29). La clase `con-scroll` la pone `barra-estado.js`. Hasta el lote 297 la regla del diseño anterior seguía en `tema-vidrio.css`, que se borró en el lote 298.

### Tokens (`html.f2c` en `fintora-2c.css`)

| Grupo | Variables |
| --- | --- |
| Fondos | `--bg` #F3EFE7 (papel) · `--surface` y `--bg-elev` #FBF8F2 · `--surface-2` #ECE6DA · `--surface-3` #E1D9CA |
| Líneas | `--line` (tinta al 8 %) · `--line-fuerte` (16 %) |
| Texto | `--text-primary` #1E1A15 · `--text-secondary` (75 %) · `--text-muted` (68 %) · `--text-tenue` (45 %) |
| Estados | `--green` #0F7B5F · `--coral` #C2412D · `--amarillo` #C98A1B · `--blue` #2F4F86, con `-tenue`, `-borde` y `-texto` donde hace falta |
| Heredados | `--amber`, `--purple` y `--orange` apuntan a la tinta (#1E1A15) y `--tinta-ambar` al papel, para las reglas de `heredadas-2c.css` |
| Radios | `--r-sm` 12 px · `--r-md` 16 px · `--r-lg` 22 px · `--r-xl` 26 px |
| Sombras | `--sombra-flota` · `--sombra-modal` |
| Movimiento | `--ease-out` · `--ease-spring` |

Tipografía: Familjen Grotesk para todo, también las cifras (`--mono` apunta a ella).

### Prefijos por zona

`.f2c-` base · `.i2c-` Inicio · `.p2c-` Pagos · `.c2c-` Cuotas · `.s2c-` Suscripciones · `.pr2c-` Préstamos · `.pl2c-` Plan · `.ca2c-` y `.ct2c-` Categorías · `.rv2c-` Revisar cartola · `.seg2c-` Seguridad y encuesta · `.l2c-` landing · `.lg2c-` legales · `.ac2c-` acceso. Las clases sin prefijo (`.sec-*`, `.swipe`, `.modal-*`) son piezas de antes del 2c que siguen en uso.

### Teléfono

- Cortes: `@media (max-width: 1000px)` (la barra lateral pasa a barra de abajo) y `(max-width: 720px)`. La landing, las legales y el acceso usan 900 px.
- Se respetan las áreas seguras (`env(safe-area-inset-*)`), la barra de estado `black-translucent` en la app instalada y objetivos táctiles de 44 px. En pantallas táctiles sin mouse, lo que en el computador aparece al pasar el mouse se ve siempre.

### Accesibilidad

- Foco visible en todos los controles.
- `prefers-reduced-motion` apaga las transiciones entre pantallas y las animaciones.
- Lo que falta (botones bajo 44 px, letra de 10 y 11 px, texto tenue) está en el punto 4 de la revisión visual de `RUTA.md`.

## JavaScript

### Pruebas

`pruebas_js/` tiene pruebas con el ejecutor que trae Node (`node:test`), sin dependencias: cargan el archivo real con `vm` sobre un DOM mínimo escrito en la misma prueba. Hoy cubren `anotar-tope.js` y los avisos de `sw.js`. Se corren con `node --test pruebas_js/*.test.js`, y el CI lo hace en el trabajo `javascript`. La carpeta está fuera de `static/` para que no se publique.

### Global: `static/js/finapp.js`

Se carga en `base_2c.html`, `auth_base_2c.html` y `login_2c.html`. Marca `window.__finappJsCargado`, para no inicializar dos veces.

| Función | Qué hace |
| --- | --- |
| Modales y hojas | `finappOpen(id)` y `finappClose()`, cierre con Esc y con el fondo |
| Confirmación | Intercepta el envío de los formularios que piden confirmación y la muestra en una hoja propia (`pedirConfirmacion(texto, destructivo, alAceptar)`), en vez de `confirm()` del navegador |
| Registro rápido | El panel del botón “Registrar”: gasto o ingreso (`abrirComo(tipo)`), teclado de monto, categorías según el tipo |
| Filas deslizables | En el teléfono, deslizar una fila de pago o de movimiento muestra las acciones (pagar, anular, editar) |
| Acciones AJAX | Los botones de pagar, anular y abonar envían con `fetch` y `X-Requested-With`, y actualizan la fila con la respuesta JSON |

### Por pantalla: `static/js/pantallas/*.js`

Hay 70 archivos, uno o más por plantilla, con el nombre de la plantilla (`dashboard.js`, `deudas.js`, `revisar-cartola.js`…). Los que terminan en `-2`, `-3`, etc. son bloques distintos de la misma plantilla que se separaron al sacar los `<script>` en línea (lote 4). Casos destacados:

- `dashboard.js`: gráficos con Chart.js, con formato chileno y cifras cortas en pantallas angostas.
- `analisis-2.js`: pide la interpretación a `/analisis/ia/` y la pinta con `textContent`.
- `revisar-cartola.js`: totales en vivo al marcar o desmarcar filas, y mostrar u ocultar las opciones de cuotas y “me deben”.
- `verificar.js`: seis casillas para el código, con pegado y avance automático.
- `landing.js`: teléfono animado, pestañas, aparición al bajar y chat de ayuda.
- `legal.js`: índice construido desde las secciones y marca de la sección actual.
- `inicio-movimientos.js`: filtros, sumas y títulos de día de la lista de movimientos.
- `plan-simulador.js`: el simulador de cuotas del Plan.
- `plan-proyeccion.js`: los gráficos del fondo para imprevistos y del depósito a plazo.
- `inicio-2c.js`: «Escuchar mi mes» en Inicio, con las palabras que se iluminan mientras habla (ver [02](02-ARQUITECTURA.md#la-voz-de-la-esfera)).
- `esfera-escritorio.js`: la tarjeta de salud de la barra lateral lee el resumen de la pantalla.
- `saludo-cielo.js`: el sol o la luna del saludo según la hora, actualizado cada minuto.
- `categorias-2.js`: porcentaje y barra de cada categoría.
- Los de `base_2c.html`, con nombre por lo que hacen (lote 189; antes `base.js` a `base-5.js`):
  - `modales-temprano.js` (en `<head>`): abre y cierra los modales mientras `finapp.js` no ha cargado, y esconde la lista de primeros pasos si se ocultó.
  - `registro-sw.js` (en `<head>`): registra el *service worker*, recarga al tomar uno nuevo y recarga cuando Safari muestra una página guardada al ir Atrás.
  - `barra-estado.js` (en `<head>`): la clase `con-scroll` de la franja de la barra de estado.
  - `saludo-hora.js`: «Buenos días», «Buenas tardes» o «Buenas noches» según la hora.
  - `panel-carga.js`: deja que el panel Registrar se cargue al usarlo (lote 190). Al primer toque en un botón que abre `#modalGasto` pide en orden `anotar.js`, `anotar-tope.js` y `panel-anotar.js`, y recién entonces abre el panel con el tipo del botón (llega a `panel-anotar.js` en su `data-preset-tipo`). Con `?registrar=1` o `abrir_panel` los carga al abrir la página. Si otro script abre el panel (por ejemplo `mantener-lugar.js`), los carga igual.
  - `panel-anotar.js`: el panel Registrar (tipo, categorías, teclado, «¿Ya la pagaste?»).
  - `tour-arranque.js`: decide si hace falta el recorrido y solo entonces carga `tour.js` (ver más abajo).
- `recordatorios.js` (solo en Inicio y Perfil, desde el lote 189): el interruptor de Perfil, el permiso del navegador, suscribir o quitar el aparato, «Probar aviso» y la invitación de Inicio, que «Ahora no» esconde en ese aparato (`localStorage`). En un iPhone sin la app instalada explica cómo agregarla.
- `categorias-topes.js`: la ventana «Poner tope», con el promedio y la sugerencia de un 10 % menos.
- `anotar-tope.js`: el aviso del panel Registrar cuando el gasto llega al 80 % o pasa el tope. Lee `topes_json`, que agrega `contadores`.

### Consentimiento: `static/js/consentimiento.js`

Solo en las páginas públicas y si hay al menos un píxel configurado. Muestra el aviso de cookies, carga Google Analytics y los píxeles solo después de «Aceptar», y al rechazar después de haber aceptado borra sus cookies y recarga.

### Face ID: `static/js/passkeys.js`

Expone `window.FintoraPasskeys = { soportado, registrar, entrar, mensaje }`. Convierte entre base64url y `ArrayBuffer`, llama a `navigator.credentials.create/get` con las opciones del servidor y envía la credencial con el token CSRF. `mensaje()` traduce los errores del navegador (cancelado, no permitido, sin soporte) a texto en español.

### Celular o computador: `static/js/dispositivo.js`

Expone `window.FintoraDispositivo.movil` y agrega la clase `es-movil` a `<html>` en iPhone, iPad, Android o pantallas táctiles sin mouse. El CSS oculta `[data-solo-movil]` en el computador y `[data-solo-pc]` en el celular. Se usa para que Face ID solo aparezca en celular y tablet; `login.js` además no muestra el botón si `movil` es falso.

### Recorrido guiado: `static/js/tour.js`

No se carga en cada página: `tour-arranque.js` lo pide recién cuando hay algo que mostrar (`?tour=1`, un paso a medias, las novedades de una versión nueva o la lista de primeros pasos) o cuando se toca «Ver el tour» u «Ocultar», y en ese caso repite el toque cuando termina de cargar. `VERSION_TOUR` de `tour-arranque.js` tiene que ser igual a `VERSION` de `tour.js`; una prueba lo revisa.

Expone `window.finappTour = { iniciar, mostrar, reiniciar }`. Recorre las pantallas con un foco sobre el elemento real (`data-tour="…"` en las plantillas) y una tarjeta de explicación. Arranca con `?tour=1` después de la bienvenida. `reiniciar()` lo vuelve a empezar. Guarda el avance en `localStorage` y distingue entre el recorrido completo y el de “novedades” para quien ya lo hizo, según la versión (hoy la 4, que sumó «La esfera de tu mes»). Hay pasos solo para el teléfono (la esfera, el botón «Gasto» de Inicio) y solo para el computador (la salud del mes de la barra lateral), así la cuenta de pasos sale bien en cada aparato.

### Estado en `localStorage`

Las claves usan el prefijo `finapp.` (por ejemplo, `finapp.pasos.oculto`, la lista de primeros pasos oculta, y las del recorrido). **No se deben renombrar:** cambiar la clave hace que reaparezca lo que cada persona ocultó o terminó.

## PWA

| Pieza | Dónde |
| --- | --- |
| Manifiesto | `static/site.webmanifest` (nombre, íconos, `display: standalone`, colores). Los íconos de 192 y 512 px, y el *maskable*, están en `static/img/` |
| Íconos | `static/img/favicon.svg`, `favicon.png`, `favicon-180.png` (iPhone) |
| *Service worker* | `static/js/sw.js`, servido en `/sw.js` para que controle todo el sitio |
| Entrada | La app instalada abre `/?fuente=pwa`: sin sesión va directo al acceso, sin pasar por la landing |

Estrategia del *service worker* (`VERSION` en `sw.js`; se sube en cada lote que cambia algo de `static/`):

- **Navegación:** siempre por la red. Si no hay conexión, muestra la página «Sin conexión» en papel crema con la esfera, embebida en `sw.js`. **Nunca guarda HTML**: una página con datos financieros no queda en la caché del teléfono.
- **`.css`, `.js` y `.json` de `/static/`:** primero la red y, si falla, lo guardado (desde el lote 258). Así la app instalada no se queda con una hoja o un script viejo.
- **Imágenes, letra y lo demás de `/static/`:** lo guardado, mientras se pide de nuevo a la red y se actualiza para la próxima vez.
- **Al activarse:** borra las cachés `finapp-*` de versiones anteriores y toma control de las pestañas abiertas. `registro-sw.js` recarga la página cuando entra un *service worker* nuevo.
- **Avisos:** el evento `push` muestra el aviso con título, cuerpo y etiqueta (uno nuevo con la misma etiqueta reemplaza al anterior). Al tocarlo, abre la dirección que trae si es de Fintora, en una pestaña abierta si la hay.

### Precarga

`base_2c.html` trae reglas de *Speculation Rules* (lote 197) que precargan, al ir a tocar, los enlaces de la barra lateral, la barra de abajo, el menú de la cuenta, las pestañas de Plan, Tú y Pagos, el mes y, en Inicio, los cuadros de categoría, «Ver todo» y la tarjeta de cuotas. Nunca prerenderiza y deja fuera `/cartola/`. `test_precarga.py` y `test_restos_2c.py` lo revisan.

## Cómo agregar una pantalla

1. La vista en `finanzas/views/<tema>.py`, con `@login_required` y `context.update(contadores(request.user))`.
2. La ruta en `urls.py` con el estilo `/<recurso>/<id>/<acción>/`.
3. La plantilla `<pantalla>_2c.html` extendiendo `finanzas/base_2c.html`, con `{% block title %}… · Fintora{% endblock %}`.
4. Los estilos en una hoja `<pantalla>-2c.css` dentro de `@layer app`, cargada en el `extra_head` de la plantilla, con los tokens de `fintora-2c.css`. Subir la versión de `sw.js`.
5. El script en `static/js/pantallas/<plantilla>.js`, cargado con `<script src="{% static … %}" nonce="{{ csp_nonce }}">`. Nada de `onclick=` en el HTML: la CSP lo bloquea.
6. Si la pantalla tiene un paso en el recorrido, agregar `data-tour` y el paso en `tour.js`.
