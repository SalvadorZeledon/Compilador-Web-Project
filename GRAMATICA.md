# Gramática de PupusaCode — v0.3 (EBNF)

Las cadenas entre comillas son terminales. `[ X ]` es opcional y `{ X }` significa cero o más repeticiones; `|` indica alternativas. Los tokens provienen de `src/lexer.py`. Las palabras inglesas se conservan como alias para aceptar los casos de referencia del catedrático; los ejemplos propios utilizan la forma temática.

## Léxico

- `ID = [A-Za-z_][A-Za-z0-9_]*` excepto palabras reservadas, con distinción de mayúsculas/minúsculas.
- `INT_LITERAL = [0-9]+`; `FLOAT_LITERAL = [0-9]+\.[0-9]+`. Los signos se analizan por separado. No se admite notación científica.
- `STRING_LITERAL`: comillas dobles, sin saltos de línea literales. Escapes `\n`, `\t`, `\r`, `\"`, `\\`.
- Comentarios `anotar:` o `//` hasta fin de línea; `anotar{ ... }` o `/* ... */`, sin anidamiento. Espacios, tabuladores y saltos de línea se descartan.

## Programa, declaraciones y funciones

```ebnf
programa       = { funcion | declaracion | sentencia }, EOF ;
funcion        = [ "receta" ], tipo_retorno, ID, "(", [ parametros ], ")", bloque
               | "comal", [ "(", ")" ], bloque ;
parametros     = parametro, { ",", parametro } ;
parametro      = tipo, ID ;
tipo_retorno   = tipo | "sinrelleno" | "void" ;
tipo           = "queso" | "loroco" | "ayote" | "frijol"
               | "int" | "float" | "string" ;
declaracion    = decl_sin_punto_coma, ";" ;
decl_sin_punto_coma = tipo, variable, { ",", variable } ;
variable       = ID, [ "=", expresion | "[", INT_LITERAL, "]" ] ;
bloque         = "{", { declaracion | sentencia }, "}" ;
```

Las funciones solo se declaran en el nivel global. `comal { ... }` o `comal() { ... }` se representan como `void main()` sin parámetros. Las declaraciones de función convencionales y las declaraciones de variables comparten un prefijo: el parser utiliza hasta dos tokens de anticipación para distinguir `tipo ID (` de una declaración de variables.

Los arreglos admiten elementos de tipo entero y un tamaño literal de 1 a 4096. Se inicializan con ceros al ejecutar su declaración. Sus índices empiezan en cero. Un acceso fuera de rango detiene el programa con un diagnóstico.

## Sentencias y resolución de `sino`

Para evitar ambigüedad en el *dangling else*, se distinguen las sentencias cerradas (todos los condicionales que permiten un `sino` ya están resueltos) de las abiertas. El parser implementa la regla equivalente de asociar `sino` al `probar` más cercano que aún no tenga rama alternativa. `if`, `while` y `for` admiten una sentencia sin llaves; las declaraciones como cuerpo de control requieren llaves.

```ebnf
sentencia      = cerrada | abierta ;
cerrada        = simple | bloque
               | kw_if, "(", expresion, ")", cerrada, kw_else, cerrada
               | kw_while, "(", expresion, ")", cerrada
               | kw_for, cabecera_for, cerrada ;
abierta        = kw_if, "(", expresion, ")", sentencia
               | kw_if, "(", expresion, ")", cerrada, kw_else, abierta
               | kw_while, "(", expresion, ")", abierta
               | kw_for, cabecera_for, abierta ;
kw_if          = "probar" | "if" ;
kw_else        = "sino" | "else" ;
kw_while       = "cocinar" | "while" ;
kw_for         = "voltear" | "for" ;
cabecera_for   = "(", [ decl_sin_punto_coma | expresion ], ";",
                 [ expresion ], ";", [ expresion ], ")" ;
simple         = ( "entregar" | "return" ), [ expresion ], ";"
               | ( "sacar" | "break" | "seguir" | "continue" ), ";"
               | "pedir", "(", ID, ")", ";"
               | expresion, ";" | ";" ;
```

## Expresiones

```ebnf
expresion      = asignacion ;
asignacion     = or_logico, [ "=", asignacion ] ;
or_logico      = and_logico, { "||", and_logico } ;
and_logico     = igualdad, { "&&", igualdad } ;
igualdad       = relacional, { ( "==" | "!=" ), relacional } ;
relacional     = aditiva, { ( "<" | ">" | "<=" | ">=" ), aditiva } ;
aditiva        = multiplicativa, { ( "+" | "-" ), multiplicativa } ;
multiplicativa = unaria, { ( "*" | "/" | "%" ), unaria } ;
unaria         = ( "-" | "!" ), unaria | postfija ;
postfija       = primaria, [ "++" | "--" ] ;
primaria       = INT_LITERAL | FLOAT_LITERAL | STRING_LITERAL
               | "verdadero" | "falso"
               | ID, [ "(", [ argumentos ], ")" | "[", expresion, "]" ]
               | "servir", "(", [ argumentos ], ")"
               | "(", expresion, ")" ;
argumentos     = expresion, { ",", expresion } ;
```

El lado izquierdo de `=` admite un identificador o un acceso a un elemento del arreglo. El operando de `++` o `--` debe ser un identificador escalar. Se permiten paréntesis alrededor de un identificador. Las llamadas son a funciones por nombre, sin funciones de orden superior.

| De menor a mayor precedencia | Asociatividad |
|---|---|
| `=` | Derecha |
| `||` | Izquierda |
| `&&` | Izquierda |
| `==`, `!=` | Izquierda |
| `<`, `>`, `<=`, `>=` | Izquierda |
| `+`, `-` | Izquierda |
| `*`, `/`, `%` | Izquierda |
| `-`, `!` (unarios) | Derecha |
| `++`, `--` (postfijos) | Una aplicación |
| Literales, identificadores, llamadas, paréntesis | Primarios |

No existe recursión por la izquierda: cada nivel de operadores binarios usa repetición iterativa; la asignación y los unarios utilizan recursión a la derecha.

## Recuperación de errores (modo pánico)

Cada regla lanza `ParseError` cuando encuentra un token inesperado o faltante. El nivel de secuencia (global o bloque) almacena el error, y `synchronize()` descarta tokens hasta encontrar `;`, `}`, el inicio de otra sentencia/declaración o `EOF`. No consume la llave de cierre de un bloque válido. Si la regla no avanzó, se fuerza progreso; esto evita bucles infinitos. Un `sino` sin condicional se reporta expresamente. Para `;` y `)` faltantes se señala el final del último token consumido, siguiendo la plantilla. Para EOF se usa la posición real del final del texto desde `main.py`.

El AST contiene `kind`, `value`, `children`, `line`, `column` y, tras la fase 3, `type` para las expresiones. El análisis semántico se omite si hubo errores anteriores.

## Protección de profundidad

Se detecta el anidamiento que excede la capacidad recursiva del parser y se reporta un error sintáctico con posición. Un recorrido iterativo comprueba además que el AST no exceda 120 niveles, evitando que los análisis posteriores fallen por profundidad extrema. En estos casos se cancela la compilación; el modo pánico continúa aplicándose a errores sintácticos ordinarios.
