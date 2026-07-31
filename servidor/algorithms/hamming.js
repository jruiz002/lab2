/**
 * algorithms/hamming.js
 * =====================
 * Decodificación y corrección del Código de Hamming.
 * El servidor usa esto para verificar y corregir tramas recibidas del cajero.
 */

'use strict';

/**
 * Calcula el número mínimo de bits de paridad r tal que (m + r + 1) <= 2^r
 * @param {number} m - Número de bits de datos
 * @returns {number} r - Número de bits de paridad
 */
function calcParityBits(m) {
  let r = 0;
  while ((m + r + 1) > Math.pow(2, r)) {
    r++;
  }
  return r;
}

/**
 * Decodifica una trama Hamming: detecta y corrige hasta 1 error de bit.
 * @param {string} receivedBits - Cadena de bits recibida
 * @returns {{ dataBits: string, errorPos: number, corrected: boolean }}
 *   dataBits:  bits de datos originales (corregidos si había 1 error)
 *   errorPos:  posición del error (1-indexed); 0 = sin error
 *   corrected: true si se corrigió un error
 */
function hammingDecode(receivedBits) {
  const n = receivedBits.length;

  // Reconstruir arreglo 1-indexed (índice 0 no se usa)
  const code = ['0', ...receivedBits.split('')];

  // Calcular síndrome
  let syndrome = 0;
  let p = 1;
  while (p <= n) {
    let xorVal = 0;
    for (let i = 1; i <= n; i++) {
      if (i & p) {
        xorVal ^= parseInt(code[i]);
      }
    }
    if (xorVal) syndrome += p;
    p *= 2;
  }

  // Corregir error si el síndrome es distinto de 0
  const errorPos = syndrome;
  let corrected = false;
  if (errorPos !== 0 && errorPos <= n) {
    code[errorPos] = code[errorPos] === '0' ? '1' : '0';
    corrected = true;
  }

  // Extraer bits de datos (posiciones que no son potencias de 2)
  let dataBits = '';
  for (let i = 1; i <= n; i++) {
    if ((i & (i - 1)) !== 0) {  // no es potencia de 2
      dataBits += code[i];
    }
  }

  return { dataBits, errorPos, corrected };
}

/**
 * Codifica una trama con Hamming (para el lado servidor si se necesita re-enviar).
 * @param {string} dataBits - Cadena de bits de datos
 * @returns {string} Trama codificada con bits de paridad
 */
function hammingEncode(dataBits) {
  const m = dataBits.length;
  const r = calcParityBits(m);
  const n = m + r;

  const code = new Array(n + 1).fill('0');

  // Insertar bits de datos en posiciones que NO son potencias de 2
  let dataIdx = 0;
  for (let i = 1; i <= n; i++) {
    if ((i & (i - 1)) !== 0) {
      code[i] = dataBits[dataIdx++];
    }
  }

  // Calcular cada bit de paridad
  for (let p = 0; p < r; p++) {
    const parityPos = Math.pow(2, p);
    let xorVal = 0;
    for (let i = 1; i <= n; i++) {
      if (i & parityPos) {
        xorVal ^= parseInt(code[i]);
      }
    }
    code[parityPos] = xorVal.toString();
  }

  return code.slice(1).join('');
}

module.exports = { hammingDecode, hammingEncode, calcParityBits };
