/**
 * link_layer.js
 * =============
 * Capa de Enlace – Receptor (Servidor)
 *
 * Servicios:
 *   - verificarIntegridad: verifica la trama usando el algoritmo indicado
 *   - corregirMensaje:     si el algoritmo lo permite, corrige errores
 */

'use strict';

const { hammingDecode } = require('./algorithms/hamming');
const { crc32Verify }   = require('./algorithms/crc32');

/**
 * Verifica la integridad de la trama y, si es posible, la corrige.
 *
 * @param {string} trama     - Cadena de bits recibida (datos + redundancia)
 * @param {string} algoritmo - 'hamming' | 'crc32'
 * @returns {{
 *   dataBits:  string,   // bits de datos (corregidos si aplica)
 *   isValid:   boolean,  // ¿trama íntegra o corregida exitosamente?
 *   corrected: boolean,  // ¿se corrigió algún error?
 *   errorPos:  number,   // posición del error (Hamming, 0 = sin error)
 *   details:   string    // mensaje descriptivo
 * }}
 */
function verificarIntegridad(trama, algoritmo) {
  algoritmo = algoritmo.toLowerCase().trim();

  if (algoritmo === 'hamming') {
    const { dataBits, errorPos, corrected } = hammingDecode(trama);

    let details;
    if (errorPos === 0) {
      details = '[ENLACE] Hamming: sin errores detectados. ✓';
    } else if (corrected) {
      details = `[ENLACE] Hamming: error en posición ${errorPos} → corregido. ✓`;
    } else {
      details = `[ENLACE] Hamming: error detectado en posición ${errorPos} (fuera de rango, no corregible). ✗`;
    }

    return {
      dataBits,
      isValid:   errorPos === 0 || corrected,
      corrected,
      errorPos,
      details
    };
  }

  if (algoritmo === 'crc32') {
    const { isValid, dataBits, receivedCrc, expectedCrc } = crc32Verify(trama);

    let details;
    if (isValid) {
      details = '[ENLACE] CRC-32: integridad verificada. ✓';
    } else {
      details = `[ENLACE] CRC-32: error detectado. CRC recibido ≠ CRC esperado. ✗\n` +
                `  Recibido: ${receivedCrc}\n  Esperado: ${expectedCrc}`;
    }

    return {
      dataBits,
      isValid,
      corrected: false,   // CRC-32 solo detecta, no corrige
      errorPos:  0,
      details
    };
  }

  // Algoritmo desconocido
  return {
    dataBits:  trama,
    isValid:   false,
    corrected: false,
    errorPos:  0,
    details:   `[ENLACE] Algoritmo desconocido: '${algoritmo}'`
  };
}

module.exports = { verificarIntegridad };
