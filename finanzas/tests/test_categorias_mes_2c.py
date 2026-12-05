from pathlib import Path

from django.conf import settings
from django.contrib.auth.models import User
from django.test import SimpleTestCase, TestCase
from django.urls import reverse

HOJA = Path(settings.BASE_DIR) / 'static' / 'css' / 'secciones-2c.css'


class CategoriasMesTests(TestCase):
    def setUp(self):
        self.ana = User.objects.create_user('ana', 'ana@ejemplo.cl', 'clave-larga-1')
        self.client.force_login(self.ana)

    def test_el_encabezado_trae_el_mes(self):
        respuesta = self.client.get(reverse('categorias'))
        self.assertContains(respuesta, 'class="p2c-top ca2c-top ct2c-top"')
        self.assertContains(respuesta, 'class="mes-tel"')


class CategoriasMesHojaTests(SimpleTestCase):
    def test_el_mes_va_a_la_derecha_y_centrado(self):
        hoja = HOJA.read_text('utf-8')
        self.assertIn('.ct2c-top { align-items: center; }', hoja)
        self.assertIn('.ct2c-top .mes-tel { margin-left: auto;', hoja)
        self.assertIn('.ct2c-top .f2c-titulo-tel { flex: 1; min-width: 0;', hoja)
