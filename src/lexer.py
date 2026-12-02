"""
lexer.py
---------------------------------------------------------------------------
Analizador lexico (Scanner) de JOGJScript.

Lee el codigo fuente caracter por caracter y lo convierte en una lista de
tokens. Cada metodo corresponde a un estado del automata del diagrama
docs/diagrama_automata.png:

    scan_token()          q0       decide que hacer con cada caracter
    identifier()          q1       nombres y palabras reservadas
    number()              q2       numeros enteros
    string()              q3, q4   cadenas entre comillas
    line_comment()        q6       comentario //
    block_comment()       q7, q8   comentario /* ... */
    invalid_symbol()      q24      @ $ # y caracteres fuera de ASCII

Herramientas basicas para recorrer el texto:
    advance()    consume el caracter actual y lo regresa
    peek()       mira el caracter actual SIN consumirlo
    peek_next()  mira el caracter que sigue despues del actual
    match(c)     si el caracter actual es c, lo consume y regresa True

Cuando encuentra un error no se detiene: lo reporta al ErrorHandler y sigue
con el resto del programa.
"""

from typing import List

from errors import ErrorHandler, ErrorType
from tokens import (DELIMITADORES, ENTERO_MAXIMO, FUNCIONES_INTEGRADAS,
                    PALABRAS_RESERVADAS, Token, TokenType)


# ---------------------------------------------------------------------------
# Clasificacion de caracteres (solo ASCII, para evitar sorpresas con acentos)
# ---------------------------------------------------------------------------
def es_digito(c: str) -> bool:
    return "0" <= c <= "9"


def es_letra(c: str) -> bool:
    return ("a" <= c <= "z") or ("A" <= c <= "Z") or c == "_"


def es_caracter_de_nombre(c: str) -> bool:
    """Letras, digitos y guion bajo: lo que puede ir dentro de un identificador."""
    return es_letra(c) or es_digito(c)


def es_simbolo_invalido_en_nombre(c: str) -> bool:
    """@ $ # o cualquier caracter fuera de ASCII (a, n con tilde, etc.)."""
    return c in "@$#" or (ord(c) > 127 and not c.isspace())


