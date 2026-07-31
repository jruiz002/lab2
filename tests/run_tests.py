"""
tests/run_tests.py
==================
Script de pruebas automatizadas para el Lab 2 de Redes.

Genera datos variando:
  - Tamaño del mensaje (10, 50, 100, 500 caracteres)
  - Tasa de error (0, 0.001, 0.005, 0.01, 0.05, 0.1)
  - Algoritmo (hamming, crc32)

Y produce gráficas en tests/graphs/:
  1. Tasa de error vs % de detección exitosa (por algoritmo)
  2. Tasa de error vs % de corrección exitosa (solo Hamming)
  3. Overhead (bits extra) vs tamaño del mensaje
  4. Comparativa de overhead: Hamming vs CRC-32

Uso:
  cd lab2
  python tests/run_tests.py

Requiere:
  pip install matplotlib
"""

import sys
import os
import random
import string
import math
import json

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'cajero'))

from algorithms.hamming import hamming_encode, hamming_decode, hamming_overhead
from algorithms.crc32   import crc32_encode, crc32_verify, crc32_overhead
from presentation_layer import codificar_mensaje
from noise_layer        import aplicar_ruido

# ─── Configuración de pruebas ─────────────────────────────────────────────────
MSG_SIZES   = [10, 50, 100, 200, 500]
ERROR_RATES = [0, 0.001, 0.005, 0.01, 0.05, 0.1]
N_TRIALS    = 100    # repeticiones por configuración (para promediar)
GRAPHS_DIR  = os.path.join(os.path.dirname(__file__), 'graphs')

try:
    import matplotlib
    matplotlib.use('Agg')  # sin GUI
    import matplotlib.pyplot as plt
    HAS_MPL = True
except ImportError:
    HAS_MPL = False
    print("[WARN] matplotlib no está instalado. Solo se guardarán los datos JSON.")
    print("       Instale con: pip install matplotlib\n")

# ─── Helpers ──────────────────────────────────────────────────────────────────

def random_message(n: int) -> str:
    """Genera un mensaje aleatorio de n caracteres ASCII imprimibles."""
    return ''.join(random.choices(string.printable[:94], k=n))


def test_hamming(msg_size: int, error_rate: float, trials: int = N_TRIALS) -> dict:
    """
    Ejecuta trials pruebas de Hamming con un mensaje de msg_size chars
    y una tasa de error dada.

    Retorna dict con:
      - detected:  % de pruebas donde el error fue detectado Y corregido
      - corrected: % de pruebas donde el mensaje llegó igual que el original
      - total_bits, data_bits, overhead_pct
    """
    corrected_count = 0
    overhead_info   = None

    for _ in range(trials):
        msg   = random_message(msg_size)
        bits  = codificar_mensaje(msg)
        trama = hamming_encode(bits)

        if overhead_info is None:
            overhead_info = hamming_overhead(len(bits))

        noisy, _ = aplicar_ruido(trama, error_rate)
        data_decoded, error_pos = hamming_decode(noisy)

        # Si el mensaje decodificado == original → corrección exitosa
        if data_decoded == bits:
            corrected_count += 1

    return {
        "algorithm":     "hamming",
        "msg_size":      msg_size,
        "error_rate":    error_rate,
        "corrected_pct": round(corrected_count / trials * 100, 2),
        "overhead_info": overhead_info
    }


def test_crc32(msg_size: int, error_rate: float, trials: int = N_TRIALS) -> dict:
    """
    Ejecuta trials pruebas de CRC-32.

    Retorna dict con:
      - detected_pct:   % de pruebas donde el error fue detectado (cuando había error)
      - false_neg_pct:  % de falsos negativos (error no detectado)
      - overhead_info
    """
    detected_count   = 0
    false_neg_count  = 0
    no_error_count   = 0
    overhead_info    = None

    for _ in range(trials):
        msg   = random_message(msg_size)
        bits  = codificar_mensaje(msg)
        trama = crc32_encode(bits)

        if overhead_info is None:
            overhead_info = crc32_overhead(len(bits))

        noisy, flipped_pos = aplicar_ruido(trama, error_rate)
        is_valid, _ = crc32_verify(noisy)

        if not flipped_pos:
            # No hubo error real
            no_error_count += 1
            if is_valid:
                detected_count += 1  # correcto: sin error y verificación OK
        else:
            # Hubo error
            if not is_valid:
                detected_count += 1  # correcto: error detectado
            else:
                false_neg_count += 1  # falso negativo: error no detectado

    return {
        "algorithm":     "crc32",
        "msg_size":      msg_size,
        "error_rate":    error_rate,
        "correct_pct":   round(detected_count / trials * 100, 2),  # % éxito total
        "false_neg_pct": round(false_neg_count / trials * 100, 2),
        "overhead_info": overhead_info
    }


