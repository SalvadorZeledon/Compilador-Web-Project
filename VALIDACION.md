# Validación y auditoría de PupusaCode v0.3

## Base y alcance

Se partió del ZIP original con el lexer de PupusaCode (26 pruebas) y de las plantillas oficiales de las fases 2, 3 y 4. Se conservó el contrato `Lexer(code).tokenize() -> (tokens, errores)`, la estructura `Token(type,value,line,column)` y los nodos AST de referencia. Los ejemplos `lexico.py` y `Verificador(1).py` son material didáctico, no módulos adicionales necesarios para la ejecución.

Las referencias oficiales indican que el proyecto debe generar código intermedio de tres direcciones y ensamblador MIPS32 para MARS 4.5. No se sustituyó este objetivo por un intérprete de Python. El ejecutor de cuádruplos de `tests/test_compilador.py` se usa únicamente como oráculo de pruebas.

## Matriz de cumplimiento

| Requerimiento | Implementación / evidencia | Estado |
|---|---|---|
| Fase 1: Python, scanner propio y CLI | `src/lexer.py`, `main.py` (argparse sobre argv) | Probado |
| Tokens y posiciones, comentarios simples y multilínea, múltiples errores | `tests/test_lexer.py`, `tests/fase1/` | Probado |
| Salida de tokens y errores con etiquetas y posición | `--fase 1`, `evidencias/errores_lexicos.txt` | Probado |
| Fase 2: parser descendente recursivo, EBNF, precedencia y AST | `src/sintactico.py`, `GRAMATICA.md` | Probado |
| Cuatro casos oficiales válidos de Fase 2 | `tests/referencias/fase2_*.txt` | Los 4 pasan sintaxis y semántica |
| Modo pánico y cinco errores de diferente clase | `tests/fase2/caso_error.txt` | 5 errores, se recupera al final |
| Fase 3: símbolos, tipos, ámbitos, recursión y 6 verificaciones | `src/semantico.py`, `tests/fase3/` | Probado |
| Referencia semántica del catedrático | `tests/referencias/fase3_error.txt` | 10 errores esperados, líneas correctas |
| Caso semántico propio | `tests/fase3/caso_error.txt` | 12 errores, incluye extras |
| AST decorado y bloqueo de fases dependientes | `--ast`, `test_cli_bloquea_fases` | Probado |
| Fase 4A: cuádruplos, conversiones, saltos, nombres únicos, llamadas y recursión | `src/intermedio.py`, oráculo IR | Probado en Python |
| Fase 4B: ensamblador MIPS32 | `src/mips.py`, 3 archivos `.asm` y verificación estructural de etiquetas | Generado; pendiente ejecución real |
| Promedio, recursión y división entre cero | `tests/caso_valido.txt`, `caso_recursion.txt`, `caso_error_division.txt` | Cuádruplos comprobados; ASM generado |
| Capturas de MARS ejecutando los tres casos | Obtener en el equipo del estudiante | Pendiente |
| README, gramática, convención de llamadas | `README.md`, `GRAMATICA.md` | Incluidos; plantilla oficial separada de README no recibida |

## Pruebas efectuadas en esta copia

- Python 3.13.5: `python -m unittest discover -s tests -v` ejecutó 65 pruebas; 57 aprobadas y 8 omitidas por falta de MARS_JAR. Ninguna falló.
- Las 26 pruebas originales permanecen sin modificaciones de contenido. Las 31 nuevas pruebas en Python cubren léxico adicional, parser, semántica, cuádruplos y generación estática de MIPS.
- Sintaxis de todos los archivos Python verificada con `ast.parse(..., feature_version=(3,11))`. Falta ejecutar esta versión ampliada en el Python 3.11.4 del estudiante; la versión inicial ya fue ejecutada allí en octubre.
- Los cuatro casos oficiales de sintaxis pasan también el análisis semántico.
- Las tres salidas requeridas se comprobaron mediante un ejecutor independiente de cuádruplos para pruebas; se generaron los archivos `.asm` y se verificaron referencias de etiquetas. **Esto no es una ejecución en MARS ni certifica el ensamblador en el simulador.**
- Se incluyen salidas reales de la CLI y pruebas en `evidencias/`. No son capturas de MARS.

No se dispone de `Mars4_5.jar` en este entorno. No se generaron capturas simuladas. La validación de MARS requiere el JAR oficial y Java.

## Validación local de MARS

