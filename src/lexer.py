"""
MÓDULO: lexer.py
PROYECTO: PupusaCode
FASE 1: Analizador Léxico
"""

import re
from typing import List, NamedTuple, Tuple


class Token(NamedTuple):
    """Representa un token reconocido por el analizador léxico."""
    type: str
    value: str
    line: int
    column: int


class LexicalError(NamedTuple):
    """Representa un error encontrado durante el análisis léxico."""
    message: str
    char: str
    line: int
    column: int


class Lexer:
    """
    Analizador léxico de PupusaCode.

    Convierte el código fuente en:
    - una lista de tokens válidos;
    - una lista de errores léxicos.
    """

    # ==========================================================
    # PALABRAS RESERVADAS DE PUPUSACODE
    # ==========================================================

    KEYWORD_MAP = {
        # Tipos de datos
        "queso": "PR_QUESO",
        "loroco": "PR_LOROCO",
        "ayote": "PR_AYOTE",
        "frijol": "PR_FRIJOL",
        "sinrelleno": "PR_SINRELLENO",
        # Alias para los casos de referencia del catedrático.
        **{w: "PR_" + w.upper() for w in ("int", "float", "string", "void", "if", "else", "while", "for", "return", "break", "continue")},

        # Booleanos
        "verdadero": "PR_VERDADERO",
        "falso": "PR_FALSO",

        # Condicionales
        "probar": "PR_PROBAR",
        "sino": "PR_SINO",

        # Ciclos
        "cocinar": "PR_COCINAR",
        "voltear": "PR_VOLTEAR",
        "sacar": "PR_SACAR",
        "seguir": "PR_SEGUIR",

        # Funciones
        "receta": "PR_RECETA",
        "entregar": "PR_ENTREGAR",

        # Entrada / salida
        "servir": "PR_SERVIR",
        "pedir": "PR_PEDIR",

        # Programa principal
        "comal": "PR_COMAL",
    }

    # ==========================================================
    # ESPECIFICACIÓN DE TOKENS
    # ==========================================================

    TOKEN_SPECIFICATION = [

        # ------------------------------------------------------
        # COMENTARIOS
        # ------------------------------------------------------

        # Comentario multilínea correctamente cerrado.
        ("COMMENT_MULTI", r"(?:anotar\{[\s\S]*?\}|/\*[\s\S]*?\*/)"),

        # Detecta un comentario multilínea que llegó hasta el
        # final del archivo sin encontrar su llave de cierre.
        ("UNTERMINATED_COMMENT", r"(?:anotar\{|/\*)[\s\S]*\Z"),

        # Comentario de una sola línea.
        ("COMMENT_SINGLE", r"(?:anotar:|//)[^\r\n]*"),

        # ------------------------------------------------------
        # ESPACIOS Y SALTOS DE LÍNEA
        # ------------------------------------------------------

        ("NEWLINE", r"\n"),
        ("SKIP", r"[ \t\r]+"),

        # ------------------------------------------------------
        # LITERALES
        # ------------------------------------------------------

        # Números mal formados (el lenguaje no admite notación científica).
        ("MALFORMED_NUMBER", r"(?:[0-9]+(?:\.[0-9]+)?[A-Za-z_][A-Za-z_0-9]*|[0-9]+\.[0-9]+\.[0-9.]*|[0-9]+\.(?![0-9]))"),

        # Debe aparecer antes que INT_LITERAL.
        ("FLOAT_LITERAL", r"[0-9]+\.[0-9]+"),

        ("INT_LITERAL", r"[0-9]+"),

        # Cadena correctamente cerrada.
        # Permite secuencias escapadas como \" o \n.
        ("STRING_LITERAL", r'"(?:\\.|[^"\\\n])*"'),

        # Cadena que comenzó con " pero llegó al final
        # de la línea/archivo sin cerrarse.
        ("UNTERMINATED_STRING", r'"(?:\\[^\n]|[^"\\\n])*(?:\\)?(?=\n|\Z)'),

        # ------------------------------------------------------
        # IDENTIFICADORES
        # ------------------------------------------------------

        ("ID", r"[A-Za-z_][A-Za-z0-9_]*"),

        # ------------------------------------------------------
        # OPERADORES DE DOS CARACTERES
        # Deben aparecer antes que sus versiones simples.
        # ------------------------------------------------------

        ("OP_IGUAL", r"=="),
        ("OP_DIFERENTE", r"!="),
        ("OP_MAYOR_IGUAL", r">="),
        ("OP_MENOR_IGUAL", r"<="),

        ("OP_INCREMENTO", r"\+\+"),
        ("OP_DECREMENTO", r"--"),

        ("OP_AND", r"&&"),
        ("OP_OR", r"\|\|"),

        # ------------------------------------------------------
        # OPERADORES DE UN CARACTER
        # ------------------------------------------------------

        ("OP_ASSIGN", r"="),

        ("OP_MAYOR", r">"),
        ("OP_MENOR", r"<"),

        ("OP_SUMA", r"\+"),
        ("OP_RESTA", r"-"),
        ("OP_MULT", r"\*"),
        ("OP_DIV", r"/"),
        ("OP_MOD", r"%"),

        ("OP_NOT", r"!"),

        # ------------------------------------------------------
        # DELIMITADORES
        # ------------------------------------------------------

        ("PARENTESIS_IZQ", r"\("),
        ("PARENTESIS_DER", r"\)"),

        ("LLAVE_IZQ", r"\{"),
        ("LLAVE_DER", r"\}"),
        ("CORCHETE_IZQ", r"\["),
        ("CORCHETE_DER", r"\]"),

        ("PUNTO_COMA", r";"),
        ("COMA", r","),

        # ------------------------------------------------------
        # ERROR LÉXICO
        # ------------------------------------------------------

        # Debe quedar siempre al final.
        ("MISMATCH", r"."),
    ]

    # ==========================================================
    # CONSTRUCTOR
    # ==========================================================

    def __init__(self, code: str):
        self.code = code.replace("\r\n", "\n").replace("\r", "\n")

        token_regex = "|".join(
            f"(?P<{token_name}>{pattern})"
            for token_name, pattern in self.TOKEN_SPECIFICATION
        )

        self.regex = re.compile(token_regex)

    # ==========================================================
    # ANALIZADOR LÉXICO
    # ==========================================================

    def tokenize(self) -> Tuple[List[Token], List[LexicalError]]:
        """
        Recorre el código fuente y devuelve:

        - lista de tokens válidos;
        - lista de errores léxicos.
        """

        tokens: List[Token] = []
        errors: List[LexicalError] = []

        line_num = 1
        line_start = 0

        for match in self.regex.finditer(self.code):

            kind = match.lastgroup
            value = match.group()
            position = match.start()

            column = position - line_start + 1

            # --------------------------------------------------
            # SALTO DE LÍNEA
            # --------------------------------------------------

            if kind == "NEWLINE":
                line_num += 1
                line_start = match.end()
                continue

            # --------------------------------------------------
            # ESPACIOS
            # --------------------------------------------------

            if kind == "SKIP":
                continue

            # --------------------------------------------------
            # COMENTARIO DE UNA LÍNEA
            # --------------------------------------------------

            if kind == "COMMENT_SINGLE":
                continue

            # --------------------------------------------------
            # COMENTARIO MULTILÍNEA SIN CERRAR
            # --------------------------------------------------

            if kind == "UNTERMINATED_COMMENT":
                errors.append(
                    LexicalError(
                        "Comentario multilínea sin cerrar",
                        value,
                        line_num,
                        column,
                    )
                )
                continue

            # --------------------------------------------------
            # COMENTARIO MULTILÍNEA
            # --------------------------------------------------

            if kind == "COMMENT_MULTI":

                newline_count = value.count("\n")

                if newline_count:
                    line_num += newline_count

                    # Actualizamos dónde comenzó la última línea
                    # dentro del comentario.
                    line_start = (
                        match.start()
                        + value.rfind("\n")
                        + 1
                    )

                continue

            # --------------------------------------------------
            # IDENTIFICADORES Y PALABRAS RESERVADAS
            # --------------------------------------------------

            if kind == "ID":

                token_type = self.KEYWORD_MAP.get(
                    value,
                    "ID"
                )

                tokens.append(
                    Token(
                        token_type,
                        value,
                        line_num,
                        column
                    )
                )

                continue

            # --------------------------------------------------
            # STRING SIN CERRAR
            # --------------------------------------------------

            if kind == "UNTERMINATED_STRING":

                errors.append(
                    LexicalError(
                        "Cadena de texto sin cerrar",
                        value,
                        line_num,
                        column,
                    )
                )

                continue

            if kind == "MALFORMED_NUMBER":
                errors.append(LexicalError("Número mal formado", value, line_num, column))
                continue

            if kind == "STRING_LITERAL":
                invalid = next((m for m in re.finditer(r"\\(.)", value) if m[1] not in 'ntr"\\'), None)
                if invalid:
                    errors.append(LexicalError("Secuencia de escape no reconocida", invalid.group(), line_num, column + invalid.start()))
                    continue

            # --------------------------------------------------
            # CARÁCTER DESCONOCIDO
            # --------------------------------------------------

            if kind == "MISMATCH":

                errors.append(
                    LexicalError(
                        "Carácter no reconocido",
                        value,
                        line_num,
                        column,
                    )
                )

                continue

            # --------------------------------------------------
            # TOKEN VÁLIDO
            # --------------------------------------------------

            tokens.append(
                Token(
                    kind,
                    value,
                    line_num,
                    column
                )
            )

        return tokens, errors
