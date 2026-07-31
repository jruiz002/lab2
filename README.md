# Lab 2 – Redes CC3067
# Esquemas de Detección y Corrección de Errores

## Universidad del Valle de Guatemala – Facultad de Ingeniería

---

## Integrantes
- José Ruiz
- Gerardo (apellido)

---

## Descripción

Implementación de una arquitectura de capas para la transmisión segura de mensajes entre un **Cajero Automático (emisor, Python)** y un **Servidor Bancario (receptor, Node.js)**, con detección y corrección de errores y simulación de ruido en el canal.

### Algoritmos implementados
| Algoritmo | Tipo | Lenguaje | Responsable |
|---|---|---|---|
| **Código de Hamming** | Corrección de errores | Python + JS | José |
| **CRC-32** | Detección de errores | Python + JS | Gerardo |

---

## Estructura del Proyecto

```
lab2/
├── cajero/                     ← Emisor (Python)
│   ├── main.py                 # Punto de entrada del cajero
│   ├── presentation_layer.py   # Codificación ASCII binario
│   ├── link_layer.py           # Capa de enlace (integridad)
│   ├── noise_layer.py          # Simulación de ruido
│   ├── transport_layer.py      # Envío por sockets TCP
│   └── algorithms/
│       ├── hamming.py          # Código de Hamming
│       └── crc32.py            # CRC-32
│
├── servidor/                   ← Receptor (Node.js)
│   ├── server.js               # Punto de entrada del servidor
│   ├── presentation_layer.js   # Decodificación ASCII binario
│   ├── link_layer.js           # Verificación de integridad
│   └── algorithms/
│       ├── hamming.js          # Decodificador Hamming
│       └── crc32.js            # Verificador CRC-32
│
├── tests/
│   ├── run_tests.py            # Pruebas automatizadas + gráficas
│   └── graphs/                 # Gráficas generadas
│
├── client.py                   # Archivo base del profesor
├── server.py                   # Archivo base del profesor
└── README.md
```

---

## Requisitos

### Cajero (Python 3.10+)
```bash
# Sin dependencias externas para ejecutar el cajero
# Para las pruebas y gráficas:
pip install matplotlib
```

### Servidor (Node.js 18+)
```bash
# Sin dependencias npm (solo stdlib de Node)
node --version   # verificar >= 18
```

---

## Ejecución

### 1. Iniciar el servidor (en Terminal 1)
```bash
cd lab2/servidor
node server.js
# Por defecto escucha en 127.0.0.1:9000
# Puerto alternativo: node server.js 8080
```

### 2. Ejecutar el cajero (en Terminal 2)
```bash
cd lab2/cajero
python main.py
```

El cajero le pedirá:
1. El mensaje a enviar
2. El algoritmo (1 = Hamming, 2 = CRC-32)
3. La tasa de error (ej: `0.01` o `1/100`)

### 3. Correr las pruebas automatizadas
```bash
cd lab2
python tests/run_tests.py
```
Las gráficas se guardan en `tests/graphs/`.

---

## Arquitectura de Capas

```
EMISOR (Cajero - Python)           RECEPTOR (Servidor - Node.js)
──────────────────────────         ─────────────────────────────
[APLICACIÓN]                       [APLICACIÓN]
  Solicitar mensaje                  Mostrar mensaje
       ↓                                  ↑
[PRESENTACIÓN]                     [PRESENTACIÓN]
  codificar_mensaje()                decodificar_mensaje()
  texto → ASCII bin                  ASCII bin → texto
       ↓                                  ↑
[ENLACE]                           [ENLACE]
  calcular_integridad()              verificar_integridad()
  Hamming o CRC-32                   corregir_mensaje() [Hamming]
       ↓                                  ↑
[RUIDO]
  aplicar_ruido()
  flip de bits aleatorio
       ↓                                  ↑
[TRANSMISIÓN]  ←── socket TCP ───→  [TRANSMISIÓN]
  enviar_informacion()               recibir_informacion()
```

---

## Protocolo de Mensaje

El mensaje que viaja por el socket tiene el formato:

```
algoritmo|trama_bits
```

Ejemplo:
```
hamming|0100000101001000010000010111001000100...
crc32|0100000101001000...10101011110011001...
```

---

## Algoritmos

### Código de Hamming
- Genera `r` bits de paridad en posiciones potencias de 2
- Permite corregir **1 error de bit** y detectar hasta 2
- `r` mínimo tal que `(m + r + 1) ≤ 2^r`

### CRC-32
- Polinomio estándar IEEE 802.3: `0x04C11DB7`
- 32 bits de redundancia fijos
- Detecta errores (no corrige)
- Padding a 32 bits si el mensaje es menor

---

## Gráficas Generadas

| Archivo | Descripción |
|---|---|
| `01_detection_vs_error_rate.png` | Tasa de error vs % éxito (Hamming vs CRC-32) |
| `02_hamming_correction_by_size.png` | Corrección Hamming por tamaño de mensaje |
| `03_overhead_percent_comparison.png` | Overhead % vs tamaño de mensaje |
| `04_redundancy_bits_comparison.png` | Bits de redundancia: Hamming vs CRC-32 |

---

## Referencias

- Forouzan, B. A. (2007). *Data Communications and Networking* (4th ed.). McGraw-Hill.
- IEEE 802.3 CRC-32 polynomial standard.
- Tanenbaum, A. S., & Wetherall, D. J. (2011). *Computer Networks* (5th ed.). Pearson.
