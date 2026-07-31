/**
 * algorithms/crc32.js
 * ====================
 * Verificación CRC-32 para el servidor (receptor).
 * Polinomio estándar IEEE 802.3: 0x04C11DB7
 */

'use strict';

const CRC32_POLY = 0x04C11DB7;
const CRC32_BITS = 32;

/**
 * Convierte cadena de bits a BigInt
 * @param {string} bits
 * @returns {BigInt}
 */
function bitsToInt(bits) {
  return bits.length > 0 ? BigInt('0b' + bits) : 0n;
}

/**
 * Convierte BigInt a cadena de bits con ancho fijo
 * @param {BigInt} value
 * @param {number} width
 * @returns {string}
 */
function intToBits(value, width) {
  return value.toString(2).padStart(width, '0');
}

/**
 * Calcula el CRC-32 de una cadena de bits.
 * @param {string} dataBits - Cadena de '0' y '1'
 * @returns {string} CRC de 32 bits como cadena de bits
 */
function crc32Calculate(dataBits) {
  // Padding si el mensaje es menor a 32 bits
  if (dataBits.length < CRC32_BITS) {
    dataBits = dataBits.padEnd(CRC32_BITS, '0');
  }

  // Agregar 32 bits de cero (espacio para el residuo)
  const augmented = dataBits + '0'.repeat(CRC32_BITS);
  const n = augmented.length;

  let dividend = bitsToInt(augmented);
  const poly = BigInt(CRC32_POLY);

  // División binaria (XOR)
  const polyShifted = poly << BigInt(n - CRC32_BITS - 1);

  for (let i = 0; i < n - CRC32_BITS; i++) {
    if (dividend & (1n << BigInt(n - 1 - i))) {
      dividend ^= polyShifted >> BigInt(i);
    }
  }

  // Residuo = últimos 32 bits
  const remainder = dividend & ((1n << BigInt(CRC32_BITS)) - 1n);
  return intToBits(remainder, CRC32_BITS);
}

/**
 * Verifica la integridad de una trama con CRC-32 al final.
 * @param {string} receivedBits - Trama completa (datos + 32 bits de CRC)
 * @returns {{ isValid: boolean, dataBits: string, receivedCrc: string, expectedCrc: string }}
 */
function crc32Verify(receivedBits) {
  if (receivedBits.length <= CRC32_BITS) {
    return {
      isValid: false,
      dataBits: receivedBits,
      receivedCrc: '',
      expectedCrc: ''
    };
  }

  const dataBits    = receivedBits.slice(0, -CRC32_BITS);
  const receivedCrc = receivedBits.slice(-CRC32_BITS);
  const expectedCrc = crc32Calculate(dataBits);

  return {
    isValid: receivedCrc === expectedCrc,
    dataBits,
    receivedCrc,
    expectedCrc
  };
}

module.exports = { crc32Calculate, crc32Verify, CRC32_BITS };
