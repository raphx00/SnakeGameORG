"""Genera la tabla FoodSequence de Snake.mas con posiciones aleatorias.

La salida es una permutacion de las 256 celdas del tablero (0..255), cada
una exactamente una vez, en formato MARIE listo para pegar en Snake.mas en
lugar del bloque FoodSequence actual. Como contiene todas las celdas,
PlaceFood siempre encuentra una libre.

Uso:
    python scripts/generar_comida.py                 # aleatorio
    python scripts/generar_comida.py --semilla 7     # reproducible
    python scripts/generar_comida.py --primeras 122 105 106
    python scripts/generar_comida.py --salida comida.txt
"""

import argparse
import random

CELDAS = 256
CUERPO_INICIAL = {119, 120, 121}


def generar(semilla=None, primeras=()):
    for p in primeras:
        if not 0 <= p < CELDAS:
            raise SystemExit(f"Posicion fuera del tablero: {p}")
    if len(set(primeras)) != len(primeras):
        raise SystemExit("Las posiciones de --primeras no deben repetirse.")

    random.seed(semilla)            # None = semilla distinta en cada ejecucion
    resto = [p for p in range(CELDAS) if p not in primeras]
    random.shuffle(resto)           # mezcla las posiciones al azar
    secuencia = list(primeras) + resto

    # La primera comida no debe caer sobre la serpiente inicial.
    if not primeras:
        while secuencia[0] in CUERPO_INICIAL:
            secuencia.append(secuencia.pop(0))
    elif secuencia[0] in CUERPO_INICIAL:
        raise SystemExit("La primera comida no puede estar en 119, 120 o 121.")

    assert sorted(secuencia) == list(range(CELDAS))
    return secuencia


def formatear(secuencia, semilla):
    origen = f"semilla {semilla}" if semilla is not None else "semilla aleatoria"
    lineas = [
        "/ Secuencia de alimento generada con scripts/generar_comida.py "
        f"({origen}).",
        "/ Contiene las 256 posiciones una vez; PlaceFood salta las ocupadas.",
        f"FoodSequence,       DEC {secuencia[0]}",
    ]
    lineas += [f"                    DEC {p}" for p in secuencia[1:]]
    return "\n".join(lineas) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--semilla", type=int,
                        help="semilla para obtener siempre la misma secuencia")
    parser.add_argument("--primeras", type=int, nargs="*", default=[],
                        help="posiciones fijas al inicio (por ejemplo 122 105 106)")
    parser.add_argument("--salida", help="archivo donde guardar el bloque")
    args = parser.parse_args()

    texto = formatear(generar(args.semilla, args.primeras), args.semilla)
    if args.salida:
        with open(args.salida, "w", encoding="utf-8") as f:
            f.write(texto)
        print(f"Bloque guardado en {args.salida}")
    else:
        print(texto, end="")


if __name__ == "__main__":
    main()
