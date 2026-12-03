import random  # Elige posiciones de ejemplo al azar.
from pathlib import Path  # Guarda el archivo junto a este script.

CANTIDAD = 50  # Ejemplo corto; no reemplaza la tabla FoodSequence de 256 valores.
SEMILLA = 2026  # Permite repetir la misma lista al volver a ejecutar.
CUERPO_INICIAL = {119, 120, 121}  # Evita poner la comida sobre la serpiente inicial.

random.seed(SEMILLA)  # Fija el resultado aleatorio.
posiciones_libres = [p for p in range(256) if p not in CUERPO_INICIAL]  # Celdas disponibles.
numeros = random.sample(posiciones_libres, CANTIDAD)  # Elige valores sin repetir.

archivo = Path(__file__).with_name("numeros.txt")  # TXT con instrucciones MARIE.
with archivo.open("w", encoding="utf-8") as salida:  # Sobrescribe el archivo generado.
    salida.write(f"FoodSequence,       DEC {numeros[0]}\n")  # Escribe la etiqueta y el primer DEC.
    for numero in numeros[1:]:  # Escribe los demas valores.
        salida.write(f"                    DEC {numero}\n")  # Una instruccion por linea.

print(f"Codigo MARIE guardado en {archivo}")  # Confirma donde quedo el resultado.
