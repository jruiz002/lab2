"""
Capa de Ruido – Emisor (Cajero)
================================
Servicio:
  - aplicar_ruido: simula interferencia en el canal aplicando bit-flips
    con una probabilidad dada (p = errores / bits transmitidos).

El ruido afecta tanto los bits de datos como los bits de redundancia.
"""

import random


def aplicar_ruido(trama: str, tasa_error: float) -> tuple[str, list[int]]:
    """
    Aplica ruido a la trama de bits.

    Parámetros:
        trama:       cadena de bits (datos + redundancia)
        tasa_error:  probabilidad de error por bit (ej. 0.01 = 1/100)

    Retorna:
        (trama_ruidosa, posiciones_afectadas)
        trama_ruidosa:       trama con bits flipeados
        posiciones_afectadas: lista de índices que sufrieron flip (0-indexed)
    """
    if tasa_error <= 0:
        return trama, []

    trama_lista = list(trama)
    posiciones = []

    for i, bit in enumerate(trama_lista):
        if random.random() < tasa_error:
            trama_lista[i] = '1' if bit == '0' else '0'
            posiciones.append(i)

    return ''.join(trama_lista), posiciones
