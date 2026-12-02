# JOGJScript — Analizador Léxico

Analizador léxico de **JOGJScript**, un subconjunto de JavaScript diseñado para
que el compilador **JOGJ** lo traduzca a ensamblador x86 de 32 bits
(MASM + Irvine32). Este repositorio contiene la primera fase del compilador:
el lexer, que convierte un programa `.jogj` en una lista de tokens y reporta
los errores léxicos con su línea y columna.

Implementado en **Python 3**, de forma manual (sin ANTLR ni Flex) y **sin
dependencias externas**.

## Información del Curso

| Campo | Valor |
|---|---|
| **Materia** | Programación de Sistemas de Base 1 |
| **Institución** | Universidad Autónoma de Tamaulipas — Facultad de Ingeniería Tampico |
| **Semestre** | 8.º semestre, grupo 8M |
| **Fecha de entrega** | 1 de diciembre de 2026 |
| **Profesor** | Dante Adolfo Muñoz Quintero |

## Integrantes del Equipo

| Nombre | Matrícula |
|---|---|
| Brizuela Gonzalez Gustavo Adrian | a2231330026 |
| Gonzalez Gonzalez Oswaldo | a2231330031 |
| Polanco Tijerina José Luis | a2171390334 |
| Ponce Medina Jesús | a2231330036 |

## Descripción del Lenguaje

**Nombre:** *JOGJ* son las iniciales de los integrantes (**J**osé,
**O**swaldo, **G**ustavo, **J**esús) y *Script* indica que es un subconjunto
de Java**Script**.

**Propósito:** escribir programas sencillos que leen enteros del teclado,
hacen cálculos y muestran resultados. Todo programa JOGJScript válido es
también JavaScript válido, así que puede ejecutarse con Node.js para comparar
resultados. Los archivos fuente usan la extensión `.jogj`.

**Incluye:** enteros de 32 bits, variables `let` y `const`, operadores
aritméticos, de comparación estricta y lógicos, `if`/`else`, `while`, `for`,
`break`, `continue`, funciones con `return` (incluida la recursión),
`console.log(...)` para mostrar, `parseInt(prompt())` para leer y
`Math.trunc(a / b)` para la división entera.

**No incluye:** números decimales, `==` / `!=` (se usan `===` / `!==`),
objetos, arreglos ni clases.

```javascript
// Suma los dígitos de un número de forma recursiva
function sumaDigitos(x) {
  if (x < 10) { return x; }
  return x % 10 + sumaDigitos(Math.trunc(x / 10));
}
const n = parseInt(prompt());
console.log(sumaDigitos(n));
```

## Tokens Reconocidos

| Categoría | Tokens |
|---|---|
| `PALABRA_RESERVADA` | `function` `return` `let` `const` `if` `else` `while` `for` `break` `continue` `true` `false` |
| `FUNCION_INTEGRADA` | `console` `Math` `parseInt` `prompt` |
| `IDENTIFICADOR` | Letra o `_`, seguida de letras, dígitos o `_` (solo ASCII): `total`, `sumaDigitos`, `_aux2` |
| `NUMERO` | Enteros de 0 a 2147483647: `0`, `42`, `3600` |
| `CADENA` | Texto entre `"..."` o `'...'` en una sola línea |
| `OPERADOR` | `+` `-` `*` `/` `%` `=` `+=` `-=` `*=` `%=` `++` `--` `===` `!==` `<` `>` `<=` `>=` `&&` `\|\|` `!` (y `==` `!=` con advertencia) |
| `DELIMITADOR` | `(` `)` `{` `}` `;` `,` `.` |
| *(se descartan)* | Comentarios `// ...` y `/* ... */`, espacios, tabuladores y saltos de línea |

### Errores léxicos que detecta

| Código | Error | Ejemplo |
|---|---|---|
| L001 | Símbolo desconocido | `$`  `#`  `~`  `?` |
| L002 | Identificador que empieza con dígito | `123abc` |
| L003 | Identificador con símbolo no permitido | `@var`  `precio#`  `año` |
| L004 | Número decimal no soportado | `3.5` |
| L005 | Entero fuera del rango de 32 bits | `3000000000` |
| L006 | Cadena sin cerrar | `"Hola` |
| L007 | Comentario de bloque sin cerrar | `/* ...` |
| W001 | *Advertencia:* igualdad no estricta | `x == 5` |
| W002 | *Advertencia:* acento o ñ dentro de una cadena | `"Calificación"` |

## Aportaciones Originales

