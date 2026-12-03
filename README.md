# PupusaCode v0.3

PupusaCode es un lenguaje académico con sintaxis de estilo C y vocabulario inspirado en la cocina salvadoreña. Nació a partir de las plantillas del curso de compiladores. Usa `queso` para declarar enteros, `voltear` para escribir un ciclo `for` y `receta` para declarar funciones.

El compilador en Python analiza el código, genera cuádruplos y los traduce a ensamblador MIPS32. La terminal y la consola web comparten el mismo compilador. La web usa React y Vite para el editor, FastAPI para recibir el código y MARS 4.5 para ejecutar el ensamblador.

## Instalación y uso (Windows / VS Code)

### Consola web (React y FastAPI)

Para desarrollo local, instala Python 3.11 o posterior y Node.js 20.19+ o 22.12+. Desde la raíz, abre PowerShell para iniciar la API:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
.\.venv\Scripts\python.exe -m uvicorn backend.app:app --host 127.0.0.1 --port 8000
```

En otra terminal, desde la raíz:

```powershell
cd frontend
npm.cmd ci
npm.cmd run dev
```

Abre la URL local que indica Vite (normalmente `http://localhost:5173`). **Compilar** muestra el ensamblador MIPS32 o los diagnósticos con línea y columna. **Ejecutar** compila y corre ese mismo ensamblador en MARS. Verás lo que imprime `servir` en **Salida del programa** y el código MIPS32 debajo. Si tu programa usa `pedir`, puedes responder con **Enter** mientras se ejecuta. También puedes preparar un valor por línea antes de ejecutar.

Para habilitar **Ejecutar**, instala Java y coloca `Mars4_5.jar` en la raíz según las instrucciones de MARS más abajo. También puedes configurar las rutas con las variables `MARS_JAVA` y `MARS_JAR` antes de iniciar FastAPI. Vite reenvía `/api/compilar` y `/api/ejecutar` a FastAPI. La documentación de la API está en `http://127.0.0.1:8000/docs`.

#### Qué ofrece la consola web

**Cargar archivo** abre un `.pup` o `.txt` en UTF-8 en el editor, con un máximo de 50 000 caracteres. Puedes editarlo y luego pulsar **Compilar** o **Ejecutar**. Si necesitas recuperar el texto anterior, pulsa **Ctrl+Z** en el editor.

- **Editor PupusaCode.** CodeMirror distingue palabras reservadas, tipos, funciones, literales, operadores y comentarios. El editor guarda el borrador en el navegador y lo recupera al recargar o volver de la documentación.
- **Diagnósticos navegables.** Al activar un error con el ratón o el teclado, el cursor salta a la línea y columna indicadas y se resalta la línea.
- **Resultados separados.** La salida del programa y el ensamblador aparecen con un efecto de escritura. El MIPS32 distingue instrucciones, registros, etiquetas, directivas, cadenas, números y comentarios. Su panel sigue el texto mientras se escribe y te cede el desplazamiento cuando interactúas con él.
- **Inspector de compilación.** **Ver fases** muestra tokens con ubicación, el árbol sintáctico en texto con tipos, la tabla de símbolos y los cuádruplos. Puedes consultar las fases alcanzadas incluso si hay errores. El diálogo conserva su tamaño al cambiar de vista y permite desplazar los resultados en su interior.
- **Documentación del lenguaje.** La página `/documentacion/` cuenta el origen del proyecto y presenta ejemplos de PupusaCode seguidos de sus equivalentes en C. Cubre variables, arreglos, operadores, ciclos, funciones, entrada, salida y un programa integral. **Probar en la consola** carga el ejemplo y su entrada de prueba cuando corresponde. **Volver a mi borrador** recupera tu código personal.
- **Navegación y diseño.** La consola y la guía comparten logotipo, favicon y paleta. El encabezado de la guía queda fijo al desplazarte. Su índice lleva a cada sección con desplazamiento suave. El diseño se adapta al tamaño de la pantalla y los efectos ajustan su movimiento según la preferencia del navegador.

FastAPI ejecuta el ensamblador generado en un proceso de MARS. Las ejecuciones sin entrada o con entrada preparada tienen un límite de ocho segundos. La sesión interactiva usa el WebSocket `/api/interactivo` y permite hasta dos minutos para responder. Ambas modalidades limitan la salida a 64 KiB. Los endpoints HTTP aceptan `incluir_fases: true` para devolver los datos del inspector.

