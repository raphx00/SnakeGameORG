# Snake para MARIE.js

Abre [Snake.mas](Snake.mas) en [MARIE.js](https://marie.js.org/), ensambla y ejecuta. Consulta la pestana **Display** para ver el tablero de 16 x 16.

El tablero usa memoria de display 0F00..0FFF, con posiciones fila * 16 + columna.

- 0000: fondo negro.
- 03E0: serpiente verde.
- 7C00: alimento rojo.

La serpiente empieza con tres segmentos en (7,7), (7,8) y (7,9), de cola a cabeza, y direccion derecha. `BodyStorage` conserva el cuerpo y `HeadPosition` la posicion de la cabeza. El primer alimento aparece delante de la cabeza en (7,10); los siguientes se calculan automaticamente.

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
3. Comer y generar comida automaticamente. Ingresa `4`. La cabeza llega al primer alimento en `(7,10)`, el puntaje pasa a 1 y la longitud pasa a 4. El programa coloca automaticamente el siguiente alimento libre de la tabla.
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

Ejecuta `py -3 scripts\generar_comida.py` para crear `scripts\comida.txt` con las 256 posiciones en formato `DEC`. El archivo empieza con la posicion 122 (la comida inicial, delante de la cabeza) y contiene cada celda una vez. Copia sus valores para reemplazar las 256 instrucciones `DEC` de `FoodSequence` al final de `Snake.mas`, conservando la etiqueta `FoodSequence`.

`py -3 scripts\generar_numeros.py` crea una lista de 50 candidatos como ejemplo; no la pegues sola en `FoodSequence`, porque el juego recorre 256 posiciones.

## Cambio en la limpieza del tablero

`Main` ya no llama a `ClearDisplay`, asi que se evita recorrer las 256 celdas al arrancar. Al quitar la rutina completa, las direcciones de los datos se desplazaron 21 palabras, aunque `FoodSequenceBase` seguia apuntando a `02B0`. Por eso se leia el valor 20 de la tabla en vez del 122 inicial, y la comida aparecia en la fila 1, columna 4. El ensamblador de MARIE.js dio error de sintaxis al intentar fijar esas ubicaciones con `ORG 01B0` y `ORG 02B0`. Para conservar el mapa de memoria sin ejecutar la limpieza, la rutina `ClearDisplay`, sus variables y una palabra de alineacion se mantienen en el codigo, pero `Main` no la llama.

La primera comida vuelve a ser `122`, fila 7, columna 10; `BodyStorage` queda en `01B0` y `FoodSequence` en `02B0`. El display ya no se limpia automaticamente, asi que ensambla de nuevo para empezar una partida limpia.
