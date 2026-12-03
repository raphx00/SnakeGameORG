# Snake para MARIE.js

Abre [Snake.mas](Snake.mas) en [MARIE.js](https://marie.js.org/), ensambla y ejecuta. Consulta la pestana **Display** para ver el tablero de 16 x 16.

El tablero usa memoria de display 0F00..0FFF, con posiciones fila * 16 + columna.

- 0000: fondo negro.
- 03E0: serpiente verde.
- 7C00: alimento rojo.

La serpiente empieza con tres segmentos en (7,7), (7,8) y (7,9), de cola a cabeza (tabla `InitialBody`), y direccion derecha. `BodyStorage` conserva el cuerpo y `HeadPosition` la posicion de la cabeza. El primer alimento aparece delante de la cabeza en (7,10). Los siguientes se toman en orden de la tabla `FoodSequence`: primero 105, 106 y 2, y despues posiciones mezcladas al azar por `scripts\generar_comida.py`. Si una posicion esta ocupada por la serpiente, se salta a la siguiente.

Los comandos son `1` arriba, `2` abajo, `3` izquierda y `4` derecha. Cada turno se ingresa una direccion y la serpiente avanza una celda en esa direccion. Cualquier otro valor (por ejemplo `5` o `9`) se rechaza y se pide otro sin mover la serpiente; tambien se rechaza el giro de 180 grados cuando la serpiente tiene mas de una celda. La comida aparece al iniciar y, cada vez que se come, el programa coloca otra automaticamente; no hay que presionar una tecla para generarla. Al detenerse el programa, los dos ultimos valores de salida son GameState y el puntaje final: 1 significa pared, 2 cuerpo propio y 3 tablero completo.

## Pruebas manuales

Antes de cada prueba, vuelve a ensamblar y ejecutar para empezar una partida nueva. Cada vez que MARIE.js pida un valor, escribe **un solo numero** y confirma con Enter o el boton de aceptar. No escribas las comas ni pegues toda la secuencia de una vez: ingresa los numeros de arriba hacia abajo, uno por cada solicitud. La salida `0` que puede aparecer al inicio es el puntaje inicial, no es un comando que debas ingresar.

1. Comandos invalidos y direcciones. Ingresa estos valores, uno por solicitud:
   ```text
   9
   5
   2
   3
   1
   4
   ```
   El `9` y el `5` se rechazan y MARIE.js vuelve a pedir un valor sin mover la serpiente. Cada direccion valida avanza una casilla: abajo, izquierda, arriba y derecha. El cuerpo termina en `136, 120, 121` (cola a cabeza).
2. Movimiento sin comer. Ingresa `2`. La serpiente baja desde `(7,9)` hasta `(8,9)` y la longitud permanece en 3.
3. Comer y generar comida automaticamente. Ingresa `4`. La cabeza llega al primer alimento en `(7,10)`, el puntaje pasa a 1 y la longitud pasa a 4. El programa coloca automaticamente el siguiente alimento libre de la tabla, en `105` = `(6,9)`.
4. Choque con la pared superior. Después de reiniciar, ingresa `1` ocho veces:
   ```text
   1
   1
   1
   1
   1
   1
   1
   1
   ```
   Los siete primeros avances llevan la cabeza hasta la fila superior y el ultimo intento intenta salir del tablero. El juego termina con estado `1` y con el puntaje obtenido antes del choque.
5. Choque con el cuerpo. Ingresa estos valores, uno por solicitud:
   ```text
   4
   1
   3
   2
   ```
   Primero se come la comida inicial y la serpiente crece. Luego sube, gira a la izquierda y baja hacia una celda del cuerpo. El juego termina con estado `2` y el puntaje correspondiente a las comidas obtenidas.
6. Giro de 180 grados rechazado: ingresa `3` y luego `4`. Al inicio la serpiente va a la derecha, por lo que `3` (izquierda) se rechaza y MARIE.js vuelve a pedir un valor sin moverla; `4` avanza a la derecha.
7. Entrar en la celda que libera la cola. Ingresa `4`, `2`, `3` y `1`. Tras comer, el cuerpo es `121, 122, 138, 137` (cola a cabeza); al subir, la cabeza entra en `121`, la celda que la cola libera en ese mismo movimiento. Es valido: el juego continua y el cuerpo queda `122, 138, 137, 121`.

En las pruebas 1, 2, 3, 6 y 7, el juego no termina despues de esos comandos: comprueba el tablero y el puntaje, y detiene la ejecucion con **Stop**. En las pruebas de pared y cuerpo, el programa se detiene por si solo y muestra al final el estado y el puntaje.

## Generar la tabla de comida para MARIE

Ejecuta `py -3 scripts\generar_comida.py` para crear `scripts\comida.txt` con las 256 posiciones en formato `DEC`. El archivo empieza con las posiciones fijas 122, 105, 106 y 2 (122 es la comida inicial, delante de la cabeza; las pruebas dependen de las primeras comidas), sigue con las otras 252 celdas mezcladas al azar con la semilla 2026, y contiene cada celda una vez. La tabla actual de `Snake.mas` es exactamente esa salida. Copia sus valores para reemplazar las 256 instrucciones `DEC` de `FoodSequence` al final de `Snake.mas`, conservando la etiqueta `FoodSequence`.

`py -3 scripts\generar_numeros.py` crea una lista de 50 candidatos como ejemplo; no la pegues sola en `FoodSequence`, porque el juego recorre 256 posiciones.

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

No hay que modificar `InitializeSnake`: copia `Length` valores de la tabla y toma el ultimo como cabeza. Las posiciones deben ser contiguas, la cabeza debe quedar a la derecha porque la direccion inicial es derecha, y la serpiente no debe tapar la primera comida (`122`).

## Direcciones de memoria y `ADR`

Los punteros a las tablas se declaran con la directiva `ADR`, que guarda la direccion de una etiqueta: `BodyBase` es `ADR BodyStorage`, `FoodSequenceBase` es `ADR FoodSequence` e `InitialBodyBase` es `ADR InitialBody`. El ensamblador calcula esas direcciones, asi que se pueden agregar o quitar instrucciones sin recalcular nada.

Antes eran constantes fijas (`HEX 01B0` y `HEX 02B0`). Cuando se quito `ClearDisplay`, los datos se desplazaron 21 palabras y `FoodSequenceBase` seguia apuntando a `02B0`, por lo que la primera comida aparecia en la fila 1, columna 4 en vez de en `122`. MARIE.js solo acepta un `ORG` al inicio del archivo, asi que tampoco se podian fijar las tablas con `ORG 01B0` y `ORG 02B0`. Por eso se mantenia codigo sin usar como relleno. Con `ADR` ese relleno se elimino: `ClearDisplay` y sus variables, `DisplayLayoutPad`, `TestAdvance` y `AdvanceCommand`.

Con el codigo actual, `BodyStorage` esta en `019F..029E` y `FoodSequence` en `029F..039E`. Al ensamblar se puede comprobar en la tabla de simbolos que `BodyBase` y `FoodSequenceBase` contienen esas direcciones. El display no se limpia al arrancar, asi que ensambla de nuevo para empezar una partida limpia.
