/**
 * server.js – Servidor Bancario
 * ==============================
 * Punto de entrada del servidor (receptor).
 *
 * Arquitectura de capas (receptor):
 *
 *   [TRANSMISIÓN]  → recibir_informacion (socket TCP escuchando)
 *        ↓
 *   [ENLACE]       → verificar_integridad + corregir_mensaje (Hamming / CRC-32)
 *        ↓
 *   [PRESENTACIÓN] → decodificar_mensaje (bits → texto)
 *        ↓
 *   [APLICACIÓN]   → mostrar_mensaje al operador del banco
 *
 * Basado en los archivos base proporcionados por el profesor (server.py).
 *
 * Uso:
 *   node server.js [puerto]     (por defecto: 9000)
 */

'use strict';

const net  = require('net');
const { verificarIntegridad } = require('./link_layer');
const { decodificarMensaje }  = require('./presentation_layer');

// ─── Configuración ────────────────────────────────────────────────────────────
const HOST = '127.0.0.1';
const PORT = parseInt(process.argv[2] || '9000', 10);

// ─── Colores ANSI ─────────────────────────────────────────────────────────────
const C = {
  reset:   '\x1b[0m',
  bold:    '\x1b[1m',
  green:   '\x1b[92m',
  yellow:  '\x1b[93m',
  red:     '\x1b[91m',
  cyan:    '\x1b[96m',
  blue:    '\x1b[94m',
  magenta: '\x1b[95m',
};

function log(tag, msg, color = C.reset) {
  const ts = new Date().toLocaleTimeString();
  console.log(`${C.bold}[${ts}] [${tag}]${C.reset} ${color}${msg}${C.reset}`);
}

function banner() {
  console.log(`
${C.cyan}${C.bold}╔══════════════════════════════════════════════════════╗
║         SERVIDOR BANCARIO – Banco Universidad        ║
║         Sistema de Recepción Segura de Mensajes      ║
╚══════════════════════════════════════════════════════╝${C.reset}
`);
}

// ─── Manejo de conexión (una por cliente) ─────────────────────────────────────
function handleClient(socket) {
  const addr = `${socket.remoteAddress}:${socket.remotePort}`;
  log('TRANSMISIÓN', `Nueva conexión desde ${addr}`, C.green);

  let buffer = '';

  socket.on('data', (chunk) => {
    buffer += chunk.toString('utf8');
  });

  socket.on('end', () => {
    // ── CAPA TRANSMISIÓN: recibir información ───────────────────────────
    log('TRANSMISIÓN', `Trama recibida (${buffer.length} bytes)`, C.blue);

    // Parsear el mensaje: "algoritmo|trama_bits"
    const separatorIdx = buffer.indexOf('|');
    if (separatorIdx === -1) {
      const errMsg = '[ERROR] Formato de trama inválido (falta separador "|")';
      log('TRANSMISIÓN', errMsg, C.red);
      socket.write(`ERROR|${errMsg}`);
      socket.end();
      return;
    }

    const algoritmo = buffer.slice(0, separatorIdx).trim().toLowerCase();
    const tramaBits = buffer.slice(separatorIdx + 1).trim();

    log('TRANSMISIÓN', `Algoritmo: ${algoritmo.toUpperCase()} | Bits recibidos: ${tramaBits.length}`, C.cyan);

    // Vista previa de la trama
    const preview = tramaBits.slice(0, 64) + (tramaBits.length > 64 ? '...' : '');
    log('TRANSMISIÓN', `Trama: ${preview}`, C.yellow);

    // ── CAPA ENLACE: verificar integridad ───────────────────────────────
    const resultado = verificarIntegridad(tramaBits, algoritmo);
    log('ENLACE', resultado.details, resultado.isValid ? C.green : C.red);

    if (resultado.corrected) {
      log('ENLACE', `✓ Error corregido en posición ${resultado.errorPos}`, C.yellow);
    }

    // ── CAPA PRESENTACIÓN: decodificar mensaje ──────────────────────────
    const { texto, error } = decodificarMensaje(resultado.dataBits, !resultado.isValid);

    let respuesta;

    if (error) {
      // ── CAPA APLICACIÓN: mostrar error ───────────────────────────────
      log('PRESENTACIÓN', error, C.red);
      log('APLICACIÓN', '✗ Mensaje no recuperable. Error de transmisión.', C.red);
      respuesta = `ERROR|${error}`;

    } else {
      // ── CAPA APLICACIÓN: mostrar mensaje ────────────────────────────
      log('PRESENTACIÓN', `Mensaje decodificado exitosamente (${texto.length} chars)`, C.green);
      console.log(`\n${C.magenta}${'═'.repeat(56)}`);
      console.log(`${C.bold}  📨 MENSAJE RECIBIDO DEL CAJERO:${C.reset}`);
      console.log(`${C.green}  "${texto}"${C.reset}`);
      console.log(`${C.magenta}${'═'.repeat(56)}${C.reset}\n`);

      log('APLICACIÓN', `✓ Mensaje mostrado correctamente`, C.green);
      respuesta = `OK|${texto}`;
    }

    // Enviar respuesta al cajero
    socket.write(respuesta);
    socket.end();
  });

  socket.on('error', (err) => {
    log('ERROR', `Error en socket: ${err.message}`, C.red);
  });
}

// ─── Servidor principal ───────────────────────────────────────────────────────
function main() {
  banner();

  const server = net.createServer(handleClient);

  server.listen(PORT, HOST, () => {
    log('TRANSMISIÓN', `Servidor escuchando en ${HOST}:${PORT}`, C.green);
    log('TRANSMISIÓN', 'Esperando conexiones del cajero automático...', C.cyan);
    log('INFO', 'Algoritmos soportados: HAMMING (corrección) | CRC-32 (detección)', C.blue);
    console.log('');
  });

  server.on('error', (err) => {
    if (err.code === 'EADDRINUSE') {
      log('ERROR', `Puerto ${PORT} ya está en uso. Intente con otro puerto.`, C.red);
    } else {
      log('ERROR', err.message, C.red);
    }
    process.exit(1);
  });

  // Manejo de cierre limpio
  process.on('SIGINT', () => {
    console.log(`\n${C.yellow}[SERVIDOR] Cerrando servidor...${C.reset}`);
    server.close(() => {
      console.log(`${C.green}[SERVIDOR] Servidor cerrado correctamente.${C.reset}`);
      process.exit(0);
    });
  });
}

main();
