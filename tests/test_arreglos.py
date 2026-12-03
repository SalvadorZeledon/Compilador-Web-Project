import unittest

from src.compilador import compilar


class TestArreglos(unittest.TestCase):
    def test_declaracion_acceso_asignacion_y_ciclo(self):
        resultado = compilar('''comal {
            queso pedidos[3], total = 0;
            pedidos[0] = 5;
            voltear (queso i = 0; i < 3; i++) total = total + pedidos[i];
            servir(total);
        }''')
        self.assertFalse(resultado.errores)
        self.assertIn('int[3]', [s.type for s in resultado.tabla.all_symbols])
        self.assertTrue({'array_init', 'array_load', 'array_store'} <= {q.op for q in resultado.quads})
        self.assertIn('__err_index:', resultado.asm)

    def test_rechaza_dimensiones_tipos_e_indices_invalidos(self):
        casos = [
            ('queso a[0];', 'entre 1 y'),
            ('queso a[4097];', 'entre 1 y'),
            ('queso a[3.5];', 'tamaño entero literal'),
            ('loroco a[3];', 'arreglos de enteros'),
            ('queso a[2]; servir(a[1.5]);', 'índice debe ser entero'),
            ('queso a[2]; a[0] = "texto";', 'elemento debe ser entero'),
            ('queso a; servir(a[0]);', 'no es un arreglo'),
            ('queso a[2]; servir(a);', 'requiere un índice'),
            ('queso a[2]; a = 1;', 'requiere un índice'),
        ]
        for codigo, mensaje in casos:
            with self.subTest(codigo=codigo):
                resultado = compilar('comal { ' + codigo + ' }')
                self.assertIsNone(resultado.asm)
                self.assertTrue(any(mensaje in e.message for e in resultado.errores), resultado.errores)
