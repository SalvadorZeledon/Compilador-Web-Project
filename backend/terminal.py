"""Transmite la salida de MARS y entrega entradas sin cerrar su stdin."""

import asyncio
import codecs
import os
from pathlib import Path
import subprocess
import tempfile

from .mars import LIMITE_SALIDA, comando_mars


async def ejecutar_terminal(socket, ensamblador):
    with tempfile.TemporaryDirectory(prefix='pupusacode-') as directorio:
        programa = Path(directorio) / 'programa.asm'
        programa.write_text(ensamblador, encoding='utf-8')
        with subprocess.Popen(
            comando_mars(programa), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, cwd=directorio,
        ) as proceso:
            async def leer():
                restante = LIMITE_SALIDA
                decoder = codecs.getincrementaldecoder('utf-8')(errors='replace')
                while bloque := await asyncio.to_thread(os.read, proceso.stdout.fileno(), 4096):
                    texto = decoder.decode(bloque[:restante])
                    if texto:
                        await socket.send_json({'tipo': 'salida', 'texto': texto})
                    if len(bloque) > restante:
                        return 'La ejecución superó el límite de salida de 64 KiB.'
                    restante -= len(bloque)
                final = decoder.decode(b'', final=True)
                if final:
                    await socket.send_json({'tipo': 'salida', 'texto': final})
                if await asyncio.to_thread(proceso.wait):
                    return 'MARS detuvo la ejecución por un error.'
                return None

            def escribir(linea):
                proceso.stdin.write(linea)
                proceso.stdin.flush()

            async def recibir():
                total = 0
                while True:
                    entrada = await socket.receive_text()
                    if '\n' in entrada or '\r' in entrada:
                        return 'Ingresa un valor por línea.'
                    linea = (entrada + '\n').encode('utf-8')
                    total += len(linea)
                    if len(linea) > 257 or total > 4000:
                        return 'La ejecución superó el límite de entrada.'
                    await asyncio.to_thread(escribir, linea)

            tareas = [asyncio.create_task(leer()), asyncio.create_task(recibir())]
            try:
                completas, _ = await asyncio.wait(tareas, timeout=120, return_when=asyncio.FIRST_COMPLETED)
                if not completas:
                    return 'La sesión de ejecución superó el límite de dos minutos.'
                return (tareas[0] if tareas[0] in completas else tareas[1]).result()
            finally:
                if proceso.poll() is None:
                    proceso.kill()
                for tarea in tareas:
                    tarea.cancel()
                await asyncio.gather(*tareas, return_exceptions=True)
