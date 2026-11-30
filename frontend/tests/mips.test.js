import assert from 'node:assert/strict';
import test from 'node:test';
import { segmentarMips } from '../src/mips.js';

test('separa instrucciones, registros, directivas, etiquetas y referencias', () => {
  const mips = '.data\nmain: li $t0, -8\n    jal f_main\n';
  const segmentos = segmentarMips(mips);
  assert.equal(segmentos.map((segmento) => segmento.texto).join(''), mips);
  assert.deepEqual(segmentos.filter(({ tipo }) => tipo).map(({ texto, tipo }) => [texto, tipo]), [
    ['.data', 'directiva'], ['main:', 'etiqueta'], ['li', 'instruccion'],
    ['$t0', 'registro'], ['-8', 'numero'], ['jal', 'instruccion'], ['f_main', 'referencia'],
  ]);
});

test('trata las marcas de comentario dentro de una cadena como texto', () => {
  const mips = 'msg: .asciiz "Total # 10" # cadena para servir\r\n';
  const segmentos = segmentarMips(mips);
  assert.equal(segmentos.map((segmento) => segmento.texto).join(''), mips);
  assert.deepEqual(segmentos.filter(({ tipo }) => tipo === 'cadena' || tipo === 'comentario'), [
    { texto: '"Total # 10"', tipo: 'cadena' },
    { texto: '# cadena para servir', tipo: 'comentario' },
  ]);
});