- **Contexto visual de cada error:** muestra la línea del programa y subraya con `^` el lexema completo.
- **Advertencias además de errores:** `==` / `!=` y acentos en cadenas no detienen el análisis, pero se señalan.
- **Posición de cada token** `[línea:columna]`, lista para el analizador sintáctico.
- **Diseño pensado en el ensamblador x86:** rechaza decimales y enteros que no caben en 32 bits.
- **Errores como una unidad:** `123abc` o `@var` se reportan como un solo identificador inválido.
- **Validación con Node.js:** los programas válidos son JavaScript real.
- **Robustez:** soporta saltos de línea de Windows, tabuladores, BOM, emojis y caracteres como `²`.
- **Salidas reproducibles:** `--guardar` escribe en `tests/salidas/` lo mismo que se ve en pantalla.

Las expresiones regulares de cada token están en
[`grammar/reglas_lexicas.md`](grammar/reglas_lexicas.md) y el autómata en
[`docs/diagrama_automata.png`](docs/diagrama_automata.png).

## Estructura del Proyecto

```
analizador-lexico-jogjscript/
├── README.md
├── LICENSE
├── .gitignore
├── src/
│   ├── main.py        # Punto de entrada: lee el archivo e imprime tokens y errores
│   ├── lexer.py       # Scanner: recorre el código carácter por carácter
│   ├── tokens.py      # Tipos de token, palabras reservadas y clase Token
│   └── errors.py      # Catálogo, manejo y reporte de errores
├── grammar/
│   └── reglas_lexicas.md   # Reglas léxicas como expresiones regulares
├── tests/
│   ├── valid/         # Entradas válidas: programa1.jogj, programa2.jogj, programa3.jogj
│   ├── invalid/       # Entradas con errores: errores1.jogj, errores2.jogj
│   └── salidas/       # Salidas del analizador en .txt (una por cada entrada)
├── docs/
│   ├── entregable_final.pdf
│   └── diagrama_automata.png
└── capturas/          # Capturas de pantalla de la ejecución
```

Los archivos de entrada `.jogj` son **archivos de texto plano** (UTF-8): se
pueden abrir con cualquier editor; la extensión solo identifica el lenguaje.

## Cómo Ejecutar

**Requisito:** Python 3.8 o superior. No hay que instalar ninguna librería.

```bash
# Desde la carpeta del proyecto
python3 src/main.py tests/valid/programa1.jogj

# Varios archivos a la vez
python3 src/main.py tests/invalid/errores1.jogj tests/invalid/errores2.jogj

# Además de mostrar la salida, guardarla en tests/salidas/<nombre>_salida.txt
python3 src/main.py tests/valid/programa1.jogj --guardar

# Regenerar las 5 salidas de tests/salidas/
python3 src/main.py tests/valid/*.jogj tests/invalid/*.jogj --guardar
```

En Windows se usa `python` en lugar de `python3`. El programa termina con
código 0 si no hubo errores léxicos y con código 1 si los hubo.

## Ejemplos de Uso

### Programa válido

```
$ python3 src/main.py tests/valid/programa1.jogj
==================================================================
  JOGJScript - Analizador Léxico
  Archivo: tests/valid/programa1.jogj
==================================================================

Lista de tokens:
    1: (PALABRA_RESERVADA, "function")                [1:1]
    2: (IDENTIFICADOR, "sumaDigitos")                 [1:10]
    3: (DELIMITADOR, "(")                             [1:21]
    4: (IDENTIFICADOR, "x")                           [1:22]
    5: (DELIMITADOR, ")")                             [1:23]
    6: (DELIMITADOR, "{")                             [1:25]
    7: (PALABRA_RESERVADA, "if")                      [2:3]
  ...
  132: (DELIMITADOR, ";")                             [15:19]

Resumen: 132 tokens, 0 error(es), 0 advertencia(s).
No se encontraron errores léxicos.
```

Cada token se muestra como `número: (CATEGORÍA, "lexema")` seguido de su
posición `[línea:columna]`.

### Programa con errores

```
$ python3 src/main.py tests/invalid/errores1.jogj
...
Lista de errores:
  Línea 2, Columna 5: Identificador inválido '123abc': un identificador no puede empezar con un dígito.
      2 | let 123abc = 5;
        |     ^^^^^^
  Línea 3, Columna 5: Identificador inválido '@var': contiene el carácter no permitido '@'.
      3 | let @var = 10;
        |     ^^^^
  Línea 6, Columna 15: Símbolo desconocido '$'.
      6 | let total = 5 $ 3;
        |               ^
  ...

Resumen: 36 tokens, 7 error(es), 0 advertencia(s).
```

Los errores no detienen el análisis: el lexer reporta cada uno y continúa con
el resto del programa.
