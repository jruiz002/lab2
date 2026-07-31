"""
Cajero Automático – Punto de entrada principal
===============================================
Arquitectura de capas (emisor):

  [APLICACIÓN]      → solicitar_mensaje, seleccionar algoritmo, mostrar resultado
       ↓
  [PRESENTACIÓN]    → codificar_mensaje (texto → ASCII binario)
       ↓
  [ENLACE]          → calcular_integridad (Hamming o CRC-32)
       ↓
  [RUIDO]           → aplicar_ruido (bit-flips aleatorios)
       ↓
  [TRANSMISIÓN]     → enviar_informacion (socket TCP → servidor)

Basado en los archivos base proporcionados por el profesor (client.py).
"""

import sys
import os

# Asegurar que el directorio cajero/ esté en el path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from presentation_layer import codificar_mensaje
from link_layer import calcular_integridad, ALGORITMOS
from noise_layer import aplicar_ruido
from transport_layer import enviar_informacion, HOST, PORT

# ─── Colores ANSI para la terminal ───────────────────────────────────────────
GREEN  = "\033[92m"
YELLOW = "\033[93m"
RED    = "\033[91m"
CYAN   = "\033[96m"
BOLD   = "\033[1m"
RESET  = "\033[0m"
BLUE   = "\033[94m"
MAGENTA = "\033[95m"


def banner():
    print(f"""
{CYAN}{BOLD}╔══════════════════════════════════════════════════════╗
║         CAJERO AUTOMÁTICO – Banco Universidad        ║
║         Sistema de Transmisión Segura de Mensajes    ║
╚══════════════════════════════════════════════════════╝{RESET}
""")


def seleccionar_algoritmo() -> str:
    """Capa de Aplicación: solicita el algoritmo a utilizar."""
    print(f"\n{BOLD}Algoritmos disponibles:{RESET}")
    for idx, (key, desc) in enumerate(ALGORITMOS.items(), 1):
        print(f"  {CYAN}{idx}{RESET}) {BOLD}{key.upper()}{RESET} – {desc}")

    while True:
        opcion = input(f"\n{BOLD}Seleccione algoritmo [1-{len(ALGORITMOS)}]: {RESET}").strip()
        keys = list(ALGORITMOS.keys())
        if opcion.isdigit() and 1 <= int(opcion) <= len(keys):
            return keys[int(opcion) - 1]
        # Permitir también escribir directamente el nombre
        if opcion.lower() in ALGORITMOS:
            return opcion.lower()
        print(f"  {RED}Opción inválida.{RESET}")


def solicitar_tasa_error() -> float:
    """Capa de Aplicación: solicita la tasa de error (errores/bits)."""
    print(f"\n{BOLD}Tasa de error (errores por bit transmitido):{RESET}")
    print(f"  Ejemplos: {CYAN}0{RESET} (sin ruido), {CYAN}0.001{RESET} (1/1000), {CYAN}0.01{RESET} (1/100), {CYAN}0.1{RESET} (1/10)")

    while True:
        raw = input(f"{BOLD}Ingrese tasa de error: {RESET}").strip()
        # Permitir formato fracción: "1/100"
        try:
            if '/' in raw:
                num, den = raw.split('/')
                tasa = float(num) / float(den)
            else:
                tasa = float(raw)
            if 0 <= tasa <= 1:
                return tasa
            print(f"  {RED}Debe ser un valor entre 0 y 1.{RESET}")
        except (ValueError, ZeroDivisionError):
            print(f"  {RED}Formato inválido. Use decimal (0.01) o fracción (1/100).{RESET}")


def mostrar_estadisticas(info: dict, posiciones_ruido: list, algoritmo: str):
    """Muestra estadísticas de la transmisión."""
    print(f"\n{BLUE}{BOLD}{'─'*54}")
    print(f"  ESTADÍSTICAS DE LA TRANSMISIÓN")
    print(f"{'─'*54}{RESET}")
    print(f"  Algoritmo:        {CYAN}{algoritmo.upper()}{RESET}")
    print(f"  Bits de datos:    {info.get('bits_datos', '—')}")

    if algoritmo == "hamming":
        print(f"  Bits de paridad:  {info.get('bits_paridad', '—')}")
    else:
        print(f"  Bits CRC-32:      {info.get('bits_crc', 32)}")

    print(f"  Bits totales:     {info.get('bits_total', '—')}")
    print(f"  Overhead:         {info.get('overhead_pct', '—')}%")
    print(f"  Bits con error:   {YELLOW}{len(posiciones_ruido)}{RESET}")
    if posiciones_ruido:
        pos_str = str(posiciones_ruido[:10])
        if len(posiciones_ruido) > 10:
            pos_str = pos_str[:-1] + ", ...]"
        print(f"  Posiciones:       {YELLOW}{pos_str}{RESET}")
    print(f"{BLUE}{'─'*54}{RESET}\n")


