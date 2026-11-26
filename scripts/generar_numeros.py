"""Genera 50 posiciones aleatorias de comida para Snake.mas.

Cada numero es una celda del tablero 16 x 16 (0..255, fila*16 + columna).
Las posiciones no se repiten y ninguna cae sobre la serpiente inicial
(119, 120, 121). La salida esta en formato MARIE, lista para reemplazar
el bloque FoodSequence al final de Snake.mas.

Uso:
    python scripts/generar_numeros.py               # aleatorio
    python scripts/generar_numeros.py --semilla 7   # reproducible
"""

import argparse
import random

CANTIDAD = 50
CELDAS = 256
CUERPO_INICIAL = {119, 120, 121}


def generar(semilla=None):
    random.seed(semilla)
    libres = [p for p in range(CELDAS) if p not in CUERPO_INICIAL]
    return random.sample(libres, CANTIDAD)


def formatear(numeros, semilla):
    origen = f"semilla {semilla}" if semilla is not None else "semilla aleatoria"
    lineas = [
        f"/ {CANTIDAD} posiciones aleatorias de comida (scripts/generar_numeros.py, {origen}).",
        "/ PlaceFood las recorre en orden circular y salta las ocupadas.",
        f"FoodSequence,       DEC {numeros[0]}",
    ]
    lineas += [f"                    DEC {p}" for p in numeros[1:]]
    return "\n".join(lineas) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--semilla", type=int,
                        help="semilla para obtener siempre los mismos numeros")
    args = parser.parse_args()
    print(formatear(generar(args.semilla), args.semilla), end="")


if __name__ == "__main__":
    main()