# ─── Gráficas ─────────────────────────────────────────────────────────────────

COLORS = {
    "hamming": "#4F9EFF",
    "crc32":   "#FF7C5C",
}

def plot_detection_vs_error_rate(results_hamming, results_crc32, msg_size=100):
    """Gráfica 1: Tasa de error vs % de éxito (ambos algoritmos, tamaño fijo)."""
    h = [r for r in results_hamming if r["msg_size"] == msg_size]
    c = [r for r in results_crc32   if r["msg_size"] == msg_size]

    rates_h = [r["error_rate"] for r in h]
    pcts_h  = [r["corrected_pct"] for r in h]
    rates_c = [r["error_rate"] for r in c]
    pcts_c  = [r["correct_pct"] for r in c]

    fig, ax = plt.subplots(figsize=(9, 5))
    ax.plot(rates_h, pcts_h, 'o-', color=COLORS["hamming"], linewidth=2.5,
            markersize=8, label="Hamming (corrección + detección)")
    ax.plot(rates_c, pcts_c, 's--', color=COLORS["crc32"], linewidth=2.5,
            markersize=8, label="CRC-32 (detección)")

    ax.set_xlabel("Tasa de error (errores/bit)", fontsize=12)
    ax.set_ylabel("% de mensajes procesados correctamente", fontsize=12)
    ax.set_title(f"Tasa de error vs. Éxito de procesamiento\n(mensaje de {msg_size} caracteres, {N_TRIALS} pruebas)", fontsize=13)
    ax.legend(fontsize=11)
    ax.grid(True, alpha=0.35)
    ax.set_ylim(-5, 105)
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"{x:.3f}"))

    plt.tight_layout()
    path = os.path.join(GRAPHS_DIR, "01_detection_vs_error_rate.png")
    plt.savefig(path, dpi=150)
    plt.close()
    print(f"  [OK] Guardada: {path}")


def plot_hamming_correction(results_hamming):
    """Gráfica 2: Tasa de error vs % corrección Hamming (múltiples tamaños)."""
    fig, ax = plt.subplots(figsize=(9, 5))

    for size in MSG_SIZES:
        h = [r for r in results_hamming if r["msg_size"] == size]
        rates = [r["error_rate"] for r in h]
        pcts  = [r["corrected_pct"] for r in h]
        ax.plot(rates, pcts, 'o-', linewidth=2, markersize=6, label=f"{size} chars")

    ax.set_xlabel("Tasa de error (errores/bit)", fontsize=12)
    ax.set_ylabel("% de mensajes corregidos exitosamente", fontsize=12)
    ax.set_title(f"Hamming – Corrección vs. Tasa de Error\n(por tamaño de mensaje, {N_TRIALS} pruebas)", fontsize=13)
    ax.legend(title="Tamaño del mensaje", fontsize=10)
    ax.grid(True, alpha=0.35)
    ax.set_ylim(-5, 105)
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"{x:.3f}"))

    plt.tight_layout()
    path = os.path.join(GRAPHS_DIR, "02_hamming_correction_by_size.png")
    plt.savefig(path, dpi=150)
    plt.close()
    print(f"  [OK] Guardada: {path}")


