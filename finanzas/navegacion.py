from django.urls import reverse


def _entrada(clave, etiqueta, icono, **extra):
    return {'clave': clave, 'etiqueta': etiqueta, 'icono': icono, **extra}


ENTRADAS = (
    _entrada('dashboard', 'Inicio', 'fa-house'),
    _entrada('por_pagar', 'Por pagar', 'fa-list-check'),
    _entrada('deudas', 'Cuotas', 'fa-credit-card', contador='cuotas_activas'),
    _entrada('prestamos', 'Préstamos', 'fa-hand-holding-dollar', contador='prestamos_activos'),
    _entrada('suscripciones', 'Suscripciones', 'fa-rotate', contador='subs_pendientes'),
    _entrada('metas', 'Metas', 'fa-bullseye'),
    _entrada('plan_plata', 'Plan para tu plata', 'fa-route'),
    _entrada('analisis_predictivo', 'Análisis IA', 'fa-brain'),
    _entrada('estadisticas', 'Estadísticas', 'fa-chart-pie'),
    _entrada('importar_cartola', 'Importar cartola', 'fa-file-import', tambien=('revisar_cartola',)),
    _entrada('categorias', 'Categorías', 'fa-tags'),
    _entrada('perfil', 'Mi perfil', 'fa-user', cuenta=True),
    _entrada('encuesta', 'Danos tu opinión', 'fa-comment-dots', cuenta=True),
    _entrada('encuesta_resultados', 'Resultados encuesta', 'fa-square-poll-vertical', cuenta=True,
             solo_personal=True),
    _entrada('clave_api', 'Anotar desde afuera', 'fa-key', cuenta=True),
)


def armar(actual, contadores, es_personal):
    items = []
    for e in ENTRADAS:
        if e.get('solo_personal') and not es_personal:
            continue
        items.append({
            **e,
            'url': reverse(e['clave']),
            'activa': actual == e['clave'] or actual in e.get('tambien', ()),
            'cuenta_items': contadores.get(e['contador']) if e.get('contador') else None,
        })
    return items


def menu_cuenta(items):
    return [i for i in items if i.get('cuenta')]


SECCIONES_2C = (
    ('inicio', 'Inicio', 'fa-house', 'dashboard', ('dashboard',)),
    ('pagos', 'Pagos', 'fa-receipt', 'por_pagar',
     ('por_pagar', 'deudas', 'crear_deuda', 'editar_deuda', 'suscripciones', 'editar_suscripcion', 'prestamos')),
    ('plan', 'Plan', 'fa-chart-pie', 'metas', ('metas', 'plan_plata', 'estadisticas', 'analisis_predictivo')),
    ('tu', 'Tú', 'fa-user', 'perfil',
     ('perfil', 'categorias', 'importar_cartola', 'revisar_cartola', 'clave_api', 'encuesta',
      'encuesta_resultados', 'sesiones_activas', 'actividad_cuenta', 'mis_datos')),
)

PESTANAS_2C = {
    'plan': (('metas', 'Metas', ()), ('plan_plata', 'Tu plan', ()), ('estadisticas', 'Estadísticas', ()),
             ('analisis_predictivo', 'Análisis IA', ())),
    'tu': (('perfil', 'Perfil', ('sesiones_activas', 'actividad_cuenta', 'mis_datos')),
           ('categorias', 'Categorías y topes', ()), ('importar_cartola', 'Importar cartola', ('revisar_cartola',)),
           ('clave_api', 'Anotar desde afuera', ())),
}


def seccion_2c(actual):
    return next((s[0] for s in SECCIONES_2C if actual in s[4]), None)


def barra_2c(actual):
    seccion = seccion_2c(actual)
    return [{'clave': clave, 'etiqueta': etiqueta, 'icono': icono, 'url': reverse(url), 'activa': seccion == clave}
            for clave, etiqueta, icono, url, _ in SECCIONES_2C]


def pestanas_2c(actual):
    seccion = seccion_2c(actual)
    return [{'etiqueta': etiqueta, 'url': reverse(clave), 'activa': actual == clave or actual in tambien}
            for clave, etiqueta, tambien in PESTANAS_2C.get(seccion, ())]
