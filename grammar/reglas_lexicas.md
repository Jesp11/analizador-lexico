# Reglas léxicas de JOGJScript

Este archivo describe, con expresiones regulares, qué secuencias de caracteres
forman cada token de JOGJScript. El analizador léxico (`src/lexer.py`) **no**
usa una herramienta generadora como ANTLR o Flex: es una implementación manual
que recorre el código carácter por carácter y aplica estas mismas reglas en
sus métodos (`identifier()`, `number()`, `string()`, etc.).

El diagrama del autómata que implementa estas reglas está en
[`docs/diagrama_automata.png`](../docs/diagrama_automata.png).

## 1. Tabla de tokens

| Categoría | Token(s) | Descripción | Patrón (expresión regular) |
|---|---|---|---|
| PALABRA_RESERVADA | `FUNCTION` `RETURN` `LET` `CONST` `IF` `ELSE` `WHILE` `FOR` `BREAK` `CONTINUE` `TRUE` `FALSE` | Palabras propias del lenguaje; no pueden usarse como nombres | `function\|return\|let\|const\|if\|else\|while\|for\|break\|continue\|true\|false` |
| FUNCION_INTEGRADA | `CONSOLE` `MATH` `PARSEINT` `PROMPT` | Entrada/salida (`console.log`, `parseInt(prompt())`) y división entera (`Math.trunc`) | `console\|Math\|parseInt\|prompt` |
| IDENTIFICADOR | `IDENTIFICADOR` | Nombres de variables y funciones (solo ASCII) | `[a-zA-Z_][a-zA-Z0-9_]*` |
| NUMERO | `NUMERO` | Entero sin signo de 32 bits (máximo 2147483647) | `[0-9]+` |
| CADENA | `CADENA` | Texto entre comillas dobles o simples, en una sola línea | `"[^"\r\n]*"\|'[^'\r\n]*'` |
| OPERADOR | `SUMA` `RESTA` `MULTIPLICACION` `DIVISION` `MODULO` | Aritméticos | `\+\|-\|\*\|/\|%` |
| OPERADOR | `ASIGNACION` `SUMA_ASIGNACION` `RESTA_ASIGNACION` `MULT_ASIGNACION` `MODULO_ASIGNACION` | Asignación simple y compuesta | `=\|\+=\|-=\|\*=\|%=` |
| OPERADOR | `INCREMENTO` `DECREMENTO` | Incremento y decremento | `\+\+\|--` |
| OPERADOR | `IGUAL_ESTRICTO` `DIFERENTE_ESTRICTO` `MENOR` `MAYOR` `MENOR_IGUAL` `MAYOR_IGUAL` | Comparación | `===\|!==\|<\|>\|<=\|>=` |
| OPERADOR | `IGUAL_DEBIL` `DIFERENTE_DEBIL` | Se reconocen, pero generan una advertencia (usar `===` / `!==`) | `==\|!=` |
| OPERADOR | `AND` `OR` `NOT` | Lógicos | `&&\|\|\|\|!` |
| DELIMITADOR | `PAREN_IZQ` `PAREN_DER` `LLAVE_IZQ` `LLAVE_DER` `PUNTO_COMA` `COMA` `PUNTO` | Agrupación y separación | `[(){};,.]` |
| (se descarta) | — | Comentario de línea | `//[^\n]*` |
| (se descarta) | — | Comentario de bloque | `/\*(.\|\n)*?\*/` |
| (se descarta) | — | Espacios, tabuladores y saltos de línea | `\s+` |

### Reglas de desempate

1. **Se toma el lexema más largo posible.** `===` es un solo token, no `==` y `=`;
   `++` es un incremento, no dos sumas.
2. **Las palabras reservadas se buscan después de leer el nombre completo.**
   `if` es `IF`, pero `iffy` es un `IDENTIFICADOR`.

## 2. Errores léxicos

| Código | Error | Patrón que lo provoca | Ejemplo |
|---|---|---|---|
| L001 | Símbolo desconocido | Cualquier carácter que no inicia ningún token | `$`  `#`  `~`  `?`  `&` solo |
| L002 | Identificador que empieza con dígito | `[0-9]+[a-zA-Z_][a-zA-Z0-9_]*` | `123abc`  `2dato` |
| L003 | Identificador con símbolo no permitido | Nombre que contiene `@`, `$`, `#` o un carácter fuera de ASCII | `@var`  `precio#`  `año` |
| L004 | Número decimal no soportado | `[0-9]+\.[0-9]+` | `3.5` |
| L005 | Entero fuera de rango | Entero mayor que 2147483647 | `3000000000` |
| L006 | Cadena sin cerrar | `"[^"\r\n]*` o `'[^'\r\n]*` seguido de fin de línea | `"Hola` |
| L007 | Comentario de bloque sin cerrar | `/*` sin `*/` antes del fin del archivo | `/* comentario` |

| Código | Advertencia | Ejemplo |
|---|---|---|
| W001 | Igualdad no estricta: JOGJScript solo admite `===` y `!==` | `x == 5` |
| W002 | Carácter no ASCII dentro de una cadena (Irvine32 puede mostrarlo mal) | `"Calificación"` |

Un error **no detiene** el análisis: se reporta con su línea y columna, y el
analizador continúa con el siguiente carácter.
