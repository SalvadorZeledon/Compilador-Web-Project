"""Compilación de texto compartida por la terminal y la API."""

from dataclasses import dataclass, field
from typing import List, Optional, Union

from .intermedio import IntermediateCodeGenerator, Quad
from .lexer import Lexer, LexicalError, Token
from .mips import MipsGenerator
from .semantico import SemanticAnalyzer, SemanticError, SymbolTable
from .sintactico import ASTNode, ParseError, Parser


@dataclass
class Resultado:
    fase: int = 1
    tokens: List[Token] = field(default_factory=list)
    errores: List[Union[LexicalError, ParseError, SemanticError]] = field(default_factory=list)
    ast: Optional[ASTNode] = None
    tabla: Optional[SymbolTable] = None
    quads: List[Quad] = field(default_factory=list)
    asm: Optional[str] = None


def compilar(codigo: str, fase: int = 4, solo_ir: bool = False) -> Resultado:
    codigo = codigo.removeprefix('\ufeff').replace('\r\n', '\n').replace('\r', '\n')
    resultado = Resultado()
    resultado.tokens, resultado.errores = Lexer(codigo).tokenize()
    if resultado.errores or fase == 1:
        return resultado

    resultado.fase = 2
    eof = Token('EOF', '', codigo.count('\n') + 1, len(codigo.rsplit('\n', 1)[-1]) + 1)
    resultado.ast, resultado.errores = Parser(resultado.tokens, eof).parse()
    if resultado.errores or fase == 2:
        return resultado

    resultado.fase = 3
    resultado.tabla, resultado.errores = SemanticAnalyzer().analyze(resultado.ast)
    if resultado.errores or fase == 3:
        return resultado

    resultado.fase = 4
    generador = IntermediateCodeGenerator()
    resultado.quads = generador.generate(resultado.ast)
    if not solo_ir:
        resultado.asm = MipsGenerator(resultado.quads, generador.types, generador.return_types).generate()
    return resultado
