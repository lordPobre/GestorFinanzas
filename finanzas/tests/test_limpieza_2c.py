import re
from pathlib import Path

from django.conf import settings
from django.test import SimpleTestCase

from ..servicios import pendientes
from ..views import panel

RAIZ = Path(settings.BASE_DIR)
HOJAS = RAIZ / 'static' / 'css'
PANTALLAS = RAIZ / 'static' / 'js' / 'pantallas'
PLANTILLAS = RAIZ / 'finanzas' / 'templates'

BORRADOS = (
    'static/css/tema-vidrio.css',
    'static/js/pantallas/analisis.js',
    'static/js/pantallas/auth-vitrina.js',
    'static/js/pantallas/estadisticas.js',
    'static/js/pantallas/estadisticas-2.js',
    'static/js/pantallas/inicio-calendario.js',
    'static/js/pantallas/inicio-cifra.js',
    'static/js/pantallas/inicio-esfera.js',
    'static/js/pantallas/login-esfera.js',
    'static/js/pantallas/me-deben-mes.js',
    'finanzas/templates/finanzas/_esfera.html',
    'finanzas/templates/finanzas/_inicio_calendario.html',
    'finanzas/templates/registration/_vitrina.html',
)
SCRIPT = re.compile(r"static '(js/[^']+\.js)'")
HOJA = re.compile(r"static '(css/[^']+\.css)'")


class LimpiezaTests(SimpleTestCase):

    def test_lo_que_no_se_usaba_ya_no_esta(self):
        for ruta in BORRADOS:
            with self.subTest(ruta=ruta):
                self.assertFalse((RAIZ / ruta).exists())

    def test_cada_script_y_hoja_que_se_pide_existe(self):
        for plantilla in sorted(PLANTILLAS.rglob('*.html')):
            texto = plantilla.read_text('utf-8')
            for ruta in SCRIPT.findall(texto) + HOJA.findall(texto):
                with self.subTest(plantilla=plantilla.name, ruta=ruta):
                    self.assertTrue((RAIZ / 'static' / ruta).exists())

    def test_cada_script_de_pantallas_se_usa(self):
        pedidos = set()
        for plantilla in PLANTILLAS.rglob('*.html'):
            pedidos.update(SCRIPT.findall(plantilla.read_text('utf-8')))
        for script in sorted(PANTALLAS.glob('*.js')):
            with self.subTest(script=script.name):
                self.assertIn(f'js/pantallas/{script.name}', pedidos)

    def test_cada_hoja_se_carga_en_alguna_plantilla(self):
        pedidas = {'capas.css'}
        for plantilla in PLANTILLAS.rglob('*.html'):
            pedidas.update(Path(r).name for r in HOJA.findall(plantilla.read_text('utf-8')))
        for hoja in sorted(HOJAS.glob('*.css')):
            with self.subTest(hoja=hoja.name):
                self.assertIn(hoja.name, pedidas)

    def test_heredadas_sin_reglas_de_las_pantallas_viejas(self):
        hoja = (HOJAS / 'heredadas-2c.css').read_text('utf-8')
        for clase in ('.rp-fila', '.ses-hero', '.tfa-hero', '.ca-hero', '.fo-meta', '.fila-lista', '.btn-soft'):
            with self.subTest(clase=clase):
                self.assertNotRegex(hoja, re.escape(clase) + r'(?![\w-])')

    def test_la_franja_de_la_barra_de_estado_sigue_en_el_2c(self):
        franja = (HOJAS / 'franja-2c.css').read_text('utf-8')
        self.assertIn('html.f2c body::after {', franja)
        self.assertIn('opacity: 0;', franja)
        self.assertIn('html.f2c.con-scroll body::after { opacity: 1; }', franja)
        base = (PLANTILLAS / 'finanzas' / 'base_2c.html').read_text('utf-8')
        self.assertIn("css/franja-2c.css", base)
        self.assertIn("js/pantallas/barra-estado.js", base)

    def test_sin_el_calendario_viejo(self):
        self.assertFalse(hasattr(panel, 'calendario_inicio'))
        self.assertFalse(hasattr(pendientes, 'calendario_del_mes'))
