"""Pruebas de regresión e integración, sin dependencias externas."""
import ast as py_ast
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from src.lexer import Lexer, Token
from src.sintactico import Parser
from src.semantico import SemanticAnalyzer
from src.intermedio import IntermediateCodeGenerator
from src.mips import MipsGenerator

ROOT = Path(__file__).resolve().parents[1]
TESTS = ROOT / 'tests'


def parse(code):
    tokens, lex = Lexer(code).tokenize()
    assert not lex, lex
    eof = Token('EOF', '', code.count('\n') + 1, len(code.rsplit('\n', 1)[-1]) + 1)
    return Parser(tokens, eof).parse()


def compile_ir(code):
    tree, errs = parse(code)
    assert not errs, errs
    table, errs = SemanticAnalyzer().analyze(tree)
    assert not errs, errs
    gen = IntermediateCodeGenerator()
    gen.generate(tree)
    return gen


class IRTestRunner:
    """Oráculo de pruebas para cuádruplos. No participa en el compilador ni sustituye MARS."""
    def __init__(self, gen):
        self.gen = gen
        self.output = []
        self.globals = {}
        self.segments = {'': []}
        self.params = {}
        name = ''
        for q in gen.code:
            if q.op == 'func':
                name = q.arg1
                self.segments[name] = []
                self.params[name] = q.arg2.split(', ') if q.arg2 else []
            elif q.op == 'end_func':
                name = ''
            else:
                self.segments[name].append(q)
        self.steps = 0

    def run(self, name='', args=()):
        env = self.globals if not name else dict(zip(self.params[name], args))
        code = self.segments[name]
        labels = {q.result: i for i, q in enumerate(code) if q.op == 'label'}
        pending = []
        def get(x):
            if x is None: return None
            if x.startswith('"'): return py_ast.literal_eval(x)
            if x.lstrip('-')[0].isdigit(): return float(x) if '.' in x else int(x)
            return env[x] if x in env else self.globals[x]
        def put(x, v):
            if x in self.gen.types[name]: env[x] = v
            else: self.globals[x] = v
        i = 0
        while i < len(code):
            self.steps += 1
            if self.steps > 50000: raise AssertionError('Bucle no previsto en prueba IR')
            q = code[i]
            op = q.op
            if op == '=': put(q.result, get(q.arg1))
            elif op == 'itof': put(q.result, float(get(q.arg1)))
            elif op == 'neg': put(q.result, -get(q.arg1))
            elif op in ('+', '-', '*', '/', '%', '<', '>', '<=', '>=', '==', '!='):
                a, b = get(q.arg1), get(q.arg2)
                if op in ('/', '%') and b == 0: raise ZeroDivisionError('Division entre cero')
                if op == '+': value = a + b
                elif op == '-': value = a - b
                elif op == '*': value = a * b
                elif op == '/': value = int(a / b) if type(a) is type(b) is int else a / b
                elif op == '%': value = a - int(a / b) * b
                else: value = int({'<': lambda: a < b, '>': lambda: a > b, '<=': lambda: a <= b,
                    '>=': lambda: a >= b, '==': lambda: a == b, '!=': lambda: a != b}[op]())
                put(q.result, value)
            elif op == 'label': pass
            elif op == 'goto' or (op == 'if_false' and not get(q.arg1)):
                i = labels[q.result]
                continue
            elif op == 'if_false': pass
            elif op == 'param': pending.append(get(q.arg1))
            elif op == 'call':
                count = int(q.arg2)
                params = pending[-count:] if count else []
                if count: del pending[-count:]
                if q.arg1 == 'imprimir':
                    self.output.append(' '.join(str(v) for v in params))
                    ret = None
                else: ret = self.run(q.arg1, params)
                if q.result is not None: put(q.result, ret)
            elif op == 'return': return get(q.arg1)
            elif op == 'halt': return None
            else: raise AssertionError(f'Cuádruplo inesperado: {q}')
            i += 1
        if name and self.gen.return_types[name] != 'void': raise RuntimeError('Función sin retorno')


def run_ir(code):
    runner = IRTestRunner(compile_ir(code))
    runner.run()
    return runner.output


