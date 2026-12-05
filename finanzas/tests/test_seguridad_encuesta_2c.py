from pathlib import Path

from django.conf import settings
from django.contrib.auth.models import User
from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from finanzas import plantillas_2c

PLANTILLAS = Path(settings.BASE_DIR) / 'finanzas' / 'templates' / 'finanzas'
PANTALLAS = {
    'sesiones_activas': 'sesiones',
    'actividad_cuenta': 'actividad',
    'passkeys': 'passkeys',
    'eliminar_cuenta': 'eliminar_cuenta',
    'configurar_2fa': 'configurar_2fa',
    'encuesta': 'encuesta',
}
VIEJAS = ('sesiones', 'actividad', 'passkeys', 'eliminar_cuenta', 'configurar_2fa', 'codigos_respaldo', 'encuesta')


class SeguridadEncuesta2cTests(TestCase):
    def setUp(self):
        self.ana = User.objects.create_user('ana', 'ana@ejemplo.cl', 'clave-larga-1')
        self.client.force_login(self.ana)

    def test_cada_pantalla_usa_la_hoja_2c(self):
        for nombre, plantilla in PANTALLAS.items():
            with self.subTest(pantalla=nombre):
                respuesta = self.client.get(reverse(nombre))
                self.assertEqual(respuesta.status_code, 200)
                self.assertTemplateUsed(respuesta, f'finanzas/{plantilla}_2c.html')
                self.assertContains(respuesta, 'class="fo2c-hoja"')
                for viejo in ('sec-top centrado', 'sec-hoja fo-hoja', 'chip-vidrio', 'FinApp'):
                    self.assertNotContains(respuesta, viejo)

    def test_sesiones_marca_la_actual(self):
        self.assertContains(self.client.get(reverse('sesiones_activas')), 'Esta sesión')

    def test_eliminar_pide_confirmacion_y_contrasena(self):
        cuerpo = self.client.get(reverse('eliminar_cuenta')).content.decode('utf-8')
        self.assertIn('name="confirmacion"', cuerpo)
        self.assertIn('name="password"', cuerpo)
        self.assertIn('class="f2c-btn seg2c-peligro"', cuerpo)

    def test_la_encuesta_conserva_sus_pasos(self):
        cuerpo = self.client.get(reverse('encuesta')).content.decode('utf-8')
        self.assertIn('id="formEncuesta"', cuerpo)
        self.assertIn('data-siguiente', cuerpo)
        self.assertIn('class="f2c-btn encuesta-principal"', cuerpo)

    def test_dos_pasos_mantiene_el_qr_y_los_modales(self):
        cuerpo = self.client.get(reverse('configurar_2fa')).content.decode('utf-8')
        self.assertEqual(cuerpo.count('class="tfa-paso-cuerpo"'), 2)
        self.assertIn('id="modalDesactivar"', cuerpo)
        self.assertNotIn('class="field"', cuerpo)


class PlantillasViejasSeguridadTests(SimpleTestCase):
    def test_las_viejas_ya_no_estan(self):
        for vieja in VIEJAS:
            with self.subTest(vieja=vieja):
                self.assertEqual(plantillas_2c.plantilla(f'finanzas/{vieja}.html'), f'finanzas/{vieja}_2c.html')
                self.assertFalse((PLANTILLAS / f'{vieja}.html').exists())
                self.assertTrue((PLANTILLAS / f'{vieja}_2c.html').exists())
