# Informe técnico: `Snake.mas`

## 1. Qué es este proyecto

El proyecto implementa el juego **Snake** para el simulador educativo [MARIE.js](https://marie.js.org/). No es un programa de alto nivel: está escrito en ensamblador de la máquina hipotética MARIE, por lo que cada instrucción opera directamente sobre memoria y sobre un único registro de trabajo llamado **AC** (acumulador).

El tablero mide 16 × 16, es decir, tiene 256 celdas. Cada celda se representa con un número entre 0 y 255:

```text
posición = fila × 16 + columna
```

Por ejemplo, la celda `(7, 9)` es `7 × 16 + 9 = 121`.

El juego comienza así:

```text
cola  (7, 7) = 119  ──>  (7, 8) = 120  ──>  cabeza (7, 9) = 121
dirección inicial: derecha
primer alimento: (7, 10) = 122
```

## 2. Conceptos de MARIE necesarios para leer el código

MARIE tiene un acumulador (`AC`). Casi todas las operaciones cargan un valor allí, lo calculan y, si hace falta conservarlo, lo guardan en memoria.

| Instrucción | Significado en este programa |
|---|---|
| `Load X` | Copia el contenido de `X` en `AC`. |
| `Store X` | Copia `AC` en `X`. |
| `Add X` / `Subt X` | Suma o resta el contenido de `X` a `AC`. |
| `Input` / `Output` | Lee un número del usuario o muestra el valor de `AC`. |
| `Jump X` | Salto incondicional a la etiqueta `X`. |
| `SkipCond 000` | Omite la siguiente instrucción si `AC < 0`. |
| `SkipCond 400` | Omite la siguiente instrucción si `AC = 0`. |
| `SkipCond 800` | Omite la siguiente instrucción si `AC > 0`. |
| `LoadI P` | Carga el dato cuya dirección está guardada en `P` (lectura indirecta). |
| `StoreI P` | Guarda en la dirección que está almacenada en `P` (escritura indirecta). |
| `JnS R` | Llama a la subrutina `R`: guarda la dirección de retorno en la primera palabra de `R` y continúa en la siguiente. |
| `JumpI R` | Regresa de una subrutina usando la dirección de retorno guardada por `JnS`. |
| `DEC` / `HEX` | Declara una palabra de memoria decimal o hexadecimal. |

Por esto cada rutina llamada con `JnS`, por ejemplo `ClearDisplay`, empieza con `HEX 0000`: esa celda no contiene lógica; es el espacio donde MARIE guarda la dirección a la que debe volver al ejecutar `JumpI ClearDisplay`.

## 3. Modelo de memoria y representación del juego

### Display

Las direcciones `0F00` a `0FFF` se usan como pantalla. Son exactamente 256 palabras, una por píxel/celda del tablero.

| Valor | Uso |
|---|---|
| `0000` | Fondo negro. |
| `03E0` | Segmento verde de la serpiente. |
| `7C00` | Alimento rojo. |

Para pintar una posición `p`, el programa escribe el color en `0F00 + p`. La rutina `DrawCell` centraliza esa operación.

### Cuerpo de la serpiente

`BodyStorage` reserva 256 palabras desde `01AA` hasta `02A9`. El arreglo se organiza de **cola a cabeza**:

```text
BodyStorage[0]              = cola
BodyStorage[1..Length - 2]  = segmentos intermedios
BodyStorage[Length - 1]     = cabeza
HeadPosition                = misma posición que BodyStorage[Length - 1]
```

Se reserva espacio para 256 segmentos porque ese es el máximo de celdas que puede ocupar la serpiente. Aunque inicialmente solo usa tres, así puede crecer sin recolocar datos.

### Secuencia de alimento

`FoodSequence`, en `02AA..03A9`, también ocupa 256 palabras. Es una permutación determinista de todas las posiciones del tablero; no genera números aleatorios. `FoodIndex` elige el candidato actual y `PlaceFood` avanza por la secuencia hasta encontrar una celda libre.

Sus primeros valores son `122`, `105` y `106`. De este modo, el primer alimento aparece delante de la cabeza y los siguientes resultados son reproducibles, algo útil para probar el programa.

## 4. Flujo general del programa (`Main`, líneas 20–46)

`ORG 000` indica que el programa empieza en la dirección de memoria cero. `Main` realiza la preparación inicial:

1. Llama a `ClearDisplay` para dejar las 256 celdas negras.
2. Carga la longitud inicial (`3`) en `Length`.
3. Establece `CurrentDirection` en derecha (`4`).
4. Inicializa `Score`, `GameState` y `FoodIndex` en cero.
5. Llama a `InitializeSnake`, que registra y pinta los tres segmentos iniciales.
6. Llama a `PlaceFood`, que ubica y pinta el alimento inicial.
7. Muestra el puntaje inicial (`0`).

Después entra en `TurnStart`, el bucle principal. Cada turno sigue este orden:

```text
leer dirección válida
        ↓
calcular la siguiente cabeza y comprobar pared/alimento
        ↓
comprobar choque con el cuerpo
        ↓
¿comió?
 ├─ no → mover sin crecer
 └─ sí → mover, crecer, sumar puntaje y crear alimento
        ↓
volver a iniciar otro turno
```

Una colisión no vuelve al bucle: las rutinas de detección saltan a `FinishGame`, muestran el motivo y el puntaje final, y ejecutan `Halt`.

## 5. Rutina `ClearDisplay` (líneas 48–66)

Su responsabilidad es borrar todo el tablero.

- `ClearPointer` comienza con `DisplayBase` (`0F00`).
- `ClearCount` comienza con `BoardCells` (`256`).
- En cada iteración, `StoreI ClearPointer` escribe `BackgroundColor` en la dirección que señala el puntero.
- Luego incrementa el puntero y decrementa el contador.
- Cuando el contador llega a cero, `SkipCond 400` hace que el flujo salte a `JumpI ClearDisplay`, el retorno de la subrutina.

Es el patrón de recorrido secuencial más básico del programa: **puntero + contador**.

## 6. Rutina `InitializeSnake` (líneas 68–106)

Primero guarda los valores iniciales `119`, `120` y `121` en las tres primeras posiciones de `BodyStorage`.

```text
BodyStorage[0] = InitialTail   = 119
BodyStorage[1] = InitialMiddle = 120
BodyStorage[2] = InitialHead   = 121
HeadPosition   = 121
```

`BodyWritePointer` actúa como índice indirecto: guarda la dirección del siguiente espacio del arreglo. `StoreI BodyWritePointer` escribe la posición del segmento en esa dirección.

Después pinta los segmentos. `DrawReadPointer` empieza al comienzo del cuerpo y `DrawCount` en `Length`. El bucle lee cada posición mediante `LoadI DrawReadPointer`, la deja en `DrawPosition`, selecciona `SnakeColor` y llama a `DrawCell`.

Separar el guardado de los datos y el pintado permite que la lógica de pantalla no dependa del arreglo concreto que se esté dibujando.

## 7. Rutina `DrawCell` (líneas 108–115)

Es una rutina pequeña pero reutilizada en varias partes:

```text
DisplayPointer = DisplayBase + DrawPosition
memoria[DisplayPointer] = DrawColor
```

No conoce si dibuja comida, cabeza, cuerpo o fondo. Sus dos parámetros implícitos son las variables compartidas `DrawPosition` y `DrawColor`. Por ejemplo:

- al borrar la cola, recibe posición de cola y color negro;
- al dibujar una cabeza, recibe la nueva posición y color verde;
- al colocar alimento, recibe la posición elegida y color rojo.

## 8. Lectura y validación de dirección (`ReadValidDirection`, líneas 117–180)

El usuario escribe una dirección por turno:

| Entrada | Dirección |
|---:|---|
| 1 | Arriba |
| 2 | Abajo |
| 3 | Izquierda |
| 4 | Derecha |

### Validación de rango

Las etiquetas `TestDirectionDown`, `TestDirectionLeft` y `TestDirectionRight` encadenan comparaciones. Cada bloque resta uno de los valores admitidos a `RequestedDirection`.

Por ejemplo, al comparar contra arriba:

```text
RequestedDirection - DirectionUp == 0
```

Si da cero, `SkipCond 400` evita el salto a la siguiente prueba y lleva la ejecución a `DirectionIsValid`. Si no coincide, prueba el siguiente código. Si no coincide con ninguno, salta a `RequestDirection` y vuelve a pedir entrada.

### Bloqueo de giro de 180°

Una serpiente con más de un segmento no puede invertir su dirección directamente: si va a la derecha, no puede ir a la izquierda en el siguiente turno. Si `Length = 1`, la inversión sí es permitida, porque no produciría un choque consigo misma.

`FindOppositeDirection` calcula la opuesta de `CurrentDirection`:

```text
arriba ↔ abajo
izquierda ↔ derecha
```

Después `CompareWithOpposite` rechaza la petición si es igual a `OppositeDirection`; en ese caso vuelve a `RequestDirection`. De lo contrario, `AcceptDirection` copia la solicitud a `CurrentDirection` y retorna.

## 9. Cálculo de la siguiente cabeza (`CalculateNextHead`, líneas 182–260)

Esta rutina produce dos resultados:

- `NewHeadPosition`: celda a la que intentará moverse la cabeza.
- `AteFood`: `1` si esa celda contiene la comida actual; `0` en otro caso.

### Obtener fila y columna

MARIE no tiene división ni módulo. Para hallar la fila y la columna de `HeadPosition`, el programa resta 16 repetidamente:

```text
PositionRemainder = HeadPosition
HeadRow = 0
mientras PositionRemainder - 16 no sea negativo:
    PositionRemainder -= 16
    HeadRow += 1
HeadColumn = PositionRemainder
```

Esto equivale a `HeadRow = HeadPosition / 16` y `HeadColumn = HeadPosition % 16`. `SkipCond 000` controla el momento en que una nueva resta haría el valor negativo.

### Aplicar la dirección y controlar paredes

La posición se actualiza según la dirección:

| Dirección | Condición de pared | Nueva posición |
|---|---|---|
| Arriba | `HeadRow = 0` | `HeadPosition - 16` |
| Abajo | `HeadRow = 15` | `HeadPosition + 16` |
| Izquierda | `HeadColumn = 0` | `HeadPosition - 1` |
| Derecha | `HeadColumn = 15` | `HeadPosition + 1` |

Antes de efectuar cada movimiento se comprueba el borde correspondiente. Si se intenta cruzarlo, el control pasa a `WallCollision` y no se modifica el cuerpo.

### Saber si se comió

`CheckFood` compara `NewHeadPosition` con `FoodPosition`. Si la resta es cero, almacena `1` en `AteFood`; de lo contrario, almacena `0`. Esta bandera decide las reglas de colisión y el tipo de movimiento posterior.

## 10. Colisión con el propio cuerpo (`CheckSelfCollision`, líneas 262–293)

La rutina compara la futura cabeza (`NewHeadPosition`) con los segmentos actualmente almacenados.

Hay un detalle correcto e importante de las reglas de Snake:

- **Si come**, la cola no se mueve. Por ello se compara contra todos los segmentos, incluido `BodyStorage[0]`.
- **Si no come**, la cola se elimina antes de que la nueva cabeza quede visible. Por ello se empieza a comparar en `BodyStorage[1]` y se permite entrar en la antigua celda de la cola.

El bloque de líneas 269–277 implementa exactamente esa excepción. Cuando `AteFood` vale cero, adelanta `ScanPointer` una posición y resta uno a `ScanCount`. Después, el bucle lee cada segmento con `LoadI ScanPointer`, lo compara y:

- salta a `SelfCollision` si coincide;
- avanza al siguiente segmento si no coincide;
- retorna si agotó los segmentos sin coincidencias.

## 11. Movimiento sin comida (`MoveWithoutFood`, líneas 295–338)

El tamaño de la serpiente no cambia. Conceptualmente transforma esto:

```text
[cola, s1, s2, ..., cabeza] → [s1, s2, ..., cabeza, nuevaCabeza]
```

Como el arreglo conserva la misma longitud, en realidad sobrescribe desde el principio:

1. Lee `BodyStorage[0]`, la cola, y la dibuja con el color de fondo para borrarla de la pantalla.
2. Inicializa `ShiftSource` en `BodyBase + 1` y `ShiftDestination` en `BodyBase`.
3. Copia `Length - 1` elementos de la fuente al destino. Así, el antiguo segundo segmento pasa a ser cola, el tercero pasa a ser el segundo, etc.
4. Calcula la última celda como `BodyBase + Length - 1`.
5. Escribe allí `NewHeadPosition` y la guarda también en `HeadPosition`.
6. Dibuja esa nueva cabeza en verde.

El desplazamiento se hace de izquierda a derecha porque la fuente siempre está una posición por delante del destino; así, ningún valor necesario se pierde antes de ser leído.

## 12. Movimiento al comer (`MoveAfterEating`, líneas 340–375)

Cuando la cabeza alcanza alimento, la cola permanece donde está y la longitud aumenta una unidad.

1. Calcula `BodyBase + Length`, que es el primer espacio libre justo después de la cabeza antigua.
2. Guarda allí `NewHeadPosition`.
3. Actualiza `HeadPosition` y dibuja la nueva cabeza.
4. Incrementa `Length` y `Score`.
5. Muestra el nuevo puntaje mediante `Output`.
6. Comprueba si `Length = BoardCells`.
   - Si sí, no queda celda libre: salta a `BoardCompleted`.
   - Si no, avanza `FoodIndex` y llama a `PlaceFood`.

El índice se incrementa antes de buscar la siguiente comida para no repetir el alimento que acaba de ser comido. Si llega a 256, vuelve a cero y sigue la secuencia de forma circular.

## 13. Colocación del alimento (`PlaceFood`, líneas 377–420)

La rutina garantiza que el alimento nunca se coloque sobre la serpiente.

1. Calcula la dirección `FoodSequenceBase + FoodIndex`.
2. Lee indirectamente esa palabra y la guarda como `FoodPosition`.
3. Recorre los `Length` segmentos del cuerpo.
4. Si algún segmento coincide con el candidato, incrementa `FoodIndex` y prueba el siguiente candidato de la secuencia.
5. Si termina el recorrido sin coincidencias, copia `FoodPosition` a `DrawPosition`, selecciona `FoodColor` y llama a `DrawCell`.

El recorrido es circular: al alcanzar el final de las 256 entradas, `FoodIndex` se reinicia a cero. Como la secuencia contiene todas las celdas y la partida solo intenta colocar comida si aún queda al menos una libre, siempre encontrará una posición válida.

## 14. Final de la partida (`WallCollision`, `SelfCollision`, `BoardCompleted` y `FinishGame`, líneas 422–435)

Las tres condiciones terminales usan `GameState` como código de salida:

| Código | Etiqueta | Significado |
|---:|---|---|
| 1 | `WallCollision` | La nueva cabeza intentó salir del tablero. |
| 2 | `SelfCollision` | La nueva cabeza chocó con un segmento que no se iba a liberar. |
| 3 | `BoardCompleted` | La serpiente ocupó las 256 celdas. |

Todas convergen en `FinishGame`, que genera dos salidas en este orden:

```text
GameState
Score
```

Finalmente `Halt` detiene el simulador. Antes de esas dos salidas, el programa ya emitió una salida de puntaje inicial y una por cada alimento comido. Por eso los **dos últimos valores** siempre son la razón de fin y el puntaje definitivo.

## 15. Constantes y variables (líneas 437–487)

Las líneas 438–458 declaran valores que no cambian durante la ejecución.

| Grupo | Nombres | Finalidad |
|---|---|---|
| Números base | `Zero`, `One`, `Two`, `Three`, `Sixteen`, `Fifteen`, `BoardCells` | Evitan literales repetidos y permiten cálculos. |
| Dirección | `DirectionUp`, `DirectionDown`, `DirectionLeft`, `DirectionRight` | Códigos de entrada 1–4. |
| Estado inicial | `InitialLength`, `InitialTail`, `InitialMiddle`, `InitialHead` | Describen el estado de partida. |
| Colores y bases | `BackgroundColor`, `SnakeColor`, `FoodColor`, `DisplayBase`, `BodyBase`, `FoodSequenceBase` | Configuran pantalla y zonas de memoria. |

Las líneas 460–487 son variables modificables. Su función puede agruparse así:

| Grupo | Variables | Finalidad |
|---|---|---|
| Estado principal | `Length`, `CurrentDirection`, `HeadPosition`, `FoodPosition`, `FoodIndex`, `Score`, `GameState`, `AteFood` | Estado persistente de la partida. |
| Entrada | `RequestedDirection`, `OppositeDirection` | Validación de la acción del usuario. |
| Coordenadas | `NewHeadPosition`, `PositionRemainder`, `HeadRow`, `HeadColumn` | Cálculo del próximo movimiento. |
| Dibujo | `DisplayPointer`, `DrawPosition`, `DrawColor`, `DrawReadPointer`, `DrawCount` | Parámetros y contadores para la pantalla. |
| Recorridos | `ClearPointer`, `ClearCount`, `BodyWritePointer`, `ScanPointer`, `ScanCount`, `ShiftSource`, `ShiftDestination`, `ShiftCount`, `FoodPointer` | Punteros y contadores temporales. |

En ensamblador no existen variables locales automáticas. Estas variables temporales son globales y se reutilizan, por lo que las subrutinas están diseñadas para ejecutarse una a la vez, no de forma concurrente.

## 16. Los dos arreglos grandes

### `BodyStorage` (líneas 489–745)

Son 256 declaraciones `DEC 0`. Al iniciar no contienen segmentos reales; solo reservan el bloque de memoria. `InitializeSnake`, `MoveWithoutFood` y `MoveAfterEating` escriben las posiciones efectivas según avanza la partida.

No hay que interpretar cada cero como una parte de la serpiente: solo las posiciones desde `0` hasta `Length - 1` son válidas en cada instante.

### `FoodSequence` (líneas 747–1004)

Contiene las 256 posiciones del tablero una vez cada una. Es una lista de datos, no un segundo algoritmo. La elección se hizo para que los primeros alimentos sean previsibles:

```text
índice 0 → 122  (primer alimento)
índice 1 → 105  (segundo candidato)
índice 2 → 106  (tercer candidato)
```

Después aparecen las demás celdas. Si alguna está ocupada, `PlaceFood` no la usa y sigue con la siguiente. Esta estrategia sustituye un generador aleatorio y hace que las pruebas sean repetibles.

## 17. Ejemplo de un turno inicial

Si, al comenzar, la persona introduce `4` (derecha):

1. `ReadValidDirection` acepta `4`; no es el opuesto de la dirección actual.
2. `CalculateNextHead` calcula fila 7, columna 9 y propone la posición `121 + 1 = 122`.
3. `CheckFood` detecta que `122 = FoodPosition`; deja `AteFood = 1`.
4. `CheckSelfCollision` revisa los tres segmentos, porque al comer la cola no se liberará, y no hay choque.
5. `MoveAfterEating` añade `122` después de `121`, cambia `Length` de 3 a 4 y `Score` de 0 a 1.
6. `FoodIndex` pasa de 0 a 1; `PlaceFood` consulta la celda 105, que está libre, y la pinta de rojo.
7. El flujo vuelve a `TurnStart` y espera otra dirección.

## 18. Cómo ejecutar y observar el programa

1. Abrir `Snake.mas` en [MARIE.js](https://marie.js.org/).
2. Ensamblar y ejecutar.
3. Abrir la pestaña **Display** para observar el tablero.
4. Al pedirse una entrada, escribir `1`, `2`, `3` o `4` y confirmar.
5. Consultar las salidas numéricas para ver el puntaje y, al final, el estado de cierre.

`README.md` incluye secuencias manuales para verificar entradas inválidas, crecimiento, choque con paredes, choque propio, giro de 180° y la regla especial de entrar en la celda de cola que se libera.

## 19. Idea central del diseño

El programa resuelve Snake con cuatro ideas simples y consistentes:

1. Cada coordenada del tablero se reduce a un único número de 0 a 255.
2. El cuerpo se guarda ordenado de cola a cabeza en un arreglo de memoria.
3. El movimiento sin comida desplaza ese arreglo; comer añade una nueva cabeza sin mover la cola.
4. La pantalla es otro bloque de memoria y se actualiza escribiendo un color en `0F00 + posición`.

Ese diseño evita estructuras complejas que MARIE no posee y permite implementar todas las reglas esenciales del juego solo con comparaciones, sumas, restas, saltos y acceso indirecto a memoria.
