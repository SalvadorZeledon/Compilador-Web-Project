import React, { useEffect, useLayoutEffect, useRef, useState } from 'react';
import { createRoot } from 'react-dom/client';
import Encabezado from './Encabezado';
import IntroPupusa, { transicionIntro } from './IntroPupusa';
import { recorridos } from './pasosFlujo';
import './styles.css';
import './flujo.css';

const lugares = {
  navegador: 'Navegador',
  api: 'FastAPI · Servidor',
  compilador: 'Compilador · Servidor',
  mars: 'MARS · Servidor',
  respuesta: 'Navegador · Resultado',
};

const carriles = {
  navegador: 1,
  respuesta: 1,
  api: 2,
  compilador: 3,
  mars: 3,
};

function DiagramaFlujo({ pasos, indice, anterior, irA }) {
  const ventana = useRef(null);
  const nodoActivo = useRef(null);
  const encabezados = useRef(null);
  const inicio = Math.min(indice, anterior);
  const fin = Math.max(indice, anterior);
  const retrocede = indice < anterior;
  const duracionTramo = Math.min(570, 1200 / Math.max(fin - inicio, 1));

  useEffect(() => {
    const area = ventana.current;
    const nodo = nodoActivo.current.getBoundingClientRect();
    const visible = area.getBoundingClientRect();
    const inicioVisible = visible.top + encabezados.current.offsetHeight + 12;
    const ajuste = nodo.top < inicioVisible
      ? nodo.top - inicioVisible
      : Math.max(0, nodo.bottom - visible.bottom + 12);
    const reducido = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    area.scrollTo({ top: area.scrollTop + ajuste, behavior: ajuste && !reducido ? 'smooth' : 'instant' });
  }, [indice, pasos]);

  return (
    <nav className="flujo-indice" aria-label="Diagrama de flujo del recorrido">
      <div className="flujo-ventana" ref={ventana}>
        <div className="flujo-carriles" ref={encabezados}>
          <strong>Consola web</strong>
          <strong>FastAPI</strong>
          <strong>Compilador y MARS</strong>
        </div>
        <ol
          className="flujo-diagrama"
          role="list"
          data-movimiento={indice !== anterior}
          style={{ '--flujo-aviso': `${Math.max(0, duracionTramo * (fin - inicio) - 100)}ms` }}
        >
          {pasos.map((paso, posicion) => {
            const siguiente = pasos[posicion + 1];
            const actual = posicion === indice;
            const enTrayecto = posicion >= inicio && posicion < fin;
            const orden = retrocede ? anterior - posicion - 1 : posicion - anterior;
            return (
              <li key={paso.nombre} style={{ '--carril': carriles[paso.lugar] }}>
                <button
                  type="button"
                  ref={actual ? nodoActivo : undefined}
                  className="flujo-nodo"
                  data-lugar={paso.lugar}
                  data-entrada={paso.esperaValor}
                  aria-current={actual ? 'step' : undefined}
                  aria-controls="detalle-paso"
                  onClick={() => irA(posicion)}
                >
                  <span className="flujo-numero" aria-hidden="true">{posicion + 1}</span>
                  <small className="flujo-nodo-lugar">{lugares[paso.lugar]}</small>
                  <span>{paso.nombre}</span>
                </button>
                {paso.decision && (
                  <div className="flujo-decision" data-resultado={paso.decision}>
                    <span>¿Hay errores?</span>
                    <strong>{paso.decision === 'error' ? 'Sí · devolver diagnóstico' : 'No · continuar'}</strong>
                  </div>
                )}
                {siguiente && (
                  <div
                    className="flujo-flecha"
                    data-activa={posicion === (retrocede ? indice : indice - 1)}
                    style={{ '--destino': carriles[siguiente.lugar] }}
                    aria-hidden="true"
                  >
                    <span className="flujo-tramo" />
                    <span className="flujo-punta" />
                    {enTrayecto && (
                      <span
                        key={indice}
                        className="flujo-paquete"
                        data-retrocede={retrocede}
                        style={{
                          '--flujo-duracion-tramo': `${duracionTramo}ms`,
                          '--flujo-demora-tramo': `${orden * duracionTramo}ms`,
                        }}
                      />
                    )}
                  </div>
                )}
              </li>
            );
          })}
        </ol>
      </div>
    </nav>
  );
}

