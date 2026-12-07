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
obstáculo fijo:  (7, 12) = 124
```

Además de las reglas básicas, el juego tiene dos reglas extra:

- **Obstáculo fijo:** la celda `124` termina la partida si la cabeza entra en ella, y nunca puede contener alimento.
- **Alimento especial:** cada tercera comida (3.ª, 6.ª, 9.ª…) vale 3 puntos en vez de 1, pero la serpiente crece igual una sola celda.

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
| `ADR X` | Declara una palabra que contiene la **dirección** de la etiqueta `X`; el ensamblador la calcula. |

Por esto cada rutina llamada con `JnS`, por ejemplo `DrawCell`, empieza con `HEX 0000`: esa celda no contiene lógica; es el espacio donde MARIE guarda la dirección a la que debe volver al ejecutar `JumpI DrawCell`.

## 3. Modelo de memoria y representación del juego

### Display

Las direcciones `0F00` a `0FFF` se usan como pantalla. Son exactamente 256 palabras, una por píxel/celda del tablero.

| Valor | Uso |
|---|---|
| `0000` | Fondo negro. |
| `03E0` | Segmento verde de la serpiente. |
| `7C00` | Alimento rojo. |
| `4210` | Obstáculo gris. |

Para pintar una posición `p`, el programa escribe el color en `0F00 + p`. La rutina `DrawCell` centraliza esa operación.

### Cuerpo de la serpiente

El cuerpo se guarda de cola a cabeza en `BodyStorage`, un bloque de 256 palabras que con el código actual empieza en `01BE`. `BodyBase` (`ADR BodyStorage`) apunta al primer elemento y `HeadPosition` guarda aparte la posicion de la cabeza:

```text
BodyStorage[0] = cola
BodyStorage[1..Length-2] = segmentos intermedios
BodyStorage[Length-1] = cabeza
HeadPosition = BodyStorage[Length-1]
```

Al moverse sin comer, el programa desplaza los segmentos una posicion hacia la cola y escribe la nueva cabeza al final. El arreglo admite hasta 256 segmentos.

### Secuencia de alimento

`FoodSequence` ocupa 256 palabras (con el código actual, desde `02BE`; `FoodSequenceBase` usa `ADR FoodSequence`) y contiene cada posicion del tablero una vez. `FoodIndex` elige el candidato; `PlaceFood` avanza por la lista circular hasta encontrar una celda libre. La tabla la genera `scripts\generar_comida.py` (ver la seccion de datos al final): empieza con 122, delante de la cabeza inicial, luego 105, 106 y 2, y el resto son posiciones mezcladas al azar con una semilla fija.

La comida se pinta automáticamente al comenzar y, después de comer, `MoveAfterEating` llama a `PlaceFood` para colocar la siguiente. No se necesita un comando para generar comida.

## 4. Flujo general del programa (`Main`)

`ORG 000` indica que el programa empieza en la dirección de memoria cero. `Main` realiza la preparación inicial:

1. Carga la longitud inicial (`InitialLength = 3`) en `Length` y establece `CurrentDirection` en derecha (`4`).
2. Inicializa `Score`, `GameState`, `FoodIndex` y `FoodCounter` en cero.
3. Llama a `InitializeSnake`, que copia la tabla `InitialBody` al cuerpo y pinta los segmentos iniciales.
4. Llama a `PlaceFood`, que ubica y pinta la comida inicial automáticamente.
5. Pinta el obstáculo: copia `ObstacleCell` a `DrawPosition`, `ObstacleColor` a `DrawColor` y llama a `DrawCell`.
6. Muestra el puntaje inicial (`0`).

El tablero no se limpia al arrancar: el display empieza en negro al ensamblar, por lo que basta con volver a ensamblar para empezar una partida limpia.

Después entra en `TurnStart`, el bucle principal. `ReadCommand` espera comandos: `1` arriba, `2` abajo, `3` izquierda y `4` derecha. Cada dirección válida fija el rumbo y avanza una casilla en ese mismo turno. Cada avance sigue este orden:

```text
leer un comando 1-4 (fija la direccion; otro valor se ignora)
        ↓
calcular la siguiente cabeza y comprobar pared/obstáculo/alimento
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

## 5. Direcciones de las tablas (`ADR`)

