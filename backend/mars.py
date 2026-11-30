"""Ejecuta en MARS únicamente el ensamblador generado por PupusaCode."""

import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from threading import Thread
from typing import Optional


RAIZ = Path(__file__).resolve().parents[1]
LIMITE_SALIDA = 64 * 1024
LIMITE_SEGUNDOS = 8


@dataclass
class Ejecucion:
    salida: str = ''
    error: Optional[str] = None


def comando_mars(programa: Path) -> list[str]:
    jar = Path(os.environ.get('MARS_JAR') or RAIZ / 'Mars4_5.jar').resolve()
    java_portatil = next(RAIZ.glob('.venv/java-runtime/*/bin/java.exe'), None)
    java = os.environ.get('MARS_JAVA') or shutil.which('java') or java_portatil
    if not jar.is_file() or not java:
        raise RuntimeError('Para ejecutar, configura Java y Mars4_5.jar en el servidor.')
    return [
        str(java), '-Xmx128m', '-Dfile.encoding=UTF-8', '-jar', str(jar),
        'nc', 'ae1', 'se2', str(programa),
    ]


def ejecutar_mips(ensamblador: str, entrada: str) -> Ejecucion:
    datos = b''
    try:
        with tempfile.TemporaryDirectory(prefix='pupusacode-') as carpeta:
            programa = Path(carpeta) / 'programa.asm'
            programa.write_text(ensamblador, encoding='utf-8')
            with tempfile.TemporaryFile() as stdin:
                stdin.write(entrada.encode('utf-8'))
                stdin.seek(0)
                with subprocess.Popen(
                    comando_mars(programa), stdin=stdin, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                    cwd=carpeta,
                ) as proceso:
                    def leer_salida():
                        nonlocal datos
                        datos = proceso.stdout.read(LIMITE_SALIDA + 1)
                        if len(datos) > LIMITE_SALIDA:
                            proceso.kill()

                    lector = Thread(target=leer_salida)
                    lector.start()
                    try:
                        proceso.wait(timeout=LIMITE_SEGUNDOS)
                    except subprocess.TimeoutExpired:
                        proceso.kill()
                        proceso.wait()
                        error = 'La ejecución superó el límite de 8 segundos.'
                    else:
                        error = 'MARS detuvo la ejecución por un error.' if proceso.returncode else None
                    finally:
                        lector.join()
    except RuntimeError as exc:
        return Ejecucion(error=str(exc))
    except OSError:
        return Ejecucion(error='No se pudo iniciar MARS. Revisa la configuración de Java y del JAR.')

    if len(datos) > LIMITE_SALIDA:
        error = 'La ejecución superó el límite de salida de 64 KiB.'
    salida = datos[:LIMITE_SALIDA].decode('utf-8', errors='replace')
    return Ejecucion(salida, error)
