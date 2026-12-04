from decimal import Decimal
from pathlib import Path

from django.conf import settings
from django.contrib.auth.models import User
from django.core.cache import cache
from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from finanzas import plantillas_2c
from finanzas.models import MetaAhorro
from finanzas.views.cartola import SESION

PLANTILLAS = Path(settings.BASE_DIR) / 'finanzas' / 'templates' / 'finanzas'


def _mov(fecha, descripcion, monto, tipo='EGRESO', categoria='Comida'):
    return {'fecha': fecha, 'descripcion': descripcion, 'monto': monto, 'tipo': tipo, 'categoria': categoria,
            'cuota_actual': 0, 'cuota_total': 0, 'es_suscripcion': False, 'ya_existe': False, 'aviso': ''}


class MetaFormulario2cTests(TestCase):
    def setUp(self):
        self.ana = User.objects.create_user('ana', 'ana@ejemplo.cl', 'clave-larga-1')
        self.client.force_login(self.ana)

    def test_nueva_meta_usa_la_hoja_2c(self):
        respuesta = self.client.get(reverse('crear_meta'))
        self.assertTemplateUsed(respuesta, 'finanzas/crear_meta_2c.html')
        self.assertContains(respuesta, 'class="fo2c-hoja"')
        self.assertContains(respuesta, 'id="cajaPlan" hidden')
        self.assertNotContains(respuesta, 'fo-meta')
        self.assertNotContains(respuesta, 'FinApp')

    def test_editar_meta_trae_el_nombre_y_eliminar(self):
        meta = MetaAhorro.objects.create(usuario=self.ana, nombre='Viaje', monto_meta=Decimal('500000'))
        respuesta = self.client.get(reverse('editar_meta', args=[meta.pk]))
        self.assertTemplateUsed(respuesta, 'finanzas/crear_meta_2c.html')
        self.assertContains(respuesta, 'Editar Viaje')
        self.assertContains(respuesta, 'Guardar cambios')
        self.assertContains(respuesta, f'action="{reverse("eliminar_meta", args=[meta.pk])}"')

    def test_editar_meta_guarda(self):
        meta = MetaAhorro.objects.create(usuario=self.ana, nombre='Viaje', monto_meta=Decimal('500000'))
        self.client.post(reverse('editar_meta', args=[meta.pk]), {
            'nombre': 'Viaje al sur', 'monto_meta': '600000', 'monto_actual': '0', 'next': reverse('metas')})
        meta.refresh_from_db()
        self.assertEqual((meta.nombre, meta.monto_meta), ('Viaje al sur', Decimal('600000')))


class RevisarCartola2cTests(TestCase):
    def setUp(self):
        cache.clear()
        self.ana = User.objects.create_user('ana', 'ana@ejemplo.cl', 'clave-larga-1')
        self.client.force_login(self.ana)
        sesion = self.client.session
        sesion[SESION] = {
            'banco': 'Banco de Chile', 'periodo': 'Noviembre 2026', 'cuenta': '', 'cuadra': True,
            'descuadre': '0', 'nota_cuadre': '', 'saldo_inicial': '', 'saldo_final': '',
            'movimientos': [_mov('2026-11-15', 'SUPERMERCADO', '54990')],
        }
        sesion.save()

    def test_usa_la_plantilla_2c_con_la_lista_de_siempre(self):
        respuesta = self.client.get(reverse('revisar_cartola'))
        self.assertTemplateUsed(respuesta, 'finanzas/revisar_cartola_2c.html')
        self.assertContains(respuesta, 'class="f2c-pagina rv2c rv-hoja"')
        self.assertContains(respuesta, 'Revisa antes de guardar')
        self.assertContains(respuesta, 'La cartola cuadra')
        self.assertContains(respuesta, 'name="sel_0"')
        self.assertContains(respuesta, 'id="formConfirmar"')
        self.assertContains(respuesta, 'id="btnGuardarCartola"')
        for viejo in ('sec-top centrado', 'sec-hero', 'chip-vidrio', 'sec-tip', 'sec-btn agua'):
            with self.subTest(viejo=viejo):
                self.assertNotContains(respuesta, viejo)


class PlantillasViejasTests(SimpleTestCase):
    def test_las_plantillas_viejas_ya_no_estan(self):
        for vieja in ('crear_meta', 'revisar_cartola'):
            with self.subTest(vieja=vieja):
                self.assertEqual(plantillas_2c.plantilla(f'finanzas/{vieja}.html'), f'finanzas/{vieja}_2c.html')
                self.assertFalse((PLANTILLAS / f'{vieja}.html').exists())

    def test_el_plan_de_la_meta_se_oculta_con_hidden(self):
        js = (Path(settings.BASE_DIR) / 'static' / 'js' / 'pantallas' / 'crear-meta.js').read_text('utf-8')
        self.assertNotIn('style.display', js)
        self.assertIn('caja.hidden = false', js)
