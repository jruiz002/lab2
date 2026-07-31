/**
 * presentation_layer.js
 * =====================
 * Capa de Presentación – Receptor (Servidor)
 *
 * Servicios:
 *   - decodificarMensaje: convierte cadena de bits ASCII a texto
 *     Si hay error no corregible, retorna null y un mensaje de error.
 */

'use strict';

/**
 * Decodifica una cadena de bits ASCII binario (8 bits/carácter) a texto.
 *
 * @param {string} bits    - Cadena de bits de datos (ya verificada/corregida)
 * @param {boolean} hasError - Si true, indica que hay un error no corregido
 * @returns {{ texto: string|null, error: string|null }}
 */
function decodificarMensaje(bits, hasError = false) {
  if (hasError) {
    return {
      texto: null,
      error: '[PRESENTACIÓN] Error detectado en la trama. Mensaje no recuperable.'
    };
  }

  if (bits.length % 8 !== 0) {
    return {
      texto: null,
      error: `[PRESENTACIÓN] Longitud de bits inválida: ${bits.length} (no es múltiplo de 8).`
    };
  }

  let texto = '';
  for (let i = 0; i < bits.length; i += 8) {
    const byte = bits.slice(i, i + 8);
    const charCode = parseInt(byte, 2);
    texto += String.fromCharCode(charCode);
  }

  return { texto, error: null };
}

module.exports = { decodificarMensaje };