### Compilador de terminal

Se recomienda Python 3.11.4, la versión usada en la fase inicial. Desde la raíz del proyecto, en PowerShell:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python --version
```

En VS Code, seleccionar `.venv\Scripts\python.exe` con **Python: Select Interpreter**. No es necesario instalar paquetes; `requirements.txt` solo documenta esa decisión. Si la activación está bloqueada, puede ejecutarse directamente `.\.venv\Scripts\python.exe main.py tests\caso_valido.txt`.

Compilar el programa (por defecto ejecuta las cuatro fases):

```powershell
python main.py tests\caso_valido.txt
python main.py tests\caso_valido.txt --tokens --ast --cuadruplos --asm
```

| Opción | Función |
|---|---|
| `--fase 1` | Solo léxico; imprime los tokens y errores en orden. |
| `--fase 2` | Léxico y sintáctico; imprime el AST si es válido. |
| `--fase 3` | También semántico y tabla de símbolos. |
| `--tokens` | Muestra tokens durante la compilación. |
| `--ast` | Muestra AST decorado con tipos tras análisis semántico. |
| `--cuadruplos` | Muestra tabla de cuádruplos además del código de tres direcciones. |
| `--asm` | Imprime ensamblador además de guardarlo. |
| `--solo-ir` | En fase 4, termina tras generar código intermedio. |
| `--salida ruta.asm` | Permite elegir otro archivo de salida; por defecto, junto al fuente. |

Entrada: `.txt` o `.pup`, codificación UTF-8 (se admite BOM). Si dos archivos tienen el mismo nombre base, como `ejemplos/programa_valido.txt` y `.pup`, por defecto compartirán destino `.asm`; usar `--salida` para conservar ambas salidas. No se genera ni actualiza ensamblador si existen errores anteriores; un `.asm` antiguo, si existe, no se elimina automáticamente. Código de salida: `0` éxito, `1` errores de análisis, `2` error de archivo/argumentos.

## Ejemplo de PupusaCode

```text
anotar: Una receta que calcula el costo de un pedido.
receta queso cobrar(queso cantidad, queso precio) {
    entregar cantidad * precio;
}
comal {
    queso total = cobrar(3, 2);
    probar (total >= 6) servir("Total:", total);
    sino servir("Pedido pequeño");
}
```

La salida esperada al ejecutar el ensamblador es `Total: 6`.

| PupusaCode | Significado | Tipo interno |
|---|---|---|
| `queso` | entero de 32 bits | int |
| `loroco` | decimal de doble precisión | float |
| `ayote` | cadena | string |
| `frijol` | alias entero, usado como booleano | int |
| `sinrelleno` | función sin valor de retorno | void |
| `verdadero`, `falso` | 1 y 0 | int |
| `probar`, `sino` | if, else | — |
| `cocinar`, `voltear` | while, for | — |
| `receta`, `entregar` | declaración de función, return | — |
| `comal` | función principal, sin parámetros | void main |
| `servir` | salida variádica, alias de imprimir | void |
| `pedir` | entrada a variable numérica existente | — |
| `sacar`, `seguir` | break, continue | — |

También se reconocen `int`, `float`, `string`, `void`, `if`, `else`, `while`, `for`, `return`, `break`, `continue` y la sintaxis convencional de funciones; `imprimir` es una función predefinida. Son alias de compatibilidad con los casos oficiales, no reemplazos del estilo propio de PupusaCode. `frijol` no es un tipo booleano separado: comparte las reglas de `int` para ajustarse al sistema de tipos oficial.

### Arreglos de enteros

`queso pedidos[3];` declara un arreglo de tamaño fijo con tres posiciones inicializadas en cero. El tamaño es un entero literal de 1 a 4096. Puedes declararlo en el ámbito global o dentro de un bloque. Cada llamada a una función reserva su propio almacenamiento para sus arreglos locales.

```text
comal {
    queso pedidos[3], total = 0;
    pedidos[0] = 5;
    pedidos[1] = 3;
    pedidos[2] = 4;
    voltear (queso i = 0; i < 3; i++) {
        total = total + pedidos[i];
    }
    servir("Total de pupusas:", total);
}
```

La salida es `Total de pupusas: 12`. Los índices empiezan en cero y pueden ser expresiones enteras, como `pedidos[i + 1]`. Un acceso fuera de rango al leer o escribir muestra un diagnóstico y termina el programa. La [gramática](GRAMATICA.md) describe la declaración y el acceso por índice.

## Fase 1 — Analizador léxico

`src/lexer.py` reconoce palabras reservadas, identificadores ASCII, enteros, decimales, strings, operadores y delimitadores. Conserva tipo, lexema, línea y columna. Se usa `re` con patrones ordenados: decimales antes que enteros y operadores compuestos antes que los simples. Se reconoce primero la forma de un identificador y se consulta `KEYWORD_MAP` para palabras reservadas exactas.

Se ignoran espacios y ambos estilos de comentarios:

```text
anotar: comentario simple
anotar{ comentario de varias líneas }
// comentario compatible con los ejemplos del profesor
/* comentario de varias líneas */
```

El scanner acumula errores sin abortar, incluyendo caracteres inválidos, números mal formados, cadenas o comentarios sin cerrar y escapes inválidos. Los comentarios multilínea no se anidan. Las líneas y columnas empiezan en 1; una tabulación ocupa una posición de carácter.

```powershell
python main.py tests\fase1\caso_valido.txt --fase 1
python main.py tests\fase1\caso_error.txt --fase 1
```

Ejemplo de salida: `[TOKEN] Tipo: PR_QUESO | Lexema: 'queso' | Posición: [Línea 1, Col 1]`.

## Fase 2 — Analizador sintáctico

`src/sintactico.py` implementa descenso recursivo, con un método por regla y como máximo dos tokens de anticipación. Construye un AST con la ubicación del token de origen. Se admiten declaraciones múltiples, asignaciones encadenadas, bloques, if/else, while, for con partes opcionales, funciones tipadas, parámetros, llamadas anidadas, retornos con o sin valor y sentencias vacías. Los operadores lógicos, incremento/decremento, `sacar`, `seguir` y `pedir` amplían el conjunto obligatorio.

La gramática EBNF, tabla de precedencia, asociatividad y recuperación en modo pánico se documentan en `GRAMATICA.md`. Cuando falta un delimitador o aparece una expresión inválida, se registra el error y se busca un punto de sincronización.

```powershell
python main.py tests\fase2\caso_valido.txt --fase 2
python main.py tests\fase2\caso_error.txt --fase 2
```

Ejemplo de AST para `queso x = 2 + 3 * 4;`:

```text
Programa
└── Declaracion: int
    └── Variable: x
        └── OpBinaria: +
            ├── Entero: 2
            └── OpBinaria: *
                ├── Entero: 3
                └── Entero: 4
