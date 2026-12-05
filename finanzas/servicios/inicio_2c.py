from .. import fechas
from .cuotas import serie_cuotas
from .vida_2c import categorias_y_dias


def _lo_que_viene(pagos, sueldo, plata):
    lista = [i for i in pagos if not i['pagado']][:5]
    if sueldo:
        tarde = sueldo['tarde']
        detalle = 'márcalo cuando llegue' if tarde else 'suma a tu cifra cuando llegue'
        fila = {
            'tipo': 'sueldo',
            'nombre': f'Sueldo · {"debía llegar" if tarde else "llega"} el {sueldo["fecha"].day}',
            'detalle': f'Por recibir · {detalle}',
            'monto': plata(sueldo['monto']),
            'fecha': sueldo['dia'],
            'atrasado': False,
        }
        donde = next((n for n, i in enumerate(lista) if not i['atrasado'] and i['fecha'] > sueldo['dia']),
                     len(lista))
        lista.insert(donde, fila)
    return lista


def datos_inicio_2c(usuario, r, plata, proyecciones_deuda, pagos=None, sueldo=None):
    cifra = [
        {'etiqueta': 'Entró', 'signo': '+', 'monto': plata(r['ingresos']), 'tono': 'verde'},
        {'etiqueta': 'Gastos', 'signo': '−', 'monto': plata(r['gastos']), 'tono': ''},
        {'etiqueta': 'Cuotas del mes', 'signo': '−', 'monto': plata(r['total_cuotas_mes']), 'tono': ''},
    ]
    if r['atrasado_arrastrado']:
        cifra.append({'etiqueta': 'Cuotas que no pagaste', 'signo': '−',
                      'monto': plata(r['atrasado_arrastrado']), 'tono': 'rojo'})
    if r['total_debo_mes']:
        cifra.append({'etiqueta': 'Le debes a personas', 'signo': '−',
                      'monto': plata(r['total_debo_mes']), 'tono': ''})

    serie = serie_cuotas(usuario, atras=0, adelante=5)
    tope = max([f['total'] for f in serie] + [1])
    for f in serie:
        f['alto_pct'] = max(8, round(f['total'] / tope * 100))
        f['corto'] = f['mes_corto'][:3]

    categorias, dia_a_dia = categorias_y_dias(usuario, r, plata, pagos or [], fechas.hoy())

    return {
        'cifra_2c': cifra,
        'disponible_abs': plata(abs(r['disponible'])),
        'cifra_pasada': r['disponible'] < 0 and r['ingresos'] > 0,
        'cifra_sin_ingreso': r['disponible'] < 0 and not r['ingresos'] > 0,
        'categorias_2c': categorias[:4],
        'dia_a_dia': dia_a_dia,
        'cuotas_6_meses': serie,
        'termina_todo': proyecciones_deuda[-1]['mes_fin'] if proyecciones_deuda else None,
        'ultimo_dia': r['ultimo_dia'],
        'lo_que_viene': _lo_que_viene(pagos or [], sueldo, plata),
        'sueldo_viene': sueldo,
    }