class TestCompilador(unittest.TestCase):
    def test_comentarios_tradicionales(self):
        tokens, errors = Lexer('// hola\n/* uno\n dos */ queso x = 1;').tokenize()
        self.assertFalse(errors)
        self.assertEqual((tokens[0].value, tokens[0].line, tokens[0].column), ('queso', 3, 9))

    def test_comentario_tradicional_sin_cerrar(self):
        self.assertEqual(Lexer('/* hola').tokenize()[1][0].message, 'Comentario multilínea sin cerrar')

    def test_numeros_malformados(self):
        _, errs = Lexer('1.2.3 12abc 12.').tokenize()
        self.assertEqual(len(errs), 3)
        self.assertTrue(all(e.message == 'Número mal formado' for e in errs))

    def test_escape_invalido(self):
        _, errs = Lexer(r'"hola\q"').tokenize()
        self.assertEqual(errs[0].char, r'\q')

    def test_cadena_larga_sin_cerrar(self):
        _, errs = Lexer('"' + '\\' * 10001).tokenize()
        self.assertEqual(len(errs), 1)

    def test_referencias_fase2(self):
        for p in sorted((TESTS/'referencias').glob('fase2_*.txt')):
            with self.subTest(p=p.name):
                tree, errors = parse(p.read_text(encoding='utf-8'))
                self.assertFalse(errors)
                self.assertFalse(SemanticAnalyzer().analyze(tree)[1])

    def test_precedencia(self):
        tree, _ = parse('queso a = 2 + 3 * 4;')
        expr = tree.children[0].children[0].children[0]
        self.assertEqual(expr.value, '+')
        self.assertEqual(expr.children[1].value, '*')
        self.assertEqual(run_ir('comal { servir(2+3*4, (2+3)*4, 10-3-2); }'), ['14 20 5'])

    def test_asignacion_derecha(self):
        self.assertEqual(run_ir('comal { queso a,b,c; a=b=c=8; servir(a,b,c); }'), ['8 8 8'])

    def test_modo_panico(self):
        tree, errors = parse((TESTS/'fase2/caso_error.txt').read_text(encoding='utf-8'))
        self.assertEqual(len(errors), 5)
        self.assertIn('Recuperación', tree.pretty())

    def test_else_cercano(self):
        self.assertEqual(run_ir('comal { probar(1) probar(0) servir(1); sino servir(2); }'), ['2'])

    def test_error_en_eof(self):
        _, errors = parse('comal {\n\n')
        self.assertEqual((errors[-1].line, errors[-1].column), (3, 1))

    def test_referencia_semantica_valida(self):
        self.assertTrue(compile_ir((TESTS/'referencias/fase3_valido.txt').read_text(encoding='utf-8')).code)

    def test_referencia_semantica_diez_errores(self):
        tree, _ = parse((TESTS/'referencias/fase3_error.txt').read_text(encoding='utf-8'))
        _, errors = SemanticAnalyzer().analyze(tree)
        self.assertEqual(len(errors), 10)
        self.assertEqual([e.line for e in errors], [10,16,17,18,19,20,21,22,23,24])

    def test_ambitos_y_no_cascada(self):
        tree, _ = parse('comal { queso x=1; { queso x=2; } x = (z+1)*2; }')
        table, errors = SemanticAnalyzer().analyze(tree)
        self.assertEqual(len(errors), 1)
        self.assertEqual(len([s for s in table.all_symbols if s.name == 'x']), 2)

    def test_colision_temporales_y_ambitos(self):
        self.assertEqual(run_ir('queso t1=9; comal { queso t1=1; { queso t1=2; servir(t1); } { queso t1=3; servir(t1); } servir(t1); }'), ['2','3','1'])

    def test_argumentos_con_efectos_laterales(self):
        self.assertEqual(run_ir('receta queso f(queso a, queso b){entregar a*10+b;} comal {queso x=1; servir(f(x,x=2), x++ + x, x); }'), ['12 5 3'])

    def test_llamadas_anidadas(self):
        self.assertEqual(run_ir('receta queso doble(queso n){entregar n*2;} receta queso suma(queso a, queso b){entregar a+b;} comal {servir(suma(doble(3),doble(4)));}'), ['14'])

    def test_promociones_y_cadenas(self):
        self.assertEqual(run_ir('receta loroco f(loroco x){entregar 2;} comal {loroco a=f(1); ayote b="a"+"b"; servir(a+1,b,b=="ab",b!="ab");}'), ['3.0 ab 1 0'])

    def test_cortocircuito(self):
        self.assertEqual(run_ir('comal {queso x=0; servir(0&&(x=1),1||(x=2),x, !0); }'), ['0 1 0 1'])

    def test_break_continue_y_for(self):
        self.assertEqual(run_ir('comal { queso total=0; voltear(queso i=0;i<8;i++){probar(i==2) seguir; probar(i==5) sacar; total=total+i;} servir(total); }'), ['8'])

    def test_pedir_generado(self):
        gen = compile_ir('comal { queso x; pedir(x); servir(x); }')
        self.assertIn('li $v0, 5', MipsGenerator(gen.code,gen.types,gen.return_types).generate())

    def test_limites_entero(self):
        self.assertEqual(run_ir('comal { servir(-2147483648); }'), ['-2147483648'])
        tree, _ = parse('queso a=2147483648;')
        self.assertEqual(len(SemanticAnalyzer().analyze(tree)[1]), 1)

    def test_promedio_ir(self):
        self.assertEqual(run_ir((TESTS/'caso_valido.txt').read_text(encoding='utf-8')), ['Nota 1: 8','Nota 2: 9','Nota 3: 7','Promedio: 8','Estado: Aprobado'])

    def test_recursion_ir(self):
        self.assertEqual(run_ir((TESTS/'caso_recursion.txt').read_text(encoding='utf-8')), [f'Factorial de {i} {n}' for i,n in enumerate([1,2,6,24,120],1)])

    def test_division_cero_ir(self):
        runner = IRTestRunner(compile_ir((TESTS/'caso_error_division.txt').read_text(encoding='utf-8')))
        with self.assertRaises(ZeroDivisionError): runner.run()
        self.assertEqual(runner.output, ['Antes de dividir'])

    def test_sin_return_runtime(self):
        gen = compile_ir('receta queso f(){;} comal { servir(f()); }')
        asm = MipsGenerator(gen.code,gen.types,gen.return_types).generate()
        self.assertIn('__noret_f', asm)
        with self.assertRaises(RuntimeError): IRTestRunner(gen).run()

    def test_asm_etiquetas_y_rutinas(self):
        for p in [TESTS/'caso_valido.txt', TESTS/'caso_recursion.txt', TESTS/'caso_error_division.txt', TESTS/'fase3/caso_valido.txt', TESTS/'referencias/fase2_completo.txt']:
            with self.subTest(p=p.name):
                gen=compile_ir(p.read_text(encoding='utf-8'))
                asm=MipsGenerator(gen.code,gen.types,gen.return_types).generate()
                labels=re.findall(r'^([\w.]+):',asm,re.M)
                self.assertEqual(len(labels),len(set(labels)))
                for line in asm.splitlines():
                    line=line.strip()
                    if re.match(r'(j|jal|beq|bne|bgt|beqz|bc1t|bc1f)\s',line):
                        self.assertIn(line.split()[-1],labels)
                self.assertIn('.globl main',asm)
                self.assertIn('__err_div:',asm)
                self.assertIn('__err_stack:',asm)

    def test_defensa_integral(self):
        code = (TESTS/'defensa/exito_integral.txt').read_text(encoding='utf-8')
        self.assertEqual(run_ir(code), ['Pedido aceptado', 'Pedidos: 3', 'Total: 12', 'Factorial: 120'])

    def test_profundidad_sin_traceback(self):
        cases = ['comal { servir(' + '(' * 200 + '1' + ')' * 200 + '); }',
                 'comal { servir(' + '+'.join(['1'] * 400) + '); }']
        for code in cases:
            with self.subTest(longitud=len(code)), tempfile.TemporaryDirectory() as d:
                src = Path(d)/'profundo.txt'
                src.write_text(code, encoding='utf-8')
                r = subprocess.run([sys.executable, str(ROOT/'main.py'), str(src)],
                                   capture_output=True, text=True, encoding='utf-8',
                                   env={**os.environ, 'PYTHONIOENCODING':'utf-8'}, timeout=10)
                self.assertEqual(r.returncode, 1, r.stderr)
                self.assertNotIn('Traceback', r.stderr)
                self.assertIn('[ERROR SINTÁCTICO]', r.stdout)
                self.assertFalse(src.with_suffix('.asm').exists())

    def test_defensa_errores_runtime_generados(self):
        for file, expected in [('error_recursion_infinita.txt', '__err_stack'),
                               ('error_sin_return.txt', '__noret_calcular')]:
            with self.subTest(file=file):
                gen = compile_ir((TESTS/'defensa'/file).read_text(encoding='utf-8'))
                asm = MipsGenerator(gen.code, gen.types, gen.return_types).generate()
                self.assertIn(expected, asm)

    def test_cli_bloquea_fases(self):
        for p in [TESTS/'fase1/caso_error.txt', TESTS/'fase2/caso_error.txt', TESTS/'fase3/caso_error.txt']:
            with self.subTest(p=p):
                with tempfile.TemporaryDirectory() as d:
                    src=Path(d)/'entrada.txt'; src.write_text(p.read_text(encoding='utf-8'),encoding='utf-8')
                    r=subprocess.run([sys.executable,str(ROOT/'main.py'),str(src)],capture_output=True,text=True,encoding='utf-8',env={**os.environ,'PYTHONIOENCODING':'utf-8'})
                    self.assertEqual(r.returncode,1,r.stderr)
                    self.assertFalse(src.with_suffix('.asm').exists())
                    self.assertIn('Generación de código omitida',r.stdout)


if __name__ == '__main__': unittest.main()
