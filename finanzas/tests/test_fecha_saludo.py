from pathlib import Path

from django.conf import settings
from django.contrib.auth.models import User
from django.test import SimpleTestCase, TestCase
from django.urls import reverse

HOJA = Path(settings.BASE_DIR) / 'static' / 'css' / 'vida-2c.css'


class FechaSobreElSaludoTests(TestCase):

    def setUp(self):
        self.ana = User.objects.create_user('ana', 'ana@ejemplo.cl', 'clave-larga-1')
        self.client.force_login(self.ana)

    def test_la_fecha_va_antes_del_saludo(self):
        html = self.client.get(reverse('dashboard')).content.decode()
        caja = html[html.index('class="i2c-saludo"'):]
        caja = caja[:caja.index('</b></span></div>')]
        self.assertIn('class="i2c-saludo-txt"', caja)
        self.assertLess(caja.index('class="i2c-saludo-fecha"'), caja.index('data-saludo>'))


class HojaSaludoTests(SimpleTestCase):

    def test_las_dos_lineas_van_en_columna(self):
        hoja = HOJA.read_text('utf-8')
        self.assertIn('.i2c-saludo-txt { display: flex; flex-direction: column;', hoja)
        self.assertNotIn('.i2c-saludo { display: flex; align-items: center; flex-wrap: wrap;', hoja)
