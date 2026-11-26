import random
from pathlib import Path

CANTIDAD = 50
SEMILLA = 2026
CUERPO_INICIAL = {119, 120, 121}

random.seed(SEMILLA)
posiciones_libres = [p for p in range(256) if p not in CUERPO_INICIAL]
numeros = random.sample(posiciones_libres, CANTIDAD)

archivo = Path(__file__).with_name("numeros.txt")
with archivo.open("w", encoding="utf-8") as salida:
    salida.write(f"FoodSequence,       DEC {numeros[0]}\n")
    for numero in numeros[1:]:
        salida.write(f"                    DEC {numero}\n")

print(f"Codigo MARIE guardado en {archivo}")
