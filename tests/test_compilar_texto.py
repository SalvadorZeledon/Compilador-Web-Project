import unittest
from pathlib import Path

from src.compilador import compilar


class TestCompilarTexto(unittest.TestCase):
    def test_genera_el_mismo_ensamblador_del_ejemplo(self):
        ejemplo = Path(__file__).with_name('caso_valido.txt')
        resultado = compilar(ejemplo.read_text(encoding='utf-8'))
        self.assertEqual(resultado.asm, ejemplo.with_suffix('.asm').read_text(encoding='utf-8'))
        self.assertFalse(resultado.errores)

    def test_error_con_ubicacion_detiene_la_compilacion(self):
        resultado = compilar('comal {\n    queso pedido = 2\n}')
        self.assertEqual(resultado.fase, 2)
        self.assertEqual(resultado.errores[0].line, 2)
        self.assertEqual(resultado.errores[0].column, 21)
        self.assertIsNone(resultado.asm)

    def test_puede_detenerse_antes_del_ensamblador(self):
        resultado = compilar('comal {}', solo_ir=True)
        self.assertTrue(resultado.quads)
        self.assertIsNone(resultado.asm)
