import { HighlightStyle, StreamLanguage } from '@codemirror/language';
import { tags } from '@lezer/highlight';

const tipos = new Set('queso loroco ayote frijol sinrelleno int float string void'.split(' '));
const reservadas = new Set(
  'comal receta entregar probar sino cocinar voltear sacar seguir if else while for return break continue'.split(' '),
);
const integradas = new Set(['servir', 'pedir', 'imprimir']);
const booleanos = new Set(['verdadero', 'falso']);

const categorias = {
  reservada: tags.keyword,
  tipo: tags.typeName,
  integrada: tags.standard(tags.function(tags.variableName)),
  funcion: tags.function(tags.variableName),
  booleano: tags.bool,
  cadena: tags.string,
  numero: tags.number,
  comentario: tags.comment,
  operador: tags.operator,
  delimitador: tags.punctuation,
};

export const resaltado = HighlightStyle.define(
  Object.entries(categorias).map(([nombre, tag]) => ({ tag, class: 'tok-' + nombre })),
);

function comentarioBloque(linea, estado) {
  const fin = linea.string.indexOf(estado.cierre, linea.pos);
  if (fin === -1) {
    linea.skipToEnd();
  } else {
    linea.pos = fin + estado.cierre.length;
    estado.cierre = null;
  }
  return 'comentario';
}

export const pupusacode = StreamLanguage.define({
  name: 'PupusaCode',
  startState: () => ({ cierre: null }),
  tokenTable: categorias,
  token(linea, estado) {
    if (estado.cierre) return comentarioBloque(linea, estado);
    if (linea.eatSpace()) return null;
    if (linea.match(/^(?:anotar:|\/\/)/)) {
      linea.skipToEnd();
      return 'comentario';
    }
    const apertura = linea.match(/^(?:anotar\{|\/\*)/);
    if (apertura) {
      estado.cierre = apertura[0] === '/*' ? '*/' : '}';
      return comentarioBloque(linea, estado);
    }
    if (linea.match(/^"(?:\\.|[^"\\])*"?/)) return 'cadena';
    if (linea.match(/^\d+(?:\.\d+)?/)) return 'numero';
    if (linea.match(/^[a-zA-Z_][a-zA-Z0-9_]*/)) {
      const palabra = linea.current();
      if (tipos.has(palabra)) return 'tipo';
      if (reservadas.has(palabra)) return 'reservada';
      if (integradas.has(palabra)) return 'integrada';
      if (booleanos.has(palabra)) return 'booleano';
      return linea.match(/^\s*\(/, false) ? 'funcion' : null;
    }
    if (linea.match(/^(?:\+\+|--|&&|\|\||[!=<>]=|[-+*/%=<>!])/)) return 'operador';
    if (linea.match(/^[{}()\[\],;]/)) return 'delimitador';
    linea.next();
    return null;
  },
});
