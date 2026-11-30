from typing import Optional

from fastapi import FastAPI
from pydantic import BaseModel, Field

from src.compilador import Resultado, compilar
from src.lexer import LexicalError
from .mars import ejecutar_mips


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
