import unittest

from src.lexer import Lexer


class TestPupusaCodeLexer(unittest.TestCase):

    # ==========================================================
    # FUNCIONES AUXILIARES
    # ==========================================================

    def analizar_sin_errores(self, code: str):
        """
        Ejecuta el lexer y verifica que no existan errores léxicos.
        Retorna la lista de tokens.
        """
        tokens, errors = Lexer(code).tokenize()

        self.assertEqual(
            errors,
            [],
            msg=f"Se encontraron errores inesperados: {errors}"
        )

        return tokens

    def obtener_tipos(self, code: str):
        """
        Retorna únicamente los tipos de tokens generados.
        """
        tokens = self.analizar_sin_errores(code)

        return [
            token.type
            for token in tokens
        ]

    # ==========================================================
    # 1. PALABRAS RESERVADAS
    # ==========================================================

    def test_todas_las_palabras_reservadas(self):

        code = (
            "queso loroco ayote frijol "
            "verdadero falso "
            "probar sino "
            "cocinar voltear sacar seguir "
            "receta entregar "
            "servir pedir "
            "comal"
        )

        types = self.obtener_tipos(code)

        self.assertEqual(
            types,
            [
                "PR_QUESO",
                "PR_LOROCO",
                "PR_AYOTE",
                "PR_FRIJOL",
                "PR_VERDADERO",
                "PR_FALSO",
                "PR_PROBAR",
                "PR_SINO",
                "PR_COCINAR",
                "PR_VOLTEAR",
                "PR_SACAR",
                "PR_SEGUIR",
                "PR_RECETA",
                "PR_ENTREGAR",
                "PR_SERVIR",
                "PR_PEDIR",
                "PR_COMAL",
            ]
        )

    # ==========================================================
    # 2. PALABRA RESERVADA VS IDENTIFICADOR
    # ==========================================================

    def test_palabra_reservada_vs_identificador(self):

        code = (
            "queso quesito "
            "probar probador "
            "servir servidor"
        )

        types = self.obtener_tipos(code)

        self.assertEqual(
            types,
            [
                "PR_QUESO",
                "ID",
                "PR_PROBAR",
                "ID",
                "PR_SERVIR",
                "ID",
            ]
        )

    # ==========================================================
    # 3. CASE SENSITIVE
    # ==========================================================

    def test_case_sensitive(self):

        code = "queso Queso QUESO"

        types = self.obtener_tipos(code)

        self.assertEqual(
            types,
            [
                "PR_QUESO",
                "ID",
                "ID",
            ]
        )

    # ==========================================================
    # 4. IDENTIFICADORES VÁLIDOS
    # ==========================================================

    def test_identificadores_validos(self):

        code = (
            "edad "
            "_cantidad "
            "precio_total "
            "cliente1 "
            "cantidadPupusas"
        )

        types = self.obtener_tipos(code)

        self.assertEqual(
            types,
            ["ID"] * 5
        )

    # ==========================================================
    # 5. ENTEROS
    # ==========================================================

    def test_enteros(self):

        code = "0 25 100 99999"

        types = self.obtener_tipos(code)

        self.assertEqual(
            types,
            [
                "INT_LITERAL",
                "INT_LITERAL",
                "INT_LITERAL",
                "INT_LITERAL",
            ]
        )

    # ==========================================================
    # 6. DECIMALES
    # ==========================================================

    def test_decimales(self):

        code = "1.25 0.50 999.001"

        tokens = self.analizar_sin_errores(code)

        self.assertEqual(
            [token.type for token in tokens],
            [
                "FLOAT_LITERAL",
                "FLOAT_LITERAL",
                "FLOAT_LITERAL",
            ]
        )

        self.assertEqual(
            tokens[0].value,
            "1.25"
        )

    # ==========================================================
    # 7. FLOAT TIENE PRIORIDAD SOBRE INT
    # ==========================================================

    def test_float_no_se_divide_en_enteros(self):

        tokens = self.analizar_sin_errores(
            "loroco precio = 12.50;"
        )

        values = [
            (token.type, token.value)
            for token in tokens
        ]

        self.assertIn(
            ("FLOAT_LITERAL", "12.50"),
            values
        )

        self.assertNotIn(
            ("INT_LITERAL", "12"),
            values
        )

    # ==========================================================
    # 8. STRINGS
    # ==========================================================

    def test_strings_validos(self):

        code = (
            r'"" '
            r'"Hola" '
            r'"Pedido de pupusas" '
            r'"Hola \"USO\""'
        )

        types = self.obtener_tipos(code)

        self.assertEqual(
            types,
            [
                "STRING_LITERAL",
                "STRING_LITERAL",
                "STRING_LITERAL",
                "STRING_LITERAL",
            ]
        )

    # ==========================================================
    # 9. OPERADORES ARITMÉTICOS
    # ==========================================================

    def test_operadores_aritmeticos(self):

        code = "+ - * / %"

        types = self.obtener_tipos(code)

        self.assertEqual(
            types,
            [
                "OP_SUMA",
                "OP_RESTA",
                "OP_MULT",
                "OP_DIV",
                "OP_MOD",
            ]
        )

    # ==========================================================
    # 10. OPERADORES RELACIONALES
    # ==========================================================

    def test_operadores_relacionales(self):

        code = "== != >= <= > < ="

        types = self.obtener_tipos(code)

        self.assertEqual(
            types,
            [
                "OP_IGUAL",
                "OP_DIFERENTE",
                "OP_MAYOR_IGUAL",
                "OP_MENOR_IGUAL",
                "OP_MAYOR",
                "OP_MENOR",
                "OP_ASSIGN",
            ]
        )

    # ==========================================================
    # 11. OPERADORES LÓGICOS
    # ==========================================================

    def test_operadores_logicos(self):

        code = "&& || !"

        types = self.obtener_tipos(code)

        self.assertEqual(
            types,
            [
                "OP_AND",
                "OP_OR",
                "OP_NOT",
            ]
        )

    # ==========================================================
    # 12. INCREMENTO Y DECREMENTO
    # ==========================================================

    def test_incremento_decremento(self):

        code = "contador++; contador--;"

        types = self.obtener_tipos(code)

        self.assertIn(
            "OP_INCREMENTO",
            types
        )

        self.assertIn(
            "OP_DECREMENTO",
            types
        )

    # ==========================================================
    # 13. MAXIMAL MUNCH
    # ==========================================================

    def test_maximal_munch(self):

        code = (
            "a++>=b--!=c;"
        )

        types = self.obtener_tipos(code)

        self.assertEqual(
            types,
            [
                "ID",
                "OP_INCREMENTO",
                "OP_MAYOR_IGUAL",
                "ID",
                "OP_DECREMENTO",
                "OP_DIFERENTE",
                "ID",
                "PUNTO_COMA",
            ]
        )

    # ==========================================================
    # 14. DELIMITADORES
    # ==========================================================

    def test_delimitadores(self):

        code = "( ) { } ; ,"

        types = self.obtener_tipos(code)

        self.assertEqual(
            types,
            [
                "PARENTESIS_IZQ",
                "PARENTESIS_DER",
                "LLAVE_IZQ",
                "LLAVE_DER",
                "PUNTO_COMA",
                "COMA",
            ]
        )

    # ==========================================================
    # 15. ESPACIOS, TABULACIONES Y SALTOS
    # ==========================================================

    def test_espacios_se_ignoran(self):

        code = (
            "queso\t  cantidad\r\n"
            "= \t3;"
        )

        types = self.obtener_tipos(code)

        self.assertEqual(
            types,
            [
                "PR_QUESO",
                "ID",
                "OP_ASSIGN",
                "INT_LITERAL",
                "PUNTO_COMA",
            ]
        )

    # ==========================================================
    # 16. LÍNEA Y COLUMNA
    # ==========================================================

    def test_linea_y_columna(self):

        code = "  queso total = 25;"

        tokens = self.analizar_sin_errores(code)

        result = [
            (
                token.value,
                token.line,
                token.column
            )
            for token in tokens
        ]

        self.assertEqual(
            result,
            [
                ("queso", 1, 3),
                ("total", 1, 9),
                ("=", 1, 15),
                ("25", 1, 17),
                (";", 1, 19),
            ]
        )

    # ==========================================================
    # 17. COMENTARIO DE UNA LÍNEA
    # ==========================================================

    def test_comentario_simple(self):

        code = (
            "queso x = 1; "
            "anotar: @ >= && esto se ignora\n"
            "servir(x);"
        )

        tokens = self.analizar_sin_errores(code)

        types = [
            token.type
            for token in tokens
        ]

        self.assertEqual(
            types,
            [
                "PR_QUESO",
                "ID",
                "OP_ASSIGN",
                "INT_LITERAL",
                "PUNTO_COMA",
                "PR_SERVIR",
                "PARENTESIS_IZQ",
                "ID",
                "PARENTESIS_DER",
                "PUNTO_COMA",
            ]
        )

    # ==========================================================
    # 18. COMENTARIO MULTILÍNEA
    # ==========================================================

    def test_comentario_multilinea(self):

        code = """queso x = 1;

anotar{
Esto es un comentario.
Puede contener @, $, >= y cualquier texto.
Nada de esto genera tokens.
}

servir(x);"""

        tokens = self.analizar_sin_errores(code)

        types = [
            token.type
            for token in tokens
        ]

        self.assertEqual(
            types,
            [
                "PR_QUESO",
                "ID",
                "OP_ASSIGN",
                "INT_LITERAL",
                "PUNTO_COMA",
                "PR_SERVIR",
                "PARENTESIS_IZQ",
                "ID",
                "PARENTESIS_DER",
                "PUNTO_COMA",
            ]
        )

    # ==========================================================
    # 19. COMENTARIO MULTILÍNEA ACTUALIZA LÍNEA
    # ==========================================================

    def test_comentario_multilinea_actualiza_linea(self):

        code = """anotar{
uno
dos
}
queso x = 1;"""

        tokens = self.analizar_sin_errores(code)

        self.assertEqual(
            tokens[0].type,
            "PR_QUESO"
        )

        self.assertEqual(
            tokens[0].line,
            5
        )

        self.assertEqual(
            tokens[0].column,
            1
        )

    # ==========================================================
    # 20. COMENTARIO MULTILÍNEA SIN CERRAR
    # ==========================================================

    def test_comentario_sin_cerrar(self):

        code = """queso x = 1;
anotar{
Este comentario nunca termina"""

        tokens, errors = Lexer(code).tokenize()

        self.assertEqual(
            len(errors),
            1
        )

        self.assertEqual(
            errors[0].message,
            "Comentario multilínea sin cerrar"
        )

        self.assertEqual(
            errors[0].line,
            2
        )

        self.assertEqual(
            errors[0].column,
            1
        )

        self.assertIn(
            "PR_QUESO",
            [
                token.type
                for token in tokens
            ]
        )

    # ==========================================================
    # 21. STRING SIN CERRAR
    # ==========================================================

    def test_string_sin_cerrar(self):

        code = (
            'servir("Pedido pendiente);\n'
            'queso cantidad = 3;'
        )

        tokens, errors = Lexer(code).tokenize()

        self.assertEqual(
            len(errors),
            1
        )

        self.assertEqual(
            errors[0].message,
            "Cadena de texto sin cerrar"
        )

        self.assertEqual(
            errors[0].line,
            1
        )

        # El lexer debe continuar en la siguiente línea.
        self.assertIn(
            "PR_QUESO",
            [
                token.type
                for token in tokens
            ]
        )

    # ==========================================================
    # 22. MÚLTIPLES ERRORES
    # ==========================================================

    def test_multiples_errores(self):

        code = """queso x = 1@;
loroco precio = 1.25$;
ayote nombre = "USO";"""

        tokens, errors = Lexer(code).tokenize()

        self.assertEqual(
            len(errors),
            2
        )

        self.assertEqual(
            [
                error.char
                for error in errors
            ],
            [
                "@",
                "$",
            ]
        )

        self.assertEqual(
            [
                error.line
                for error in errors
            ],
            [
                1,
                2,
            ]
        )

        # Comprueba que continuó procesando hasta la línea 3.
        self.assertIn(
            "PR_AYOTE",
            [
                token.type
                for token in tokens
            ]
        )

    # ==========================================================
    # 23. CARÁCTER FUERA DEL ALFABETO
    # ==========================================================

    def test_caracter_no_reconocido(self):

        code = "queso cantidad = 3@;"

        tokens, errors = Lexer(code).tokenize()

        self.assertEqual(
            len(errors),
            1
        )

        self.assertEqual(
            errors[0].char,
            "@"
        )

        self.assertEqual(
            errors[0].message,
            "Carácter no reconocido"
        )

    # ==========================================================
    # 24. IDENTIFICADORES ASCII
    # ==========================================================

    def test_identificador_con_enie_produce_error(self):

        code = "queso niño = 1;"

        tokens, errors = Lexer(code).tokenize()

        self.assertEqual(
            len(errors),
            1
        )

        self.assertEqual(
            errors[0].char,
            "ñ"
        )

    # ==========================================================
    # 25. MARCADOR DE COMENTARIO DENTRO DE STRING
    # ==========================================================

    def test_anotar_dentro_de_string_no_es_comentario(self):

        code = (
            'servir("anotar: esto sigue siendo texto");'
        )

        tokens = self.analizar_sin_errores(code)

        strings = [
            token
            for token in tokens
            if token.type == "STRING_LITERAL"
        ]

        self.assertEqual(
            len(strings),
            1
        )

        self.assertIn(
            "anotar:",
            strings[0].value
        )

    # ==========================================================
    # 26. PROGRAMA COMPLETO
    # ==========================================================

    def test_programa_completo(self):

        code = """anotar: Programa de prueba

comal {

    queso cantidad = 3;
    loroco precio = 1.25;
    ayote cliente = "USO";
    frijol disponible = verdadero;

    probar (cantidad >= 3 && disponible == verdadero) {

        loroco total = cantidad * precio;

        servir("Pedido aceptado");
        servir(total);

    } sino {

        servir("Pedido rechazado");
    }

    queso contador = 0;

    cocinar (contador < cantidad) {
        servir(contador);
        contador++;
    }
}"""

        tokens, errors = Lexer(code).tokenize()

        self.assertEqual(
            errors,
            []
        )

        # Para este ejemplo exacto esperamos 81 tokens.
        self.assertEqual(
            len(tokens),
            81
        )

        self.assertEqual(
            tokens[0].type,
            "PR_COMAL"
        )

        self.assertEqual(
            tokens[-1].type,
            "LLAVE_DER"
        )


if __name__ == "__main__":
    unittest.main()