```

## Fase 3 — Análisis semántico

`src/semantico.py` recorre el AST, mantiene una pila de ámbitos y conserva un historial de símbolos incluso después de cerrar un ámbito. Cada símbolo registra nombre, categoría, tipo, ámbito y línea; las funciones incluyen la firma de sus parámetros. Las variables se buscan del ámbito interno al global. Se permiten nombres iguales en ámbitos diferentes (ocultamiento), pero no duplicados en el mismo. El cuerpo exterior de la función comparte el ámbito de sus parámetros; los bloques internos y cada `for` crean ámbitos adicionales. Las funciones se registran antes de analizar su cuerpo, lo que permite la recursión, pero las llamadas hacia funciones aún no declaradas son errores.

### Reglas de tipos

| Operación | Resultado / restricción |
|---|---|
| `int + - * / int` | int; división truncada hacia cero |
| Operación aritmética entre int y float | float; promoción int a float |
| `float + - * / float` | float |
| `string + string` | string |
| Comparación numérica | int (0 o 1) |
| `string == string`, `string != string` | int |
| `string` con otro operador aritmético/relacional | Error |
| Asignación | mismo tipo o int → float; las demás combinaciones son error |
| Menos unario | numérico |
| `%` | ambos operandos int |
| `&&`, `||`, `!` | numéricos; resultado int; cortocircuito |
| `++`, `--` | variable numérica; devuelve valor anterior |
| Condiciones | int o float; 0 es falso |
| `void` | solo retorno de función; no usable como valor |

### Verificaciones implementadas

Se comprueban las seis verificaciones obligatorias: nombres no declarados, redeclaración, asignación incompatible, operación incompatible, cantidad de argumentos y retorno con/sin valor de acuerdo con el tipo. Además: condiciones numéricas, tipos de argumentos, uso de void en una expresión, compatibilidad del tipo de retorno, categoría de símbolo, uso de break/continue fuera de ciclos, retorno fuera de función, auto-inicialización directa y rango de literales. Una expresión errónea se marca `error` para evitar cascadas. Se decora cada expresión con su tipo calculado. No se realiza análisis de flujo para advertencias de variables no usadas; tampoco se exige estáticamente que todos los caminos de una función retornen, porque el enunciado establece una comprobación de ejecución para ese caso.

```powershell
python main.py tests\fase3\caso_valido.txt --fase 3 --ast
python main.py tests\fase3\caso_error.txt --fase 3
```

Ejemplo: `[ERROR SEMÁNTICO] Variable 'cantidad' no declarada en Posición: [Línea 17, Col 22]`.

## Fase 4 — Generación de código intermedio y MIPS32

### Parte A: código de tres direcciones

`src/intermedio.py` traduce el AST decorado a cuádruplos `(op, arg1, arg2, result)`; usa temporales `t1`, `t2`, etc. y etiquetas `L1`, `L2`, etc. Se inserta `itof` en las promociones a float. Los nombres de variables se vinculan al símbolo resuelto en semántica; cuando coinciden con otro símbolo o con un temporal, se renombra con sufijos como `cantidad.1`. Se conserva el valor de operandos/argumentos antes de evaluar otros que podrían modificarlos; los argumentos se evalúan de izquierda a derecha y se emiten juntos antes de `call`. Esto permite llamadas anidadas y evita mezclas de parámetros. Las declaraciones sin inicializador se inicializan con 0, 0.0 o cadena vacía.

| Cuádruplo (op) | Significado |
|---|---|
| `=` | Copia/asignación |
| `+`, `-`, `*`, `/`, `%` | Operación binaria |
| `<`, `>`, `<=`, `>=`, `==`, `!=` | Comparación que produce 0 o 1 |
| `neg` | Negación numérica |
| `itof` | Conversión implícita de int a float |
| `label`, `goto`, `if_false` | Etiquetas y saltos |
| `param`, `call`, `return` | Argumentos, llamada y retorno |
| `func`, `end_func`, `halt` | Delimitación de función y fin de programa |
| `read` | Entrada numérica (extensión de PupusaCode) |
| `array_init`, `array_load`, `array_store` | Inicialización, lectura y escritura de arreglos de enteros |

Los operadores lógicos se traducen con saltos para cortocircuito; los incrementos y decrementos se traducen a operaciones y asignaciones. Se emite primero el código global, luego `call main, 0` si existe la función principal, después `halt` y finalmente los cuerpos de funciones.

Ejemplo conceptual de `queso total = 2 + 3 * 4;`:

```text
0: t1 = 3 * 4
1: t2 = 2 + t1
2: total = t2
3: halt
```

Cada operación genera un temporal. Se pueden introducir copias adicionales para mantener el orden de evaluación con efectos laterales.

### Parte B: ensamblador MIPS

`src/mips.py` reutiliza la convención de llamadas y las rutinas de apoyo de la plantilla. Los globales se almacenan en `.data` (`g_nombre`), las cadenas fijas mediante `.asciiz` y los valores escalares locales en ranuras de 8 bytes dentro del registro de activación. Los arreglos reservan 4 bytes por entero y se alinean a 8 bytes. Cada cuádruplo aparece como comentario antes de las instrucciones correspondientes. Las lecturas y escrituras de arreglos verifican el índice. La división y el módulo enteros verifican el divisor. La rutina de error imprime el mensaje y termina el programa.

Los casos automatizados de MARS cubren la ejecución de enteros y decimales, la concatenación y comparación de cadenas, la entrada numérica, la recursión y los arreglos locales y globales. MARS puede señalar desbordamientos aritméticos de 32 bits como excepciones de ejecución. Para las demostraciones se usan entradas y salidas de texto ASCII.

### Convención de llamadas

El llamador coloca los argumentos en la pila, en orden, reservando 8 bytes por cada uno. `jal f_nombre` guarda la dirección de retorno en `$ra`. La función salva `$ra` y `$fp`, fija su nuevo `$fp` y reserva los locales y temporales. Cada invocación tiene su propio registro de activación, incluso si es recursiva.

```text
Direcciones mayores
  $fp + 16 + 8*(n-1-k) : parámetro k de n
  $fp + 8              : $ra guardado
  $fp + 0              : $fp anterior
  $fp - 8              : local/temporal 0
  $fp - 16             : local/temporal 1
  ...