function Flujo() {
  const [recorrido, setRecorrido] = useState(recorridos[0]);
  const [{ indice, anterior }, setPosicion] = useState({ indice: 0, anterior: 0 });
  const [reproduciendo, setReproduciendo] = useState(false);
  const [repeticionIntro, setRepeticionIntro] = useState(0);
  const contenidoFlujo = useRef(null);
  const detallePaso = useRef(null);
  const tituloPaso = useRef(null);
  const { pasos } = recorrido;
  const paso = pasos[indice];
  const esUltimo = indice === pasos.length - 1;
  const esperaValor = paso.esperaValor ?? false;

  useEffect(() => {
    if (!reproduciendo) return;
    const temporizador = window.setTimeout(() => {
      const siguiente = indice + 1;
      setPosicion({ indice: siguiente, anterior: indice });
      if (siguiente === pasos.length - 1 || pasos[siguiente].esperaValor) {
        setReproduciendo(false);
      }
    }, 7000);
    return () => window.clearTimeout(temporizador);
  }, [reproduciendo, indice, pasos]);

  useLayoutEffect(() => {
    if (indice === anterior) return;
    const reducido = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    const distancia = indice > anterior ? 18 : -18;
    const fotogramas = reducido
      ? [{ opacity: 0.55 }, { opacity: 1 }]
      : [{ opacity: 0.28, transform: `translateY(${distancia}px)` }, { opacity: 1, transform: 'translateY(0)' }];
    const animacion = detallePaso.current.animate(fotogramas, {
      duration: reducido ? 220 : 470,
      easing: 'cubic-bezier(.22, .65, .28, 1)',
    });
    return () => animacion.cancel();
  }, [indice, anterior, recorrido]);

  function irA(destino) {
    setReproduciendo(false);
    setPosicion((actual) => actual.indice === destino ? actual : { indice: destino, anterior: actual.indice });
  }

  function elegir(ruta) {
    if (ruta === recorrido) return;
    setRecorrido(ruta);
    setReproduciendo(false);
    setPosicion({ indice: 0, anterior: 0 });
  }

  function alternarReproduccion() {
    if (esperaValor) return;
    if (esUltimo) setPosicion({ indice: 0, anterior: 0 });
    setReproduciendo(!reproduciendo);
  }

  function enviarValor() {
    irA(indice + 1);
    tituloPaso.current.focus();
  }

  function irAlFlujo(omitir) {
    const destino = contenidoFlujo.current;
    if (!omitir && destino.getBoundingClientRect().top <= 0) return;
    const movimientoReducido = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    const desplazamiento = movimientoReducido ? 'instant' : 'smooth';

    function mostrarContenido(behavior) {
      destino.focus({ preventScroll: true });
      destino.scrollIntoView({ behavior, block: 'start' });
    }

    if (omitir) {
      mostrarContenido(desplazamiento);
      return;
    }

    if (typeof document.startViewTransition !== 'function') {
      mostrarContenido(desplazamiento);
      destino.animate([{ opacity: 0.25 }, { opacity: 1 }], { duration: 560, easing: 'ease-out' });
      return;
    }

    const mostrarVuelo = !movimientoReducido || repeticionIntro > 0;
    void transicionIntro(mostrarVuelo ? 'portada' : 'fundido', () => {
      if (mostrarVuelo) document.documentElement.dataset.transicionIntro = 'contenido';
      mostrarContenido('instant');
    });
  }

  function iniciarIntro() {
    setRepeticionIntro((repeticion) => repeticion + 1);
  }

  const ejemploUrl = import.meta.env.BASE_URL + '?ejemplo=flujo';

  return (
    <>
      <IntroPupusa
        key={repeticionIntro}
        portada
        solicitada={repeticionIntro > 0}
        onIniciar={iniciarIntro}
        onContinuar={irAlFlujo}
      />
      <main className="pagina-flujo" tabIndex={-1} ref={contenidoFlujo}>
        <Encabezado pagina="flujo" />
        <section className="flujo-introduccion" aria-labelledby="titulo-flujo">
          <div>
            <h1 id="titulo-flujo">Del código a la pantalla</h1>
            <p>Sigue un programa de PupusaCode desde el editor hasta el resultado. Verás qué viaja entre la consola y FastAPI, cómo el compilador traduce el programa y cuándo MARS lo ejecuta.</p>
            <a className="flujo-enlace" href={ejemploUrl}>Abrir el ejemplo en la consola <span aria-hidden="true">↗</span></a>
          </div>
          <IntroPupusa onIniciar={iniciarIntro} />
        </section>

        <section className="flujo-recorrido" aria-labelledby="titulo-recorrido">
          <h2 id="titulo-recorrido">Elige un recorrido</h2>
          <div className="flujo-opciones" role="group" aria-labelledby="titulo-recorrido">
            {recorridos.map((ruta) => (
              <button type="button" key={ruta.id} aria-pressed={ruta === recorrido} onClick={() => elegir(ruta)}>
                <strong>{ruta.nombre}</strong>
                <span>{ruta.descripcion}</span>
              </button>
            ))}
          </div>

          <div className="flujo-visor" data-lugar={paso.lugar}>
            <div className="flujo-controles" aria-label="Controles del recorrido" role="group">
              <span className="flujo-progreso" role="status">Paso {indice + 1} de {pasos.length} · {paso.nombre}</span>
              <div className="flujo-botones">
                <button type="button" className="boton-accion boton-compilar" aria-disabled={indice === 0} onClick={() => indice > 0 && irA(indice - 1)}>
                  <span aria-hidden="true">←</span> Anterior
                </button>
                <button type="button" className="boton-accion boton-ejecutar" aria-disabled={esperaValor} onClick={alternarReproduccion}>
                  {reproduciendo ? 'Pausar' : esUltimo ? 'Repetir' : 'Reproducir'}
                </button>
                <button type="button" className="boton-accion boton-compilar" aria-disabled={esUltimo} onClick={() => !esUltimo && irA(indice + 1)}>
                  Siguiente <span aria-hidden="true">→</span>
                </button>
              </div>
            </div>

            <div className="flujo-cuerpo">
              <DiagramaFlujo pasos={pasos} indice={indice} anterior={anterior} irA={irA} />
              <article ref={detallePaso} id="detalle-paso" className="flujo-paso" aria-labelledby="titulo-paso">
                <p className="flujo-lugar">{lugares[paso.lugar]}</p>
                <h3 id="titulo-paso" tabIndex={-1} ref={tituloPaso}>{paso.titulo}</h3>
                <div className="flujo-contenido" key={recorrido.id + indice}>
                  <p className="flujo-transferencia">{paso.trayecto}</p>
                  <div className="flujo-explicacion">
                    <p>{paso.explicacion}</p>
                    <p className="flujo-efecto"><strong>Qué pasa después</strong>{paso.efecto}</p>
                    <details>
                      <summary>Ver cómo está implementado</summary>
                      <p><code>{paso.archivo}</code></p>
                      <p>{paso.detalle}</p>
                    </details>
                  </div>
                  <figure className="flujo-muestra">
                    <figcaption id="titulo-muestra">{paso.etiqueta}</figcaption>
                    <pre tabIndex={0} aria-labelledby="titulo-muestra"><code>{paso.muestra}</code></pre>
                    {esperaValor && (
                      <div className="flujo-responder">
                        <p>La reproducción espera aquí para que pruebes el envío.</p>
                        <button type="button" className="boton-accion boton-ejecutar" onClick={enviarValor}>Enviar 5 y continuar</button>
                      </div>
                    )}
                  </figure>
                </div>
              </article>
            </div>
          </div>
        </section>

        <section className="flujo-referencia" aria-labelledby="titulo-referencia">
          <h2 id="titulo-referencia">Para leer lo que ves en la consola</h2>
          <div>
            <article>
              <h3>¿Dónde ocurre cada cosa?</h3>
              <p>El <strong>frontend</strong> es la pantalla que usas. El <strong>backend</strong> es el servidor que trabaja con los datos que le envía la pantalla. FastAPI recibe las solicitudes y entrega las respuestas. El compilador en Python traduce el programa y MARS lo ejecuta cuando corresponde.</p>
              <p>En desarrollo, Vite sirve la web y reenvía las solicitudes de la consola a FastAPI en el puerto 8000.</p>
            </article>
            <article>
              <h3>¿Por qué existen dos conexiones?</h3>
              <p>Con <strong>HTTP</strong>, la web manda una solicitud y recibe una respuesta. Es suficiente para compilar o ejecutar cuando todos los datos se enviaron al principio.</p>
              <p>Con <strong>WebSocket</strong>, el canal permanece abierto. La web puede mostrar texto que acaba de imprimir el programa y llevar un nuevo dato de vuelta a MARS.</p>
            </article>
            <article>
              <h3>¿Dónde se puede detener?</h3>
              <p>Un error <strong>léxico</strong> señala piezas inválidas. Uno <strong>sintáctico</strong> señala una instrucción mal formada. Uno <strong>semántico</strong> señala un problema de significado, como usar un nombre sin declararlo.</p>
              <p>Un error de <strong>ejecución</strong> aparece después de compilar, cuando se intenta correr el programa. Si falta Java o MARS, el servidor también puede devolver un error al iniciar la ejecución.</p>
            </article>
          </div>
        </section>
      </main>
    </>
  );
}

createRoot(document.getElementById('root')).render(<Flujo />);
