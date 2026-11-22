# Snake para MARIE.js

Abre [Snake.mas](Snake.mas) en [MARIE.js](https://marie.js.org/), ensambla y ejecuta. Consulta la pestana **Display** para ver el tablero de 16 x 16.

El tablero usa memoria de display 0F00..0FFF, con posiciones fila * 16 + columna.

- 0000: fondo negro.
- 03E0: serpiente verde.
- 7C00: alimento rojo.

La serpiente empieza con tres segmentos en (7,7), (7,8) y (7,9), de cola a cabeza, y direccion derecha. El primer alimento esta en (7,10).

Las direcciones de entrada son 1 arriba, 2 abajo, 3 izquierda y 4 derecha. Al detenerse el programa, los dos ultimos valores de salida son GameState y el puntaje final: 1 significa pared, 2 cuerpo propio y 3 tablero completo.

## Pruebas manuales

Vuelve a ensamblar y ejecutar antes de cada prueba. Introduce los numeros en este orden cuando MARIE.js los solicite.

1. Entradas invalidas y cuatro direcciones: 9, 2, 3, 1, 4. El 9 se rechaza sin mover; luego se avanza abajo, izquierda, arriba y derecha.
2. Movimiento normal sin comer: 2. La longitud permanece en 3.
3. Comer y crecer: 4. Se come el alimento inicial; el puntaje pasa a 1, la longitud a 4 y aparece el siguiente alimento libre en (6,9).
4. Pared y final: 1, 1, 1, 1, 1, 1, 1, 1. El ultimo 1 intenta salir por arriba. La salida final es estado 1 y puntaje 0.
5. Cuerpo propio y final: 4, 2, 3, 1, 1, 4, 2, 3. Termina con estado 2 y puntaje 3.
6. Giro de 180 grados rechazado: 3, 4. Al inicio la serpiente va a la derecha, por lo que 3 se ignora; 4 si avanza.
7. Entrada en la celda de cola liberada: 4, 2, 3, 1. El ultimo movimiento entra en la celda que era la cola antes de mover; es valido y la partida continua.
