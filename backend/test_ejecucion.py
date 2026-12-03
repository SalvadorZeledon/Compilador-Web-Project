import unittest
from unittest.mock import patch

from backend.app import SolicitudEjecucion, ejecutar_codigo
from backend.mars import Ejecucion


class TestEjecucionWeb(unittest.TestCase):
    @patch('backend.app.ejecutar_mips')
    def test_ejecuta_el_mismo_ensamblador_que_devuelve(self, ejecutar):
        ejecutar.return_value = Ejecucion('Total: 10\n')
        resultado = ejecutar_codigo(SolicitudEjecucion(
            codigo='comal { servir("Total:", 5 * 2); }',
            entrada='4',
        ))
        self.assertIn('.text', resultado.ensamblador)
        self.assertEqual(resultado.salida, 'Total: 10\n')
        self.assertEqual(resultado.errores, [])
        ejecutar.assert_called_once_with(resultado.ensamblador, '4')

    @patch('backend.app.ejecutar_mips')
    def test_no_ejecuta_si_hay_errores_de_compilacion(self, ejecutar):
        resultado = ejecutar_codigo(SolicitudEjecucion(codigo='comal { servir(1) }'))
        self.assertEqual(resultado.errores[0].fase, 'Sintáctico')
        self.assertIsNone(resultado.salida)
        ejecutar.assert_not_called()
