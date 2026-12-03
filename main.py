"""PupusaCode: integración de las cuatro fases del compilador."""
import argparse
from pathlib import Path
from src.compilador import compilar
from src.lexer import Token
from src.semantico import format_table
from src.intermedio import format_code, format_quads


def location(item):
    return f'[Línea {item.line}, Col {item.column}]'


def analyze_file(path: Path, args) -> int:
    if path.suffix.lower() not in ('.txt', '.pup') or not path.is_file():
        print(f'Error: se esperaba un archivo existente .txt o .pup: {path}')
        return 2
    try:
        code = path.read_text(encoding='utf-8-sig')
    except (OSError, UnicodeError) as exc:
        print(f'Error de lectura: {exc}')
        return 2
    resultado = compilar(code, args.fase, args.solo_ir)
    print('=== ANÁLISIS LÉXICO ===')
    tokens = resultado.tokens
    errors = resultado.errores if resultado.fase == 1 else []
    for item in sorted([*tokens, *errors], key=lambda x: (x.line, x.column)):
        if isinstance(item, Token):
            if args.tokens or args.fase == 1:
                print(f'[TOKEN] Tipo: {item.type:<20} | Lexema: {item.value!r} | Posición: {location(item)}')
        else:
            print(f'[ERROR LÉXICO] {item.message} {item.char!r} en Posición: {location(item)}')
    print(f'Tokens reconocidos: {len(tokens)}\nErrores léxicos: {len(errors)}')
    if errors:
        print('Análisis sintáctico omitido: corrija primero los errores léxicos.')
        if args.fase >= 3:
            print('Análisis semántico omitido: corrija primero los errores anteriores.')
        if args.fase >= 4:
            print('Generación de código omitida; ningún .asm fue actualizado.')
        return 1
    if args.fase == 1:
        print('Resultado: ANÁLISIS LÉXICO EXITOSO')
        return 0

    print('\n=== ANÁLISIS SINTÁCTICO ===')
    ast = resultado.ast
    errors = resultado.errores if resultado.fase == 2 else []
    for e in errors:
        print(f'[ERROR SINTÁCTICO] {e.message} en Posición: {location(e)}')
    print(f'Errores sintácticos: {len(errors)}')
    if errors:
        if args.fase >= 3:
            print('Análisis semántico omitido: corrija primero los errores anteriores.')
        if args.fase >= 4:
            print('Generación de código omitida; ningún .asm fue actualizado.')
        return 1
    print('Análisis sintáctico completado sin errores.')
    if args.fase == 2:
        print(ast.pretty())
        print('Resultado: ANÁLISIS SINTÁCTICO EXITOSO')
        return 0

    print('\n=== ANÁLISIS SEMÁNTICO ===')
    table = resultado.tabla
    errors = resultado.errores if resultado.fase == 3 else []
    for e in errors:
        print(f'[ERROR SEMÁNTICO] {e.message} en Posición: {location(e)}')
    if not errors:
        print('Análisis semántico completado sin errores.')
    print('\n=== TABLA DE SÍMBOLOS ===')
    print(format_table(table))
    print(f'Errores semánticos: {len(errors)}')
    if errors:
        if args.fase == 4:
            print('Generación de código omitida; ningún .asm fue actualizado.')
        print(f'Resultado: {len(errors)} error(es) encontrados')
        return 1
    if args.ast:
        print('\n=== AST DECORADO ===')
        print(ast.pretty())
    if args.fase == 3:
        print('Resultado: ANÁLISIS SEMÁNTICO EXITOSO')
        return 0

    print('\n=== CÓDIGO INTERMEDIO (TRES DIRECCIONES) ===')
    quads = resultado.quads
    print(format_code(quads))
    if args.cuadruplos:
        print('\n=== CUÁDRUPLOS ===')
        print(format_quads(quads))
    if args.solo_ir:
        print('Resultado: CÓDIGO INTERMEDIO GENERADO')
        return 0
    print('\n=== CÓDIGO MIPS ===')
    asm = resultado.asm
    target = args.salida or path.with_suffix('.asm')
    if target.suffix.lower() != '.asm':
        print('Error: la ruta de salida debe terminar en .asm.')
        return 2
    try:
        target.write_text(asm, encoding='utf-8')
    except OSError as exc:
        print(f'Error al escribir ensamblador: {exc}')
        return 2
    print(f'Ensamblador generado: {target} ({len(asm.splitlines())} líneas)')
    if args.asm:
        print(asm)
    print(f'Para ejecutarlo: java -jar Mars4_5.jar nc "{target}"')
    print('Resultado: COMPILACIÓN EXITOSA')
    return 0


def main():
    parser = argparse.ArgumentParser(description='Compilador PupusaCode (.txt / .pup)')
    parser.add_argument('archivo', type=Path)
    parser.add_argument('--fase', type=int, choices=(1, 2, 3, 4), default=4, help='Última fase que se ejecuta')
    parser.add_argument('--tokens', action='store_true')
    parser.add_argument('--ast', action='store_true')
    parser.add_argument('--cuadruplos', action='store_true')
    parser.add_argument('--asm', action='store_true')
    parser.add_argument('--salida', type=Path, help='Ruta .asm alternativa (por defecto junto al archivo fuente)')
    parser.add_argument('--solo-ir', action='store_true', help='Detenerse tras generar el código intermedio')
    args = parser.parse_args()
    return analyze_file(args.archivo, args)


if __name__ == '__main__':
    raise SystemExit(main())
