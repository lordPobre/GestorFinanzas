from datetime import date
from decimal import Decimal
from pathlib import Path

from django.conf import settings
from django.contrib.auth.models import User
from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from finanzas import fechas
from finanzas.models import Deuda, Suscripcion, Transaccion

RAIZ = Path(settings.BASE_DIR)


class TotalPagosTests(TestCase):

    def setUp(self):
        self.ana = User.objects.create_user('ana', 'ana@ejemplo.cl', 'clave-larga-1')
        self.client.force_login(self.ana)
        self.hoy = fechas.hoy()
        self.inicio = date(self.hoy.year, self.hoy.month, 1)
        self.periodo = self.hoy.year * 100 + self.hoy.month

    def _datos(self):
        deuda = Deuda.objects.create(usuario=self.ana, acreedor='Notebook', monto_total=Decimal('120000'),
                                     cuotas_totales=12, fecha_inicio=self.inicio)
        sub = Suscripcion.objects.create(usuario=self.ana, nombre='Spotify', monto=Decimal('5990'),
                                         dia_cobro=28, fecha_inicio=self.inicio)
        Transaccion.objects.create(usuario=self.ana, tipo='EGRESO', monto=Decimal('20000'), categoria='Otros',
                                   fecha=self.hoy, descripcion='Supermercado', pagado=True)
        Transaccion.objects.create(usuario=self.ana, tipo='EGRESO', monto=Decimal('38450'), categoria='Otros',
                                   fecha=self.hoy, descripcion='Luz', pagado=False)
        return deuda, sub

    def _total(self):
        return self.client.get(reverse('por_pagar')).context['total_mes']

    def test_suma_cuotas_suscripciones_y_gastos_unicos(self):
        self._datos()
        total = self._total()
        partes = {p['clave']: p['monto'] for p in total['partes']}
        self.assertEqual(partes['cuota'], Decimal('10000'))
        self.assertEqual(partes['servicio'], Decimal('5990'))
        self.assertEqual(partes['unico'], Decimal('58450'))
        self.assertEqual(total['total'], Decimal('74440'))

    def test_pagar_una_cuota_o_una_suscripcion_no_la_cuenta_dos_veces(self):
        deuda, sub = self._datos()
        destino = reverse('por_pagar')
        self.client.post(reverse('pagar_cuota', args=[deuda.pk]), {'periodo': self.periodo, 'next': destino})
        self.client.post(reverse('pagar_servicio', args=[sub.pk]), {'periodo': self.periodo, 'next': destino})
        self.assertEqual(deuda.pagos.filter(periodo=self.periodo).count(), 1)
        self.assertEqual(self._total()['total'], Decimal('74440'))

    def test_no_suma_lo_de_otra_persona(self):
        bruno = User.objects.create_user('bruno', 'bruno@ejemplo.cl', 'clave-larga-2')
        Transaccion.objects.create(usuario=bruno, tipo='EGRESO', monto=Decimal('777'), categoria='Otros',
                                   fecha=self.hoy, descripcion='Ajeno', pagado=True)
        self.assertEqual(self._total()['total'], Decimal('0'))

    def test_la_pantalla_muestra_el_total_con_los_gastos_unicos(self):
        self._datos()
        respuesta = self.client.get(reverse('por_pagar'))
        self.assertContains(respuesta, 'data-pp-total')
        self.assertContains(respuesta, 'Total del mes')
        self.assertContains(respuesta, 'Gastos únicos')

    def test_solo_gastos_unicos_pagados_igual_muestra_el_total(self):
        Transaccion.objects.create(usuario=self.ana, tipo='EGRESO', monto=Decimal('15000'), categoria='Otros',
                                   fecha=self.hoy, descripcion='Farmacia', pagado=True)
        respuesta = self.client.get(reverse('por_pagar'))
        self.assertContains(respuesta, 'Nada por pagar')
        self.assertContains(respuesta, 'data-pp-total')
        self.assertEqual(respuesta.context['total_mes']['total'], Decimal('15000'))

    def test_sin_nada_no_muestra_el_total(self):
        self.assertNotContains(self.client.get(reverse('por_pagar')), 'data-pp-total')


class HojaTotalPagosTests(SimpleTestCase):

    def test_en_el_telefono_el_detalle_parte_cerrado(self):
        hoja = (RAIZ / 'static' / 'css' / 'pagos-2c.css').read_text('utf-8')
        self.assertIn('.p2c-desglose:not(.invertido) .p2c-desglose-partes { display: none; }', hoja)
        self.assertIn('.p2c-desglose.invertido .p2c-desglose-partes { display: none; }', hoja)
        self.assertNotIn('.p2c-desglose, .p2c-aviso, .p2c-filtros { display: none; }', hoja)
        self.assertNotIn('.p2c-desglose div {', hoja)

    def test_el_script_abre_y_cierra_el_detalle(self):
        script = (RAIZ / 'static' / 'js' / 'pantallas' / 'por-pagar.js').read_text('utf-8')
        self.assertIn("document.querySelector('[data-pp-total]')", script)
        self.assertIn("aria-expanded", script)
