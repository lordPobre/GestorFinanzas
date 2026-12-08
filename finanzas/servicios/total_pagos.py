import calendar
from datetime import date
from decimal import Decimal

from django.db.models import Sum

from ..dinero import suma
from ..models import PagoCuota, Prestamo, Transaccion

PARTES = (
    ('cuota', 'Cuotas'),
    ('servicio', 'Suscripciones'),
    ('cuenta', 'Cuentas por pagar'),
    ('debo', 'A personas'),
    ('unico', 'Gastos únicos'),
)


def gastos_unicos(usuario, year, month):
    _, ultimo = calendar.monthrange(year, month)
    de_cuotas = PagoCuota.objects.filter(deuda__usuario=usuario, transaccion__isnull=False).values('transaccion')
    total = (Transaccion.objects
             .filter(usuario=usuario, tipo='EGRESO', es_cuota=False,
                     fecha__gte=date(year, month, 1), fecha__lte=date(year, month, ultimo))
             .exclude(Transaccion.q_vinculados())
             .exclude(pk__in=de_cuotas)
             .aggregate(t=Sum('monto'))['t'])
    return total or Decimal('0')


def abonado_a_personas(usuario, year, month):
    prestamos = Prestamo.objects.filter(persona__usuario=usuario, persona__lado='LE_DEBO').prefetch_related('abonos')
    return suma(pr.abonado_en(year, month) for pr in prestamos)


def total_del_mes(usuario, year, month, items, arrastrado=0):
    montos = {clave: suma(i['monto'] for i in items if i['tipo'] == clave)
              for clave in ('cuota', 'servicio', 'cuenta', 'debo')}
    montos['debo'] += abonado_a_personas(usuario, year, month)
    montos['unico'] = gastos_unicos(usuario, year, month)
    partes = [{'clave': c, 'nombre': n, 'monto': montos[c]} for c, n in PARTES if montos[c]]
    if arrastrado:
        partes.append({'clave': 'arrastrado', 'nombre': 'Cuotas de meses anteriores', 'monto': arrastrado,
                       'rojo': True})
    return {'partes': partes, 'total': suma(p['monto'] for p in partes)}
