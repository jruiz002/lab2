"""
Código de Hamming – Corrección de errores
==========================================
Implementa la codificación y decodificación de Hamming para cualquier
código (n, m) que cumpla (m + r + 1) <= 2^r.

Terminología:
  m = número de bits de datos
  r = número de bits de paridad
  n = m + r = longitud total del código
"""


def _calc_parity_bits(m: int) -> int:
    """Calcula el número mínimo de bits de paridad r tal que (m + r + 1) <= 2^r."""
    r = 0
    while (m + r + 1) > (2 ** r):
        r += 1
    return r


def hamming_encode(data_bits: str) -> str:
    """
    Codifica una cadena de bits con Hamming.

    Parámetros:
        data_bits: cadena de '0' y '1' (bits de datos originales)

    Retorna:
        Cadena de bits codificada con bits de paridad insertados en
        posiciones potencias de 2 (1-indexed).
    """
    m = len(data_bits)
    r = _calc_parity_bits(m)
    n = m + r

    # Crear arreglo indexado 1..n; posición 0 no se usa
    code = ['0'] * (n + 1)

    # Insertar bits de datos en posiciones que NO son potencias de 2
    data_idx = 0
    for i in range(1, n + 1):
        if (i & (i - 1)) != 0:   # no es potencia de 2
            code[i] = data_bits[data_idx]
            data_idx += 1

    # Calcular cada bit de paridad (posiciones 1, 2, 4, 8, ...)
    for p in range(r):
        parity_pos = 2 ** p
        xor_val = 0
        for i in range(1, n + 1):
            if i & parity_pos:    # este bit contribuye a esta paridad
                xor_val ^= int(code[i])
        code[parity_pos] = str(xor_val)

    return ''.join(code[1:])  # retornar sin el índice 0


def hamming_decode(received_bits: str) -> tuple[str, int]:
    """
    Decodifica y corrige hasta 1 error de bit en un código Hamming.

    Parámetros:
        received_bits: cadena de bits recibida (puede tener 1 error)

    Retorna:
        (data_bits, error_pos)
        data_bits:  bits de datos originales (corregidos si había error)
        error_pos:  posición del error (1-indexed); 0 = sin errores
    """
    n = len(received_bits)

    # Reconstruir arreglo 1-indexed
    code = ['0'] + list(received_bits)

    # Calcular síndrome
    syndrome = 0
    p = 1
    while p <= n:
        xor_val = 0
        for i in range(1, n + 1):
            if i & p:
                xor_val ^= int(code[i])
        if xor_val:
            syndrome += p
        p *= 2

    # Corregir error si existe
    error_pos = syndrome
    if error_pos != 0 and error_pos <= n:
        # Flip del bit erróneo
        code[error_pos] = '1' if code[error_pos] == '0' else '0'

    # Extraer bits de datos (posiciones que no son potencias de 2)
    data_bits = ''
    for i in range(1, n + 1):
        if (i & (i - 1)) != 0:
            data_bits += code[i]

    return data_bits, error_pos


def hamming_overhead(m: int) -> dict:
    """Retorna estadísticas de overhead para m bits de datos."""
    r = _calc_parity_bits(m)
    n = m + r
    return {
        "data_bits": m,
        "parity_bits": r,
        "total_bits": n,
        "overhead_ratio": r / n,
        "overhead_percent": round(r / n * 100, 2)
    }
