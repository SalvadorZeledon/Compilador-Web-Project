"""
MÓDULO: sintactico.py
PROYECTO FINAL: COMPILADORES - FASE 2
(Plantilla)

Analizador Sintáctico Descendente Recursivo. Cada regla de la gramática
(ver GRAMATICA.md) corresponde a un método de la clase Parser.

Nota: no se llama parser.py porque en Python 3.8 y 3.9 existe un módulo
estándar con ese nombre que tiene prioridad al hacer el import.
"""

from typing import List, Optional, Tuple

from .lexer import Token

# ==============================================================================
# 1. ESTRUCTURAS DE DATOS
# ==============================================================================

class ASTNode:
    """Nodo del Árbol de Sintaxis Abstracta (AST)."""

    def __init__(self, kind: str, value: Optional[str] = None,
                 children: Optional[List['ASTNode']] = None, line: int = 0, column: int = 0):
        self.kind = kind            # Tipo de nodo: 'Programa', 'If', 'OpBinaria', ...
        self.value = value          # Dato asociado: nombre, operador, literal...
        self.children = children or []
        self.line = line            # Posición del token de origen (para la Fase 3)
        self.column = column
        self.type = None  # se decora en la fase semántica

    def pretty(self, prefix: str = "", is_last: bool = True, is_root: bool = True) -> str:
        """Devuelve el árbol como texto con sangría."""
        label = self.kind if self.value is None else f"{self.kind}: {self.value}"
        if self.type is not None:
            label += f" [{self.type}]"
        if is_root:
            lines, child_prefix = [label], ""
        else:
            lines = [prefix + ("└── " if is_last else "├── ") + label]
            child_prefix = prefix + ("    " if is_last else "│   ")
        for i, child in enumerate(self.children):
            lines.append(child.pretty(child_prefix, i == len(self.children) - 1, False))
        return "\n".join(lines)


class ParseError(Exception):
    """Error sintáctico detectado (se lanza para abortar la regla actual)."""

    def __init__(self, message: str, line: int, column: int):
        super().__init__(message)
        self.message = message
        self.line = line
        self.column = column

# ==============================================================================
# 2. CONSTANTES DE LA GRAMÁTICA
# ==============================================================================

# Operadores, delimitadores y palabras reservadas se comparan por su LEXEMA
# (token.value) con self.check(...), así no importa cómo se llamen sus tipos
# en el lexer. Identificadores y literales se comparan por su TIPO.
TYPES = {'queso': 'int', 'loroco': 'float', 'ayote': 'string', 'frijol': 'int',
         'sinrelleno': 'void', 'int': 'int', 'float': 'float', 'string': 'string', 'void': 'void'}
LITERALS = {'INT_LITERAL': 'Entero', 'FLOAT_LITERAL': 'Flotante', 'STRING_LITERAL': 'Cadena'}

# Límite de profundidad del AST para proteger los recorridos recursivos.
MAX_AST_DEPTH = 120

# ==============================================================================
# 3. CLASE PRINCIPAL DEL ANALIZADOR SINTÁCTICO
# ==============================================================================