1. Descargar el JAR de https://github.com/dpetersanderson/MARS/releases y colocarlo en la raíz del proyecto (no subirlo a GitHub).
2. Abrir PowerShell en la raíz, activar `.venv`, comprobar Java y ejecutar:

```powershell
python --version
java -version
$env:MARS_JAR = (Resolve-Path .\Mars4_5.jar).Path
python -m unittest discover -s tests -v
```

Si las ocho pruebas de MARS se ejecutan correctamente, el resumen esperado es `Ran 65 tests ... OK` sin omisiones. Si alguna falla, conservar el mensaje exacto; no dar la fase 4 por cerrada.

### Evidencias obligatorias

Compilar cada archivo con `python main.py tests\nombre.txt --cuadruplos`. Abrir el ASM en MARS, ensamblar y ejecutar con delayed branching desactivado. Capturar la interfaz real con el panel de ejecución y el resultado. Las salidas esperadas son:

**Promedio de 3 notas (`caso_valido.asm`):**

```text
Nota 1: 8
Nota 2: 9
Nota 3: 7
Promedio: 8
Estado: Aprobado
```

**Recursión (`caso_recursion.asm`):**

```text
Factorial de 1 1
Factorial de 2 2
Factorial de 3 6
Factorial de 4 24
Factorial de 5 120
```

**División entre cero (`caso_error_division.asm`):**

```text
Antes de dividir
[ERROR DE EJECUCION] Division entre cero
```

La línea `Esto ya no se imprime` no debe aparecer. La compilación es correcta porque la división por cero en ese caso se detecta durante ejecución, no durante el análisis semántico.

### Riesgos y decisiones pendientes de confirmación

- Los tipos internos se ajustan al sistema oficial; `frijol` se conserva como alias de `int` con `verdadero/falso` 1/0. Se añadió `sinrelleno` como tipo `void`. Se aceptan alias convencionales para los casos oficiales.
- La salida MIPS con decimales, cadenas dinámicas, entrada numérica y los otros casos de runtime se implementó, pero requiere la prueba real indicada. Los textos ASCII son preferibles para las evidencias hasta comprobar caracteres extendidos.
- No se añadieron advertencias de flujo ni optimizaciones opcionales. No se pretende construir un compilador de producción; el parser protege el análisis ante anidamiento excesivo y limita el AST a 120 niveles. No se garantiza profundidad sintáctica ilimitada.
- Las instrucciones de fase 3 y 4 mencionan `main.py` proporcionado pero no venía en los ZIP; se integró un punto de entrada propio. Tampoco se recibió la plantilla separada de README, por lo que se documentó siguiendo el contenido de los enunciados.
- El proyecto ampliado se entrega sin `.git` ni `.venv`: debe copiarse sobre una rama del repositorio original para conservar el historial. No se han realizado commits ni push en GitHub desde este entorno.

## Revisión adicional según la rúbrica de seis páginas

- Se incorporó `tests/defensa/exito_integral.txt` con funciones, if/else, while, for y recursión en un solo programa, más su ASM y salida de compilación. El oráculo IR comprobó la salida; la prueba MARS está pendiente.
- Se incorporaron `tests/defensa/error_recursion_infinita.txt` y `error_sin_return.txt` y su ASM. Se prueban junto al caso obligatorio de división por cero. La ausencia de return en un camino se detecta en ejecución, tal como requiere la rúbrica.
- Se reprodujeron dos `RecursionError` de Python en v0.2: paréntesis muy anidados y cadenas largas de operadores binarios. Se incorporó recuperación controlada de profundidad en el parser, una comprobación iterativa del AST (120 niveles) y pruebas CLI sin traceback. No se afirma que todos los programas posibles estén libres de defectos.
- `tests/capturas/` reserva la ubicación pedida para las tres capturas reales (aún pendientes). `DEFENSA.md` contiene comandos, salidas esperadas, guía de estudio y verificación.
- No se implementaron optimizaciones nuevas: los extras solo se habilitan al alcanzar 25/35 en funcionamiento. Los extras de float y string y las verificaciones semánticas adicionales existentes siguen sujetos a validación y evaluación del docente; no se presupone una puntuación.
- La rúbrica pide Python 3.8 o superior. Se mantiene 3.11.4 como versión objetivo local. No se ha ejecutado la batería en 3.8.
- No hay revisión previa según la rúbrica. La evaluación, la modificación en vivo, las preguntas individuales y las evidencias reales están pendientes. No se han hecho commits ni push.
