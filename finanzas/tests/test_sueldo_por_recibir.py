from datetime import date
from decimal import Decimal
from unittest import mock

from django.contrib.auth.models import User
from django.core.cache import cache
from django.db import connection
from django.test import TestCase
from django.test.utils import CaptureQueriesContext
from django.urls import reverse

from ..models import IngresoFijo, Transaccion, UserProfile
from ..servicios import ingreso_fijo
from ..servicios.mes import resumen_mes
from ..servicios.proyeccion import proyeccion

HOY = date(2026, 11, 24)
SUELDO = Decimal('1250000')


def _hoy(fecha=HOY):
    return mock.patch('finanzas.fechas.hoy', return_value=fecha)


class SueldoPorRecibirTests(TestCase):
    def setUp(self):
        cache.clear()
        self.ana = User.objects.create_user('ana', 'ana@ejemplo.cl', 'clave-larga-1')
        UserProfile.objects.update_or_create(usuario=self.ana, defaults={'onboarding_completado': True})
        self.client.force_login(self.ana)
        for mes in (8, 9, 10):
            f = date(2026, mes, 10)
            Transaccion.objects.create(usuario=self.ana, tipo='INGRESO', monto=Decimal('1000000'),
                                       categoria='Sueldo', fecha=f)
            Transaccion.objects.create(usuario=self.ana, tipo='EGRESO', monto=Decimal('400000'),
                                       categoria='Comida', fecha=f, pagado=True)
        Transaccion.objects.create(usuario=self.ana, tipo='EGRESO', monto=Decimal('300000'),
                                   categoria='Comida', fecha=date(2026, 11, 5), pagado=True)

    def _sueldo(self, dia=30):
        with _hoy():
            ingreso_fijo.guardar(self.ana, 'Constructora Valpo', SUELDO, dia, HOY)
        return IngresoFijo.objects.get(usuario=self.ana)

    def _proyeccion(self):
        cache.clear()
        with _hoy():
            return proyeccion(self.ana, hoy=HOY), resumen_mes(self.ana, 2026, 11)

    def _inicio(self, **params):
        cache.clear()
        with _hoy():
            return self.client.get(reverse('dashboard'), params)

    def test_la_linea_sube_el_dia_de_pago(self):
        self._sueldo()
        p, r = self._proyeccion()
        dias = {d['fecha']: d for d in p['dias']}
        self.assertEqual(dias[date(2026, 11, 29)]['saldo'], r['disponible'])
        self.assertEqual(dias[date(2026, 11, 30)]['saldo'], r['disponible'] + SUELDO)
        self.assertEqual([c['monto'] for c in dias[date(2026, 11, 30)]['ingresos']], [SUELDO])
        self.assertEqual(p['meses'][0]['libre'], r['disponible'] + SUELDO)

    def test_el_mes_mas_justo_se_calcula_con_el_sueldo(self):
        sin, _ = self._proyeccion()
        self.assertEqual(sin['mas_justo'], 202611)
        self._sueldo()
        con, _ = self._proyeccion()
        self.assertNotEqual(con['mas_justo'], 202611)

    def test_la_cifra_del_mes_no_cambia(self):
        _, antes = self._proyeccion()
        self._sueldo()
        _, despues = self._proyeccion()
        self.assertEqual(despues['disponible'], antes['disponible'])
        self.assertEqual(despues['ingresos'], antes['ingresos'])

    def test_cuando_llega_deja_de_esperarse(self):
        ingreso = self._sueldo()
        with _hoy():
            ingreso_fijo.llego(ingreso, 202611, HOY)
        p, r = self._proyeccion()
        self.assertFalse(any(d['ingresos'] for d in p['dias']))
        self.assertEqual(p['meses'][0]['libre'], r['disponible'])
        self.assertEqual(r['ingresos'], SUELDO)

    def test_un_sueldo_anotado_a_mano_no_se_cuenta_dos_veces(self):
        self._sueldo()
        Transaccion.objects.create(usuario=self.ana, tipo='INGRESO', monto=SUELDO, categoria='Sueldo',
                                   fecha=date(2026, 11, 20))
        with _hoy():
            self.assertIsNone(ingreso_fijo.por_recibir(self.ana, HOY))

    def test_si_ya_paso_el_dia_queda_en_hoy(self):
        self._sueldo(dia=1)
        with _hoy():
            s = ingreso_fijo.por_recibir(self.ana, HOY)
        self.assertEqual((s['fecha'], s['dia'], s['tarde']), (date(2026, 11, 1), HOY, True))

    def test_inicio_lo_muestra_en_lo_que_viene(self):
        self._sueldo()
        r = self._inicio()
        self.assertContains(r, 'class="i2c-linea-fila sueldo"')
        self.assertContains(r, 'Sueldo · llega el 30')
        self.assertContains(r, 'Por recibir · suma a tu cifra cuando llegue')
        self.assertContains(r, '1.250.000')
        self.assertContains(r, 'y sumado tu sueldo el día que llega')
        self.assertNotContains(r, 'Pagaste todo lo de')

    def test_otro_mes_o_ya_recibido_no_aparece(self):
        ingreso = self._sueldo()
        self.assertNotContains(self._inicio(year=2026, month=10), 'i2c-linea-fila sueldo')
        with _hoy():
            ingreso_fijo.llego(ingreso, 202611, HOY)
        self.assertNotContains(self._inicio(), 'i2c-linea-fila sueldo')

    def test_la_tarjeta_recibe_el_sueldo(self):
        self._sueldo()
        cache.clear()
        with _hoy():
            d = self.client.get(reverse('inicio_proyeccion'), HTTP_X_REQUESTED_WITH='XMLHttpRequest').json()
        self.assertTrue(d['ok'])
        self.assertTrue(d['dias'][-1]['ingreso'])
        self.assertGreater(d['dias'][-1]['s'], d['dias'][-2]['s'])
        self.assertEqual(d['sueldo']['dia'], '30 nov')
        sueldo = [c for c in d['cobros'] if c['ingreso']]
        self.assertEqual(len(sueldo), 1)
        self.assertTrue(sueldo[0]['monto'].startswith('+'))

    def test_con_sueldo_inicio_suma_a_lo_mas_dos_consultas(self):
        def contar():
            cache.clear()
            with _hoy(), CaptureQueriesContext(connection) as consultas:
                self.client.get(reverse('dashboard'))
            return len(consultas.captured_queries)

        contar()
        sin = contar()
        self._sueldo()
        self.assertLessEqual(contar(), sin + 2)

    def test_el_aviso_dice_cuando_llega_el_sueldo(self):
        self._sueldo()
        r = self._inicio()
        self.assertContains(r, 'Tu sueldo llega el 30')
        self.assertContains(r, 'Ver en Ingresos')
        self.assertNotContains(r, 'Falta tu ingreso de')

    def test_sin_sueldo_fijo_sigue_el_aviso_de_siempre(self):
        self.assertContains(self._inicio(), 'Falta tu ingreso de')
