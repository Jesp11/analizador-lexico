"""
main.py
---------------------------------------------------------------------------
Punto de entrada del analizador lexico de JOGJScript.

Uso:
    python3 src/main.py <archivo.jogj> [<archivo2.jogj> ...] [--guardar]

Ejemplos:
    python3 src/main.py tests/valid/programa1.jogj
    python3 src/main.py tests/invalid/errores1.jogj --guardar

Para cada archivo muestra:
  1. La lista numerada de tokens:  1: (PALABRA_RESERVADA, "function")
  2. La lista de errores:          Línea 2, Columna 5: Identificador inválido ...
  3. Las advertencias y un resumen.
Con --guardar, ademas escribe esa misma salida en tests/salidas/<nombre>_salida.txt
Termina con codigo 1 si encontro errores lexicos.
"""

import contextlib
import io
import os
import sys
from typing import List

# Carpeta donde --guardar escribe las salidas (tests/salidas dentro del proyecto)
CARPETA_SALIDAS = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tests", "salidas")

from errors import ErrorHandler, ErrorReporter
from lexer import Scanner
from tokens import Token, TokenType


def print_tokens(tokens: List[Token]) -> None:
    print("\nLista de tokens:")
    numero = 0
    for token in tokens:
        if token.type == TokenType.EOF:
            continue
        numero += 1
        print(f"  {numero:>3}: {str(token):<46} [{token.linea}:{token.columna}]")


def analyze_file(ruta: str) -> bool:
    """Analiza un archivo. Regresa True si no tuvo errores lexicos."""
    print("=" * 66)
    print("  JOGJScript - Analizador Léxico")
    print(f"  Archivo: {ruta}")
    print("=" * 66)

    try:
        # utf-8-sig ignora la marca BOM que agregan algunos editores de Windows
        with open(ruta, encoding="utf-8-sig") as archivo:
            codigo = archivo.read()
    except FileNotFoundError:
        print(f"\nNo se encontró el archivo '{ruta}'.\n")
        return False
    except UnicodeDecodeError:
        print(f"\nEl archivo '{ruta}' no está guardado en UTF-8.\n")
        return False

    error_handler = ErrorHandler()
    tokens = Scanner(codigo, error_handler).scan_tokens()

    print_tokens(tokens)
    ErrorReporter.print_errors(error_handler, codigo)

    total_tokens = len(tokens) - 1          # sin contar EOF
    errores = len(error_handler.errores)
    advertencias = len(error_handler.advertencias)
    print(f"\nResumen: {total_tokens} tokens, {errores} error(es), "
          f"{advertencias} advertencia(s).")
    if errores == 0:
        print("No se encontraron errores léxicos.\n")
    return errores == 0


def save_output(ruta: str, salida: str) -> str:
    """Escribe la salida en tests/salidas/<nombre>_salida.txt y regresa esa ruta."""
    os.makedirs(CARPETA_SALIDAS, exist_ok=True)
    nombre = os.path.splitext(os.path.basename(ruta))[0] + "_salida.txt"
    destino = os.path.join(CARPETA_SALIDAS, nombre)
    with open(destino, "w", encoding="utf-8") as archivo:
        archivo.write(salida)
    return destino


def analyze_and_save(ruta: str) -> bool:
    """Igual que analyze_file, pero ademas guarda la salida en un archivo .txt."""
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):  # captura todo lo que se imprime
        sin_errores = analyze_file(ruta)
    salida = buffer.getvalue()
    print(salida, end="")                     # se muestra igual que siempre
    print(f"Salida guardada en: {os.path.relpath(save_output(ruta, salida))}\n")
    return sin_errores


def main() -> int:
    # Para que los acentos se vean bien tambien en la consola de Windows
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

    guardar = "--guardar" in sys.argv[1:]
    archivos = [a for a in sys.argv[1:] if a != "--guardar"]

    if not archivos:
        print("Uso: python3 src/main.py <archivo.jogj> [<archivo2.jogj> ...] "
              "[--guardar]")
        return 2

    todo_bien = True
    for ruta in archivos:
        sin_errores = analyze_and_save(ruta) if guardar else analyze_file(ruta)
        if not sin_errores:
            todo_bien = False
    return 0 if todo_bien else 1


if __name__ == "__main__":
    sys.exit(main())
