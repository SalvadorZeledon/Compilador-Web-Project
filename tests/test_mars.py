"""Ejecuta ensamblador real si el usuario proporciona MARS_JAR."""
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from src.mips import MipsGenerator
from test_compilador import compile_ir, TESTS

JAR = os.environ.get('MARS_JAR')


@unittest.skipUnless(JAR, 'MARS_JAR no configurado: falta validar en el simulador real')
class TestMARS(unittest.TestCase):
    def execute(self, source, input_text=''):
        jar = Path(JAR).resolve()
        self.assertTrue(jar.is_file(), f'No se encontró {jar}')
        gen = compile_ir(source)
        asm = MipsGenerator(gen.code,gen.types,gen.return_types).generate()
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder)/'programa.asm'
            target.write_text(asm,encoding='utf-8')
            result = subprocess.run(['java','-jar',str(jar),'nc','ae1','se2',str(target)],
                                    input=input_text,capture_output=True,text=True,timeout=30,encoding='utf-8',errors='replace')
            self.assertEqual(result.returncode,0,result.stdout+'\n'+result.stderr)
            return result.stdout.strip().splitlines()

    def test_promedio(self):
        self.assertEqual(self.execute((TESTS/'caso_valido.txt').read_text(encoding='utf-8')),
                         ['Nota 1: 8','Nota 2: 9','Nota 3: 7','Promedio: 8','Estado: Aprobado'])

    def test_recursion(self):
        self.assertEqual(self.execute((TESTS/'caso_recursion.txt').read_text(encoding='utf-8')),
                         [f'Factorial de {i} {n}' for i,n in enumerate([1,2,6,24,120],1)])

    def test_division_cero(self):
        self.assertEqual(self.execute((TESTS/'caso_error_division.txt').read_text(encoding='utf-8')),
                         ['Antes de dividir','[ERROR DE EJECUCION] Division entre cero'])

    def test_extras_float_string(self):
        self.assertEqual(self.execute('comal {loroco x=3; ayote s="a"+"b"; servir(x/2, s, s=="ab");}'), ['1.5 ab 1'])

    def test_entrada_entera(self):
        self.assertEqual(self.execute('comal {queso n; pedir(n); servir(n+1);}', '4\n'), ['5'])

    def test_sin_return(self):
        self.assertEqual(self.execute((TESTS/'defensa/error_sin_return.txt').read_text(encoding='utf-8')),
                         ["[ERROR DE EJECUCION] La funcion 'calcular' termino sin retornar un valor"])

    def test_limite_llamadas(self):
        self.assertEqual(self.execute((TESTS/'defensa/error_recursion_infinita.txt').read_text(encoding='utf-8')),
                         ['[ERROR DE EJECUCION] Desbordamiento de pila: mas de 1000 llamadas anidadas'])

    def test_defensa_integral(self):
        self.assertEqual(self.execute((TESTS/'defensa/exito_integral.txt').read_text(encoding='utf-8')),
                         ['Pedido aceptado', 'Pedidos: 3', 'Total: 12', 'Factorial: 120'])
