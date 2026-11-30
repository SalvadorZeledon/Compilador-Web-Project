const patrones = /(?<cadena>"(?:\\.|[^"\\])*")|(?<comentario>#[^\r\n]*)|(?<registro>\$[a-z0-9]+)|(?<directiva>\.[a-z]\w*)|(?<numero>[+-]?(?:0x[\da-f]+|\d+(?:\.\d+)?(?:e[+-]?\d+)?))|(?<etiqueta>[a-z_]\w*:)|(?<nombre>[a-z_]\w*)/gi;

export function segmentarMips(codigo) {
  const segmentos = [];
  for (const linea of codigo.match(/[^\n]*\n|[^\n]+$/g) ?? []) {
    let anterior = 0;
    let hayOperacion = false;
    for (const token of linea.matchAll(patrones)) {
      if (anterior < token.index) {
        segmentos.push({ texto: linea.slice(anterior, token.index), tipo: null });
      }

      const [texto] = token;
      const categoria = Object.keys(token.groups).find((grupo) => token.groups[grupo] !== undefined);
      const tipo = categoria === 'nombre' ? (hayOperacion ? 'referencia' : 'instruccion') : categoria;
      segmentos.push({ texto, tipo });
      if (tipo === 'instruccion' || tipo === 'directiva') hayOperacion = true;
      anterior = token.index + texto.length;
    }
    if (anterior < linea.length) segmentos.push({ texto: linea.slice(anterior), tipo: null });
  }
  return segmentos;
}
