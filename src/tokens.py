"""
tokens.py
---------------------------------------------------------------------------
Definicion de los tokens de JOGJScript.

- TokenType: todos los tipos de token que reconoce el analizador.
- PALABRAS_RESERVADAS y FUNCIONES_INTEGRADAS: tablas que usa el Scanner para
  saber si un nombre es especial o es un identificador comun.
- Token: la unidad que produce el Scanner (tipo, texto, valor y posicion).
"""

from dataclasses import dataclass
from enum import Enum, auto
from typing import Any


class TokenType(Enum):
    # ----- Palabras reservadas -----
    FUNCTION = auto()
    RETURN = auto()
    LET = auto()
    CONST = auto()
    IF = auto()
    ELSE = auto()
    WHILE = auto()
    FOR = auto()
    BREAK = auto()
    CONTINUE = auto()
    TRUE = auto()
    FALSE = auto()

    # ----- Funciones integradas (entrada/salida y division entera) -----
    CONSOLE = auto()             # console.log(...)
    MATH = auto()                # Math.trunc(...)
    PARSEINT = auto()            # parseInt(...)
    PROMPT = auto()              # prompt()

    # ----- Literales e identificadores -----
    IDENTIFICADOR = auto()       # total, sumaDigitos, _temp
    NUMERO = auto()              # 0, 42, 1000
    CADENA = auto()              # "hola" o 'hola'

    # ----- Operadores aritmeticos y de asignacion -----
    SUMA = auto()                # +
    RESTA = auto()               # -
    MULTIPLICACION = auto()      # *
    DIVISION = auto()            # /
    MODULO = auto()              # %
    ASIGNACION = auto()          # =
    SUMA_ASIGNACION = auto()     # +=
    RESTA_ASIGNACION = auto()    # -=
    MULT_ASIGNACION = auto()     # *=
    MODULO_ASIGNACION = auto()   # %=
    INCREMENTO = auto()          # ++
    DECREMENTO = auto()          # --

    # ----- Operadores de comparacion -----
    IGUAL_ESTRICTO = auto()      # ===
    DIFERENTE_ESTRICTO = auto()  # !==
    IGUAL_DEBIL = auto()         # ==  (se reconoce, pero genera advertencia)
    DIFERENTE_DEBIL = auto()     # !=  (se reconoce, pero genera advertencia)
    MENOR = auto()               # <
    MAYOR = auto()               # >
    MENOR_IGUAL = auto()         # <=
    MAYOR_IGUAL = auto()         # >=

    # ----- Operadores logicos -----
    AND = auto()                 # &&
    OR = auto()                  # ||
    NOT = auto()                 # !

    # ----- Delimitadores -----
    PAREN_IZQ = auto()           # (
    PAREN_DER = auto()           # )
    LLAVE_IZQ = auto()           # {
    LLAVE_DER = auto()           # }
    PUNTO_COMA = auto()          # ;
    COMA = auto()                # ,
    PUNTO = auto()               # .

    # ----- Control -----
    EOF = auto()                 # fin del archivo


# Palabras que NO pueden usarse como nombres de variables o funciones
PALABRAS_RESERVADAS = {
    "function": TokenType.FUNCTION,
    "return": TokenType.RETURN,
    "let": TokenType.LET,
    "const": TokenType.CONST,
    "if": TokenType.IF,
    "else": TokenType.ELSE,
    "while": TokenType.WHILE,
    "for": TokenType.FOR,
    "break": TokenType.BREAK,
    "continue": TokenType.CONTINUE,
    "true": TokenType.TRUE,
    "false": TokenType.FALSE,
}

# Nombres de las funciones que el lenguaje ya trae
FUNCIONES_INTEGRADAS = {
    "console": TokenType.CONSOLE,
    "Math": TokenType.MATH,
    "parseInt": TokenType.PARSEINT,
    "prompt": TokenType.PROMPT,
}

# Delimitadores de un solo caracter
DELIMITADORES = {
    "(": TokenType.PAREN_IZQ,
    ")": TokenType.PAREN_DER,
    "{": TokenType.LLAVE_IZQ,
    "}": TokenType.LLAVE_DER,
    ";": TokenType.PUNTO_COMA,
    ",": TokenType.COMA,
    ".": TokenType.PUNTO,
}

# Rango de un entero con signo de 32 bits (lo que cabe en un registro x86)
ENTERO_MAXIMO = 2147483647


def categoria_de(tipo: TokenType) -> str:
    """Agrupa los tipos de token en las categorias que se muestran en la salida."""
    if tipo in PALABRAS_RESERVADAS.values():
        return "PALABRA_RESERVADA"
    if tipo in FUNCIONES_INTEGRADAS.values():
        return "FUNCION_INTEGRADA"
    if tipo in DELIMITADORES.values():
        return "DELIMITADOR"
    if tipo in (TokenType.IDENTIFICADOR, TokenType.NUMERO,
                TokenType.CADENA, TokenType.EOF):
        return tipo.name
    return "OPERADOR"


@dataclass
class Token:
    """Unidad lexica reconocida por el Scanner."""

    type: TokenType   # tipo exacto: IF, IDENTIFICADOR, SUMA, ...
    lexema: str       # texto tal como aparece en el programa
    valor: Any        # int para numeros, texto sin comillas para cadenas
    linea: int        # empieza en 1
    columna: int      # empieza en 1

    @property
    def categoria(self) -> str:
        return categoria_de(self.type)

    def __str__(self) -> str:
        return f'({self.categoria}, "{self.valor}")'
