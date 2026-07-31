"""
CRC-32 – Detección de errores
==============================
Implementa CRC-32 usando el polinomio estándar IEEE 802.3:
  0x04C11DB7  →  x^32 + x^26 + x^23 + ... + x^2 + x + 1

El mensaje se opera como cadena de bits ('0'/'1').
Si el mensaje tiene menos de 32 bits se aplica padding con ceros.
"""

# Polinomio generador CRC-32 (sin el bit implícito x^32)
CRC32_POLY = 0x04C11DB7
CRC32_BITS = 32


def _bits_to_int(bits: str) -> int:
    """Convierte cadena de bits a entero."""
    return int(bits, 2) if bits else 0


def _int_to_bits(value: int, width: int) -> str:
    """Convierte entero a cadena de bits con ancho fijo."""
    return format(value, f'0{width}b')


def crc32_calculate(data_bits: str) -> str:
    """
    Calcula el CRC-32 de una cadena de bits.

    Parámetros:
        data_bits: cadena de '0' y '1' (bits de datos)

    Retorna:
        32-bit CRC como cadena de bits
    """
    # Padding si el mensaje es menor a 32 bits
    if len(data_bits) < CRC32_BITS:
        data_bits = data_bits.ljust(CRC32_BITS, '0')

    # Agregar 32 bits de cero al final (divisor requiere espacio para el residuo)
    augmented = data_bits + '0' * CRC32_BITS

    # Convertir a entero para la división binaria
    dividend = _bits_to_int(augmented)
    poly = CRC32_POLY

    # División binaria (XOR) bit a bit
    # El divisor tiene ancho = len(augmented) bits; trabajamos con enteros
    n = len(augmented)
    # Alineamos el polinomio con el bit más significativo del dividendo
    poly_shifted = poly << (n - CRC32_BITS - 1)

    for i in range(n - CRC32_BITS):
        # Si el bit más significativo del dividendo es 1, hacemos XOR
        if dividend & (1 << (n - 1 - i)):
            dividend ^= poly_shifted >> i

    # El residuo son los últimos 32 bits
    remainder = dividend & ((1 << CRC32_BITS) - 1)
    return _int_to_bits(remainder, CRC32_BITS)


def crc32_encode(data_bits: str) -> str:
    """
    Retorna la trama con CRC-32 concatenado al final.

    Parámetros:
        data_bits: bits de datos originales

    Retorna:
        data_bits + crc32 (32 bits adicionales)
    """
    crc = crc32_calculate(data_bits)
    return data_bits + crc


def crc32_verify(received_bits: str) -> tuple[bool, str]:
    """
    Verifica la integridad de una trama con CRC-32 al final.

    Parámetros:
        received_bits: trama completa (datos + 32 bits de CRC)

    Retorna:
        (is_valid, data_bits)
        is_valid:  True si no hay errores detectados
        data_bits: los bits de datos (sin el CRC)
    """
    if len(received_bits) <= CRC32_BITS:
        return False, received_bits

    data_bits = received_bits[:-CRC32_BITS]
    received_crc = received_bits[-CRC32_BITS:]
    expected_crc = crc32_calculate(data_bits)

    is_valid = (received_crc == expected_crc)
    return is_valid, data_bits


def crc32_overhead(m: int) -> dict:
    """Retorna estadísticas de overhead para m bits de datos."""
    n = m + CRC32_BITS
    return {
        "data_bits": m,
        "crc_bits": CRC32_BITS,
        "total_bits": n,
        "overhead_ratio": CRC32_BITS / n,
        "overhead_percent": round(CRC32_BITS / n * 100, 2)
    }
