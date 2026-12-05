from pathlib import Path

from django.conf import settings
from django.contrib.auth.models import User
from django.test import SimpleTestCase, TestCase
from django.urls import reverse

HOJAS = Path(settings.BASE_DIR) / 'static' / 'css'


class BotonSueldoTests(TestCase):

    def setUp(self):
        self.ana = User.objects.create_user('ana', 'ana@ejemplo.cl', 'clave-larga-1')
        self.client.force_login(self.ana)

    def test_sin_sueldo_muestra_el_boton(self):
        respuesta = self.client.get(reverse('ingresos'))
        self.assertContains(respuesta, '<button type="button" class="ig2c-nuevo" data-open="#modalIngreso">'
                                       '<i class="fas fa-plus"></i>Agregar tu sueldo</button>', html=True)


class HojasVacioTests(SimpleTestCase):

    def test_el_vacio_solo_viste_sus_hijos_directos(self):
        hoja = (HOJAS / 'pagos-2c.css').read_text('utf-8')
        for parte in ('> i {', '> b {', '> span {'):
            with self.subTest(parte=parte):
                self.assertIn('.p2c-vacio-grande ' + parte, hoja)
        for viejo in ('.p2c-vacio-grande i {', '.p2c-vacio-grande b {', '.p2c-vacio-grande span {'):
            with self.subTest(viejo=viejo):
                self.assertNotIn(viejo, hoja)

    def test_el_icono_del_boton_es_chico(self):
        hoja = (HOJAS / 'ingresos-2c.css').read_text('utf-8')
        self.assertIn('.ig2c-nuevo i { width: 28px; height: 28px;', hoja)
