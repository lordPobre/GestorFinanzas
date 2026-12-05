import re
from decimal import Decimal
from pathlib import Path

from django.conf import settings
from django.contrib.auth.models import User
from django.core.cache import cache
from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from finanzas import fechas
from finanzas.models import Transaccion

PLANTILLAS = Path(settings.BASE_DIR) / 'finanzas' / 'templates'
SCRIPT = re.compile(r'<script\b[^>]*>')


class InicioSinIngresosTests(TestCase):

    def setUp(self):
        cache.clear()
        self.ana = User.objects.create_user('ana', 'ana@ejemplo.cl', 'clave-larga-1')
        self.client.force_login(self.ana)
        self.anotar('EGRESO', '3000', 'Otros')

    def anotar(self, tipo, monto, categoria):
        Transaccion.objects.create(usuario=self.ana, tipo=tipo, monto=Decimal(monto), categoria=categoria,
                                   fecha=fechas.hoy(), descripcion='Prueba')

    def _inicio(self):
        return self.client.get(reverse('dashboard')).content.decode()

    def test_sin_ingresos_la_cifra_queda_en_gris(self):
        html = self._inicio()
        self.assertIn('<span class="i2c-etq">Llevas gastado</span>', html)
        self.assertIn('<b>=</b>Llevas gastado</span>', html)
        self.assertNotIn('Te pasaste por', html)
        self.assertNotIn('Gastaste más de lo que entró', html)
        self.assertNotIn('i2c-monto negativo', html)
        self.assertNotIn('Pasaste el límite', html)
        self.assertIn('<section class="i2c-hero" data-tour="saldo" data-estado="neutro">', html)
        self.assertIn('class="i2c-esfera" data-estado="neutro"', html)

    def test_con_ingresos_que_no_alcanzan_sigue_en_rojo(self):
        self.anotar('INGRESO', '1000', 'Sueldo')
        html = self._inicio()
        self.assertIn('<span class="i2c-etq">Te pasaste por</span>', html)
        self.assertIn('Gastaste más de lo que entró.', html)
        self.assertIn('i2c-monto negativo', html)
        self.assertIn('<section class="i2c-hero" data-tour="saldo" data-estado="rojo">', html)
        self.assertIn('Pasaste el límite', html)

    def test_con_ingresos_que_alcanzan_dice_puedes_gastar(self):
        self.anotar('INGRESO', '500000', 'Sueldo')
        html = self._inicio()
        self.assertIn('<span class="i2c-etq">Puedes gastar</span>', html)
        self.assertIn('<b>=</b>Puedes gastar</span>', html)
        self.assertNotIn('<span class="i2c-etq">Llevas gastado</span>', html)


class BaseSinRestosTests(TestCase):

    def setUp(self):
        self.ana = User.objects.create_user('ana', 'ana@ejemplo.cl', 'clave-larga-1')
        self.client.force_login(self.ana)

    def test_sin_las_hojas_que_nada_abre(self):
        for nombre in ('dashboard', 'metas', 'perfil'):
            with self.subTest(pantalla=nombre):
                html = self.client.get(reverse(nombre)).content.decode()
                self.assertNotIn('id="modalMas"', html)
                self.assertNotIn('id="modalAnotar"', html)
                self.assertNotIn('hoja-grid', html)
                self.assertIn('id="modalAvisos"', html)
                self.assertIn('id="modalGasto"', html)

    def test_la_precarga_apunta_a_enlaces_que_existen(self):
        html = self.client.get(reverse('dashboard')).content.decode()
        for viejo in ('.ini-tile', '.ini-mes[', '.hoja-grid'):
            with self.subTest(selector=viejo):
                self.assertNotIn(viejo, html)
        for nuevo in ('.p2c-pestanas a[href]', '.i2c-tile[href]', '.ini-mes-opcion[href]'):
            with self.subTest(selector=nuevo):
                self.assertIn(nuevo, html)


class ScriptsConNonceTests(SimpleTestCase):

    def test_cada_script_de_las_plantillas_lleva_nonce(self):
        for plantilla in sorted(PLANTILLAS.rglob('*.html')):
            for etiqueta in SCRIPT.findall(plantilla.read_text('utf-8')):
                with self.subTest(plantilla=plantilla.name, etiqueta=etiqueta[:60]):
                    self.assertIn('nonce="{{ csp_nonce }}"', etiqueta)
