import random  # Mezcla las posiciones para cambiar el orden de la comida.
from pathlib import Path  # Permite guardar el archivo junto a este script.

SEMILLA = 2026  # Mantiene el mismo resultado cada vez que se ejecuta.
PRIMERAS_POSICIONES = [122, 105, 106, 2]  # Fijas: 122 queda delante de la cabeza y las pruebas
                                          # del README/poster dependen de las primeras comidas.

random.seed(SEMILLA)  # Hace reproducible la mezcla.
candidatas = [numero for numero in range(256) if numero not in PRIMERAS_POSICIONES]  # Las otras 252 celdas.
random.shuffle(candidatas)  # Cambia el orden sin repetir posiciones.
posiciones = PRIMERAS_POSICIONES + candidatas  # Primero las fijas, luego las mezcladas.
assert sorted(posiciones) == list(range(256))  # Cada celda aparece exactamente una vez.

archivo = Path(__file__).with_name("comida.txt")  # TXT que se copia a Snake.mas.
with archivo.open("w", encoding="utf-8") as salida:  # Sobrescribe el TXT generado.
    salida.write(f"FoodSequence,       DEC {posiciones[0]}\n")  # Etiqueta y primer valor MARIE.
    for numero in posiciones[1:]:  # Escribe los otros 255 valores.
        salida.write(f"                    DEC {numero}\n")  # Formato DEC para pegar en MARIE.

print(f"Codigo MARIE guardado en {archivo}")  # Confirma donde quedo el resultado.
