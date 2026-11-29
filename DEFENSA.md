# Preparación de la defensa — PupusaCode v0.3

Guía basada en la rúbrica final (6 páginas). No es una certificación de ejecución ni una presentación ya realizada.

## 1. Prioridades de evaluación

| Bloque | Puntos | Preparación |
|---|---:|---|
| Presentación grupal | 20 | Recorrer todas las fases con un programa, ejecutar éxito y errores, justificar diseño |
| Preguntas individuales | 25 | Código (10), teoría aplicada (8), cambio en vivo (7) |
| Funcionamiento grupal | 35 | Léxico 3, sintaxis 7, semántica 8, IR 7, MIPS 10 |
| Código y documentación | 20 | Restricciones 4, legibilidad 5, plantillas 4, pruebas 3, README 4 |

Extras hasta 10, solo si funcionamiento llega a 25/35; nota máxima 100. Si un integrante obtiene menos de 10/25 en preguntas, se reduce a la mitad su nota de funcionamiento y documentación. El profesor entregará uno o dos programas nuevos durante la defensa. No existe revisión previa según la rúbrica.

## 2. Ensayo del recorrido completo

Desde la raíz, con Python 3.11 y MARS configurados, usar siempre el mismo archivo:

```powershell
python main.py tests\defensa\exito_integral.txt --fase 1 --tokens
python main.py tests\defensa\exito_integral.txt --fase 2 --ast
python main.py tests\defensa\exito_integral.txt --fase 3 --ast
python main.py tests\defensa\exito_integral.txt --fase 4 --cuadruplos --asm
java -jar Mars4_5.jar nc tests\defensa\exito_integral.asm
```

El programa define funciones, una variable global, if/else, while, for y recursión. Salida esperada, comprobada en el oráculo de cuádruplos, pendiente de verificación MARS:

```text
Pedido aceptado
Pedidos: 3
Total: 12
Factorial: 120
```

Explicar en cada paso: lexema y tipo de token; precedencia en AST; tipo de cada expresión y ámbitos; temporales y etiquetas; traducción a registros y memoria; salida real en MARS.

## 3. Errores que se deben mostrar

Ejecutar los siguientes comandos. Los tres primeros deben terminar con errores controlados y no generar ensamblador nuevo:

```powershell
python main.py tests\fase1\caso_error.txt --tokens
python main.py tests\fase2\caso_error.txt --ast
python main.py tests\fase3\caso_error.txt --ast
```

Esperados: 3 errores léxicos; 5 sintácticos; 12 semánticos que incluyen las 6 categorías obligatorias (nombre no declarado, redeclaración, asignación y operación incompatibles, aridad y retorno con/sin valor). Mostrar la ubicación y explicar por qué no se continúa a una fase dependiente.

Los siguientes casos sí compilan: el fallo ocurre al ejecutar el ASM. Usar MARS con delayed branching desactivado.

```powershell
python main.py tests\caso_error_division.txt
java -jar Mars4_5.jar nc tests\caso_error_division.asm
python main.py tests\defensa\error_recursion_infinita.txt
java -jar Mars4_5.jar nc tests\defensa\error_recursion_infinita.asm
python main.py tests\defensa\error_sin_return.txt
java -jar Mars4_5.jar nc tests\defensa\error_sin_return.asm
```

Mensajes esperados (pendientes de ejecución real):

```text
[ERROR DE EJECUCION] Division entre cero
[ERROR DE EJECUCION] Desbordamiento de pila: mas de 1000 llamadas anidadas
[ERROR DE EJECUCION] La funcion 'calcular' termino sin retornar un valor
```

Cada caso se ejecuta por separado porque el runtime termina el programa al detectar el error.

## 4. Preguntas y cambio individual en vivo

Todos los integrantes deben poder ubicar estas funciones, explicar sus instrucciones y hacer una modificación propia:

| Módulo | Ubicación | Conceptos a dominar |
|---|---|---|
| `src/lexer.py` | `KEYWORD_MAP`, `TOKEN_SPECIFICATION`, `tokenize` | Prioridad, regex, maximal munch, posición, recuperación |
| `src/sintactico.py` | `parse`, `sequence`, `synchronize`, `assignment`, `binary_level`, `if_statement` | Descenso recursivo, EBNF, precedencia, AST y modo pánico |
| `src/semantico.py` | `SymbolTable`, `visit_Declaracion`, `visit_Funcion`, `visit_Asignacion`, `visit_Llamada`, `visit_Return` | Ámbitos, ocultamiento, tipos, firma, propagación de error |
| `src/intermedio.py` | `generate`, `new_temp`, `convert`, `stmt_If`, `stmt_While`, `stmt_For`, `call` | Cuádruplos, saltos, conversiones, temporales, orden de argumentos |
| `src/mips.py` | `segment`, `prologue`, `epilogue`, `translate`, `binary`, `call`, `runtime` | Registros, memoria, stack frame, retorno, syscalls |
| `main.py` | `analyze_file`, `main` | Integración, bloqueo de fases, opciones CLI |

Practicar en una rama de ensayo, nunca directamente sobre main. Ejercicios: cambiar un mensaje léxico y actualizar su prueba; añadir un alias de tipo coordinando `KEYWORD_MAP` y `TYPES`; explicar cómo se introduciría un operador en lexer, precedencia, tipos, IR y MIPS. No confundir reconocer un token nuevo con implementar su significado en todas las fases.

## 5. Lista de verificación real

- [ ] `python -m unittest discover -s tests -v` en Python 3.11.4 con MARS_JAR configurado; 65 pruebas sin fallos ni omisiones.
- [ ] Ejecutar en MARS promedio, recursión, división entre cero y guardar tres capturas reales en `tests/capturas/`.
- [ ] Ejecutar el programa integral y los otros dos errores de ejecución.
- [ ] Inventar al menos dos programas nuevos por integrante y verificar salida/errores; incluir combinaciones no ensayadas.
- [ ] Ensayar todas las opciones de la CLI y el recorrido de la sección 2.
- [ ] Revisar README y GRAMATICA; explicar el registro de activación.
- [ ] Cada integrante realiza un cambio pequeño y vuelve a probar.
- [ ] Confirmar que el repositorio contiene fuentes, pruebas y documentación; no subir `.venv` ni el JAR.
- [ ] Confirmar fecha de entrega. La rúbrica penaliza 10 puntos por día hasta 3 días, después no recibe.

No inventar evidencia de MARS ni afirmar que los extras están acreditados. La ejecución del simulador y la defensa siguen pendientes.
