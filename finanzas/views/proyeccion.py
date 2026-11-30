from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.utils.dateformat import format as formato_fecha
from django.views.decorators.http import require_GET

from ..dinero import a_decimal, redondear
from ..templatetags.moneda import money
from .comun import simbolo_de

MAX_COBROS = 8


def _entero(valor):
    return int(redondear(a_decimal(valor)))


def _corto(fecha):
    return formato_fecha(fecha, 'j b')


def _fila(c, simbolo, ingreso):
    monto = money(c['monto'], simbolo)
    return {'dia': _corto(c['fecha']), 'nombre': c['nombre'], 'monto': f'+{monto}' if ingreso else monto,
            'ingreso': ingreso}


def _cobros(dias, simbolo):
    filas = []
    for d in dias:
        filas += [_fila(c, simbolo, True) for c in d['ingresos']]
        filas += [_fila(c, simbolo, False) for c in d['cobros']]
    cupo = MAX_COBROS - sum(1 for fila in filas if fila['ingreso'])
    salida = []
    for fila in filas:
        if fila['ingreso'] or cupo > 0:
            salida.append(fila)
            cupo -= 0 if fila['ingreso'] else 1
    return salida, len(filas) - len(salida)


@login_required(login_url='/login/')
@require_GET
def proyeccion_inicio(request):
    from ..servicios.proyeccion import proyeccion

    simbolo = simbolo_de(request.user)
    p = proyeccion(request.user)
    if not p['dias'] or p['base']['meses_base'] < 1:
        return JsonResponse({'ok': False})

    primero = p['dias'][0]
    inicio = (a_decimal(primero['saldo'])
              + sum((a_decimal(c['monto']) for c in primero['cobros']), a_decimal(0))
              - sum((a_decimal(c['monto']) for c in primero['ingresos']), a_decimal(0)))
    fin = a_decimal(p['dias'][-1]['saldo'])
    cobros, ocultos = _cobros(p['dias'], simbolo)
    sueldo = p['sueldo']
    if sueldo:
        sueldo = {'dia': _corto(sueldo['dia']), 'monto': money(sueldo['monto'], simbolo)}

    meses = []
    for m in p['meses']:
        if m['actual']:
            continue
        libre = a_decimal(m['libre'])
        ingreso = a_decimal(m['ingreso'])
        pct = 0 if ingreso <= 0 else max(0, min(100, _entero(libre / ingreso * 100)))
        nombre = m['etiqueta'].split()[0]
        meses.append({'nombre': nombre.capitalize(), 'corto': nombre[:3].capitalize(),
                      'libre': money(libre, simbolo), 'negativo': libre < 0,
                      'justo': m['periodo'] == p['mas_justo'], 'pct': pct})

    return JsonResponse({
        'ok': True,
        'inicio': _entero(inicio),
        'dias': [{'s': _entero(d['saldo']), 'cobro': bool(d['cobros']), 'ingreso': bool(d['ingresos'])}
                 for d in p['dias']],
        'ultimo': _corto(p['dias'][-1]['fecha']),
        'fin': money(fin, simbolo),
        'fin_negativo': fin < 0,
        'cobros': cobros,
        'mas_cobros': ocultos,
        'sueldo': sueldo,
        'meses': meses,
        'pocos_datos': p['base']['meses_base'] < 2,
    })
