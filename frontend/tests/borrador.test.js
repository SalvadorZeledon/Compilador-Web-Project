import assert from 'node:assert/strict';
import test from 'node:test';
import { guardarBorrador, leerBorrador } from '../src/borrador.js';

test('usa el ejemplo solo hasta que el usuario escribe o borra su código', (t) => {
  const datos = new Map();
  globalThis.window = {
    localStorage: {
      getItem: (clave) => datos.get(clave) ?? null,
      setItem: (clave, valor) => datos.set(clave, valor),
    },
  };
  t.after(() => delete globalThis.window);

  assert.equal(leerBorrador('ejemplo'), 'ejemplo');
  guardarBorrador('comal { servir(5); }');
  assert.equal(leerBorrador('ejemplo'), 'comal { servir(5); }');
  guardarBorrador('');
  assert.equal(leerBorrador('ejemplo'), '');
});

test('el editor funciona aunque el navegador bloquee el almacenamiento', (t) => {
  globalThis.window = { get localStorage() { throw new Error('Bloqueado'); } };
  t.after(() => delete globalThis.window);

  assert.equal(leerBorrador('ejemplo'), 'ejemplo');
  assert.doesNotThrow(() => guardarBorrador('código'));
});