El programa accede a sus tres tablas mediante punteros: `InitialBodyBase` para `InitialBody`, `BodyBase` para `BodyStorage` y `FoodSequenceBase` para `FoodSequence`. Los tres punteros se declaran con `ADR`:

```text
InitialBodyBase,    ADR InitialBody
BodyBase,           ADR BodyStorage
FoodSequenceBase,   ADR FoodSequence
```

`ADR X` guarda la dirección de la etiqueta `X`, calculada por el ensamblador. Por eso se pueden agregar o quitar instrucciones antes de las tablas sin recalcular ninguna dirección: las tablas se desplazan y los punteros las siguen.

Antes, estos punteros eran constantes escritas a mano (`HEX 01B0` y `HEX 02B0`). Para que no dejaran de coincidir, el código conservaba relleno sin usar: la rutina `ClearDisplay` (que `Main` no llamaba), sus variables `ClearPointer` y `ClearCount`, la palabra `DisplayLayoutPad`, el bloque `TestAdvance` y la constante `AdvanceCommand` del antiguo comando `5`. Con `ADR` ese relleno se eliminó (27 palabras) y las tablas pasaron a `019F` y `029F`. Después, el obstáculo y el alimento especial agregaron instrucciones y variables, y las tablas se desplazaron solas a `01BE` y `02BE` sin cambiar ningún puntero.

La única dirección fija que queda es `DisplayBase = 0F00`, que no es una etiqueta del programa sino la zona de memoria que MARIE.js usa como pantalla.

## 6. Rutina `InitializeSnake`

La serpiente inicial se describe con dos datos: `InitialLength` y la tabla `InitialBody`, que tiene una `DEC` por segmento, de cola a cabeza:

```text
InitialLength,      DEC 3
InitialBodyBase,    ADR InitialBody
InitialBody,        DEC 119   / cola
                    DEC 120
                    DEC 121   / cabeza
```

`InitializeSnake` copia `Length` valores de `InitialBody` a `BodyStorage` con el patrón **puntero + contador**:

- `InitialReadPointer` comienza en `InitialBodyBase` y `BodyWritePointer` en `BodyBase`.
- `InitialCount` comienza en `Length`.
- En cada iteración, `LoadI InitialReadPointer` lee un segmento, `StoreI BodyWritePointer` lo guarda en el cuerpo y `Store HeadPosition` lo copia también a la cabeza (`StoreI` no modifica `AC`).
- Luego avanzan ambos punteros y disminuye el contador. Cuando llega a cero, `SkipCond 400` lleva a `InitialBodyCopied`.

Como el último valor copiado es la cabeza, al terminar queda:

```text
BodyStorage[0..2] = 119, 120, 121
HeadPosition      = 121
```

Para cambiar la longitud o la posición inicial basta con editar `InitialLength` y la tabla `InitialBody`; la rutina no se modifica.

Despues pinta los segmentos. `DrawReadPointer` empieza en `BodyBase` y `DrawCount` en `Length`. El bucle lee cada posicion mediante `LoadI DrawReadPointer`, la deja en `DrawPosition`, selecciona `SnakeColor` y llama a `DrawCell`.

Separar el guardado de los datos y el pintado permite que la lógica de pantalla no dependa del arreglo concreto que se esté dibujando.

## 7. Rutina `DrawCell`

Es una rutina pequeña pero reutilizada en varias partes:

```text
DisplayPointer = DisplayBase + DrawPosition
memoria[DisplayPointer] = DrawColor
```

No conoce si dibuja comida, cabeza, cuerpo o fondo. Sus dos parámetros implícitos son las variables compartidas `DrawPosition` y `DrawColor`. Por ejemplo:

- al borrar la cola, recibe posición de cola y color negro;
- al dibujar una cabeza, recibe la nueva posición y color verde;
- al colocar alimento, recibe la posición elegida y color rojo.

## 8. Lectura y validación de comandos (`ReadCommand`)

El usuario puede escribir uno de estos comandos:

| Entrada | Dirección |
|---:|---|
| 1 | Arriba |
| 2 | Abajo |
| 3 | Izquierda |
| 4 | Derecha |

Cada comando `1`–`4` válido actualiza `CurrentDirection` y `AcceptDirection` retorna desde `ReadCommand` (`JumpI ReadCommand`), así que en ese mismo turno el flujo calcula y realiza exactamente un avance. Cualquier otro valor (incluido `5`) vuelve a `RequestDirection` sin mover la serpiente.

