"""
Capa de Presentación – Emisor (Cajero)
=======================================
Servicios:
  - codificar_mensaje: texto → ASCII binario (8 bits/carácter)
"""


def codificar_mensaje(texto: str) -> str:
    """
    Convierte cada carácter del texto a su representación ASCII binaria de 8 bits.

    Parámetros:
        texto: cadena de texto a codificar

    Retorna:
        Cadena de bits (8 bits por carácter, concatenados)

    Ejemplo:
        'A' → '01000001'
        'Hi' → '0100100001101001'
    """
    bits = ''
    for char in texto:
        bits += format(ord(char), '08b')
    return bits
