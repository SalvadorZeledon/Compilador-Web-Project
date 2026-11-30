import unittest
from unittest.mock import patch

from backend.app import Solicitud, SolicitudEjecucion, compilar_codigo, ejecutar_codigo
from backend.mars import Ejecucion


class TestFasesWeb(unittest.TestCase):
    codigo = 'comal { queso cantidad = 5; servir(cantidad); }'

    def test_compilacion_incluye_los_cuatro_resultados(self):
        resultado = compilar_codigo(Solicitud(codigo=self.codigo, incluir_fases=True))
        self.assertFalse(resultado.errores)
        self.assertIn('PR_QUESO', [token.tipo for token in resultado.fases.tokens])
        self.assertIn('cantidad', resultado.fases.ast)
        self.assertIn('cantidad', [simbolo.nombre for simbolo in resultado.fases.simbolos])
        self.assertIn('halt', [cuadruplo.operacion for cuadruplo in resultado.fases.cuadruplos])

    def test_error_sintactico_solo_permite_consultar_tokens(self):
        resultado = compilar_codigo(Solicitud(codigo='comal { servir(1) }', incluir_fases=True))
        self.assertEqual(resultado.errores[0].fase, 'Sintáctico')
        self.assertIn('PR_SERVIR', [token.tipo for token in resultado.fases.tokens])
        self.assertIsNone(resultado.fases.ast)
        self.assertIsNone(resultado.fases.simbolos)
        self.assertIsNone(resultado.fases.cuadruplos)

    def test_error_semantico_aun_muestra_el_arbol_y_los_simbolos(self):
        resultado = compilar_codigo(Solicitud(codigo='comal { servir(desconocida); }', incluir_fases=True))
        self.assertEqual(resultado.errores[0].fase, 'Semántico')
        self.assertIn('desconocida', resultado.fases.ast)
        self.assertIn('main', [simbolo.nombre for simbolo in resultado.fases.simbolos])
        self.assertIsNone(resultado.fases.cuadruplos)

    @patch('backend.app.ejecutar_mips', return_value=Ejecucion('5\n'))
    def test_ejecucion_conserva_los_resultados_del_compilador(self, ejecutar):
        peticion = SolicitudEjecucion(codigo=self.codigo, incluir_fases=True)
        resultado = ejecutar_codigo(peticion)
        self.assertEqual(resultado.fases, compilar_codigo(peticion).fases)
        self.assertEqual(resultado.salida, '5\n')
        ejecutar.assert_called_once()
