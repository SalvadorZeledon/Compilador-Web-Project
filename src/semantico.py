"""
MÓDULO: semantico.py
PROYECTO FINAL: COMPILADORES - FASE 3
(Plantilla)

Analizador Semántico: recorre el AST de la Fase 2 con un método visit_<Tipo>
por cada tipo de nodo, mantiene una Tabla de Símbolos con ámbitos anidados y
verifica tipos, declaraciones, llamadas y returns.
"""

import math
from typing import Dict, List, NamedTuple, Optional, Tuple

from .sintactico import ASTNode

# ==============================================================================
# 1. ESTRUCTURAS DE DATOS
# ==============================================================================

class Symbol(NamedTuple):
    """Entrada de la Tabla de Símbolos."""
    name: str
    category: str                   # 'variable', 'parametro' o 'funcion'
    type: str                       # tipo de la variable o tipo de retorno de la función
    scope: str                      # nombre del ámbito donde se declaró
    line: int
    params: Tuple[str, ...] = ()    # solo funciones: tipos de los parámetros
    variadic: bool = False          # solo funciones predefinidas como imprimir(...)

    def type_label(self) -> str:
        if self.category == 'funcion':
            return f"{self.type}({', '.join(self.params)})"
        return self.type


class SemanticError(NamedTuple):
    message: str
    line: int
    column: int


class SymbolTable:
    """Pila de ámbitos. Cada ámbito es un diccionario nombre -> Symbol."""

    def __init__(self):
        self.scopes: List[Tuple[str, Dict[str, Symbol]]] = [('global', {})]
        self.all_symbols: List[Symbol] = []     # historial para imprimir la tabla

    @property
    def current_scope(self) -> str:
        return self.scopes[-1][0]

    def open_scope(self, name: str):
        self.scopes.append((name, {}))

    def close_scope(self):
        self.scopes.pop()

    def declare(self, symbol: Symbol) -> Optional[Symbol]:
        """Declara en el ámbito actual. Si ya existía ahí, retorna el anterior."""
        current = self.scopes[-1][1]
        if symbol.name in current:
            return current[symbol.name]
        current[symbol.name] = symbol
        if symbol.scope != '-':
            self.all_symbols.append(symbol)
        return None

    def lookup(self, name: str) -> Optional[Symbol]:
        for _, symbols in reversed(self.scopes):
            if name in symbols:
                return symbols[name]
        return None

# ==============================================================================
# 2. REGLAS DE TIPOS
# ==============================================================================

ERROR = 'error'      # tipo de una expresión que ya generó un error (evita cascadas)
NUMERIC = ('int', 'float')

def assignable(target, value):
    return target == value or (target == 'float' and value == 'int')


def binary_result(op, left, right):
    if ERROR in (left, right):
        return ERROR
    if op == '%' and left == right == 'int':
        return 'int'
    if op in ('&&', '||') and left in NUMERIC and right in NUMERIC:
        return 'int'
    if left in NUMERIC and right in NUMERIC:
        if op in ('+', '-', '*', '/'):
            return 'float' if 'float' in (left, right) else 'int'
        if op in ('<', '>', '<=', '>=', '==', '!='):
            return 'int'
    if left == right == 'string':
        if op == '+':
            return 'string'
        if op in ('==', '!='):
            return 'int'
    return ERROR

# ==============================================================================
# 3. ANALIZADOR SEMÁNTICO
# ==============================================================================

