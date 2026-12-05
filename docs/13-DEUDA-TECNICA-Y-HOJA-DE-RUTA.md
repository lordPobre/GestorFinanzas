# 13 · Deuda técnica y hoja de ruta

Lo que queda por mejorar y lo que se resolvió: la entrega de arreglos del 28 de septiembre de 2026 y la auditoría de seguridad de octubre (lotes 77 a 80). Actualizado el 30 de noviembre de 2026 con los lotes hasta el 291. El paso a paso de lo que viene está en `RUTA.md`.

## Resuelto en la entrega de arreglos

| # | Qué era | Cómo quedó |
| --- | --- | --- |
| E1 | Reactivar una suscripción en enero daba error 500 | El mes anterior se calcula con `relativedelta` |
| E2 | La cuota importada desde una cartola quedaba pendiente y se duplicaba al pagarla | Se crea su `PagoCuota` vinculado al movimiento importado. La migración 0117 repara las deudas que ya estaban descuadradas |
| E3 | Los meses generados como pagados no tenían `PagoServicio` | Se crea junto con el cobro |
| E4 | Una cuenta solo con Google no podía desactivar la verificación en dos pasos | Confirma con un código de la app |
| E5 | Las categorías propias salían con el *slug* y el color de `Otros` | Inicio y estadísticas usan `Categoria.mapa` |
| E6 | Borrar la cuenta no tenía bloqueo real | Se bloquea después de 5 intentos fallidos |
| E7 | La página sin conexión estaba en voseo | Tutea |
| E8 | El texto llamaba público al bucket de las fotos | Corregido en el comando y en `docs/RESPALDOS.md` |
| S1 | Google vinculaba por correo sin verificar | Solo entra a una cuenta existente si su correo está confirmado |
| S2 | La pantalla de sesiones enviaba la clave de las otras sesiones | Envía el número de `SesionActiva` |
| S3 | `limitar` alargaba la ventana en cada petición | Guarda el vencimiento con el contador |
| S4 | Color, icono y tipo de categoría sin validar | Se validan contra `PALETA`, `ICONOS` y `TIPOS` |
| S5 | La cartola aceptaba cualquier categoría | Se valida contra las categorías del usuario |
| C1 | La política no decía que lo leído de una cartola queda en la sesión | Lo dice, con el plazo de 8 horas |
| C2 | `legal.VERSION` seguía en 1.2 | 1.3, vigente desde el 8 de octubre de 2026. Se despliega el 1 de octubre con el correo de aviso |
| C3 | El registro de tratamientos no tenía el chat ni el formulario | Agregados en la entrega de documentación |
| I1 | El manifiesto pedía íconos de 192 y 512 px que no existían. Los demás archivos que se daban por faltantes sí estaban en `main` | Íconos agregados en `static/img/` |
| I2 | Faltaban las configuraciones de las tareas programadas de Railway | `railway/avisos.json`, `inactivas.json` y `avatares.json`. Desde el lote 288, en `.railway/railway.ts` |
| I3 | Restos del nombre anterior | CI y respaldos de Postgres con `fintora`. Siguen a propósito `cache_finapp`, el prefijo `finapp-` de SQLite y del *service worker* y las claves de `localStorage` (ver [12 · Decisiones](12-DECISIONES.md)) |
| I4 | CI contra Postgres 17 | Postgres 18, igual que producción |
| D1 | El cobro de una suscripción se encontraba por el texto de su descripción | FK `Transaccion.suscripcion` (`related_name='cobros'`). La migración 0116 vincula los cobros existentes |
| D2 | No se podía editar una suscripción | `/suscripciones/<id>/editar/`. Renombra sus cobros y ajusta el del mes si no está pagado |
| D3 | `Prestamo` y `Persona` calculaban con `float` | `Decimal`, con la cuota redondeada al peso como en `Deuda` |
| D4 | `Deuda.cuotas_pagadas` se mantenía a mano en cada vista | Lo actualiza una señal de `PagoCuota` |

## Resuelto en la auditoría de seguridad de octubre

