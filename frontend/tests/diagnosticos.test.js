import assert from 'node:assert/strict';
import test from 'node:test';
import { EditorState } from '@codemirror/state';
import { posicionDiagnostico } from '../src/diagnosticos.js';

test('ubica el diagnóstico después de un carácter Unicode y una tabulación', () => {
  const { doc } = EditorState.create({ doc: 'comal {\n\tservir("🫓"); @\n}' });
  assert.equal(posicionDiagnostico(doc, 2, 15), doc.toString().indexOf('@'));
});

test('ubica el fin de línea y limita posiciones fuera del documento', () => {
  const { doc } = EditorState.create({ doc: 'comal {\n}' });
  assert.equal(posicionDiagnostico(doc, 1, 8), doc.line(1).to);
  assert.equal(posicionDiagnostico(doc, 99, 99), doc.length);
  assert.equal(posicionDiagnostico(doc, 0, 0), 0);
});
