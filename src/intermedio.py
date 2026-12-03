"""
MÓDULO: intermedio.py
PROYECTO FINAL: COMPILADORES - FASE 4 (PARTE A)
(Plantilla)

Generador de Código Intermedio: recorre el AST decorado por la Fase 3 (cada
expresión tiene el atributo .type) y produce Código de Tres Direcciones,
representado internamente como una lista de Cuádruplos (op, arg1, arg2, result).
"""

from typing import Dict, List, NamedTuple, Optional

from .sintactico import ASTNode

# ==============================================================================
# 1. ESTRUCTURAS DE DATOS
# ==============================================================================

class Quad(NamedTuple):
    """Cuádruplo: una instrucción de código de tres direcciones."""
    op: str
    arg1: Optional[str] = None
    arg2: Optional[str] = None
    result: Optional[str] = None

    def __str__(self) -> str:
        op, a1, a2, r = self
        if op == '=':
            return f"{r} = {a1}"
        if op in BINARY_OPS:
            return f"{r} = {a1} {op} {a2}"
        if op == 'read':
            return f'{r} = read()'
        if op == 'array_init':
            return f'{r} = arreglo[{a1}]'
        if op == 'array_load':
            return f'{r} = {a1}[{a2}]'
        if op == 'array_store':
            return f'{r}[{a2}] = {a1}'
        if op == 'neg':
            return f"{r} = -{a1}"
        if op == 'itof':
            return f"{r} = (float) {a1}"
        if op == 'label':
            return f"{r}:"
        if op == 'goto':
            return f"goto {r}"
        if op == 'if_false':
            return f"if_false {a1} goto {r}"
        if op == 'param':
            return f"param {a1}"
        if op == 'call':
            return f"{r} = call {a1}, {a2}" if r else f"call {a1}, {a2}"
        if op == 'return':
            return f"return {a1}" if a1 is not None else "return"
        if op == 'func':
            return f"func {a1}({a2 or ''}):"
        return op                                   # end_func, halt


BINARY_OPS = {'%', '+', '-', '*', '/', '<', '>', '<=', '>=', '==', '!='}
ARITHMETIC_OPS = {'+', '-', '*', '/'}
DEFAULTS = {'int': '0', 'float': '0.0', 'string': '""'}

# ==============================================================================
# 2. GENERADOR
# ==============================================================================