def main():
    banner()

    # ── CAPA APLICACIÓN: solicitar mensaje ────────────────────────────────
    print(f"{BOLD}[APLICACIÓN] Ingrese el mensaje a enviar al servidor bancario:{RESET}")
    mensaje = input(f"  {CYAN}Mensaje: {RESET}").strip()
    if not mensaje:
        print(f"{RED}El mensaje no puede estar vacío.{RESET}")
        sys.exit(1)

    algoritmo = seleccionar_algoritmo()
    tasa_error = solicitar_tasa_error()

    print(f"\n{BOLD}[APLICACIÓN]{RESET} Mensaje: {GREEN}\"{mensaje}\"{RESET}")
    print(f"{BOLD}[APLICACIÓN]{RESET} Algoritmo seleccionado: {CYAN}{algoritmo.upper()}{RESET}")
    print(f"{BOLD}[APLICACIÓN]{RESET} Tasa de error: {YELLOW}{tasa_error}{RESET}")

    # ── CAPA PRESENTACIÓN: codificar mensaje ──────────────────────────────
    bits = codificar_mensaje(mensaje)
    print(f"\n{BOLD}[PRESENTACIÓN]{RESET} Texto codificado en ASCII binario:")
    print(f"  {bits[:64]}{'...' if len(bits) > 64 else ''}")
    print(f"  ({len(bits)} bits para {len(mensaje)} caracteres)")

    # ── CAPA ENLACE: calcular integridad ──────────────────────────────────
    trama, info = calcular_integridad(bits, algoritmo)
    print(f"\n{BOLD}[ENLACE]{RESET} Trama con integridad ({algoritmo.upper()}):")
    print(f"  {trama[:64]}{'...' if len(trama) > 64 else ''}")
    print(f"  Trama total: {len(trama)} bits (overhead: {info['overhead_pct']}%)")

    # ── CAPA RUIDO: aplicar ruido ─────────────────────────────────────────
    trama_ruidosa, posiciones = aplicar_ruido(trama, tasa_error)
    if posiciones:
        print(f"\n{BOLD}[RUIDO]{RESET} ⚡ Se aplicaron {YELLOW}{len(posiciones)}{RESET} bit-flip(s)")
    else:
        print(f"\n{BOLD}[RUIDO]{RESET} ✓ Sin interferencias (tasa = {tasa_error})")

    mostrar_estadisticas(info, posiciones, algoritmo)

    # ── CAPA TRANSMISIÓN: enviar información ──────────────────────────────
    print(f"{BOLD}[TRANSMISIÓN]{RESET} Enviando trama a {HOST}:{PORT}...")
    try:
        respuesta = enviar_informacion(trama_ruidosa, algoritmo)
    except ConnectionRefusedError:
        print(f"\n{RED}[ERROR] No se pudo conectar al servidor en {HOST}:{PORT}")
        print(f"Asegúrese de que el servidor esté en ejecución.{RESET}")
        sys.exit(1)

    # ── CAPA APLICACIÓN: mostrar respuesta del servidor ───────────────────
    print(f"\n{BOLD}[TRANSMISIÓN]{RESET} Trama enviada exitosamente.")

    if respuesta.startswith("OK|"):
        msg_recibido = respuesta[3:]
        print(f"\n{GREEN}{BOLD}{'═'*54}")
        print(f"  ✓ SERVIDOR CONFIRMÓ RECEPCIÓN CORRECTA")
        print(f"  Mensaje: \"{msg_recibido}\"")
        print(f"{'═'*54}{RESET}")
        print(f"\n{BOLD}[APLICACIÓN]{RESET} {GREEN}✓ Transmisión completada sin errores.{RESET}\n")
    else:
        detalle = respuesta[6:] if respuesta.startswith("ERROR|") else respuesta
        print(f"\n{RED}{BOLD}{'═'*54}")
        print(f"  ✗ SERVIDOR REPORTÓ ERROR EN LA TRAMA")
        print(f"  Detalle: {detalle}")
        print(f"{'═'*54}{RESET}")
        print(f"\n{BOLD}[APLICACIÓN]{RESET} {RED}✗ Error detectado — mensaje no recuperable.{RESET}\n")



if __name__ == "__main__":
    main()