### Validación de comandos

Las etiquetas `TestDirectionDown`, `TestDirectionLeft` y `TestDirectionRight` encadenan comparaciones. Si no coincide con ninguna dirección, `TestDirectionRight` salta a `RequestDirection`: el valor se rechaza y se vuelve a pedir entrada sin mover la serpiente.

Por ejemplo, al comparar contra arriba:

```text
RequestedDirection - DirectionUp == 0
```

Si da cero, `SkipCond 400` evita el salto a la siguiente prueba y lleva la ejecución a `DirectionIsValid`. Si no coincide, prueba el siguiente código.

### Bloqueo de giro de 180°

Una serpiente con más de un segmento no puede invertir su dirección directamente: si va a la derecha, no puede ir a la izquierda en el siguiente turno. Si `Length = 1`, la inversión sí es permitida, porque no produciría un choque consigo misma.

`FindOppositeDirection` calcula la opuesta de `CurrentDirection`:

```text
arriba ↔ abajo
izquierda ↔ derecha
```

Después `CompareWithOpposite` rechaza la petición si es igual a `OppositeDirection`; en ese caso vuelve a `RequestDirection`. De lo contrario, `AcceptDirection` copia la solicitud a `CurrentDirection` y vuelve a esperar un comando, sin mover la cabeza.

## 9. Cálculo de la siguiente cabeza (`CalculateNextHead`)

Esta rutina produce dos resultados:

- `NewHeadPosition`: celda a la que intentará moverse la cabeza.
- `AteFood`: `1` si esa celda contiene la comida actual; `0` en otro caso.

Si la celda es una pared o el obstáculo, la rutina no retorna: salta directamente a `WallCollision`.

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

Esto equivale a `HeadRow = HeadPosition / 16` y `HeadColumn = HeadPosition % 16`. `SkipCond 000` controla el momento en que una nueva resta haria el valor negativo.

### Aplicar la dirección y controlar paredes

La posición se actualiza según la dirección:

| Dirección | Condición de pared | Nueva posición |
|---|---|---|
| Arriba | `HeadRow = 0` | `HeadPosition - 16` |
| Abajo | `HeadRow = 15` | `HeadPosition + 16` |
| Izquierda | `HeadColumn = 0` | `HeadPosition - 1` |
| Derecha | `HeadColumn = 15` | `HeadPosition + 1` |

Antes de efectuar cada movimiento se comprueba el borde correspondiente. Si se intenta cruzarlo, el control pasa a `WallCollision` y no se modifica el cuerpo.

Para un efecto tipo Pac-Man, cambia los cuatro saltos a `WallCollision` en `CalculateNextHead` para asignar la posicion equivalente del lado opuesto: arriba `240 + HeadColumn`, abajo `HeadColumn`, izquierda `fila * 16 + 15` y derecha `fila * 16`. Cambiar solo `WallCollision` no sirve porque la posicion invalida se evita antes de llegar ahi. Las instrucciones extra que agregue ese cambio no obligan a recalcular direcciones, porque los punteros a las tablas usan `ADR`.

### Choque con el obstáculo

`CheckFood` primero compara `NewHeadPosition` con `ObstacleCell` (`124`). Si la resta es cero, la cabeza entraría en el obstáculo y el control pasa a `WallCollision`, igual que al chocar con una pared: la partida termina con `GameState = 1`.

```text
NewHeadPosition - ObstacleCell == 0  →  WallCollision
```

### Saber si se comió

Si no es el obstáculo, `CheckFoodCell` compara `NewHeadPosition` con `FoodPosition`. Si la resta es cero, almacena `1` en `AteFood`; de lo contrario, almacena `0`. Esta bandera decide las reglas de colisión y el tipo de movimiento posterior.

## 10. Colisión con el propio cuerpo (`CheckSelfCollision`)

La rutina compara la futura cabeza (`NewHeadPosition`) con los segmentos actualmente almacenados.

Hay un detalle importante de las reglas de Snake:

- **Si come**, la cola no se mueve. Por ello se compara contra todos los segmentos desde `BodyStorage[0]`.
- **Si no come**, la cola se elimina durante el movimiento. Por ello la busqueda empieza en `BodyStorage[1]` y permite entrar en la antigua celda de la cola.

