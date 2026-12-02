"""
errors.py
---------------------------------------------------------------------------
Manejo y reporte de errores lexicos de JOGJScript.

- ErrorType: catalogo de errores (codigo, nivel y descripcion).
- ErrorHandler: guarda los errores y advertencias que va encontrando el
  Scanner SIN detener el analisis, para reportarlos todos al final.
- ErrorReporter: imprime cada error con su linea, columna, descripcion y la
  linea del programa senalada con ^.
"""

from dataclasses import dataclass
from enum import Enum
from typing import List

ERROR = "ERROR"
ADVERTENCIA = "ADVERTENCIA"


class ErrorType(Enum):
    #                       codigo  nivel        descripcion general
    SIMBOLO_DESCONOCIDO = ("L001", ERROR, "Simbolo desconocido")
    ID_EMPIEZA_CON_DIGITO = ("L002", ERROR, "Identificador que empieza con digito")
    ID_CON_SIMBOLO = ("L003", ERROR, "Identificador con simbolo no permitido")
    DECIMAL = ("L004", ERROR, "Numero decimal no soportado")
    FUERA_DE_RANGO = ("L005", ERROR, "Entero fuera del rango de 32 bits")
    CADENA_SIN_CERRAR = ("L006", ERROR, "Cadena sin cerrar")
    COMENTARIO_SIN_CERRAR = ("L007", ERROR, "Comentario de bloque sin cerrar")
    IGUALDAD_DEBIL = ("W001", ADVERTENCIA, "Igualdad no estricta (== o !=)")
    CADENA_NO_ASCII = ("W002", ADVERTENCIA, "Caracter no ASCII en una cadena")

    def __init__(self, codigo: str, nivel: str, descripcion: str) -> None:
        self.codigo = codigo
        self.nivel = nivel
        self.descripcion = descripcion


@dataclass
class LexError:
    """Un error (o advertencia) con su ubicacion exacta."""

    tipo: ErrorType
    mensaje: str    # descripcion clara del problema
    linea: int      # empieza en 1
    columna: int    # empieza en 1
    longitud: int   # cuantos caracteres subrayar con ^

    def __str__(self) -> str:
        return f"Línea {self.linea}, Columna {self.columna}: {self.mensaje}"


class ErrorHandler:
    """Acumula errores y advertencias para reportarlos al final."""

    def __init__(self) -> None:
        self.errores: List[LexError] = []
        self.advertencias: List[LexError] = []

    def report(self, tipo: ErrorType, mensaje: str, linea: int, columna: int,
               longitud: int = 1) -> None:
        error = LexError(tipo, mensaje, linea, columna, max(1, longitud))
        if tipo.nivel == ADVERTENCIA:
            self.advertencias.append(error)
        else:
            self.errores.append(error)

    def has_errors(self) -> bool:
        return len(self.errores) > 0


class ErrorReporter:
    """Da formato a los errores mostrando la linea del programa y un ^."""

    @staticmethod
    def format_with_context(error: LexError, lineas: List[str]) -> str:
        texto = f"  {error}"
        if 1 <= error.linea <= len(lineas):
            linea = lineas[error.linea - 1]
            # Copiar los tabuladores para que el ^ quede justo debajo
            sangria = "".join("\t" if c == "\t" else " "
                              for c in linea[:error.columna - 1])
            # No subrayar mas alla del final de la linea
            disponible = max(1, len(linea) - (error.columna - 1))
            marcas = "^" * min(error.longitud, disponible)
            numero = str(error.linea).rjust(5)
            texto += f"\n  {numero} | {linea}\n        | {sangria}{marcas}"
        return texto

    @staticmethod
    def print_errors(handler: ErrorHandler, codigo_fuente: str) -> None:
        # Separar por '\n' (igual que el Scanner cuenta las lineas)
        lineas = [l.rstrip("\r") for l in codigo_fuente.split("\n")]
        if handler.errores:
            print("\nLista de errores:")
            for error in handler.errores:
                print(ErrorReporter.format_with_context(error, lineas))
        if handler.advertencias:
            print("\nAdvertencias:")
            for advertencia in handler.advertencias:
                print(ErrorReporter.format_with_context(advertencia, lineas))
