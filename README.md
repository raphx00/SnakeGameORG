# Snake para MARIE.js

Proyecto final de **Organización de Computadores** (CMP 3004), Universidad San Francisco de Quito.

**Integrantes:** Pablo Galarza, Raphaela Cañadas y Vanessa Almagro.

## Entregables

| Entregable | Archivo |
|---|---|
| Programa en MARIE | [`Snake.mas`](Snake.mas) |
| Script de apoyo | [`scripts/generar_comida.py`](scripts/generar_comida.py) y su salida [`scripts/comida.txt`](scripts/comida.txt) |
| Póster | [`Poster/Poster_Snake_MARIE_v5.pdf`](Poster/Poster_Snake_MARIE_v5.pdf) (fuente: [`Poster/poster_v2/poster_v2.html`](Poster/poster_v2/poster_v2.html)) |
| Explicación del código | [`INFORME_CODIGO.md`](INFORME_CODIGO.md) |

## Cómo ejecutar

Abre [`Snake.mas`](Snake.mas) en [MARIE.js](https://marie.js.org/), ensambla y ejecuta. Consulta la pestaña **Display** para ver el tablero de 16 × 16.

El tablero usa la memoria de display `0F00..0FFF`, con posiciones `fila × 16 + columna`.

- `0000`: fondo negro.
- `03E0`: serpiente verde.
- `7C00`: alimento rojo.

La serpiente empieza con tres segmentos en (7,7), (7,8) y (7,9), de cola a cabeza (tabla `InitialBody`), y dirección derecha. `BodyStorage` conserva el cuerpo y `HeadPosition` la posición de la cabeza. El primer alimento aparece delante de la cabeza en (7,10). Los siguientes se toman en orden de la tabla `FoodSequence`: primero 105, 106 y 2, y después posiciones mezcladas al azar por `scripts/generar_comida.py`. Si una posición está ocupada por la serpiente, se salta a la siguiente.

Los comandos son `1` arriba, `2` abajo, `3` izquierda y `4` derecha. En cada turno se ingresa una dirección y la serpiente avanza una celda en esa dirección. Cualquier otro valor (por ejemplo `5` o `9`) se rechaza y se pide otro sin mover la serpiente; también se rechaza el giro de 180 grados cuando la serpiente tiene más de una celda. La comida aparece al iniciar y, cada vez que se come, el programa coloca otra automáticamente.

El puntaje se muestra con `OUTPUT` al inicio y después de cada comida. Al terminar, los dos últimos valores de salida son `GameState` y el puntaje final: `1` significa pared, `2` cuerpo propio y `3` tablero completo. Después el programa ejecuta `Halt`.

## Pruebas manuales

Antes de cada prueba, vuelve a ensamblar y ejecutar para empezar una partida nueva (el display no se limpia solo). Cada vez que MARIE.js pida un valor, escribe **un solo número** y confirma con Enter. No escribas las comas ni pegues toda la secuencia: ingresa los números de arriba hacia abajo, uno por solicitud. La salida `0` del inicio es el puntaje inicial, no un comando.

1. **Comandos inválidos y direcciones.** Ingresa `9`, `5`, `2`, `3`, `1`, `4`. El `9` y el `5` se rechazan sin mover la serpiente. Cada dirección válida avanza una casilla: abajo, izquierda, arriba y derecha. El cuerpo termina en `136, 120, 121` (cola a cabeza).
2. **Movimiento sin comer.** Ingresa `2`. La serpiente baja de `(7,9)` a `(8,9)` y la longitud sigue en 3.
3. **Comer y crecer.** Ingresa `4`. La cabeza llega al alimento en `(7,10)`, el puntaje pasa a 1 y la longitud a 4. El siguiente alimento aparece en `105` = `(6,9)`.
4. **Choque con la pared.** Ingresa `1` ocho veces. Los siete primeros avances llevan la cabeza a la fila superior y el octavo intenta salir del tablero. El juego termina con estado `1` y puntaje `0`.
5. **Choque con el cuerpo.** Ingresa `4`, `1`, `3`, `2`. La serpiente come dos veces y luego baja hacia una celda de su cuerpo. El juego termina con estado `2` y puntaje `2`.
6. **Giro de 180° rechazado.** Ingresa `3` y luego `4`. Como la serpiente va a la derecha, `3` (izquierda) se rechaza sin moverla; `4` avanza.
7. **Celda que libera la cola.** Ingresa `4`, `2`, `3`, `1`. Antes del último paso el cuerpo es `121, 122, 138, 137`; la cabeza entra en `121`, la celda que la cola libera en ese mismo movimiento. Es válido: el juego continúa con `122, 138, 137, 121`.

En las pruebas 1, 2, 3, 6 y 7 el juego no termina: revisa el tablero y el puntaje, y detén la ejecución con **Stop**. En las pruebas 4 y 5 el programa se detiene solo.

## Script de la tabla de comida

`py -3 scripts\generar_comida.py` crea `scripts/comida.txt` con las 256 posiciones del tablero en formato `DEC`, cada una una sola vez. Las cuatro primeras son fijas (122, 105, 106 y 2): 122 queda delante de la cabeza inicial y las demás mantienen los resultados de las pruebas. Las otras 252 se mezclan al azar con la semilla 2026, así que el resultado siempre es el mismo. La tabla `FoodSequence` de `Snake.mas` es exactamente esa salida; para cambiarla, reemplaza las 256 instrucciones `DEC` conservando la etiqueta `FoodSequence`.

El script solo prepara datos: toda la lógica del juego (movimiento, colisiones, crecimiento, puntaje y display) está en MARIE.

## Cambiar la serpiente inicial

La serpiente inicial se define en la tabla `InitialBody`, una `DEC` por segmento de cola a cabeza, y en `InitialLength`, que debe coincidir con la cantidad de `DEC`. Por ejemplo, para empezar con 5 segmentos:

```text
InitialLength,      DEC 5
InitialBodyBase,    ADR InitialBody
InitialBody,        DEC 117
                    DEC 118
                    DEC 119
                    DEC 120
                    DEC 121
```

No hay que modificar `InitializeSnake`: copia `Length` valores de la tabla y toma el último como cabeza. Las posiciones deben ser contiguas, la cabeza debe quedar a la derecha porque la dirección inicial es derecha, y la serpiente no debe tapar la primera comida (`122`).

## Direcciones de memoria

Los punteros a las tablas usan la directiva `ADR`, que guarda la dirección de una etiqueta: `BodyBase` es `ADR BodyStorage`, `FoodSequenceBase` es `ADR FoodSequence` e `InitialBodyBase` es `ADR InitialBody`. El ensamblador calcula esas direcciones, así que se pueden agregar o quitar instrucciones sin recalcular nada.

Con el código actual, `BodyStorage` está en `019F..029E` y `FoodSequence` en `029F..039E`. Se puede comprobar en la tabla de símbolos de MARIE.js después de ensamblar.
