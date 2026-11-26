# Snake para MARIE.js

Abre [Snake.mas](Snake.mas) en [MARIE.js](https://marie.js.org/), ensambla y ejecuta. Consulta la pestana **Display** para ver el tablero de 16 x 16.

El tablero usa memoria de display 0F00..0FFF, con posiciones fila * 16 + columna.

- 0000: fondo negro.
- 03E0: serpiente verde.
- 7C00: alimento rojo.

La serpiente empieza con tres segmentos en (7,7), (7,8) y (7,9), de cola a cabeza, y direccion derecha. `BodyStorage` conserva el cuerpo y `HeadPosition` la posicion de la cabeza. Con la secuencia incluida, el primer alimento aparece delante de la cabeza en (7,10).

Los comandos son `1` arriba, `2` abajo, `3` izquierda y `4` derecha: solo cambian la direccion y no mueven la serpiente. El comando `5` avanza la cabeza una celda en la direccion actual. La comida aparece al iniciar y, cada vez que se come, el programa coloca otra automaticamente; no hay que presionar una tecla para generarla. Al detenerse el programa, los dos ultimos valores de salida son GameState y el puntaje final: 1 significa pared, 2 cuerpo propio y 3 tablero completo.

## Pruebas manuales

Antes de cada prueba, vuelve a ensamblar y ejecutar para empezar una partida nueva. Cada vez que MARIE.js pida un valor, escribe **un solo numero** y confirma con Enter o el boton de aceptar. No escribas las comas ni pegues toda la secuencia de una vez: ingresa los numeros de arriba hacia abajo, uno por cada solicitud. La salida `0` que puede aparecer al inicio es el puntaje inicial, no es un comando que debas ingresar.

1. Comandos invalidos y direcciones. Ingresa estos valores, uno por solicitud:
   ```text
   9
   2
   5
   3
   5
   1
   5
   4
   5
   ```
   El `9` se rechaza y MARIE.js vuelve a pedir un valor. Las direcciones cambian el rumbo; cada `5` avanza una casilla.
2. Movimiento sin comer: ingresa `2` y luego `5`. La serpiente baja una casilla y la longitud permanece en 3.
3. Comer y generar comida automaticamente: ingresa `5`. La cabeza llega al primer alimento en (7,10); el puntaje pasa a 1, la longitud a 4 y aparece otra comida sin pedir una tecla adicional.
4. Choque con la pared: ingresa `1` y luego `5` ocho veces. Los primeros siete avances llegan hasta la fila superior; el octavo intenta salir del tablero. El juego termina y las dos ultimas salidas son estado `1` y puntaje `0`.
5. Choque con el cuerpo. Ingresa estos valores, uno por solicitud:
   ```text
   5
   1
   5
   3
   5
   1
   5
   4
   5
   2
   5
   ```
   Se comen las dos primeras comidas y el ultimo avance choca con el cuerpo. El juego termina con estado `2` y puntaje `2`.
6. Giro de 180 grados rechazado: ingresa `3`, luego `4` y luego `5`. Al inicio la serpiente va a la derecha, por lo que `3` (izquierda) se rechaza y MARIE.js vuelve a pedir un valor; `4` conserva el rumbo y `5` avanza.

En las pruebas 1, 2, 3 y 6, el juego no termina despues de esos comandos: comprueba el tablero y el puntaje, y detiene la ejecucion con **Stop**. En las pruebas de pared y cuerpo, el programa se detiene por si solo y muestra al final el estado y el puntaje.

## Generar numeros para MARIE

Ejecuta desde la carpeta del proyecto:

- `py -3 scripts\generar_comida.py` crea `scripts\comida.txt` con las 256 posiciones que usa esta version. Copia el bloque completo para reemplazar `FoodSequence`; el primer alimento cambiara segun el primer `DEC` generado.
- `py -3 scripts\generar_numeros.py` crea `scripts\numeros.txt` con 50 candidatos. Esta lista es solo un ejemplo corto: no la pegues sola en esta version, porque el codigo recorre 256 posiciones.

Para esta version, abre `scripts\comida.txt` y copia el bloque completo para reemplazar `FoodSequence` en `Snake.mas`.