class Parser:
    """
    Analizador Sintáctico (Parser) descendente recursivo.
    Transforma una lista de Tokens en un AST y una lista de Errores Sintácticos.

    Regla general: cada regla de la gramática (GRAMATICA.md) es un método.
    Un método consume los tokens de su construcción y retorna un ASTNode;
    si encuentra un token inesperado lanza un ParseError (ver self.expect).
    """

    def __init__(self, tokens: List[Token], eof: Optional[Token] = None):
        # Se agrega un token EOF para no tener que revisar el fin de la lista.
        last = tokens[-1] if tokens else Token('EOF', '', 1, 0)
        eof = eof or Token('EOF', '', last.line, last.column + len(last.value))
        self.tokens = list(tokens) + [eof]
        self.pos = 0
        self.errors: List[ParseError] = []

    # --------------------------------------------------------------------------
    # Utilidades
    # --------------------------------------------------------------------------

    @property
    def current(self) -> Token:
        return self.tokens[self.pos]

    def peek(self, k: int = 1) -> Token:
        """Mira k tokens adelante sin consumirlos (lookahead)."""
        return self.tokens[min(self.pos + k, len(self.tokens) - 1)]

    def check(self, *values: str) -> bool:
        """¿El token actual es alguno de estos lexemas? (no aplica a ID ni literales)"""
        tok = self.current
        return tok.type not in ('ID', 'EOF') and tok.type not in LITERALS and tok.value in values

    def at_end(self) -> bool:
        return self.current.type == 'EOF'

    def advance(self) -> Token:
        tok = self.current
        if not self.at_end():
            self.pos += 1
        return tok

    @staticmethod
    def describe(tok: Token) -> str:
        return "fin de archivo" if tok.type == 'EOF' else f"'{tok.value}'"

    def error(self, message: str, tok: Optional[Token] = None) -> ParseError:
        tok = tok or self.current
        return ParseError(message, tok.line, tok.column)

    def expect(self, value: str, context: str = "") -> Token:
        """Consume el lexema esperado o lanza un ParseError."""
        if self.check(value):
            return self.advance()
        msg = f"Se esperaba '{value}'{' ' + context if context else ''} pero se encontró {self.describe(self.current)}"
        # Para ';' y ')' faltantes se señala justo después del token anterior,
        # que es donde el programador olvidó escribirlo.
        if value in (';', ')') and self.pos > 0:
            prev = self.tokens[self.pos - 1]
            raise ParseError(msg, prev.line, prev.column + len(prev.value))
        raise self.error(msg)

    def expect_id(self, context: str = "") -> Token:
        if self.current.type == 'ID':
            return self.advance()
        raise self.error(f"Se esperaba un identificador{' ' + context if context else ''} "
                         f"pero se encontró {self.describe(self.current)}")

    # --------------------------------------------------------------------------
    # Recuperación de errores
    # --------------------------------------------------------------------------

    def synchronize(self, start: int, in_block: bool):
        """Conserva el inicio de la siguiente sentencia cuando ya hubo avance."""
        if self.pos == start and not self.at_end():
            if in_block and self.check('}'):
                return
            self.advance()
        while not self.at_end():
            if self.pos and self.tokens[self.pos - 1].value == ';':
                return
            if in_block and self.check('}'):
                return
            if self.check(';'):
                self.advance()
                return
            if self.current.type == 'ID' or self.check(*TYPES, 'receta', 'comal',
                    'probar', 'if', 'cocinar', 'while', 'voltear', 'for',
                    'entregar', 'return', 'servir', 'pedir', 'sacar', 'seguir',
                    'break', 'continue', '{', 'sino', 'else'):
                return
            self.advance()

    def node(self, kind, tok, value=None, children=None):
        return ASTNode(kind, value, children, tok.line, tok.column)

    def accept(self, *values):
        return self.advance() if self.check(*values) else None

    def sequence(self, in_block=False):
        children = []
        while not self.at_end() and not (in_block and self.check('}')):
            start = self.pos
            try:
                children.append(self.statement(top=not in_block))
            except ParseError as exc:
                self.errors.append(exc)
                self.synchronize(start, in_block)
            if self.pos == start and not self.at_end() and not (in_block and self.check('}')):
                self.advance()
        return children

    def parse(self) -> Tuple[ASTNode, List[ParseError]]:
        try:
            program = ASTNode('Programa', children=self.sequence(), line=1, column=1)
        except RecursionError:
            self.errors.append(self.error('Anidamiento sintáctico excesivo'))
            return ASTNode('Programa', line=1, column=1), self.errors
        # Una expresión larga puede construir un árbol profundo sin recursión
        # en el parser, pero desbordar los recorridos de las fases siguientes.
        pending = [(program, 1)]
        while pending:
            node, depth = pending.pop()
            if depth > MAX_AST_DEPTH:
                self.errors.append(ParseError(
                    f'El AST supera la profundidad máxima de {MAX_AST_DEPTH} nodos',
                    node.line, node.column))
                break
            pending.extend((child, depth + 1) for child in node.children)
        return program, self.errors

    def type_token(self, allow_void=False):
        tok = self.current
        if not self.check(*TYPES) or (not allow_void and TYPES[tok.value] == 'void'):
            raise self.error(f"Se esperaba un tipo {'de retorno' if allow_void else 'de variable'} pero se encontró {self.describe(tok)}")
        return self.advance()

    def statement(self, top=False):
        if self.check('receta', 'comal') or (self.check(*TYPES) and self.peek().type == 'ID' and self.peek(2).value == '('):
            if not top:
                raise self.error('Las funciones solo se declaran en el ámbito global')
            return self.function()
        if self.check(*TYPES):
            return self.declaration()
        if self.check('{'):
            return self.block()
        if self.check('probar', 'if'):
            return self.if_statement()
        if self.check('cocinar', 'while'):
            return self.while_statement()
        if self.check('voltear', 'for'):
            return self.for_statement()
        if self.check('entregar', 'return'):
            tok = self.advance()
            children = [] if self.check(';') else [self.expression()]
            self.expect(';')
            return self.node('Return', tok, children=children)
        if self.check('sacar', 'break', 'seguir', 'continue'):
            tok = self.advance()
            self.expect(';')
            return self.node('Break' if tok.value in ('sacar', 'break') else 'Continue', tok)
        if self.check('sino', 'else'):
            raise self.error(f"'{self.current.value}' sin condicional correspondiente")
        if self.check('pedir'):
            tok = self.advance()
            self.expect('(')
            ident = self.expect_id()
            self.expect(')')
            self.expect(';')
            return self.node('Entrada', tok, children=[self.node('Identificador', ident, ident.value)])
        tok = self.accept(';')
        if tok:
            return self.node('SentenciaVacia', tok)
        expr = self.expression()
        self.expect(';')
        return ASTNode('SentenciaExpresion', children=[expr], line=expr.line, column=expr.column)

    def declaration(self, semicolon=True):
        tok = self.type_token()
        children = []
        while True:
            ident = self.expect_id('en declaración')
            if self.accept('['):
                if self.current.type != 'INT_LITERAL':
                    raise self.error('Se esperaba un tamaño entero literal para el arreglo')
                size = self.advance()
                self.expect(']')
                children.append(self.node('Arreglo', ident, ident.value, [
                    self.node('Entero', size, size.value),
                ]))
            else:
                init = [self.expression()] if self.accept('=') else []
                children.append(self.node('Variable', ident, ident.value, init))
            if not self.accept(','):
                break
        if semicolon:
            self.expect(';')
        return self.node('Declaracion', tok, TYPES[tok.value], children)

    def function(self):
        entry = self.accept('comal')
        if entry:
            # comal { ... } es azúcar sintáctico de void main().
            if self.accept('('):
                self.expect(')')
            return self.node('Funcion', entry, 'void main', [self.node('Parametros', entry), self.block()])
        self.accept('receta')
        tok = self.type_token(allow_void=True)
        name = self.expect_id('de función')
        self.expect('(')
        params = []
        if not self.check(')'):
            while True:
                t = self.type_token()
                p = self.expect_id('de parámetro')
                params.append(self.node('Parametro', p, f'{TYPES[t.value]} {p.value}'))
                if not self.accept(','):
                    break
        self.expect(')')
        return self.node('Funcion', name, f'{TYPES[tok.value]} {name.value}', [self.node('Parametros', name, children=params), self.block()])

    def block(self):
        tok = self.expect('{')
        children = self.sequence(in_block=True)
        self.expect('}')
        return self.node('Bloque', tok, children=children)

    def controlled_statement(self):
        if self.check(*TYPES):
            raise self.error('Una declaración como cuerpo de control debe estar dentro de llaves')
        return self.statement()

    def if_statement(self):
        tok = self.advance()
        self.expect('(')
        cond = self.expression()
        self.expect(')')
        children = [self.node('Condicion', tok, children=[cond]),
                    self.node('Entonces', tok, children=[self.controlled_statement()])]
        other = self.accept('sino', 'else')
        if other:
            children.append(self.node('SiNo', other, children=[self.controlled_statement()]))
        return self.node('If', tok, children=children)

    def while_statement(self):
        tok = self.advance()
        self.expect('(')
        cond = self.expression()
        self.expect(')')
        return self.node('While', tok, children=[self.node('Condicion', tok, children=[cond]), self.controlled_statement()])

    def for_statement(self):
        tok = self.advance()
        self.expect('(')
        init = []
        if not self.check(';'):
            if self.check(*TYPES):
                init = [self.declaration(semicolon=False)]
            else:
                expr = self.expression()
                init = [ASTNode('SentenciaExpresion', children=[expr], line=expr.line, column=expr.column)]
        self.expect(';')
        cond = [] if self.check(';') else [self.expression()]
        self.expect(';')
        step = [] if self.check(')') else [self.expression()]
        self.expect(')')
        return self.node('For', tok, children=[self.node('Inicio', tok, children=init),
              self.node('Condicion', tok, children=cond), self.node('Paso', tok, children=step), self.controlled_statement()])

    def expression(self):
        return self.assignment()

    def assignment(self):
        left = self.logical_or()
        tok = self.accept('=')
        if tok:
            if left.kind == 'Elemento':
                return ASTNode('AsignacionElemento', left.value,
                               [left.children[0], self.assignment()], left.line, left.column)
            if left.kind != 'Identificador':
                raise self.error('Se esperaba un identificador a la izquierda de la asignación', tok)
            return ASTNode('Asignacion', left.value, [self.assignment()], left.line, left.column)
        return left

    def binary_level(self, next_rule, operators):
        left = next_rule()
        while self.check(*operators):
            tok = self.advance()
            left = self.node('OpBinaria', tok, tok.value, [left, next_rule()])
        return left

    def logical_or(self):
        return self.binary_level(self.logical_and, ('||',))

    def logical_and(self):
        return self.binary_level(self.equality, ('&&',))

    def equality(self):
        return self.binary_level(self.relational, ('==', '!='))

    def relational(self):
        return self.binary_level(self.additive, ('<', '>', '<=', '>='))

    def additive(self):
        return self.binary_level(self.multiplicative, ('+', '-'))

    def multiplicative(self):
        return self.binary_level(self.unary, ('*', '/', '%'))

    def unary(self):
        tok = self.accept('-', '!')
        if tok:
            return self.node('OpUnaria', tok, tok.value, [self.unary()])
        return self.postfix()

    def postfix(self):
        expr = self.primary()
        tok = self.accept('++', '--')
        if tok:
            if expr.kind != 'Identificador':
                raise self.error('El incremento/decremento requiere un identificador', tok)
            return self.node('Postfijo', tok, tok.value, [expr])
        return expr

    def primary(self):
        tok = self.current
        if tok.type in LITERALS:
            self.advance()
            return self.node(LITERALS[tok.type], tok, tok.value)
        if self.check('verdadero', 'falso'):
            self.advance()
            return self.node('Entero', tok, '1' if tok.value == 'verdadero' else '0')
        if tok.type == 'ID' or self.check('servir'):
            self.advance()
            if self.accept('('):
                args = []
                if not self.check(')'):
                    while True:
                        args.append(self.expression())
                        if not self.accept(','):
                            break
                self.expect(')')
                return self.node('Llamada', tok, 'imprimir' if tok.value == 'servir' else tok.value, args)
            if tok.type != 'ID':
                raise self.error("Se esperaba '(' después de servir")
            if self.accept('['):
                index = self.expression()
                self.expect(']')
                return self.node('Elemento', tok, tok.value, [index])
            return self.node('Identificador', tok, tok.value)
        if self.accept('('):
            expr = self.expression()
            self.expect(')')
            return expr
        raise self.error(f'Se esperaba una expresión pero se encontró {self.describe(tok)}')
