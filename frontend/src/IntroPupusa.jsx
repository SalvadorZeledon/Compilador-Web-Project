import React, { useId, useLayoutEffect, useRef, useState } from 'react';
import { flushSync } from 'react-dom';
import './introPupusa.css';

const contorno = 'M620.0,54.0 C690.8,56.2 762.1,87.0 829.7,113.7 C897.4,140.4 974.6,165.5 1025.9,214.1 C1077.2,262.8 1115.4,338.1 1137.4,405.7 C1159.4,473.3 1156.5,547.9 1158.0,620.0 C1159.5,692.1 1170.8,772.6 1146.6,838.1 C1122.5,903.7 1066.1,965.4 1013.2,1013.2 C960.2,1060.9 894.5,1094.6 828.9,1124.4 C763.4,1154.2 690.0,1191.1 620.0,1192.0 C550.0,1192.9 472.4,1161.7 408.8,1130.0 C345.1,1098.3 290.4,1050.6 238.2,1001.8 C185.9,953.1 124.6,901.0 95.2,837.4 C65.9,773.7 62.9,692.8 62.0,620.0 C61.1,547.2 60.8,464.5 89.7,400.3 C118.6,336.2 182.8,285.3 235.3,235.3 C287.9,185.4 340.8,131.0 404.9,100.8 C469.0,70.6 549.2,51.8 620.0,54.0 Z';
const llave = 'M546,369 H478 C440,369 422,395 422,440 V535 C422,592 396,630 352,640 C396,650 422,688 422,745 V835 C422,880 440,905 478,905 H546';

export function transicionIntro(fase, actualizar) {
  const raiz = document.documentElement;
  raiz.dataset.transicionIntro = fase;
  const limpiar = () => { delete raiz.dataset.transicionIntro; };
  return document.startViewTransition(actualizar).finished.then(limpiar, limpiar);
}

export default function IntroPupusa({ portada = false, solicitada = false, onIniciar, onContinuar }) {
  const titulo = useId();
  const control = useRef(null);
  const panel = useRef(null);
  const [estado, setEstado] = useState(portada ? 'reproduciendo' : 'lista');
  const activa = estado === 'reproduciendo';

  useLayoutEffect(() => {
    if (!solicitada) return;
    window.scrollTo({ top: 0, behavior: 'instant' });
    control.current.focus({ preventScroll: true });
  }, [solicitada]);

  function omitir() {
    setEstado('lista');
    onContinuar(true);
  }

  async function terminarEscena(evento) {
    if (evento.target !== evento.currentTarget || evento.animationName !== 'intro-pupusa-portada-fin') return;
    if (panel.current.getBoundingClientRect().bottom <= 0) {
      setEstado('lista');
      return;
    }

    const armarPanel = () => flushSync(() => setEstado('lista'));
    if (typeof document.startViewTransition === 'function') {
      const movimientoReducido = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
      await transicionIntro(movimientoReducido ? 'armado-reducido' : 'armado', armarPanel);
    } else {
      armarPanel();
      const animacion = panel.current.animate([{ opacity: 0.35 }, { opacity: 1 }], { duration: 350, easing: 'ease-out' });
      await animacion.finished.catch(() => {});
    }
    await new Promise((resolver) => window.setTimeout(resolver, 140));
    if (panel.current) onContinuar(false);
  }

  return (
    <section
      className={portada ? 'intro-pupusa intro-pupusa-portada' : 'intro-pupusa'}
      aria-labelledby={titulo}
      data-estado={estado}
      data-solicitada={solicitada}
    >
      <div className="intro-pupusa-panel" ref={panel}>
        <div className="intro-pupusa-barra">
          <h2 id={titulo}>
            <button className="intro-pupusa-titulo" type="button" onClick={onIniciar}>Introducción</button>
          </h2>
          <div className="intro-pupusa-acciones">
            <button
              ref={control}
              className="intro-pupusa-control boton-accion boton-compilar"
              type="button"
              onClick={portada && estado !== 'lista' ? () => setEstado(activa ? 'pausada' : 'reproduciendo') : onIniciar}
            >
              <span aria-hidden="true">{activa ? 'Ⅱ' : '▶'}</span>
              {activa ? 'Pausar animación' : 'Reproducir animación'}
            </button>
            {portada && estado !== 'lista' && (
              <button className="intro-pupusa-omitir boton-accion boton-ejecutar" type="button" onClick={omitir}>
                Saltar introducción
                <span aria-hidden="true">↓</span>
              </button>
            )}
          </div>
        </div>
        <div className="intro-pupusa-escena" onAnimationEnd={portada ? terminarEscena : undefined}>
          <div className="intro-pupusa-marca">
            <svg viewBox="0 0 1240 1240" aria-hidden="true">
              <path className="intro-pupusa-masa" d={contorno} />
              <path className="intro-pupusa-llave" d={llave} pathLength="1000" strokeDasharray="1000" />
              <g transform="translate(1248 0) scale(-1 1)">
                <path className="intro-pupusa-llave" d={llave} pathLength="1000" strokeDasharray="1000" />
              </g>
              <g transform="translate(325 245) rotate(-33)">
                <rect className="intro-pupusa-semilla" x="-62" y="-20" width="124" height="40" rx="20" />
              </g>
              <g transform="translate(910 1025) rotate(-33)">
                <rect className="intro-pupusa-semilla" x="-52" y="-18" width="104" height="36" rx="18" />
              </g>
            </svg>
            <span className="intro-pupusa-nombre">PupusaCode</span>
            <span className="intro-pupusa-punto" aria-hidden="true" />
          </div>
          <figure className="intro-pupusa-programa">
            <figcaption>hola.pup</figcaption>
            <pre tabIndex={0} aria-label="Programa de ejemplo"><code>
              <span className="intro-pupusa-linea tok-comentario">anotar: Mi primer programa</span>{'\n'}
              <span className="intro-pupusa-linea"><span className="tok-reservada">comal</span> {'{'}</span>{'\n'}
              <span className="intro-pupusa-linea">{'    '}<span className="tok-reservada">servir</span>(<span className="tok-cadena">"Hola, mundo"</span>);</span>{'\n'}
              <span className="intro-pupusa-linea">{'}'}</span>
            </code></pre>
            <div className="intro-pupusa-salida"><span aria-hidden="true">▸ </span>Hola, mundo</div>
          </figure>
        </div>
      </div>
    </section>
  );
}
