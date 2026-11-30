import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from .respaldar_postgres import CONTEOS, PREFIJO
from .respaldar_postgres import Command as Respaldo


def ultima(objetos):
    copias = [o for o in objetos if o.get('Key', '').endswith('.dump')]
    return max(copias, key=lambda o: o['LastModified'], default=None)


def comparar(metadatos, conteos):
    diferencias = []
    for clave, _ in CONTEOS:
        esperado = metadatos.get(clave)
        if esperado is not None and str(conteos[clave]) != str(esperado):
            diferencias.append(f'{clave}: {conteos[clave]} restaurados y {esperado} al copiar')
    return diferencias


def primer_lunes(dia):
    return dia.weekday() == 0 and dia.day <= 7


class Command(BaseCommand):
    help = 'Simulacro de restauración: la última copia de R2 en una base temporal, contada y borrada.'

    def add_arguments(self, parser):
        parser.add_argument('--solo-primer-lunes', action='store_true',
                            help='Sale sin hacer nada si hoy no es el primer lunes del mes.')
        parser.add_argument('--en-produccion', action='store_true',
                            help='Permite correrlo con ENTORNO=produccion.')

    def handle(self, *args, **opciones):
        hoy = timezone.localdate()
        forzar = os.environ.get('SIMULACRO_FORZAR') == '1'
        if opciones['solo_primer_lunes'] and not primer_lunes(hoy) and not forzar:
            self.stdout.write('Hoy no es el primer lunes del mes: no hay simulacro.')
            return
        if settings.ENTORNO == 'produccion' and not opciones['en_produccion']:
            raise CommandError('El simulacro va en staging (ENTORNO=staging). Ver docs/RESPALDOS.md.')
        pg_restore, psql = self._herramientas()
        respaldo = Respaldo()
        cliente, bucket = respaldo._r2()
        copia = ultima(self._copias(cliente, bucket))
        if copia is None:
            raise CommandError(f'No hay copias en r2://{bucket}/{PREFIJO}.')
        clave = copia['Key']
        nombre = clave.rsplit('/', 1)[-1]
        metadatos = cliente.head_object(Bucket=bucket, Key=clave).get('Metadata') or {}
        entorno = respaldo._entorno(settings.DATABASES['default'])
        temporal = 'simulacro_' + timezone.now().strftime('%Y%m%d_%H%M%S')

        with tempfile.TemporaryDirectory() as carpeta:
            ruta = Path(carpeta) / nombre
            cliente.download_file(bucket, clave, str(ruta))
            huella = respaldo._sha256(ruta)
            if metadatos.get('sha256') and metadatos['sha256'] != huella:
                raise CommandError(f'{nombre}: el sha256 no calza con el que se guardó al copiar.')
            self.stdout.write(f'Copia {nombre}, {ruta.stat().st_size / 1_048_576:.1f} MB, sha256 {huella[:16]}…')
            self._psql(psql, entorno, f'CREATE DATABASE "{temporal}"')
            try:
                avisos = self._restaurar(pg_restore, entorno, temporal, ruta)
                conteos = {c: self._contar(psql, entorno, temporal, sql) for c, sql in CONTEOS}
            finally:
                self._psql(psql, entorno, f'DROP DATABASE IF EXISTS "{temporal}" WITH (FORCE)')

        if avisos:
            self.stdout.write(self.style.WARNING('pg_restore avisó: ' + avisos))
        resumen = f'{conteos["usuarios"]} usuarios, {conteos["movimientos"]} movimientos'
        diferencias = comparar(metadatos, conteos)
        if diferencias:
            raise CommandError(f'No calza con la copia: {"; ".join(diferencias)}. Base temporal borrada.')
        con_conteos = all(metadatos.get(c) is not None for c, _ in CONTEOS)
        resultado = 'Coincide con producción' if con_conteos else 'Sin conteos en la copia: compáralos a mano'
        hash_ok = 'sha256 ok' if metadatos.get('sha256') else 'sin sha256 en la copia'
        self.stdout.write(self.style.SUCCESS(f'Simulacro bien: {resumen}. Base temporal borrada.'))
        self.stdout.write(f'| {hoy.isoformat()} | {nombre} | {resultado} ({resumen}, {hash_ok}) | '
                          'simulacro_respaldo |')

    def _herramientas(self):
        if 'postgresql' not in settings.DATABASES['default']['ENGINE']:
            raise CommandError('El simulacro necesita Postgres.')
        pg_restore, psql = shutil.which('pg_restore'), shutil.which('psql')
        if not (pg_restore and psql):
            raise CommandError('Faltan pg_restore o psql. Corre el simulacro en el servicio simulacro, '
                               'que usa railway/Dockerfile.respaldo.')
        return pg_restore, psql

    def _copias(self, cliente, bucket):
        objetos = []
        for pagina in cliente.get_paginator('list_objects_v2').paginate(Bucket=bucket, Prefix=PREFIJO):
            objetos.extend(pagina.get('Contents', []))
        return objetos

    def _psql(self, psql, entorno, sql, base=None):
        datos = dict(entorno, PGDATABASE=base) if base else entorno
        try:
            r = subprocess.run([psql, '-v', 'ON_ERROR_STOP=1', '-t', '-A', '-c', sql], env=datos,
                               check=True, capture_output=True, timeout=120)
        except subprocess.CalledProcessError as e:
            raise CommandError('psql falló: ' + e.stderr.decode(errors='replace')[-800:]) from e
        except subprocess.TimeoutExpired as e:
            raise CommandError('psql tardó más de 2 minutos y se cortó.') from e
        return r.stdout.decode(errors='replace').strip()

    def _contar(self, psql, entorno, temporal, sql):
        texto = self._psql(psql, entorno, sql, temporal)
        try:
            return int(texto.splitlines()[-1])
        except (IndexError, ValueError) as e:
            raise CommandError(f'No se pudo contar en la base restaurada: {texto[-200:]}') from e

    def _restaurar(self, pg_restore, entorno, temporal, ruta):
        orden = [pg_restore, '--no-owner', '--no-privileges', f'--dbname={temporal}', str(ruta)]
        try:
            r = subprocess.run(orden, env=entorno, capture_output=True, timeout=1800)
        except subprocess.TimeoutExpired as e:
            raise CommandError('pg_restore tardó más de 30 minutos y se cortó.') from e
        return r.stderr.decode(errors='replace').strip()[-400:] if r.returncode else ''
