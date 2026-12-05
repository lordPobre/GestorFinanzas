from datetime import date
from decimal import Decimal

from django.contrib.auth.models import User
from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse

from finanzas.models import Persona, Prestamo


class PrestamosAjenosTests(TestCase):

    def setUp(self):
        cache.clear()
        self.ana = User.objects.create_user('ana', 'ana@ejemplo.cl', 'clave-larga-1')
        self.beto = User.objects.create_user('beto', 'beto@ejemplo.cl', 'clave-larga-2')
        self.client.force_login(self.ana)

    def prestamo(self, usuario, nombre, descripcion, monto, lado='ME_DEBE'):
        persona, _ = Persona.objects.get_or_create(usuario=usuario, nombre=nombre, lado=lado)
        return Prestamo.objects.create(persona=persona, descripcion=descripcion, monto=Decimal(monto),
                                       tipo='CUOTAS', cuotas_totales=3, fecha=date.today())

    def test_no_mezcla_prestamos_de_otra_cuenta(self):
        self.prestamo(self.ana, 'Claude', 'Notebook', '300000')
        self.prestamo(self.beto, 'Zoe', 'Ajeno', '50000')
        respuesta = self.client.get(reverse('prestamos'))
        self.assertContains(respuesta, 'Claude')
        self.assertNotContains(respuesta, 'Zoe')

    def test_debo_tampoco_los_mezcla(self):
        self.prestamo(self.ana, 'Banco', 'Préstamo', '100000', lado='LE_DEBO')
        self.prestamo(self.beto, 'Zoe', 'Ajeno', '50000', lado='LE_DEBO')
        respuesta = self.client.get(reverse('prestamos') + '?lado=debo')
        self.assertContains(respuesta, 'Banco')
        self.assertNotContains(respuesta, 'Zoe')