class Scanner:
    def __init__(self, fuente: str, error_handler: ErrorHandler) -> None:
        self.fuente = fuente
        self.error_handler = error_handler
        self.tokens: List[Token] = []

        self.inicio = 0           # indice donde empieza el lexema actual
        self.actual = 0           # indice del siguiente caracter por leer
        self.linea = 1            # posicion del caracter actual
        self.columna = 1
        self.linea_inicio = 1     # posicion donde empezo el lexema actual
        self.columna_inicio = 1

    # =======================================================================
    # Ciclo principal
    # =======================================================================
    def scan_tokens(self) -> List[Token]:
        while not self.is_at_end():
            # Marcar el inicio del siguiente lexema
            self.inicio = self.actual
            self.linea_inicio = self.linea
            self.columna_inicio = self.columna
            self.scan_token()

        self.tokens.append(Token(TokenType.EOF, "", None, self.linea, self.columna))
        return self.tokens

    def scan_token(self) -> None:
        """Estado q0: lee un caracter y decide a que estado ir."""
        c = self.advance()

        # Espacios, tabuladores y saltos de linea: se ignoran
        if c.isspace():
            return

        # Delimitadores de un caracter: ( ) { } ; , .
        if c in DELIMITADORES:
            self.add_token(DELIMITADORES[c])

        # Operadores que pueden ser de uno, dos o tres caracteres
        elif c == "+":
            if self.match("+"):
                self.add_token(TokenType.INCREMENTO)          # ++
            elif self.match("="):
                self.add_token(TokenType.SUMA_ASIGNACION)     # +=
            else:
                self.add_token(TokenType.SUMA)                # +
        elif c == "-":
            if self.match("-"):
                self.add_token(TokenType.DECREMENTO)          # --
            elif self.match("="):
                self.add_token(TokenType.RESTA_ASIGNACION)    # -=
            else:
                self.add_token(TokenType.RESTA)               # -
        elif c == "*":
            if self.match("="):
                self.add_token(TokenType.MULT_ASIGNACION)     # *=
            else:
                self.add_token(TokenType.MULTIPLICACION)      # *
        elif c == "%":
            if self.match("="):
                self.add_token(TokenType.MODULO_ASIGNACION)   # %=
            else:
                self.add_token(TokenType.MODULO)              # %
        elif c == "/":
            if self.match("/"):
                self.line_comment()                           # // ...
            elif self.match("*"):
                self.block_comment()                          # /* ... */
            else:
                self.add_token(TokenType.DIVISION)            # /
        elif c == "=":
            if self.match("="):
                if self.match("="):
                    self.add_token(TokenType.IGUAL_ESTRICTO)  # ===
                else:
                    self.add_token(TokenType.IGUAL_DEBIL)     # ==
                    self.warning(ErrorType.IGUALDAD_DEBIL,
                                 "'==' no está soportado en JOGJScript; usa '==='.")
            else:
                self.add_token(TokenType.ASIGNACION)          # =
        elif c == "!":
            if self.match("="):
                if self.match("="):
                    self.add_token(TokenType.DIFERENTE_ESTRICTO)  # !==
                else:
                    self.add_token(TokenType.DIFERENTE_DEBIL)     # !=
                    self.warning(ErrorType.IGUALDAD_DEBIL,
                                 "'!=' no está soportado en JOGJScript; usa '!=='.")
            else:
                self.add_token(TokenType.NOT)                 # !
        elif c == "<":
            if self.match("="):
                self.add_token(TokenType.MENOR_IGUAL)         # <=
            else:
                self.add_token(TokenType.MENOR)               # <
        elif c == ">":
            if self.match("="):
                self.add_token(TokenType.MAYOR_IGUAL)         # >=
            else:
                self.add_token(TokenType.MAYOR)               # >
        elif c == "&":
            if self.match("&"):
                self.add_token(TokenType.AND)                 # &&
            else:
                self.error(ErrorType.SIMBOLO_DESCONOCIDO,
                           "Símbolo desconocido '&' (¿quisiste escribir '&&'?).")
        elif c == "|":
            if self.match("|"):
                self.add_token(TokenType.OR)                  # ||
            else:
                self.error(ErrorType.SIMBOLO_DESCONOCIDO,
                           "Símbolo desconocido '|' (¿quisiste escribir '||'?).")

        # Literales, nombres y simbolos no validos
        elif c == '"' or c == "'":
            self.string(c)
        elif es_digito(c):
            self.number()
        elif es_letra(c):
            self.identifier()
        elif es_simbolo_invalido_en_nombre(c):
            self.invalid_symbol(c)
        else:
            self.error(ErrorType.SIMBOLO_DESCONOCIDO, f"Símbolo desconocido '{c}'.")

    # =======================================================================
    # Estados del automata
    # =======================================================================
    def identifier(self) -> None:
        """Estado q1: letra o _ seguido de letras, digitos o _."""
        while es_caracter_de_nombre(self.peek()):
            self.advance()

        # Si el nombre continua con @ $ # o un acento, es un identificador invalido
        if es_simbolo_invalido_en_nombre(self.peek()):
            self.consume_rest_of_name()
            self.report_invalid_name()
            return

        texto = self.lexema()
        # Primero se busca en las tablas; si no esta, es un identificador
        tipo = PALABRAS_RESERVADAS.get(texto) or FUNCIONES_INTEGRADAS.get(texto)
        self.add_token(tipo or TokenType.IDENTIFICADOR)

    def number(self) -> None:
        """Estado q2: uno o mas digitos."""
        while es_digito(self.peek()):
            self.advance()

        # Punto seguido de digito: es un decimal (no soportado)
        if self.peek() == "." and es_digito(self.peek_next()):
            self.advance()                       # consumir el punto
            while es_digito(self.peek()):
                self.advance()
            self.error(ErrorType.DECIMAL,
                       f"Número decimal '{self.lexema()}' no soportado: "
                       f"JOGJScript solo maneja enteros.")
            return

        # Digitos seguidos de una letra: identificador que empieza con digito
        if es_letra(self.peek()):
            self.consume_rest_of_name()
            self.error(ErrorType.ID_EMPIEZA_CON_DIGITO,
                       f"Identificador inválido '{self.lexema()}': "
                       f"un identificador no puede empezar con un dígito.")
            return

        valor = int(self.lexema())
        if valor > ENTERO_MAXIMO:
            self.error(ErrorType.FUERA_DE_RANGO,
                       f"El entero {self.lexema()} excede el rango de 32 bits "
                       f"(máximo {ENTERO_MAXIMO}).")
            return
        self.add_token(TokenType.NUMERO, valor)

    def string(self, comilla: str) -> None:
        """Estados q3 y q4: texto entre comillas dobles o simples, en una linea."""
        while (self.peek() != comilla and self.peek() not in "\r\n"
               and not self.is_at_end()):
            self.advance()

        if self.peek() != comilla:
            # Llego al final de la linea o del archivo sin cerrar la cadena
            self.error(ErrorType.CADENA_SIN_CERRAR,
                       f"Cadena sin cerrar: falta la comilla de cierre ({comilla}) "
                       f"antes del final de la línea.")
            return

        self.advance()                           # consumir la comilla de cierre
        valor = self.fuente[self.inicio + 1:self.actual - 1]   # sin comillas

        no_ascii = [ch for ch in valor if ord(ch) > 127]
        if no_ascii:
            self.warning(ErrorType.CADENA_NO_ASCII,
                         f"La cadena contiene '{no_ascii[0]}'. Usa solo caracteres "
                         f"ASCII (sin acentos ni ñ): la consola de Windows con "
                         f"Irvine32 puede mostrarlos mal.")
        self.add_token(TokenType.CADENA, valor)

    def line_comment(self) -> None:
        """Estado q6: todo hasta el final de la linea se descarta."""
        while self.peek() != "\n" and not self.is_at_end():
            self.advance()

    def block_comment(self) -> None:
        """Estados q7 y q8: todo hasta encontrar */ se descarta."""
        while not self.is_at_end():
            if self.peek() == "*" and self.peek_next() == "/":
                self.advance()                   # *
                self.advance()                   # /
                return
            self.advance()
        # Se acabo el archivo y nunca aparecio */
        self.error(ErrorType.COMENTARIO_SIN_CERRAR,
                   "Comentario de bloque sin cerrar: falta '*/'.", longitud=2)

    def invalid_symbol(self, c: str) -> None:
        """Estado q24: @ $ # o un caracter fuera de ASCII."""
        if es_caracter_de_nombre(self.peek()):
            # Pegado a un nombre (@var, $total, ñandu): identificador invalido
            self.consume_rest_of_name()
            self.report_invalid_name()
        else:
            self.error(ErrorType.SIMBOLO_DESCONOCIDO, f"Símbolo desconocido '{c}'.")

    # =======================================================================
    # Auxiliares de los estados
    # =======================================================================
    def consume_rest_of_name(self) -> None:
        """Consume lo que siga pegado al nombre: letras, digitos, _, @, $, #, acentos."""
        while (es_caracter_de_nombre(self.peek())
               or es_simbolo_invalido_en_nombre(self.peek())):
            self.advance()

    def report_invalid_name(self) -> None:
        texto = self.lexema()
        invalido = next(ch for ch in texto if not es_caracter_de_nombre(ch))
        self.error(ErrorType.ID_CON_SIMBOLO,
                   f"Identificador inválido '{texto}': "
                   f"contiene el carácter no permitido '{invalido}'.")

    # =======================================================================
    # Herramientas basicas para recorrer el texto
    # =======================================================================
    def is_at_end(self) -> bool:
        return self.actual >= len(self.fuente)

    def advance(self) -> str:
        """Consume el caracter actual, actualiza linea y columna, y lo regresa."""
        c = self.fuente[self.actual]
        self.actual += 1
        if c == "\n":
            self.linea += 1
            self.columna = 1          # la primera columna de cada linea es 1
        else:
            self.columna += 1
        return c

    def peek(self) -> str:
        """Regresa el caracter actual sin consumirlo ('\\0' si ya se acabo)."""
        if self.is_at_end():
            return "\0"
        return self.fuente[self.actual]

    def peek_next(self) -> str:
        """Regresa el caracter que sigue despues del actual."""
        if self.actual + 1 >= len(self.fuente):
            return "\0"
        return self.fuente[self.actual + 1]

    def match(self, esperado: str) -> bool:
        """Si el caracter actual es el esperado, lo consume y regresa True."""
        if self.is_at_end() or self.fuente[self.actual] != esperado:
            return False
        self.advance()
        return True

    def lexema(self) -> str:
        """Texto desde el inicio del token hasta el caracter actual."""
        return self.fuente[self.inicio:self.actual]

    # =======================================================================
    # Crear tokens y reportar errores en la posicion donde empezo el lexema
    # =======================================================================
    def add_token(self, tipo: TokenType, valor=None) -> None:
        texto = self.lexema()
        self.tokens.append(Token(tipo, texto, texto if valor is None else valor,
                                 self.linea_inicio, self.columna_inicio))

    def error(self, tipo: ErrorType, mensaje: str, longitud: int = 0) -> None:
        self.error_handler.report(tipo, mensaje, self.linea_inicio,
                                  self.columna_inicio,
                                  longitud or len(self.lexema()))

    def warning(self, tipo: ErrorType, mensaje: str) -> None:
        self.error(tipo, mensaje)
