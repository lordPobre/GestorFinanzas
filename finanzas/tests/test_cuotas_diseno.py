from decimal import Decimal
from pathlib import Path

from django.conf import settings
from django.contrib.auth.models import User
from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from finanzas import fechas, plantillas_2c
from finanzas.models import Deuda

PLANTILLAS = Path(settings.BASE_DIR) / 'finanzas' / 'templates' / 'finanzas'
ESTATICOS = Path(settings.BASE_DIR) / 'static'


class CuotasDisenoTests(TestCase):
    def setUp(self):
        self.ana = User.objects.create_user('ana', 'ana@ejemplo.cl', 'clave-larga-1')
        self.client.force_login(self.ana)

    def test_la_lista_carga(self):
        respuesta = self.client.get(reverse('deudas'))
        self.assertEqual(respuesta.status_code, 200)
        self.assertNotIn('Al día</span>', respuesta.content.decode('utf-8'))

    def test_anotar_cuota_abre_el_formulario_2c(self):
        respuesta = self.client.get(reverse('crear_deuda'))
        self.assertTemplateUsed(respuesta, 'finanzas/form_deuda_2c.html')
        self.assertContains(respuesta, 'class="fo2c-hoja"')
        self.assertContains(respuesta, 'class="chips c2c-chips-cat"')
        self.assertContains(respuesta, 'id="cuotaPreview"')
        self.assertContains(respuesta, 'js/pantallas/deudas.js')
        self.assertContains(respuesta, 'type="date"')
        self.assertNotContains(respuesta, 'class="fo-ayuda"')
        self.assertNotContains(respuesta, 'sec-hoja fo-hoja')

    def test_editar_usa_el_mismo_formulario(self):
        deuda = Deuda.objects.create(usuario=self.ana, acreedor='Notebook', monto_total=Decimal('120000'),
                                     cuotas_totales=12, fecha_inicio=fechas.hoy())
        respuesta = self.client.get(reverse('editar_deuda', args=[deuda.pk]))
        self.assertTemplateUsed(respuesta, 'finanzas/form_deuda_2c.html')
        self.assertContains(respuesta, 'Editar compra')
        self.assertContains(respuesta, 'Todavía no pagas ninguna cuota.')
        self.assertContains(respuesta, 'value="10000"')
        self.assertContains(respuesta, f'action="{reverse("eliminar_deuda", args=[deuda.pk])}"')

    def test_crear_desde_anotar_guarda_y_vuelve_a_cuotas(self):
        categoria = Deuda.CATEGORIA_DEFECTO
        respuesta = self.client.post(reverse('crear_deuda'), {
            'acreedor': 'Mercadolibre regalos', 'valor_cuota': '21956', 'cuotas_totales': '12',
            'fecha_inicio': fechas.hoy().isoformat(), 'categoria': categoria, 'next': reverse('deudas'),
        })
        self.assertRedirects(respuesta, reverse('deudas'), fetch_redirect_response=False)
        self.assertEqual(Deuda.objects.get(usuario=self.ana).monto_total, Decimal('263472'))


class FormularioDeudaArchivosTests(SimpleTestCase):
    def test_la_plantilla_vieja_ya_no_esta(self):
        self.assertEqual(plantillas_2c.plantilla('finanzas/form_deuda.html'), 'finanzas/form_deuda_2c.html')
        self.assertFalse((PLANTILLAS / 'form_deuda.html').exists())
        self.assertFalse((ESTATICOS / 'js' / 'pantallas' / 'form-deuda.js').exists())

    def test_la_fecha_no_se_sale_en_el_iphone(self):
        hoja = (ESTATICOS / 'css' / 'formularios-2c.css').read_text('utf-8')
        regla = next(l for l in hoja.splitlines() if l.startswith('.c2c-campo input[type="date"] {'))
        self.assertIn('appearance: none', regla)
        self.assertIn('min-width: 0', regla)
        self.assertIn('::-webkit-date-and-time-value', hoja)