Direcciones menores
```

El retorno entero o la dirección de una cadena se entrega en `$v0`; un decimal en `$f0`. El epílogo `__ret_nombre` restaura los registros y ejecuta `jr $ra`; el llamador libera los argumentos. Se utilizan etiquetas separadas para evitar colisiones con nombres de funciones. El runtime incluye límite de 1000 llamadas anidadas y error por ausencia de retorno en una función no void.

### Ejecutar en MARS 4.5

Descargar `Mars4_5.jar` del repositorio oficial: https://github.com/dpetersanderson/MARS/releases . Java debe estar instalado (`java -version`). Colocar el JAR en la raíz del proyecto o usar su ruta completa. MARS es una herramienta externa de ejecución, no una dependencia del compilador Python.

```powershell
python main.py tests\caso_valido.txt --cuadruplos
java -jar Mars4_5.jar nc tests\caso_valido.asm
python main.py tests\caso_recursion.txt
java -jar Mars4_5.jar nc tests\caso_recursion.asm
python main.py tests\caso_error_division.txt
java -jar Mars4_5.jar nc tests\caso_error_division.asm
```

En la interfaz gráfica abrir cada `.asm`, usar **Assemble** y **Run**, con *Delayed branching* desactivado (configuración habitual). Guardar capturas reales de las tres ejecuciones en `tests/capturas/`. Ver `VALIDACION.md` para las salidas esperadas y las pruebas automatizadas del simulador.

## Organización

```text
PupusaCode/
  src/                   # compilador compartido
    compilador.py        # coordina las fases a partir de código fuente
    lexer.py
    sintactico.py
    semantico.py
    intermedio.py
    mips.py
  backend/               # API FastAPI, integración con MARS y pruebas
  frontend/              # React, Vite, CodeMirror y documentación web
    documentacion/       # entrada de la guía
    public/              # logotipo y favicon
    src/
    tests/
  ejemplos/              # ejemplos originales .txt y .pup
  tests/
    fase1/               # casos léxicos
    fase2/               # casos sintácticos
    fase3/               # casos semánticos
    referencias/         # casos de los enunciados
    caso_valido.txt      # promedio, entrega final
    caso_recursion.txt
    caso_error_division.txt
    caso_error.txt       # caso léxico de entrega
    test_lexer.py
    test_compilador.py
    test_compilar_texto.py
    test_arreglos.py
    test_mars.py
  main.py
  GRAMATICA.md
  README.md
  VALIDACION.md
  requirements.txt
  .gitignore
```

## Pruebas

Desde la raíz, ejecuta la suite de Python. Para incluir MARS, configura `MARS_JAR` y confirma que el comando `java` está disponible.

```powershell
$env:MARS_JAR = (Resolve-Path .\Mars4_5.jar).Path
python -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m unittest backend.test_ejecucion backend.test_fases -v
```

Desde `frontend/`, usa `node --test` para comprobar el borrador, las ubicaciones de diagnósticos y el resaltado de PupusaCode y MIPS32. `npm.cmd run build` genera la consola y la documentación en `frontend/dist/`. [VALIDACION.md](VALIDACION.md) conserva los casos y evidencias de la entrega académica.

## Defensa y rúbrica final

Ver `DEFENSA.md` para el recorrido por las cuatro fases con un mismo programa, los errores de ejecución requeridos, la guía de estudio y el ensayo de modificaciones. Los ejemplos originales de `tests/` se conservan. Los casos de `tests/defensa/` son material adicional para la presentación. Para evitar un traceback por profundidad extrema, el parser detecta anidamiento excesivo y limita el AST a 120 niveles; las demás fases se omiten si existe ese error.
