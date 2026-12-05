from pathlib import Path

from django.conf import settings
from django.test import SimpleTestCase

ESTATICOS = Path(settings.BASE_DIR) / 'static'
PLANTILLAS = Path(settings.BASE_DIR) / 'finanzas' / 'templates' / 'finanzas'


def leer(*partes):
    return ESTATICOS.joinpath(*partes).read_text('utf-8')


class RastrosOscurosTests(SimpleTestCase):
    def test_anotar_no_pinta_la_cifra_de_blanco(self):
        js = leer('js', 'finapp.js')
        self.assertNotIn('#f5f5f5', js)
        self.assertIn("v < 0 ? 'var(--coral-texto)' : ''", js)

    def test_categorias_marca_la_eleccion_con_la_clase_on(self):
        js = leer('js', 'pantallas', 'categorias.js')
        self.assertIn("classList.toggle('on'", js)
        for viejo in ('#f5f5f5', '#1a1200', 'var(--amber)', '.style.'):
            with self.subTest(viejo=viejo):
                self.assertNotIn(viejo, js)

    def test_los_codigos_de_respaldo_tienen_estilo_y_dicen_fintora(self):
        hoja = leer('css', 'heredadas-2c.css')
        for clase in ('.aviso-2fa', '.codigos-grid', '.codigo-respaldo', '.confirmo-2fa'):
            with self.subTest(clase=clase):
                self.assertIn('html.f2c ' + clase + ' {', hoja)
        self.assertNotIn('FinApp', leer('js', 'pantallas', 'codigos-respaldo.js'))
        self.assertNotIn('finapp-', leer('js', 'pantallas', 'codigos-respaldo.js'))
        self.assertNotIn('FinApp', (PLANTILLAS / 'codigos_respaldo_2c.html').read_text('utf-8'))

    def test_saldo_futuro_sin_colores_del_tema_oscuro(self):
        hoja = leer('css', 'saldo-futuro.css')
        self.assertNotIn('255, 255, 255', hoja)
        self.assertNotIn('color-mix(in srgb, var(--amber) 16%', hoja)

    def test_la_tarjeta_vieja_del_saludo_ya_no_esta(self):
        self.assertFalse((PLANTILLAS / '_saludo_tel.html').exists())
