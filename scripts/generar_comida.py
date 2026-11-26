import random
from pathlib import Path

SEMILLA = 2026
CUERPO_INICIAL = {119, 120, 121}

random.seed(SEMILLA)
posiciones = list(range(256))
random.shuffle(posiciones)

while posiciones[0] in CUERPO_INICIAL:
    posiciones.append(posiciones.pop(0))

archivo = Path(__file__).with_name("comida.txt")
with archivo.open("w", encoding="utf-8") as salida:
    salida.write(f"FoodSequence,       DEC {posiciones[0]}\n")
    for numero in posiciones[1:]:
        salida.write(f"                    DEC {numero}\n")

print(f"Codigo MARIE guardado en {archivo}")
