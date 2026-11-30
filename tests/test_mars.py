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

    def test_arreglos_locales_globales_y_recursion(self):
        codigo = '''
        queso pedidos[3];
        receta queso acumular(queso n) {
            queso local[2];
            local[0] = n;
            probar (n > 0) {
                queso anterior = acumular(n - 1);
                entregar local[0] + anterior;
            }
            entregar local[1];
        }
        comal {
            queso i = 0;
            pedidos[i] = (i = 1);
            pedidos[2] = acumular(3);
            queso total = 0;
            voltear (queso j = 0; j < 3; j++) total = total + pedidos[j];
            servir(pedidos[0], pedidos[1], total);
        }'''
        self.assertEqual(self.execute(codigo), ['1 0 7'])

    def test_arreglo_indice_fuera_de_rango(self):
        for codigo in ('servir(a[-1]);', 'queso i = 2; a[i] = 7;'):
            with self.subTest(codigo=codigo):
                self.assertEqual(
                    self.execute('comal { queso a[2]; ' + codigo + ' servir("Despues"); }'),
                    ['[ERROR DE EJECUCION] Indice de arreglo fuera de rango'],
                )

    def test_arreglos_con_marco_mayor_que_un_inmediato_mips(self):
        codigo = '''comal {
            queso a[4096], b[4096], c[4096], x = 9;
            a[4095] = 1;
            b[4095] = 2;
            c[4095] = 3;
            servir(a[4095], b[4095], c[4095], x);
        }'''
        self.assertEqual(self.execute(codigo), ['1 2 3 9'])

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
