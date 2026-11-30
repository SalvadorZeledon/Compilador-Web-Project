import React, { useCallback, useRef, useState } from 'react';
import { createRoot } from 'react-dom/client';
import EditorCodigo from './EditorCodigo';
import Encabezado from './Encabezado';
import InspectorFases from './InspectorFases';
import SalidaAnimada from './SalidaAnimada';
import { guardarBorrador, leerBorrador } from './borrador';
import { buscarEjemplo } from './ejemplos';
import './styles.css';

const ejemplo = `receta queso cobrar(queso cantidad) {
    entregar cantidad * 2;
}

comal {
    queso pupusas = 5;
    queso total = cobrar(pupusas);
    servir("Total del pedido:", total);
}`;

function App() {
  const editor = useRef(null);
  const [ejemploActivo] = useState(() => buscarEjemplo(new URLSearchParams(window.location.search).get('ejemplo')));
  const [codigoInicial] = useState(() => ejemploActivo?.codigo ?? leerBorrador(ejemplo));
  const [codigo, setCodigo] = useState(codigoInicial);
  const [entrada, setEntrada] = useState(ejemploActivo?.entrada ?? '');
  const [resultado, setResultado] = useState(null);
  const [mensaje, setMensaje] = useState('Pulsa Ejecutar para ver lo que imprime tu programa.');
  const [accion, setAccion] = useState(null);
  const ocupado = accion !== null;

  async function procesar(evento) {
    evento.preventDefault();
    const ejecutar = evento.nativeEvent.submitter?.value === 'ejecutar';
    const ruta = ejecutar ? 'ejecutar' : 'compilar';
    setResultado(null);
    setMensaje(ejecutar ? 'Compilando y ejecutando…' : 'Compilando…');
    setAccion(ruta);

    try {
      const respuesta = await fetch(`/api/${ruta}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ codigo, incluir_fases: true, ...(ejecutar ? { entrada } : {}) }),
      });
      if (!respuesta.ok) {
        setMensaje('El servidor no pudo procesar la solicitud.');
        return;
      }
      const datos = await respuesta.json();
      setResultado(datos);
      if (datos.errores.length) {
        setMensaje(`Diagnósticos de compilación: ${datos.errores.length}.`);
      } else if (datos.error_ejecucion) {
        setMensaje(datos.error_ejecucion);
      } else {
        setMensaje(ejecutar ? 'Ejecución finalizada.' : 'Compilación exitosa. Pulsa Ejecutar para ver la salida.');
      }
    } catch {
      setMensaje('Comprueba que FastAPI esté en ejecución y vuelve a intentarlo.');
    } finally {
      setAccion(null);
    }
  }

  const editarCodigo = useCallback((texto) => {
    setCodigo(texto);
    if (!ejemploActivo) guardarBorrador(texto);
    setResultado(null);
    setMensaje('Pulsa Ejecutar para ver lo que imprime tu programa.');
  }, [ejemploActivo]);

  return (
    <main className="pagina-consola">
      <Encabezado pagina="consola" ejemplo={ejemploActivo?.titulo} />

      <div className="consola">
        <form className="panel" onSubmit={procesar}>
          <div className="barra">
            <span id="titulo-codigo">Código fuente</span>
            <div className="acciones">
              <button className="boton-accion boton-compilar" type="submit" value="compilar" disabled={ocupado || !codigo.trim()}>
                <span className="icono-codigo" aria-hidden="true">{'{ }'}</span>
                Compilar
              </button>
              <button className="boton-accion boton-ejecutar" type="submit" value="ejecutar" disabled={ocupado || !codigo.trim()}>
                <span className="icono-ejecutar" aria-hidden="true" />
                Ejecutar
              </button>
            </div>
          </div>
          <EditorCodigo ref={editor} inicial={codigoInicial} soloLectura={ocupado} onChange={editarCodigo} />
          <details className="entrada" open={ejemploActivo?.entrada ? true : undefined}>
            <summary>Entrada para pedir</summary>
            <label htmlFor="entrada">Escribe un valor por línea.</label>
            <textarea
              id="entrada"
              value={entrada}
              onChange={(evento) => setEntrada(evento.target.value)}
              maxLength={4_000}
              readOnly={ocupado}
            />
          </details>
        </form>

        <section className="panel resultados" aria-labelledby="titulo-resultados">
          <div className="barra">
            <h2 id="titulo-resultados">Salida del programa</h2>
            {resultado?.fases && <InspectorFases fases={resultado.fases} />}
          </div>
          <p className="estado" role="status">{mensaje}</p>
          {resultado?.salida && (
            <SalidaAnimada className="salida" etiqueta="Texto impreso por el programa" texto={resultado.salida} />
          )}
          {resultado?.salida === '' && !resultado.error_ejecucion && (
            <p className="estado">El programa terminó sin imprimir texto.</p>
          )}
          {resultado?.errores.length > 0 && (
            <ul className="errores" role="list">
              {resultado.errores.map((error, indice) => (
                <li key={indice}>
                  <button
                    type="button"
                    className="diagnostico"
                    onClick={() => editor.current?.irA(error.linea, error.columna)}
                  >
                    <strong>{error.fase} · Ir a línea {error.linea}, columna {error.columna}</strong>
                    <span>{error.mensaje}</span>
                  </button>
                </li>
              ))}
            </ul>
          )}
          <div className="barra barra-mips">
            <h2>Ensamblador generado</h2>
            <span className="destino">MIPS32</span>
          </div>
          {resultado?.ensamblador ? (
            <SalidaAnimada className="salida-mips" etiqueta="Ensamblador MIPS32" texto={resultado.ensamblador} ensamblador />
          ) : (
            <p className="estado">El ensamblador aparecerá tras compilar el código.</p>
          )}
        </section>
      </div>
    </main>
  );
}

createRoot(document.getElementById('root')).render(<App />);
