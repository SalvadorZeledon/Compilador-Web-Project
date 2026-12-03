import React, { useCallback, useEffect, useRef, useState } from 'react';
import { createRoot } from 'react-dom/client';
import EditorCodigo from './EditorCodigo';
import Encabezado from './Encabezado';
import InspectorFases from './InspectorFases';
import SalidaAnimada from './SalidaAnimada';
import { guardarBorrador, leerBorrador } from './borrador';
import { buscarEjemplo } from './ejemplos';
import { leerArchivoFuente } from './archivoFuente';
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
  const selectorArchivo = useRef(null);
  const socket = useRef(null);
  const consolaEnVivo = useRef(null);
  const [ejemploActivo] = useState(() => buscarEjemplo(new URLSearchParams(window.location.search).get('ejemplo')));
  const [codigoInicial] = useState(() => ejemploActivo?.codigo ?? leerBorrador(ejemplo));
  const [codigo, setCodigo] = useState(codigoInicial);
  const [entrada, setEntrada] = useState(ejemploActivo?.entrada ?? '');
  const [resultado, setResultado] = useState(null);
  const [mensaje, setMensaje] = useState('Pulsa Ejecutar para ver lo que imprime tu programa.');
  const [accion, setAccion] = useState(null);
  const [cargandoArchivo, setCargandoArchivo] = useState(false);
  const [salidaEnVivo, setSalidaEnVivo] = useState(null);
  const [valor, setValor] = useState('');
  const ocupado = accion !== null || cargandoArchivo;

  useEffect(() => () => socket.current?.close(), []);
  useEffect(() => {
    const panel = consolaEnVivo.current;
    if (panel) panel.scrollTop = panel.scrollHeight;
  }, [salidaEnVivo]);

  function ejecutarEnVivo() {
    const destino = new URL('/api/interactivo', window.location.href);
    destino.protocol = destino.protocol === 'https:' ? 'wss:' : 'ws:';
    const conexion = new WebSocket(destino);
    socket.current = conexion;
    let compilacion;
    let usaEntrada = false;
    let salida = '';
    let finalizado = false;

    conexion.onopen = () => conexion.send(JSON.stringify({ codigo, incluir_fases: true }));
    conexion.onmessage = ({ data }) => {
      const evento = JSON.parse(data);
      if (evento.tipo === 'compilacion') {
        compilacion = evento.resultado;
        setResultado(compilacion);
        usaEntrada = Boolean(compilacion.fases?.cuadruplos?.some((q) => q.operacion === 'read'));
        if (usaEntrada) {
          setSalidaEnVivo('');
          setMensaje('Programa en ejecución. Envía cada valor con Enter.');
        }
      } else if (evento.tipo === 'salida') {
        salida += evento.texto;
        if (usaEntrada) setSalidaEnVivo(salida);
      } else if (evento.tipo === 'fin') {
        finalizado = true;
        if (compilacion && !usaEntrada) {
          setResultado({ ...compilacion, salida: compilacion.ensamblador ? salida : null, error_ejecucion: evento.error });
        }
        setMensaje(evento.error ?? (compilacion?.errores.length
          ? `Diagnósticos de compilación: ${compilacion.errores.length}.`
          : 'Ejecución finalizada.'));
        conexion.close();
      }
    };
    conexion.onclose = () => {
      if (socket.current !== conexion) return;
      socket.current = null;
      setAccion(null);
      if (!finalizado) setMensaje('La sesión se cerró antes de terminar.');
    };
  }

  function enviarEntrada(evento) {
    evento.preventDefault();
    if (socket.current?.readyState !== WebSocket.OPEN || !valor.trim()) return;
    socket.current.send(valor);
    setValor('');
  }

  async function procesar(evento) {
    evento.preventDefault();
    const ejecutar = evento.nativeEvent.submitter?.value === 'ejecutar';
    const ruta = ejecutar ? 'ejecutar' : 'compilar';
    setResultado(null);
    setSalidaEnVivo(null);
    setValor('');
    setMensaje(ejecutar ? 'Compilando y ejecutando…' : 'Compilando…');
    setAccion(ruta);

    if (ejecutar && !entrada.trim()) {
      ejecutarEnVivo();
      return;
    }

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
    setSalidaEnVivo(null);
    setMensaje('Pulsa Ejecutar para ver lo que imprime tu programa.');
  }, [ejemploActivo]);

  async function cargarArchivo(evento) {
    const selector = evento.currentTarget;
    const archivo = selector.files[0];
    selector.value = '';
    if (!archivo || ocupado) return;

    setCargandoArchivo(true);
    setMensaje('Cargando archivo…');
    try {
      const contenido = await leerArchivoFuente(archivo);
      editor.current.cargar(contenido);
      setResultado(null);
      setSalidaEnVivo(null);
      setMensaje('Archivo cargado: ' + archivo.name);
    } catch (error) {
      setMensaje(error.message || 'No se pudo leer el archivo.');
    } finally {
      setCargandoArchivo(false);
    }
  }

  return (
    <main className="pagina-consola">
      <Encabezado pagina="consola" ejemplo={ejemploActivo?.titulo} />

      <div className="consola">
        <form className="panel" onSubmit={procesar}>
          <div className="barra">
            <span id="titulo-codigo">Código fuente</span>
            <div className="acciones">
              <input
                ref={selectorArchivo}
                type="file"
                accept=".pup,.txt"
                hidden
                disabled={ocupado}
                onChange={cargarArchivo}
              />
              <button
                className="boton-accion boton-dialogo boton-cargar"
                type="button"
                aria-label="Cargar archivo"
                title="Cargar archivo"
                disabled={ocupado}
                onClick={() => selectorArchivo.current.click()}
              >
                <span className="icono-cargar" aria-hidden="true" />
              </button>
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
            <label htmlFor="entrada">Opcional. Escribe un valor por línea o deja este campo vacío para responder mientras se ejecuta.</label>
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
          {salidaEnVivo !== null && (
            <pre ref={consolaEnVivo} className="salida" aria-label="Salida en vivo del programa" tabIndex={0}>
              {salidaEnVivo}
            </pre>
          )}
          {salidaEnVivo !== null && accion === 'ejecutar' && (
            <form className="entrada-terminal" onSubmit={enviarEntrada}>
              <label htmlFor="valor-terminal">Entrada del programa</label>
              <input
                autoFocus
                id="valor-terminal"
                value={valor}
                maxLength={256}
                onChange={(evento) => setValor(evento.target.value)}
                autoComplete="off"
              />
              <button className="boton-accion boton-ejecutar" disabled={!valor.trim()} type="submit">Enviar</button>
              <button className="boton-accion boton-dialogo" type="button" onClick={() => socket.current?.close()}>Detener</button>
            </form>
          )}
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