El bloque inicial implementa esa excepcion: cuando `AteFood` vale cero, adelanta `ScanPointer` una palabra y resta uno a `ScanCount`. El bucle lee y compara cada segmento con la futura cabeza:

- salta a `SelfCollision` si coincide;
- avanza al siguiente segmento si no coincide;
- retorna si agotó los segmentos sin coincidencias.

El salto a `SelfCollision` es la respuesta fatal actual. Para que el choque no termine la partida, se debe reemplazar por la conducta deseada (por ejemplo, rebotar) y mantener coherentes `NewHeadPosition`, `HeadPosition` y `BodyStorage`; quitar solo el salto podria dejar la cabeza dentro del cuerpo.

## 11. Movimiento sin comida (`MoveWithoutFood`)

El tamaño de la serpiente no cambia. Conceptualmente transforma esto:

```text
[cola, s1, s2, ..., cabeza] → [s1, s2, ..., cabeza, nuevaCabeza]
```

El arreglo no es circular: cada segmento se copia una posicion hacia la cola.

1. Borra `BodyStorage[0]` de la pantalla.
2. `ShiftSource` empieza en `BodyBase + 1`; `ShiftDestination` empieza en `BodyBase`.
3. `ShiftBodyLoop` copia `Length - 1` segmentos hacia el inicio del arreglo.
4. `WriteMovedHead` escribe y dibuja `NewHeadPosition` en la ultima posicion.

Al ejecutarlo con **Step** o **Micro step**, el display puede mostrar brevemente solo dos cuadrados verdes: primero se pinta de negro la cola anterior y, unas instrucciones despues, se dibuja la nueva cabeza. Al terminar el movimiento vuelven a verse los tres segmentos. No es que la serpiente se encoja y crezca: `Length` no cambia en un movimiento normal; solo aumenta al comer.

El orden de copia es de izquierda a derecha: primero se lee el segmento anterior y luego se sobrescribe su posicion previa.

## 12. Movimiento al comer (`MoveAfterEating`)

Cuando la cabeza alcanza alimento, la cola permanece donde está y la longitud aumenta una unidad.

1. Guarda `NewHeadPosition` en `BodyStorage[Length]`, sin mover la cola.
2. Incrementa `Length` en uno y dibuja la nueva cabeza.
3. Actualiza el puntaje con la regla del alimento especial (ver abajo).
4. Muestra el nuevo puntaje mediante `Output`.
5. Comprueba si `Length = BoardCells`.
   - Si sí, no queda celda libre: salta a `BoardCompleted`.
   - Si no, avanza `FoodIndex` y llama automaticamente a `PlaceFood`.

El indice se incrementa antes de buscar otra comida. Si llega a 256 (`BoardCells`), vuelve a cero.

### Alimento especial (cada tercera comida)

La variable `FoodCounter` cuenta las comidas: empieza en 0 (`Main` la inicializa) y en cada comida aumenta en uno. Cuando llega a 3, la comida es especial:

```text
FoodCounter = FoodCounter + 1
si FoodCounter - 3 == 0:        / tercera comida
    FoodCounter = 0
    Score = Score + 3
si no:                          / comida normal
    Score = Score + 1
```

En MARIE, `Subt Three` deja `FoodCounter - 3` en `AC`. Si es cero, `SkipCond 400` se salta el `Jump NormalFoodScore`; el siguiente `Store FoodCounter` guarda ese 0 (reinicia el contador sin necesitar `Load Zero`) y se suma `Three`. Si no es cero, `NormalFoodScore` suma `One`. Ambos caminos llegan a `ScoreUpdated`, que carga `Score` para el `Output`.

El crecimiento no depende del tipo de comida: `Length` aumenta siempre en uno, así que la comida especial solo cambia el puntaje. Con las comidas 122, 105 y 2 de la secuencia, el puntaje avanza `1, 2, 5`.

## 13. Colocación del alimento (`PlaceFood`)

La rutina garantiza que el alimento nunca se coloque sobre la serpiente ni sobre el obstáculo.

1. Lee el valor de `FoodSequenceBase + FoodIndex` con acceso indirecto.
2. Si el candidato es `ObstacleCell` (`124`), lo descarta y salta a `FoodCellOccupied`.
3. Si no, `CheckFoodAgainstBody` recorre las `Length` posiciones de `BodyStorage`.
4. Si algún segmento coincide con el candidato, `FoodCellOccupied` incrementa `FoodIndex` y prueba el siguiente.
5. La lista contiene las 256 posiciones; cuando `FoodIndex` alcanza 256, vuelve a cero.
6. Al encontrar una libre, copia `FoodPosition` a `DrawPosition`, selecciona `FoodColor` y llama a `DrawCell`.

