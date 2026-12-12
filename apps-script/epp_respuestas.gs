/**
 * Registro de respuestas del formulario "Actualización de Información de EPP".
 *
 * Instalación (una sola vez):
 * 1. Crea una planilla nueva en Google Sheets (por ejemplo "Registro EPP").
 * 2. En la planilla: Extensiones > Apps Script. Borra el código de ejemplo y pega este archivo completo. Guarda.
 * 3. Implementar > Nueva implementación > tipo "Aplicación web".
 *    - Ejecutar como: Yo
 *    - Quién tiene acceso: Cualquier usuario
 * 4. Autoriza los permisos que pide Google y copia la "URL de la aplicación web" (termina en /exec).
 * 5. Esa URL va en la constante SHEETS_URL del formulario (actualizacion-informacion-epp.html).
 *
 * Cada envío queda como una fila de la hoja "Respuestas". Si la misma persona vuelve a enviar desde el mismo
 * celular, su fila se actualiza en vez de duplicarse. Para tener el Excel: Archivo > Descargar > Microsoft Excel (.xlsx).
 */

const HOJA = 'Respuestas';
// Correo que recibe un aviso con el resumen de cada respuesta. Déjalo en '' para no enviar avisos.
const NOTIFICAR_A = 'fleon.1984.27@gmail.com';

function doPost(e) {
  const lock = LockService.getScriptLock();
  lock.waitLock(20000);
  try {
    const d = JSON.parse(e.postData.contents);
    if (!d || !d.id || !Array.isArray(d.headers) || !Array.isArray(d.row)) return salida({ ok: false, error: 'datos incompletos' });

    const ss = SpreadsheetApp.getActiveSpreadsheet();
    const sh = ss.getSheetByName(HOJA) || ss.insertSheet(HOJA);
    const headers = ['Registrado', 'ID'].concat(d.headers.map(texto));
    if (sh.getLastRow() === 0) {
      sh.appendRow(headers);
      sh.setFrozenRows(1);
      sh.getRange(1, 1, 1, headers.length).setFontWeight('bold').setBackground('#f59e0b');
    }

    const fila = [new Date(), texto(d.id)].concat(d.row.map(texto));
    const ultima = sh.getLastRow();
    let destino = 0;
    if (ultima > 1) {
      const ids = sh.getRange(2, 2, ultima - 1, 1).getValues().map(function (r) { return r[0]; });
      const i = ids.indexOf(texto(d.id));
      if (i >= 0) destino = i + 2;
    }
    if (destino) sh.getRange(destino, 1, 1, fila.length).setValues([fila]);
    else sh.appendRow(fila);

    if (NOTIFICAR_A) MailApp.sendEmail(NOTIFICAR_A, texto(d.asunto || 'Actualización de información de EPP'), texto(d.texto || ''));
    return salida({ ok: true });
  } catch (err) {
    return salida({ ok: false, error: String(err) });
  } finally {
    lock.releaseLock();
  }
}

function doGet() {
  return ContentService.createTextOutput('Registro EPP activo');
}

// Guarda todo como texto: evita que la planilla interprete un valor como fórmula o cambie códigos como 0012.
function texto(v) {
  const s = String(v == null ? '' : v).slice(0, 2000);
  return /^[=+\-@0-9]/.test(s) ? "'" + s : s;
}

function salida(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}
