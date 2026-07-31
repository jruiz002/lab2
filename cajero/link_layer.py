"""
Capa de Enlace – Emisor (Cajero)
=================================
Servicios:
  - calcular_integridad: aplica el algoritmo seleccionado y concatena
    la información de integridad al mensaje binario.
"""

from algorithms.hamming import hamming_encode
from algorithms.crc32 import crc32_encode

ALGORITMOS = {
    "hamming": "Código de Hamming (corrección de errores)",
    "crc32":   "CRC-32 (detección de errores)"
}


def calcular_integridad(bits: str, algoritmo: str) -> tuple[str, dict]:
    """
    Aplica el algoritmo de integridad al mensaje en binario.

    Parámetros:
        bits:      cadena de bits (salida de la capa de presentación)
        algoritmo: 'hamming' | 'crc32'

    Retorna:
        (trama, info)
        trama: bits originales + bits de redundancia
        info:  dict con estadísticas del proceso
    """
    algoritmo = algoritmo.lower().strip()

    if algoritmo == "hamming":
        # Hamming trabaja caracter a caracter (bloques de 8 bits) para
        # mantener la capacidad de corrección. Procesamos el mensaje completo.
        trama = hamming_encode(bits)
        redundancia = len(trama) - len(bits)
        info = {
            "algoritmo": "hamming",
            "bits_datos": len(bits),
            "bits_paridad": redundancia,
            "bits_total": len(trama),
            "overhead_pct": round(redundancia / len(trama) * 100, 2)
        }

    elif algoritmo == "crc32":
        trama = crc32_encode(bits)
        info = {
            "algoritmo": "crc32",
            "bits_datos": len(bits),
            "bits_crc": 32,
            "bits_total": len(trama),
            "overhead_pct": round(32 / len(trama) * 100, 2)
        }

    else:
        raise ValueError(f"Algoritmo desconocido: '{algoritmo}'. Opciones: hamming, crc32")

    return trama, info
