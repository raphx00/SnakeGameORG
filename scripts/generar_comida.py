import random  # Mezcla las posiciones para cambiar el orden de la comida.
from pathlib import Path  # Permite guardar el archivo junto a este script.

SEMILLA = 2026  # Mantiene el mismo resultado cada vez que se ejecuta.
PRIMERA_POSICION = 122  # La comida inicial queda delante de la cabeza.

random.seed(SEMILLA)  # Hace reproducible la mezcla.
candidatas = [numero for numero in range(256) if numero != PRIMERA_POSICION]  # Las otras 255 celdas.
random.shuffle(candidatas)  # Cambia el orden sin repetir posiciones.
posiciones = [PRIMERA_POSICION] + candidatas  # Conserva 122 como primer alimento.

archivo = Path(__file__).with_name("comida.txt")  # TXT que se copia a Snake.mas.
with archivo.open("w", encoding="utf-8") as salida:  # Sobrescribe el TXT generado.
    salida.write(f"FoodSequence,       DEC {posiciones[0]}\n")  # Etiqueta y primer valor MARIE.
    for numero in posiciones[1:]:  # Escribe los otros 255 valores.
        salida.write(f"                    DEC {numero}\n")  # Formato DEC para pegar en MARIE.

print(f"Codigo MARIE guardado en {archivo}")  # Confirma donde quedo el resultado.
