import hashlib
import io
import os
import subprocess
from datetime import date, datetime
from pathlib import Path
from unittest import mock

from django.contrib.auth.models import User
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, override_settings

from ..management.commands import respaldar_postgres, simulacro_respaldo
from ..management.commands.simulacro_respaldo import comparar, primer_lunes, ultima

CONTENIDO = b'copia de prueba'
HUELLA = hashlib.sha256(CONTENIDO).hexdigest()


class _R2:
    def __init__(self, metadatos):
        self.metadatos = metadatos
        self.pedida = None

    def get_paginator(self, _):
        return mock.Mock(paginate=lambda **_: [{'Contents': [
            {'Key': 'postgres/fintora-20261102-070000.dump', 'LastModified': datetime(2026, 11, 2, 7)},
            {'Key': 'postgres/fintora-20261207-070000.dump', 'LastModified': datetime(2026, 12, 7, 7)},
        ]}])

    def head_object(self, **datos):
        self.pedida = datos['Key']
        return {'Metadata': self.metadatos}

    def download_file(self, _bucket, _clave, ruta):
        Path(ruta).write_bytes(CONTENIDO)


def _correr(metadatos, salida_psql=b'3\n'):
    r2 = _R2(metadatos)
    correr = mock.Mock(return_value=subprocess.CompletedProcess([], 0, stdout=salida_psql, stderr=b''))
    salida = io.StringIO()
    with mock.patch.object(simulacro_respaldo.Command, '_herramientas', return_value=('pg_restore', 'psql')), \
            mock.patch.object(respaldar_postgres.Command, '_r2', return_value=(r2, 'respaldos')), \
            mock.patch.object(simulacro_respaldo.subprocess, 'run', correr):
        try:
            call_command('simulacro_respaldo', stdout=salida)
        finally:
            sql = [c.args[0][-1] for c in correr.call_args_list if c.args[0][0] == 'psql']
    return salida.getvalue(), sql, r2


@override_settings(ENTORNO='staging')
class SimulacroRespaldoTests(TestCase):

    def test_elige_la_copia_mas_reciente(self):
        objetos = [{'Key': 'postgres/a.dump', 'LastModified': datetime(2026, 11, 1)},
                   {'Key': 'postgres/b.dump', 'LastModified': datetime(2026, 12, 1)},
                   {'Key': 'postgres/notas.txt', 'LastModified': datetime(2026, 12, 2)}]
        self.assertEqual(ultima(objetos)['Key'], 'postgres/b.dump')
        self.assertIsNone(ultima([]))

    def test_comparar_solo_lo_que_trae_la_copia(self):
        self.assertEqual(comparar({}, {'usuarios': 3, 'movimientos': 9}), [])
        self.assertEqual(comparar({'usuarios': '3', 'movimientos': '9'}, {'usuarios': 3, 'movimientos': 9}), [])
        self.assertEqual(len(comparar({'movimientos': '10'}, {'usuarios': 3, 'movimientos': 9})), 1)

    def test_primer_lunes(self):
        self.assertTrue(primer_lunes(date(2026, 12, 7)))
        self.assertFalse(primer_lunes(date(2026, 12, 14)))
        self.assertFalse(primer_lunes(date(2026, 12, 1)))

    def test_fuera_del_primer_lunes_no_hace_nada(self):
        salida = io.StringIO()
        with mock.patch.object(simulacro_respaldo.timezone, 'localdate', return_value=date(2026, 12, 14)), \
                mock.patch.object(respaldar_postgres.Command, '_r2') as r2, \
                mock.patch.dict(os.environ, {'SIMULACRO_FORZAR': ''}):
            call_command('simulacro_respaldo', '--solo-primer-lunes', stdout=salida)
        self.assertIn('no hay simulacro', salida.getvalue())
        r2.assert_not_called()

    @override_settings(ENTORNO='produccion')
    def test_en_produccion_no_corre(self):
        with self.assertRaises(CommandError):
            call_command('simulacro_respaldo', stdout=io.StringIO())

    def test_restaura_cuenta_y_borra_la_base(self):
        salida, sql, r2 = _correr({'sha256': HUELLA, 'usuarios': '3', 'movimientos': '3'})
        self.assertEqual(r2.pedida, 'postgres/fintora-20261207-070000.dump')
        self.assertTrue(sql[0].startswith('CREATE DATABASE "simulacro_'))
        self.assertTrue(sql[-1].startswith('DROP DATABASE IF EXISTS "simulacro_'))
        self.assertIn('| fintora-20261207-070000.dump | Coincide con producción (3 usuarios, 3 movimientos', salida)

    def test_si_no_calza_falla_y_borra_igual(self):
        with self.assertRaises(CommandError):
            _correr({'sha256': HUELLA, 'usuarios': '3', 'movimientos': '4'})

    def test_sha_distinto_no_restaura(self):
        r2 = _R2({'sha256': 'otro'})
        correr = mock.Mock()
        with mock.patch.object(simulacro_respaldo.Command, '_herramientas', return_value=('pg_restore', 'psql')), \
                mock.patch.object(respaldar_postgres.Command, '_r2', return_value=(r2, 'respaldos')), \
                mock.patch.object(simulacro_respaldo.subprocess, 'run', correr), \
                self.assertRaises(CommandError):
            call_command('simulacro_respaldo', stdout=io.StringIO())
        correr.assert_not_called()

    def test_copia_vieja_sin_conteos(self):
        salida, _, _ = _correr({'sha256': HUELLA})
        self.assertIn('Sin conteos en la copia', salida)


class ConteosDeLaCopiaTests(TestCase):

    def test_la_copia_anota_usuarios_y_movimientos(self):
        User.objects.create_user('ana', 'ana@ejemplo.cl', 'clave-larga-1')
        self.assertEqual(respaldar_postgres.Command()._conteos(), {'usuarios': '1', 'movimientos': '0'})
