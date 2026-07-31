"""
Capa de Transmisión – Emisor (Cajero)
======================================
Servicio:
  - enviar_informacion: envía la trama al servidor via socket TCP.

El mensaje se estructura como:
  [ALGORITMO:6chars][|][TRAMA_BITS]

Ejemplo:
  "hamming|010001100100..."
  "crc32  |010001100100..."
"""

import socket

HOST = "127.0.0.1"
PORT = 9000
BUFFER = 65536


def enviar_informacion(trama: str, algoritmo: str, host: str = HOST, port: int = PORT) -> str:
    """
    Envía la trama al servidor y espera una respuesta.

    Parámetros:
        trama:     cadena de bits a enviar
        algoritmo: 'hamming' | 'crc32'
        host:      dirección IP del servidor
        port:      puerto del servidor

    Retorna:
        Respuesta del servidor como string
    """
    # Formato del mensaje: "algoritmo|trama_bits"
    payload = f"{algoritmo}|{trama}"

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.connect((host, port))
        sock.sendall(payload.encode("utf-8"))
        # Señalizar al servidor que terminamos de enviar (EOF en escritura).
        # Esto dispara el evento 'end' en Node.js sin cerrar el socket,
        # permitiendo que el servidor procese y nos responda.
        sock.shutdown(socket.SHUT_WR)

        # Esperar respuesta del servidor
        respuesta = b""
        while True:
            chunk = sock.recv(BUFFER)
            if not chunk:
                break
            respuesta += chunk

    return respuesta.decode("utf-8")