class SemanticAnalyzer:
    """
    Recorre el AST con un método visit_<Tipo> por cada tipo de nodo
    (visit_Funcion, visit_Declaracion, visit_Asignacion, visit_OpBinaria...).
    Los métodos de sentencias no retornan nada; los de expresiones retornan
    el tipo calculado: 'int', 'float', 'string', 'void' o ERROR.

    Tipos de nodo que produce el parser de la Fase 2:
      Programa, Funcion, Parametros, Parametro, Declaracion, Variable, Bloque,
      If, While, For, Return, SentenciaExpresion, SentenciaVacia, Asignacion,
      OpBinaria, OpUnaria, Llamada, Identificador, Entero, Flotante, Cadena.

    Si falta un método visit_..., el programa se detiene indicando cuál.
    """

    def __init__(self):
        self.table = SymbolTable()
        self.errors: List[SemanticError] = []
        self.loop_depth = 0
        self.initializing = set()
        self.scope_count = 0
        self.current_function: Optional[Symbol] = None   # para validar 'return'
        # Función predefinida: imprimir(...) acepta cualquier cosa y es void.
        self.table.declare(Symbol('imprimir', 'funcion', 'void', '-', 0, variadic=True))

    def error(self, message: str, node: ASTNode):
        self.errors.append(SemanticError(message, node.line, node.column))

    def analyze(self, ast: ASTNode) -> Tuple[SymbolTable, List[SemanticError]]:
        self.visit(ast)
        return self.table, self.errors

    def visit(self, node: ASTNode):
        method = getattr(self, f"visit_{node.kind}", None)
        if method is None:
            raise ValueError(f"Nodo AST no soportado: {node.kind}")
        result = method(node)
        if isinstance(result, str):
            node.type = result
        return result

    def visit_children(self, node: ASTNode):
        for child in node.children:
            self.visit(child)

    def visit_Programa(self, node: ASTNode):
        self.visit_children(node)

    # ---------- Literales ----------
    def visit_Entero(self, node):
        digits = node.value.lstrip('0') or '0'
        if len(digits) > 10 or (len(digits) == 10 and digits > '2147483647'):
            self.error('Literal entero fuera del rango de MIPS32', node)
            return ERROR
        return 'int' 

    def visit_Flotante(self, node):
        if not math.isfinite(float(node.value)):
            self.error('Literal decimal fuera del rango de double', node)
            return ERROR
        return 'float' 

    def visit_Cadena(self, node):
        return 'string'

    # ---------- EJEMPLO RESUELTO ----------
    def visit_If(self, node: ASTNode):
        """If -> [Condicion, Entonces, SiNo?]"""
        self.check_condition(node.children[0], 'if')
        for branch in node.children[1:]:          # Entonces y SiNo
            self.visit(branch.children[0])

    def open_scope(self, node, label='bloque'):
        self.scope_count += 1
        self.table.open_scope(f'{self.table.current_scope} > {label} L{node.line} #{self.scope_count}')

    def declare(self, node, name, category, type_, params=()):
        symbol = Symbol(name, category, type_, self.table.current_scope, node.line, params)
        previous = self.table.declare(symbol)
        if previous is not None:
            self.error(f"'{name}' ya declarado en este ámbito (Línea {previous.line})", node)
            return None
        node.symbol = symbol
        return symbol

    def variable(self, node):
        symbol = self.table.lookup(node.value)
        if symbol is None:
            self.error(f"Variable '{node.value}' no declarada", node)
        elif symbol.category == 'funcion':
            self.error(f"'{node.value}' es una función, no una variable", node)
            symbol = None
        if symbol and id(symbol) in self.initializing:
            self.error(f"Variable '{node.value}' usada en su propia inicialización", node)
            return None
        if symbol:
            node.symbol = symbol
        return symbol

    def value_type(self, node):
        t = self.visit(node)
        if t == 'void':
            self.error(f"La función '{node.value}' es de tipo void y no puede usarse en una expresión", node)
            node.type = ERROR
            return ERROR
        return t

    def check_condition(self, cond, keyword):
        if not cond.children:
            return
        expr = cond.children[0]
        t = self.value_type(expr)
        if t not in NUMERIC and t != ERROR:
            self.error(f"La condición de '{keyword}' debe ser numérica, se encontró '{t}'", expr)

    def visit_Funcion(self, node):
        ret, name = node.value.split()
        params, body = node.children
        signature = tuple(p.value.split()[0] for p in params.children)
        symbol = self.declare(node, name, 'funcion', ret, signature)
        if name == 'main' and signature:
            self.error('La función principal no admite parámetros', node)
        old = self.current_function
        self.current_function = symbol or Symbol(name, 'funcion', ret, self.table.current_scope, node.line, signature)
        self.table.open_scope(name)
        try:
            for p in params.children:
                t, n = p.value.split()
                self.declare(p, n, 'parametro', t)
            # El cuerpo exterior comparte el ámbito de los parámetros.
            self.visit_children(body)
        finally:
            self.table.close_scope()
            self.current_function = old

    def visit_Declaracion(self, node):
        for var in node.children:
            if var.kind == 'Arreglo':
                self.declare_array(var, node.value)
                continue
            symbol = self.declare(var, var.value, 'variable', node.value)
            if var.children:
                if symbol:
                    self.initializing.add(id(symbol))
                try:
                    t = self.value_type(var.children[0])
                finally:
                    if symbol:
                        self.initializing.discard(id(symbol))
                if symbol and t != ERROR and not assignable(symbol.type, t):
                    self.error(f"Tipos incompatibles: no se puede inicializar '{var.value}' de tipo '{symbol.type}' con '{t}'", var)

    def declare_array(self, node, element_type):
        if element_type != 'int':
            self.error('Solo se admiten arreglos de enteros', node)
        size = node.children[0]
        digits = size.value.lstrip('0') or '0'
        if len(digits) > 4 or not 1 <= int(digits) <= 4096:
            self.error('El tamaño del arreglo debe estar entre 1 y 4096', size)
            self.declare(node, node.value, 'arreglo', ERROR)
            return
        size.type = 'int'
        node.type = f'int[{int(digits)}]' if element_type == 'int' else ERROR
        self.declare(node, node.value, 'arreglo', node.type)

    def visit_Bloque(self, node):
        self.open_scope(node)
        try:
            self.visit_children(node)
        finally:
            self.table.close_scope()

    def visit_While(self, node):
        self.check_condition(node.children[0], 'cocinar')
        self.loop_depth += 1
        try:
            self.visit(node.children[1])
        finally:
            self.loop_depth -= 1

    def visit_For(self, node):
        init, cond, step, body = node.children
        self.open_scope(node, 'voltear')
        self.loop_depth += 1
        try:
            self.visit_children(init)
            self.check_condition(cond, 'voltear')
            for expr in step.children:
                self.visit(expr)
            self.visit(body)
        finally:
            self.loop_depth -= 1
            self.table.close_scope()

    def visit_Break(self, node):
        if not self.loop_depth:
            self.error('sacar solo se permite dentro de un ciclo', node)

    def visit_Continue(self, node):
        if not self.loop_depth:
            self.error('seguir solo se permite dentro de un ciclo', node)

    def visit_Return(self, node):
        fn = self.current_function
        t = self.value_type(node.children[0]) if node.children else None
        if fn is None:
            self.error('entregar fuera de una función', node)
        elif fn.type == 'void' and t is not None:
            self.error(f"La función '{fn.name}' es de tipo void y no puede retornar un valor", node)
        elif fn.type != 'void' and t is None:
            self.error(f"La función '{fn.name}' debe retornar un valor de tipo '{fn.type}'", node)
        elif t not in (None, ERROR) and fn.type != 'void' and not assignable(fn.type, t):
            self.error(f"Retorno incompatible: se esperaba '{fn.type}', se recibió '{t}'", node)

    def visit_SentenciaExpresion(self, node):
        self.visit(node.children[0])

    def visit_SentenciaVacia(self, node):
        pass

    def visit_Identificador(self, node):
        symbol = self.variable(node)
        return self.scalar_type(symbol, node)

    def scalar_type(self, symbol, node):
        if symbol is None:
            return ERROR
        if symbol.category == 'arreglo':
            self.error(f"El arreglo '{symbol.name}' requiere un índice", node)
            return ERROR
        return symbol.type

    def visit_Elemento(self, node):
        symbol = self.variable(node)
        index = node.children[0]
        index_type = self.value_type(index)
        if index_type not in ('int', ERROR):
            self.error('El índice debe ser entero', index)
        if symbol is not None and symbol.category != 'arreglo':
            self.error(f"'{symbol.name}' no es un arreglo", node)
            return ERROR
        return 'int' if symbol and symbol.type != ERROR and index_type == 'int' else ERROR

    def visit_AsignacionElemento(self, node):
        element_type = self.visit_Elemento(node)
        value = node.children[1]
        value_type = self.value_type(value)
        if value_type not in ('int', ERROR):
            self.error('El valor del elemento debe ser entero', value)
        return element_type if value_type == 'int' else ERROR

    def visit_Asignacion(self, node):
        symbol = self.variable(node)
        target_type = self.scalar_type(symbol, node)
        t = self.value_type(node.children[0])
        if target_type == ERROR or t == ERROR:
            return ERROR
        if not assignable(symbol.type, t):
            self.error(f"Tipos incompatibles: no se puede asignar '{t}' a '{symbol.name}' de tipo '{symbol.type}'", node)
            return ERROR
        return symbol.type

    def visit_OpBinaria(self, node):
        a, b = (self.value_type(child) for child in node.children)
        t = binary_result(node.value, a, b)
        if t == ERROR and ERROR not in (a, b):
            self.error(f"Operador '{node.value}' no aplicable entre '{a}' y '{b}'", node)
        return t

    def visit_OpUnaria(self, node):
        child = node.children[0]
        if node.value == '-' and child.kind == 'Entero' and child.value.lstrip('0') == '2147483648':
            child.type = 'int'
            node.min_int = True
            return 'int'
        t = self.value_type(node.children[0])
        if t == ERROR:
            return ERROR
        if t not in NUMERIC:
            self.error(f"Operador '{node.value}' requiere un número", node)
            return ERROR
        return 'int' if node.value == '!' else t

    def visit_Postfijo(self, node):
        t = self.value_type(node.children[0])
        if t == ERROR:
            return ERROR
        if t not in NUMERIC:
            self.error(f"Operador '{node.value}' requiere una variable numérica", node)
            return ERROR
        return t

    def visit_Llamada(self, node):
        fn = self.table.lookup(node.value)
        args = [self.value_type(child) for child in node.children]
        if fn is None or fn.category != 'funcion':
            self.error(f"Función '{node.value}' no declarada" if fn is None else f"'{node.value}' no es una función", node)
            return ERROR
        node.symbol = fn
        if not fn.variadic and len(args) != len(fn.params):
            self.error(f"La función '{fn.name}' espera {len(fn.params)} argumento(s) pero recibió {len(args)}", node)
            return ERROR
        failed = ERROR in args
        if not fn.variadic:
            for i, (expected, received) in enumerate(zip(fn.params, args)):
                if received != ERROR and not assignable(expected, received):
                    self.error(f"Argumento {i+1} de '{fn.name}': se esperaba '{expected}', se recibió '{received}'", node.children[i])
                    failed = True
        return ERROR if failed else fn.type

    def visit_Entrada(self, node):
        t = self.visit(node.children[0])
        if t != ERROR and t not in NUMERIC:
            self.error('pedir admite variables queso o loroco (numéricas)', node)


def format_table(table: SymbolTable) -> str:
    headers = ("Nombre", "Categoría", "Tipo", "Ámbito", "Línea")
    rows = [(s.name, s.category, s.type_label(), s.scope, str(s.line)) for s in table.all_symbols]
    widths = [max([len(h)] + [len(r[i]) for r in rows]) for i, h in enumerate(headers)]
    widths = [max(w, 6) for w in widths]
    fmt = lambda r: " | ".join(c.ljust(w) for c, w in zip(r, widths)).rstrip()
    sep = "-+-".join("-" * w for w in widths)
    return "\n".join([fmt(headers), sep] + [fmt(r) for r in rows])