Se ejecuta al empezar la partida y automaticamente despues de comer. Para limitar la comida a numeros primos, hay que comprobar la primalidad de cada candidato en esta rutina; tambien se debe detectar que no haya candidatos primos libres para evitar un ciclo infinito.

## 14. Final de la partida (`WallCollision`, `SelfCollision`, `BoardCompleted` y `FinishGame`)

Las tres condiciones terminales usan `GameState` como código de salida:

| Código | Etiqueta | Significado |
|---:|---|---|
| 1 | `WallCollision` | La nueva cabeza intentó salir del tablero o entrar en el obstáculo. |
| 2 | `SelfCollision` | La nueva cabeza chocó con un segmento que no se iba a liberar. |
| 3 | `BoardCompleted` | La serpiente ocupó las 256 celdas. |

**Limitación del estado 3:** con el obstáculo solo quedan 255 celdas libres, pero `MoveAfterEating` sigue comparando `Length` con `BoardCells` (256). Si la serpiente llegara a 255 segmentos, `PlaceFood` no encontraría ninguna celda libre y quedaría en un ciclo infinito, por lo que el estado 3 ya no se puede alcanzar. En una partida normal no se llega a esa longitud. Para corregirlo bastaría con comparar `Length` con una constante `FreeCells, DEC 255` solo en esa comprobación; los reinicios de `FoodIndex` deben seguir usando `BoardCells`, porque la lista tiene 256 entradas.

Todas convergen en `FinishGame`, que genera dos salidas en este orden:

```text
GameState
Score
```

Finalmente `Halt` detiene el simulador. Antes de esas dos salidas, el programa ya emitió una salida de puntaje inicial y una por cada alimento comido. Por eso los **dos últimos valores** siempre son la razón de fin y el puntaje definitivo.

## 15. Constantes y variables

Las constantes declaran valores que no cambian durante la ejecución.

| Grupo | Nombres | Finalidad |
|---|---|---|
| Números base | `Zero`, `One`, `Two`, `Three`, `Sixteen`, `Fifteen`, `BoardCells` | Evitan literales repetidos y permiten cálculos. |
| Dirección | `DirectionUp`, `DirectionDown`, `DirectionLeft`, `DirectionRight` | Códigos 1–4: cada uno fija el rumbo y avanza una casilla. |
| Estado inicial | `InitialLength`, `InitialBodyBase`, tabla `InitialBody` | Longitud y segmentos de partida (de cola a cabeza). |
| Obstáculo | `ObstacleCell` (`124`), `ObstacleColor` (`4210`) | Posición y color del obstáculo fijo. |
| Colores y bases | `BackgroundColor`, `SnakeColor`, `FoodColor`, `DisplayBase`, `BodyBase`, `FoodSequenceBase` | Configuran pantalla y zonas de memoria. Las bases de tablas usan `ADR`; `DisplayBase` es fija (`0F00`). |

Las demás etiquetas son variables modificables. Su función puede agruparse así:

| Grupo | Variables | Finalidad |
|---|---|---|
| Estado principal | `Length`, `CurrentDirection`, `HeadPosition`, `FoodPosition`, `FoodIndex`, `Score`, `GameState`, `AteFood`, `FoodCounter` | Estado persistente de la partida. `FoodCounter` cuenta las comidas (0–3) para el alimento especial. |
| Entrada | `RequestedDirection`, `OppositeDirection` | Validación de la acción del usuario. |
| Coordenadas | `NewHeadPosition`, `PositionRemainder`, `HeadRow`, `HeadColumn` | Cálculo del próximo movimiento. |
| Dibujo | `DisplayPointer`, `DrawPosition`, `DrawColor`, `DrawReadPointer`, `DrawCount` | Parámetros y contadores para la pantalla. |
| Recorridos | `InitialReadPointer`, `InitialCount`, `BodyWritePointer`, `ScanPointer`, `ScanCount`, `ShiftSource`, `ShiftDestination`, `ShiftCount`, `FoodPointer` | Punteros y contadores temporales. |

