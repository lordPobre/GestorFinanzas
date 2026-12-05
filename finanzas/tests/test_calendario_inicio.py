from datetime import date
from decimal import Decimal

from django.contrib.auth.models import User
from django.core.cache import cache
from django.test import TestCase
from django.urls import NoReverseMatch, reverse

from ..models import Deuda, MetaAhorro, PagoCuota


class CalendarioInicioTests(TestCase):

    def setUp(self):
        cache.clear()
        self.ana = User.objects.create_user('ana', 'ana@ejemplo.cl', 'clave-larga-1')
        self.client.force_login(self.ana)
        self.hoy = date.today()
        self.deuda = Deuda.objects.create(usuario=self.ana, acreedor='Notebook', monto_total=Decimal('90000'),
                                          cuotas_totales=3, fecha_inicio=self.hoy.replace(day=10))
        self.otra = Deuda.objects.create(usuario=self.ana, acreedor='Celular', monto_total=Decimal('60000'),
                                         cuotas_totales=6, fecha_inicio=self.hoy.replace(day=20))
        PagoCuota.objects.create(deuda=self.otra, periodo=Deuda.periodo_de(self.hoy.year, self.hoy.month),
                                 monto=Decimal('10000'), fecha_pago=self.hoy)
        self.meta = MetaAhorro.objects.create(usuario=self.ana, nombre='Viaje', monto_meta=Decimal('500000'))

    def _inicio(self):
        return self.client.get(reverse('dashboard')).content.decode()

    def test_inicio_no_trae_el_calendario(self):
        html = self._inicio()
        self.assertNotIn('class="cal-day', html)
        self.assertNotIn('id="dia10"', html)
        self.assertNotIn('Ya pagados', html)
        self.assertNotIn('modalCalendario', html)

    def test_inicio_ya_no_lleva_los_modales_de_aporte(self):
        html = self._inicio()
        self.assertNotIn(f'id="meta{self.meta.pk}"', html)
        self.assertNotIn(reverse('aportar_meta', args=[self.meta.pk]), html)

    def test_la_ruta_del_calendario_ya_no_existe(self):
        with self.assertRaises(NoReverseMatch):
            reverse('inicio_calendario')
        self.assertEqual(self.client.get('/inicio/calendario/').status_code, 404)
