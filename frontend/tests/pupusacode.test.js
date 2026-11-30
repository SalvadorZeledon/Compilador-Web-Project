import assert from 'node:assert/strict';
import test from 'node:test';
import { highlightTree } from '@lezer/highlight';
import { pupusacode, resaltado } from '../src/pupusacode.js';

function tokens(codigo) {
  const resultado = [];
  highlightTree(pupusacode.parser.parse(codigo), resaltado, (inicio, fin, clase) => {
    resultado.push([codigo.slice(inicio, fin), clase]);
  });
  return resultado;
}

test('distingue tipos, palabras reservadas, funciones y literales', () => {
  const partes = tokens('receta queso cobrar(queso n) { servir("queso", 1.25, falso); }');
  for (const item of [
    ['receta', 'tok-reservada'], ['queso', 'tok-tipo'], ['cobrar', 'tok-funcion'],
    ['servir', 'tok-integrada'], ['"queso"', 'tok-cadena'], ['1.25', 'tok-numero'],
    ['falso', 'tok-booleano'],
  ]) {
    assert(partes.some(([texto, clase]) => texto === item[0] && clase === item[1]), item.join(' '));
  }
});

test('reconoce comentarios multilínea y no confunde una cadena con un comentario', () => {
  const codigo = 'anotar{\nqueso 2\n}\n/* comal */\nservir("anotar: \\"hola\\"");';
  const partes = tokens(codigo);
  assert(partes.some(([texto, clase]) => texto.includes('queso 2') && clase === 'tok-comentario'));
  assert(partes.some(([texto, clase]) => texto === '/* comal */' && clase === 'tok-comentario'));
  assert(partes.some(([texto, clase]) => texto.startsWith('"anotar:') && clase === 'tok-cadena'));
});
