import asyncio
from typing import Optional
from urllib.parse import urlsplit

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from pydantic import BaseModel, Field

from src.compilador import Resultado, compilar
from src.lexer import LexicalError
from .mars import ejecutar_mips
from .terminal import ejecutar_terminal


class Solicitud(BaseModel):
    codigo: str = Field(min_length=1, max_length=50_000)
    incluir_fases: bool = False


class SolicitudEjecucion(Solicitud):
    entrada: str = Field(default='', max_length=4_000)


class Diagnostico(BaseModel):
    fase: str
    mensaje: str
    linea: int
    columna: int


class TokenAnalizado(BaseModel):
    tipo: str
    lexema: str
    linea: int
    columna: int


class SimboloAnalizado(BaseModel):
    nombre: str
    categoria: str
    tipo: str
    ambito: str
    linea: int


class CuadruploAnalizado(BaseModel):
    operacion: str
    argumento1: Optional[str]
    argumento2: Optional[str]
    resultado: Optional[str]


class FasesCompilacion(BaseModel):
    tokens: list[TokenAnalizado]
    ast: Optional[str] = None
    simbolos: Optional[list[SimboloAnalizado]] = None
    cuadruplos: Optional[list[CuadruploAnalizado]] = None


class Respuesta(BaseModel):
    ensamblador: Optional[str]
    errores: list[Diagnostico]
    fases: Optional[FasesCompilacion] = None


class RespuestaEjecucion(Respuesta):
    salida: Optional[str] = None
    error_ejecucion: Optional[str] = None


app = FastAPI(title='PupusaCode')
FASES = {1: 'Léxico', 2: 'Sintáctico', 3: 'Semántico'}


def describir_fases(resultado: Resultado) -> FasesCompilacion:
    fases = FasesCompilacion(tokens=[
        TokenAnalizado(tipo=t.type, lexema=t.value, linea=t.line, columna=t.column)
        for t in resultado.tokens
    ])
    if resultado.tabla is not None:
        fases.ast = resultado.ast.pretty()
        fases.simbolos = [
            SimboloAnalizado(
                nombre=s.name, categoria=s.category, tipo=s.type_label(), ambito=s.scope, linea=s.line,
            )
            for s in resultado.tabla.all_symbols
        ]
    if resultado.fase == 4:
        fases.cuadruplos = [
            CuadruploAnalizado(operacion=q.op, argumento1=q.arg1, argumento2=q.arg2, resultado=q.result)
            for q in resultado.quads
        ]
    return fases


@app.post('/api/compilar', response_model=Respuesta)
def compilar_codigo(solicitud: Solicitud) -> Respuesta:
    resultado = compilar(solicitud.codigo)
    errores = []
    for error in resultado.errores:
        mensaje = error.message
        if isinstance(error, LexicalError):
            mensaje = f'{mensaje} {error.char!r}'
        errores.append(Diagnostico(
            fase=FASES[resultado.fase],
            mensaje=mensaje,
            linea=error.line,
            columna=error.column,
        ))
    fases = describir_fases(resultado) if solicitud.incluir_fases else None
    return Respuesta(ensamblador=resultado.asm, errores=errores, fases=fases)


@app.post('/api/ejecutar', response_model=RespuestaEjecucion)
def ejecutar_codigo(solicitud: SolicitudEjecucion) -> RespuestaEjecucion:
    compilacion = compilar_codigo(solicitud)
    respuesta = RespuestaEjecucion(**compilacion.model_dump())
    if compilacion.ensamblador is not None:
        ejecucion = ejecutar_mips(compilacion.ensamblador, solicitud.entrada)
        respuesta.salida = ejecucion.salida
        respuesta.error_ejecucion = ejecucion.error
    return respuesta


@app.websocket('/api/interactivo')
async def ejecutar_interactivo(socket: WebSocket):
    origen = socket.headers.get('origin')
    if origen and urlsplit(origen).netloc != socket.headers.get('host'):
        await socket.close(code=1008)
        return

    await socket.accept()
    try:
        datos = await asyncio.wait_for(socket.receive_json(), timeout=10)
        solicitud = Solicitud.model_validate(datos)
        solicitud.incluir_fases = True
        compilacion = await asyncio.to_thread(compilar_codigo, solicitud)
        await socket.send_json({'tipo': 'compilacion', 'resultado': compilacion.model_dump()})
        error = None
        if compilacion.ensamblador is not None:
            if any(q.operacion == 'read' for q in compilacion.fases.cuadruplos):
                error = await ejecutar_terminal(socket, compilacion.ensamblador)
            else:
                ejecucion = await asyncio.to_thread(ejecutar_mips, compilacion.ensamblador, '')
                if ejecucion.salida:
                    await socket.send_json({'tipo': 'salida', 'texto': ejecucion.salida})
                error = ejecucion.error
        await socket.send_json({'tipo': 'fin', 'error': error})
    except WebSocketDisconnect:
        return
    except (ValueError, asyncio.TimeoutError):
        await socket.send_json({'tipo': 'fin', 'error': 'La solicitud de ejecución no es válida.'})
    except OSError:
        await socket.send_json({'tipo': 'fin', 'error': 'No se pudo iniciar o continuar la ejecución de MARS.'})
    except RuntimeError as exc:
        await socket.send_json({'tipo': 'fin', 'error': str(exc)})
    await socket.close()