| # | Qué era | Cómo quedó | Lote |
| --- | --- | --- | --- |
| SA1 | `/\malo.com` pasaba el filtro de `next` | `redirecciones.py` en todos los `next` | 77 |
| SA2 | Una descripción como `=HYPERLINK(...)` se exportaba como fórmula | `'` delante en el CSV, texto en el Excel | 77 |
| SA3 | Un `.xlsx` comprimido malicioso podía agotar la memoria | Revisión del zip antes de abrirlo y `defusedxml` | 77, 79 |
| SA4 | Atrás mostraba la app después de salir | `no-store` con sesión, `Clear-Site-Data` al salir y recarga en Safari | 77, 77b |
| SA5 | Sentry podía recibir formularios y cookies | Solo cuatro cabeceras y tokens ocultos en la URL | 77 |
| SA6 | `/analisis/ia/` aceptaba GET | Solo POST con CSRF | 77 |
| SA7 | El admin no exigía 2FA | Obligatoria, revisada en cada página | 77 |
| SB1 | Cambiar el correo no pedía la contraseña | Reautenticación, enlace al correo nuevo y aviso al anterior | 78 |
| SB2 | Los contadores podían perder intentos entre workers y las IPv6 los saltaban | Tabla `Contador` y agrupación /64 | 78 |
| SB3 | Una sesión usada a diario no vencía nunca | Máximo de 7 días | 78 |
| SB4 | No se avisaba de un acceso desde un aparato nuevo | Cookie `fintora_aparato` y correo | 78 |
| SC1 | Las sesiones vencidas se acumulaban y viajaban en el respaldo | `limpieza_diaria` y respaldo sin sus datos | 79 |
| SC2 | Cookies sin prefijo y sitio accesible por varios nombres | `__Host-` y dominio canónico | 79, 79b |
| SC3 | No se buscaban secretos en el historial | Gitleaks en el CI | 79 |
| SD1 | Un `NaN` en un monto daba error 500 | `monto_post` lo rechaza | 80 |
| SD2 | Un doble toque podía pagar dos veces | Transacción con bloqueo de fila | 80 |
| SD3 | El registro decía si un correo tenía cuenta | Respuesta igual y aviso por correo | 80 |
| SD4 | Las fotos guardaban la ubicación del EXIF | Se vuelven a guardar sin EXIF | 80 |
| SD5 | Google sin PKCE ni `nonce` | Agregados | 80 |

## Resuelto en los lotes 86 a 105

| # | Qué era | Cómo quedó | Lote |
| --- | --- | --- | --- |
| D14 | Un registro nuevo entraba a la app y uno con correo repetido volvía al acceso | La cuenta se crea al confirmar el correo. Los dos casos responden igual | 90 |
| C7 | Los recordatorios se sumaron a la política 1.5 ya publicada | Política 1.6, avisada por correo y con franja en el Inicio | 88 y 89 |
| D10 | Las reglas ampliadas de `ruff` (S, B, DJ, UP) solo informaban | Los 37 avisos corregidos o justificados en `per-file-ignores`; las cuatro familias están en `select` y el trabajo `estilo-ampliado` se quitó | 91 |
| D13 | Los atributos `style` seguían permitidos (`style-src-attr 'unsafe-inline'`) | Las etiquetas `<style>` piden nonce y ninguna pantalla usa atributos `style`: `style-src-attr 'none'` en toda respuesta que no sea un error. Los estilos están en `sesion.css`, `acceso.css` y `portada.css`, y lo que depende de los datos va en atributos `data-` que aplica `estilos.js` | 90, 92, 96, 103 a 105 |
| D19 | `enviar_recordatorios` mandaba en serie, con hasta 10 segundos de espera por aparato | `--hilos` atiende varias cuentas a la vez, cada una con su conexión a la base. Railway lo corre con `--hilos 8` | 107 |
| D7 | Las pruebas de JavaScript cubrían solo el aviso al anotar y el *service worker* | 67 pruebas en `pruebas_js/`: el panel para anotar, lo por pagar en el Inicio, el chat de ayuda, el tour y la esfera. Activar los recordatorios queda a mano | 93 y 95 |

## Resuelto en los lotes 106 a 291

