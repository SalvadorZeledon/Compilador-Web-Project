export function posicionDiagnostico(doc, linea, columna) {
  const renglon = doc.line(Math.min(doc.lines, Math.max(1, linea)));
  // El compilador cuenta puntos de código y CodeMirror usa posiciones UTF-16.
  const prefijo = Array.from(renglon.text).slice(0, Math.max(0, columna - 1)).join('');
  return renglon.from + prefijo.length;
}
