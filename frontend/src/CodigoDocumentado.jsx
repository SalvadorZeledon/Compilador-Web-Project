import React from 'react';
import { cppLanguage } from '@codemirror/lang-cpp';
import { highlightTree, tagHighlighter, tags } from '@lezer/highlight';
import { pupusacode, resaltado } from './pupusacode';

const resaltadoC = tagHighlighter([
  { tag: [tags.keyword, tags.meta, tags.processingInstruction], class: 'tok-reservada' },
  { tag: tags.typeName, class: 'tok-tipo' },
  { tag: tags.function(tags.variableName), class: 'tok-funcion' },
  { tag: [tags.number, tags.bool], class: 'tok-numero' },
  { tag: [tags.string, tags.character], class: 'tok-cadena' },
  { tag: tags.comment, class: 'tok-comentario' },
  { tag: tags.operator, class: 'tok-operador' },
  { tag: tags.punctuation, class: 'tok-delimitador' },
]);

export default function CodigoDocumentado({ codigo, lenguaje }) {
  const esC = lenguaje === 'C';
  const analizador = esC ? cppLanguage : pupusacode;
  const partes = [];
  let posicion = 0;
  highlightTree(analizador.parser.parse(codigo), esC ? resaltadoC : resaltado, (inicio, fin, clase) => {
    if (inicio > posicion) partes.push(codigo.slice(posicion, inicio));
    partes.push(<span key={inicio} className={clase}>{codigo.slice(inicio, fin)}</span>);
    posicion = fin;
  });
  if (posicion < codigo.length) partes.push(codigo.slice(posicion));

  return <pre tabIndex={0} aria-label={`Código en ${lenguaje}`}><code>{partes}</code></pre>;
}