| Qué era | Cómo quedó | Lote |
| --- | --- | --- |
| D6 · La IA y el correo dentro de la petición | Cola `django-q2` sobre la base, con el servicio `Cola`: correo, análisis, plan y preguntas a la esfera | 183 a 185, 205 |
| D9 · La cartola dentro de la petición | Se lee en un hilo del proceso web, 2 a la vez, con «Leyendo tu cartola…». Con IA, en partes de 5.000 caracteres en paralelo, y la pantalla espera hasta 5 minutos | 213, 280 |
| D12 · `finapp.css` y `tema-vidrio.css` decidían por orden de carga | Capas de cascada y, con el 2c, `fintora-2c.css` y una hoja por pantalla en `@layer app`. `finapp.css` y las hojas viejas se borraron en el 276 y `tema-vidrio.css` en el 298 | 168, 169, 247, 276, 298 |
| D16 · La voz dependía del plan gratuito de ElevenLabs | DPA de ElevenLabs en `legal/dpa/` desde el 24 de noviembre, anotado en `docs/07` y en el registro de tratamientos | 287 |
| Montos con `float` | `Decimal` en el mes, Inicio, la esfera, Estadísticas y el plan, con `redondear()` | 200, 201 |
| Inicio hacía 97 consultas | Sin cálculos que no se muestran, calendario y movimientos al abrirlos, y un tope con `assertNumQueries` (59 y 41 desde el lote 286) | 192, 194 a 196 |
| Audios de la esfera en la base | MP3 en R2 con 5 horas de vida y limpieza cada hora | 182 |
| Navegación, saludo y pendientes repetidos en cada plantilla | `navegacion.py` con `{% menu %}`, el saludo en sus dos pantallas y cada pago una vez | 186 a 188 |
| Todos los scripts al cargar | Nombres por función, panel Registrar y tour al primer uso, módulos ES | 189 a 191 |
| Saldo futuro y preguntas a la esfera | `servicios/proyeccion.py` y «Cómo sigue tu plata». La esfera responde por voz o texto con Sonnet y herramientas, 30 preguntas al día | 203 a 206, 208, 211, 212, 214 |
| Anotar sin abrir la app | API `/api/v1/` con clave personal y bot de Telegram, con «Deshacer» | 217, 218, 223 |
| Rediseño 2c | Todas las pantallas desde el prototipo en `base_2c.html`. Sin cookie, plantillas ni hojas viejas desde el lote 276 | 236 a 279 |
| Ley 21.719, vigente el 1 de diciembre | Política 1.10 y tratamientos 20 a 23 en el registro, con Telegram, Anthropic y ElevenLabs | 278, 283, 287 |
| Ingreso fijo | Sueldo por recibir en Pagos · Ingresos, en Inicio y en «Cómo sigue tu plata», marcado solo por la cartola | 285, 286 |
| `railway.json` dejaba de leerse el 1 de diciembre | `.railway/railway.ts` con producción y staging, y el simulacro mensual automático | 215, 288 |
| Los cambios llegaban directo a `main` | `staging` → PR → `main`, con el PR y la puesta al día de `staging` automáticos y `main` protegida | 290 |

## Pendiente

| # | Qué | Por qué importa |
| --- | --- | --- |
| D5 | `resumen_mes` y varias pantallas recorren en Python todas las compras en cuotas y suscripciones del usuario | Correcto y sin consultas por fila, pero crece con el historial. Filtrar en la base las compras que tienen cobro en el mes |
| D8 | La tarjeta de salud de la barra lateral calcula el mes en todas las pantallas | El panel Registrar ya se carga al primer uso (lote 190). Decidir con los avisos de `Respuesta lenta` |
| D11 | La cobertura mínima está en 74 % | Subirla 5 puntos por lote, empezando por los módulos con menos cobertura en `coverage report` |
| D15 | DNSSEC y la inscripción en HSTS *preload* | El DNS está en Hostinger, que no firma la zona: DNSSEC solo se retoma si el DNS pasa a Cloudflare. El *preload* es difícil de revertir: solo cuando todos los subdominios funcionen por HTTPS |
| D17 | `esfera_salud.py` y `esfera.py` calculan el color de Inicio por separado | Hoy usan los mismos tramos. Si uno cambia, el otro tiene que cambiar igual |
| D18 | En el computador, el aviso abre Fintora pero no trae el botón «Marcar pagada» | Las acciones dentro del aviso dependen del navegador. Hoy hay que entrar a la app para pagar |
| D20 | Los recordatorios salen a la misma hora para todos | Se corren una hora con el horario de verano y no sirven a quien vive en otro huso |
| D21 | El bot de Telegram solo trae «Deshacer» | Faltan los botones con otras dos categorías para cambiarla ahí mismo (14c en `RUTA.md`) |
| D22 | Revisión visual del 2c, puntos 4 a 6 | Botones bajo 44 px, letra de 10 y 11 px, texto tenue, foco de teclado, ventanas de 721 a 1000 px y escala de letra y radios |
| D23 | Doce emisores se leen solo con IA | Sin cartolas reales no hay lector propio. Cuando llegue una, se escribe el suyo (ver `docs/CARTOLAS-COBERTURA.md`) |
| C8 | Sentry sin DPA | Solo si se activa `SENTRY_DSN`. Antes, guardar su DPA en `legal/dpa/` |

## Hoja de ruta sugerida

**Ahora:** terminar a mano el lote 290 (permisos de Actions, ruleset de `main` y la primera fusión) y revisar el aviso de la política 1.10.

**Lunes 7 de diciembre:** primer simulacro automático. Revisar su log en el servicio `simulacro` de staging y anotar la fila en `docs/RESPALDOS.md`.

**Siguiente:**

- D21 y D22, uno por lote.
- D5 y D8, con lo que muestren los avisos de `Respuesta lenta` (ver [10](10-OPERACION.md#respuestas-lentas)).
- D11, 5 puntos por lote.
- Programa de rotación de secretos con fecha por secreto (ver [10 · Operación](10-OPERACION.md)).
