import React, { useEffect, useImperativeHandle, useRef } from 'react';
import { defaultKeymap, history, historyKeymap, isolateHistory } from '@codemirror/commands';
import { syntaxHighlighting } from '@codemirror/language';
import { Compartment, EditorState } from '@codemirror/state';
import { EditorView, highlightActiveLine, highlightActiveLineGutter, keymap, lineNumbers } from '@codemirror/view';
import { posicionDiagnostico } from './diagnosticos';
import { pupusacode, resaltado } from './pupusacode';
import { limiteCodigo } from './archivoFuente';

export default function EditorCodigo({ inicial, soloLectura, onChange, ref }) {
  const contenedor = useRef(null);
  const vista = useRef(null);
  const modoLectura = useRef(new Compartment());

  useEffect(() => {
    const editor = new EditorView({
      parent: contenedor.current,
      doc: inicial,
      extensions: [
        pupusacode,
        syntaxHighlighting(resaltado),
        history(),
        lineNumbers(),
        highlightActiveLine(),
        highlightActiveLineGutter(),
        keymap.of([...defaultKeymap, ...historyKeymap]),
        modoLectura.current.of(EditorState.readOnly.of(false)),
        EditorView.contentAttributes.of({
          'aria-labelledby': 'titulo-codigo',
          spellcheck: 'false',
          autocapitalize: 'none',
          autocorrect: 'off',
        }),
        EditorState.changeFilter.of((cambio) => cambio.newDoc.length <= limiteCodigo),
        EditorView.updateListener.of((actualizacion) => {
          if (actualizacion.docChanged) onChange(actualizacion.state.doc.toString());
        }),
      ],
    });
    vista.current = editor;
    return () => {
      vista.current = null;
      editor.destroy();
    };
  }, [inicial, onChange]);

  useEffect(() => {
    vista.current.dispatch({
      effects: modoLectura.current.reconfigure(EditorState.readOnly.of(soloLectura)),
    });
  }, [soloLectura]);

  useImperativeHandle(ref, () => ({
    cargar(codigo) {
      const editor = vista.current;
      editor.dispatch({
        changes: { from: 0, to: editor.state.doc.length, insert: codigo },
        selection: { anchor: 0 },
        annotations: isolateHistory.of('full'),
        scrollIntoView: true,
      });
      editor.focus();
    },
    irA(linea, columna) {
      const editor = vista.current;
      if (!editor) return;
      const posicion = posicionDiagnostico(editor.state.doc, linea, columna);
      editor.dispatch({
        selection: { anchor: posicion },
        effects: EditorView.scrollIntoView(posicion, { y: 'center' }),
      });
      editor.focus();
    },
  }), []);

  return <div className="editor-codigo" ref={contenedor} />;
}