En ensamblador no existen variables locales automáticas. Estas variables temporales son globales y se reutilizan, por lo que las subrutinas están diseñadas para ejecutarse una a la vez, no de forma concurrente.

## 16. Reserva de memoria

Mapa de memoria con el código actual:

| Zona | Direcciones |
|---|---|
| Código, constantes y variables | `0000`–`01BD` |
| `BodyStorage` | `01BE`–`02BD` |
| `FoodSequence` | `02BE`–`03BD` |
| Display | `0F00`–`0FFF` |

Las direcciones de las dos tablas dependen del tamaño del código anterior. No hace falta mantenerlas fijas, porque `BodyBase` y `FoodSequenceBase` se calculan con `ADR`.

### `BodyStorage`

El cuerpo utiliza 256 palabras. En cada turno solo las primeras `Length` posiciones contienen el cuerpo. `MoveWithoutFood` desplaza esos valores y `MoveAfterEating` añade uno al final.

### `FoodSequence` (256 valores)

La tabla ocupa 256 palabras y contiene cada posicion del tablero una vez. `py -3 scripts\generar_comida.py` crea `scripts\comida.txt` con las 256 instrucciones `DEC`; copia los valores para reemplazar las instrucciones de la tabla, conservando la etiqueta `FoodSequence`. Las cuatro primeras posiciones son fijas (122, 105, 106 y 2): 122 hace que la comida aparezca delante de la cabeza inicial y las demas mantienen los resultados de las pruebas. Las otras 252 se mezclan al azar con la semilla 2026, asi que el resultado se puede repetir. La tabla actual de `Snake.mas` es exactamente esa salida.

## 17. Ejemplo de un turno inicial

Al comenzar, `CurrentDirection` ya es derecha. Si se introduce `4`:

1. `ReadCommand` acepta `4` (derecha) y retorna.
2. `CalculateNextHead` calcula la posición 122, una casilla a la derecha.
3. `CheckFood` detecta que la comida está en la posición 122.
4. `MoveAfterEating` agrega la cabeza, incrementa la longitud, suma 1 al puntaje (es la primera comida, `FoodCounter` pasa a 1) y llama a `PlaceFood`.
5. `PlaceFood` escoge la siguiente celda libre de la tabla (105); no se presiona una tecla para generarla.
6. El programa vuelve a esperar un comando. Cada nuevo `1`–`4` gira (si no es 180°) y avanza una casilla.

## 18. Cómo ejecutar y observar el programa

1. Abrir `Código Snake/Snake.mas` en [MARIE.js](https://marie.js.org/).
2. Ensamblar y ejecutar.
3. Abrir la pestaña **Display** para observar el tablero.
4. Al pedirse una entrada, escribir `1` (arriba), `2` (abajo), `3` (izquierda) o `4` (derecha); la serpiente avanza una casilla en esa dirección.
5. La comida aparece automáticamente al iniciar y se reemplaza automáticamente al comerla. No se introduce ningún comando para la comida.
6. Consultar las salidas numéricas para ver el puntaje y, al final, el estado de cierre. Las secuencias de pruebas manuales y sus resultados esperados están en `README.md`.

`README.md` incluye nueve secuencias manuales para verificar comandos inválidos y las cuatro direcciones, movimiento sin comer, crecimiento y colocación automática de comida, choque con la pared, choque con el cuerpo, rechazo del giro de 180°, entrada en la celda que libera la cola, alimento especial y choque con el obstáculo.

## 19. Idea central del diseño

El programa resuelve Snake con cinco ideas simples y consistentes:

1. Cada coordenada del tablero se reduce a un unico numero de 0 a 255.
2. El cuerpo se guarda de cola a cabeza en `BodyStorage`; el movimiento normal desplaza el arreglo.
3. Cada turno el usuario ingresa `1`–`4` y la serpiente avanza una casilla en esa dirección; no hay movimiento automatico.
4. Al comer, la serpiente crece una celda, suma 1 punto (3 en cada tercera comida) y la siguiente comida se coloca automaticamente, nunca sobre el cuerpo ni sobre el obstáculo.
5. La pantalla es otro bloque de memoria y se actualiza escribiendo un color en `0F00 + posicion`.

Ese diseño evita estructuras complejas que MARIE no posee y permite implementar todas las reglas esenciales del juego solo con comparaciones, sumas, restas, saltos y acceso indirecto a memoria.