def plot_overhead_comparison():
    """Gráfica 3 & 4: Overhead en bits y % para distintos tamaños de mensaje."""
    char_sizes = list(range(5, 501, 5))  # 5 a 500 chars
    bit_sizes  = [s * 8 for s in char_sizes]

    h_pcts, c_pcts = [], []
    h_extra, c_extra = [], []

    for m in bit_sizes:
        h = hamming_overhead(m)
        c = crc32_overhead(m)
        h_pcts.append(h["overhead_percent"])
        c_pcts.append(c["overhead_percent"])
        h_extra.append(h["parity_bits"])
        c_extra.append(c["crc_bits"])  # siempre 32

    # Gráfica 3: Overhead % vs tamaño
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.plot(char_sizes, h_pcts, color=COLORS["hamming"], linewidth=2.5, label="Hamming")
    ax.plot(char_sizes, c_pcts, color=COLORS["crc32"],   linewidth=2.5, linestyle='--', label="CRC-32")
    ax.set_xlabel("Tamaño del mensaje (caracteres)", fontsize=12)
    ax.set_ylabel("Overhead (%)", fontsize=12)
    ax.set_title("Comparativa de Overhead: Hamming vs. CRC-32", fontsize=13)
    ax.legend(fontsize=11)
    ax.grid(True, alpha=0.35)
    plt.tight_layout()
    path = os.path.join(GRAPHS_DIR, "03_overhead_percent_comparison.png")
    plt.savefig(path, dpi=150)
    plt.close()
    print(f"  [OK] Guardada: {path}")

    # Gráfica 4: Bits extra vs tamaño
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.plot(char_sizes, h_extra, color=COLORS["hamming"], linewidth=2.5, label="Hamming (bits de paridad)")
    ax.plot(char_sizes, c_extra, color=COLORS["crc32"],   linewidth=2.5, linestyle='--', label="CRC-32 (32 bits fijos)")
    ax.set_xlabel("Tamaño del mensaje (caracteres)", fontsize=12)
    ax.set_ylabel("Bits de redundancia añadidos", fontsize=12)
    ax.set_title("Bits de Redundancia: Hamming vs. CRC-32", fontsize=13)
    ax.legend(fontsize=11)
    ax.grid(True, alpha=0.35)
    plt.tight_layout()
    path = os.path.join(GRAPHS_DIR, "04_redundancy_bits_comparison.png")
    plt.savefig(path, dpi=150)
    plt.close()
    print(f"  [OK] Guardada: {path}")


# ─── Main ─────────────────────────────────────────────────────────────────────

def main():
    os.makedirs(GRAPHS_DIR, exist_ok=True)

    print("=" * 60)
    print("  Lab 2 Redes – Pruebas automatizadas")
    print("=" * 60)
    print(f"  Tamaños de mensaje: {MSG_SIZES}")
    print(f"  Tasas de error:     {ERROR_RATES}")
    print(f"  Repeticiones:       {N_TRIALS} por configuración")
    print(f"  Total de pruebas:   {len(MSG_SIZES) * len(ERROR_RATES) * N_TRIALS * 2}")
    print("=" * 60)

    results_hamming = []
    results_crc32   = []

    total = len(MSG_SIZES) * len(ERROR_RATES)
    done  = 0

    for size in MSG_SIZES:
        for rate in ERROR_RATES:
            done += 1
            print(f"  [{done:3}/{total}] Hamming  | size={size:4} | rate={rate:.3f} ...", end=' ')
            r = test_hamming(size, rate)
            results_hamming.append(r)
            print(f"corrected={r['corrected_pct']:6.2f}%")

            print(f"  [{done:3}/{total}] CRC-32   | size={size:4} | rate={rate:.3f} ...", end=' ')
            r = test_crc32(size, rate)
            results_crc32.append(r)
            print(f"correct={r['correct_pct']:6.2f}%")

    # Guardar resultados en JSON
    data_path = os.path.join(GRAPHS_DIR, "results.json")
    with open(data_path, 'w') as f:
        json.dump({"hamming": results_hamming, "crc32": results_crc32}, f, indent=2)
    print(f"\n  [OK] Datos guardados: {data_path}")

    # Generar gráficas
    if HAS_MPL:
        print("\n  Generando gráficas...")
        plot_detection_vs_error_rate(results_hamming, results_crc32, msg_size=100)
        plot_hamming_correction(results_hamming)
        plot_overhead_comparison()
        print(f"\n  ✓ Gráficas guardadas en: {GRAPHS_DIR}/")
    else:
        print("\n  ⚠ Instale matplotlib para generar gráficas: pip install matplotlib")

    print("\n  ✓ Pruebas completadas.\n")


if __name__ == "__main__":
    main()