class IntermediateCodeGenerator:

    def __init__(self):
        self.code: List[Quad] = []
        self.temp_count = 0
        self.label_count = 0
        self.rename_count: Dict[str, int] = {}
        self.functions: Dict[str, ASTNode] = {}
        self.current_return_type: Optional[str] = None
        # Tipo de cada variable y temporal, por función ('' = código global).
        # La generación de MIPS lo necesita para elegir instrucciones de enteros o de float.
        self.current_function = ''
        self.types: Dict[str, Dict[str, str]] = {'': {}}
        self.return_types: Dict[str, str] = {}
        self.names = {}  # identidad del símbolo -> nombre IR
        self.used_names = set()
        self.loops = []

    # ---------- utilidades ----------
    def emit(self, op, arg1=None, arg2=None, result=None):
        self.code.append(Quad(op, arg1, arg2, result))

    def new_temp(self, type_: str) -> str:
        self.temp_count += 1
        name = f"t{self.temp_count}"
        self.types[self.current_function][name] = type_
        return name

    def new_label(self) -> str:
        self.label_count += 1
        return f"L{self.label_count}"

    def bind(self, symbol):
        """Nombres únicos incluso entre bloques hermanos y variables llamadas t1."""
        name = symbol.name
        ir = name
        while ir in self.used_names or (ir.startswith('t') and ir[1:].isdigit()):
            self.rename_count[name] = self.rename_count.get(name, 0) + 1
            ir = f'{name}.{self.rename_count[name]}'
        self.used_names.add(ir)
        self.names[id(symbol)] = ir
        self.types[self.current_function][ir] = symbol.type
        return ir

    def resolve(self, node):
        return self.names[id(node.symbol)]

    def snapshot(self, operand, type_):
        """Congela un valor antes de evaluar otra expresión con efectos laterales."""
        if operand.lstrip('-')[0].isdigit() or operand.startswith('"') or (operand.startswith('t') and operand[1:].isdigit()):
            return operand
        t = self.new_temp(type_)
        self.emit('=', operand, None, t)
        return t

    def convert(self, operand: str, from_type: str, to_type: str) -> str:
        """Inserta la conversión implícita int -> float que validó la Fase 3."""
        if from_type == 'int' and to_type == 'float':
            t = self.new_temp('float')
            self.emit('itof', operand, None, t)
            return t
        return operand

    # ---------- programa ----------
    def generate(self, ast: ASTNode) -> List[Quad]:
        """
        Estructura del código generado:
          1. Código global (variables globales y sentencias fuera de funciones)
          2. call main, 0  (si existe main)  y  halt
          3. Cada función: func nombre(params): ... end_func
        """
        functions = [n for n in ast.children if n.kind == 'Funcion']
        for f in functions:
            self.functions[f.value.split()[1]] = f

        for n in ast.children:
            if n.kind != 'Funcion':
                self.statement(n)
        if 'main' in self.functions:
            self.emit('call', 'main', '0')
        self.emit('halt')
        for f in functions:
            self.function(f)
        return self.code

    def function(self, node):
        ret, name = node.value.split()
        self.current_function = name
        self.current_return_type = ret
        self.return_types[name] = ret
        self.types[name] = {}
        params, body = node.children
        names = [self.bind(p.symbol) for p in params.children]
        self.emit('func', name, ', '.join(names))
        self.stmt_Bloque(body)
        self.emit('end_func')
        self.current_function = ''
        self.current_return_type = None

    def statement(self, node):
        method = getattr(self, f'stmt_{node.kind}')
        method(node)

    def stmt_Declaracion(self, node):
        for var in node.children:
            name = self.bind(var.symbol)
            if var.kind == 'Arreglo':
                self.emit('array_init', var.children[0].value.lstrip('0'), None, name)
                continue
            if var.children:
                expr = var.children[0]
                value = self.convert(self.expr(expr), expr.type, node.value)
            else:
                value = DEFAULTS[node.value]
            self.emit('=', value, None, name)

    def stmt_SentenciaExpresion(self, node):
        expr = node.children[0]
        if expr.kind == 'Llamada':
            self.call(expr, False)
        else:
            self.expr(expr)

    def stmt_SentenciaVacia(self, node):
        pass

    def stmt_Bloque(self, node):
        for child in node.children:
            self.statement(child)

    def stmt_If(self, node):
        cond, then, *other = node.children
        false_label = self.new_label()
        self.emit('if_false', self.expr(cond.children[0]), None, false_label)
        self.statement(then.children[0])
        if other:
            end = self.new_label()
            self.emit('goto', None, None, end)
            self.emit('label', None, None, false_label)
            self.statement(other[0].children[0])
            self.emit('label', None, None, end)
        else:
            self.emit('label', None, None, false_label)

    def stmt_While(self, node):
        start, end = self.new_label(), self.new_label()
        self.emit('label', None, None, start)
        cond = self.expr(node.children[0].children[0])
        self.emit('if_false', cond, None, end)
        self.loops.append((end, start))
        self.statement(node.children[1])
        self.loops.pop()
        self.emit('goto', None, None, start)
        self.emit('label', None, None, end)

    def stmt_For(self, node):
        init, cond, step, body = node.children
        for child in init.children:
            self.statement(child)
        start, advance, end = (self.new_label() for _ in range(3))
        self.emit('label', None, None, start)
        if cond.children:
            self.emit('if_false', self.expr(cond.children[0]), None, end)
        self.loops.append((end, advance))
        self.statement(body)
        self.loops.pop()
        self.emit('label', None, None, advance)
        if step.children:
            self.expr(step.children[0])
        self.emit('goto', None, None, start)
        self.emit('label', None, None, end)

    def stmt_Break(self, node):
        self.emit('goto', None, None, self.loops[-1][0])

    def stmt_Continue(self, node):
        self.emit('goto', None, None, self.loops[-1][1])

    def stmt_Entrada(self, node):
        self.emit('read', None, None, self.resolve(node.children[0]))

    def stmt_Return(self, node):
        value = None
        if node.children:
            expr = node.children[0]
            value = self.convert(self.expr(expr), expr.type, self.current_return_type)
        self.emit('return', value)

    def logical(self, node):
        """AND y OR con cortocircuito, sin evaluar innecesariamente el segundo operando."""
        left, right = node.children
        result = self.new_temp('int')
        end = self.new_label()
        if node.value == '&&':
            self.emit('=', '0', None, result)
            self.emit('if_false', self.expr(left), None, end)
            self.emit('if_false', self.expr(right), None, end)
            self.emit('=', '1', None, result)
        else:
            alternate = self.new_label()
            self.emit('=', '1', None, result)
            self.emit('if_false', self.expr(left), None, alternate)
            self.emit('goto', None, None, end)
            self.emit('label', None, None, alternate)
            alternate = self.new_label()
            self.emit('if_false', self.expr(right), None, alternate)
            self.emit('goto', None, None, end)
            self.emit('label', None, None, alternate)
            self.emit('=', '0', None, result)
        self.emit('label', None, None, end)
        return result

    def expr(self, node):
        k = node.kind
        if k == 'Entero':
            return node.value.lstrip('0') or '0'
        if k in ('Flotante', 'Cadena'):
            return node.value
        if k == 'Identificador':
            return self.resolve(node)
        if k == 'Elemento':
            index = self.expr(node.children[0])
            result = self.new_temp(node.type)
            self.emit('array_load', self.resolve(node), index, result)
            return result
        if k == 'AsignacionElemento':
            index, value = node.children
            offset = self.snapshot(self.expr(index), index.type)
            source = self.expr(value)
            self.emit('array_store', source, offset, self.resolve(node))
            return source
        if k == 'Asignacion':
            child = node.children[0]
            value = self.convert(self.expr(child), child.type, node.type)
            name = self.resolve(node)
            self.emit('=', value, None, name)
            return name
        if k == 'OpUnaria':
            if getattr(node, 'min_int', False):
                return '-2147483648'
            child = node.children[0]
            value = self.expr(child)
            temp = self.new_temp(node.type)
            if node.value == '-':
                self.emit('neg', value, None, temp)
            else:
                zero = '0.0' if child.type == 'float' else '0'
                self.emit('==', value, zero, temp)
            return temp
        if k == 'Postfijo':
            child = node.children[0]
            name = self.resolve(child)
            old = self.snapshot(name, node.type)
            new = self.new_temp(node.type)
            one = '1.0' if node.type == 'float' else '1'
            self.emit('+' if node.value == '++' else '-', old, one, new)
            self.emit('=', new, None, name)
            return old
        if k == 'OpBinaria':
            if node.value in ('&&', '||'):
                return self.logical(node)
            left, right = node.children
            a = self.snapshot(self.expr(left), left.type)
            b = self.expr(right)
            if 'float' in (left.type, right.type):
                a = self.convert(a, left.type, 'float')
                b = self.convert(b, right.type, 'float')
            result = self.new_temp(node.type)
            self.emit(node.value, a, b, result)
            return result
        if k == 'Llamada':
            return self.call(node, True)
        raise ValueError(f'Nodo de expresión no reconocido: {k}')

    def call(self, node, want_result):
        fn = node.symbol
        args = []
        for i, child in enumerate(node.children):
            target = child.type if fn.variadic else fn.params[i]
            value = self.convert(self.expr(child), child.type, target)
            args.append(self.snapshot(value, target))
        for value in args:
            self.emit('param', value)
        result = self.new_temp(fn.type) if want_result and fn.type != 'void' else None
        self.emit('call', fn.name, str(len(args)), result)
        return result


def format_code(code: List[Quad]) -> str:
    """Código de tres direcciones numerado; el cuerpo de las funciones va con sangría."""
    lines, inside = [], False
    for i, q in enumerate(code):
        if q.op == 'func':
            inside = True
        indent = "" if q.op in ('func', 'end_func', 'label') or not inside else "    "
        lines.append(f"{i:>4}: {indent}{q}")
        if q.op == 'end_func':
            inside = False
    return "\n".join(lines)


def format_quads(code: List[Quad]) -> str:
    """Tabla de cuádruplos: # | op | arg1 | arg2 | resultado."""
    rows = [(str(i), q.op, q.arg1 or "", q.arg2 or "", q.result or "") for i, q in enumerate(code)]
    headers = ("#", "op", "arg1", "arg2", "resultado")
    widths = [max([len(h)] + [len(r[c]) for r in rows]) for c, h in enumerate(headers)]
    fmt = lambda r: " | ".join(v.ljust(w) for v, w in zip(r, widths)).rstrip()
    return "\n".join([fmt(headers), "-+-".join("-" * w for w in widths)] + [fmt(r) for r in rows])
