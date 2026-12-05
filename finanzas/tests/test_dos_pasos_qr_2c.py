from pathlib import Path

from django.conf import settings
from django.contrib.auth.models import User
from django.test import SimpleTestCase, TestCase
from django.urls import reverse

HOJA = Path(settings.BASE_DIR) / 'static' / 'css' / 'heredadas-2c.css'


class DosPasosQrTests(TestCase):
    def setUp(self):
        self.ana = User.objects.create_user('ana', 'ana@ejemplo.cl', 'clave-larga-1')
        self.client.force_login(self.ana)

    def test_el_qr_y_el_codigo_van_a_todo_el_ancho_del_paso(self):
        respuesta = self.client.get(reverse('configurar_2fa'))
        self.assertEqual(respuesta.status_code, 200)
        cuerpo = respuesta.content.decode('utf-8')
        self.assertEqual(cuerpo.count('class="tfa-paso-cuerpo"'), 2)
        self.assertIn('id="claveManual"', cuerpo)
        self.assertIn('id="campoCodigo"', cuerpo)
        self.assertNotIn('FinApp', cuerpo)


class DosPasosHojaTests(SimpleTestCase):
    def test_el_qr_se_centra_y_se_achica(self):
        hoja = HOJA.read_text('utf-8')
        self.assertIn('html.f2c .tfa-paso-cuerpo .tfa-qr { align-self: center; width: min(100%, 248px);', hoja)
        self.assertIn('html.f2c .tfa-qr svg { display: block; width: 100%; height: auto; }', hoja)
        self.assertIn('html.f2c .codigos-grid {', hoja)
