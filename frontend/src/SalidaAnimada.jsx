import React, { useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react';
import { segmentarMips } from './mips';

function crearSegmentos(texto) {
  let fin = 0;
  return segmentarMips(texto).map(({ texto, tipo }) => {
    const inicio = fin;
    fin += texto.length;
    return {
      inicio,
      fin,
      texto,
      clase: tipo ? 'mips-' + tipo : undefined,
      nodo: tipo ? <span className={'mips-' + tipo} key={inicio}>{texto}</span> : texto,
    };
  });
}

function fragmentosVisibles(segmentos, indice) {
  const fragmentos = [];
  for (const segmento of segmentos) {
    if (segmento.inicio >= indice) break;
    if (segmento.fin <= indice) {
      fragmentos.push(segmento.nodo);
    } else {
      const parte = segmento.texto.slice(0, indice - segmento.inicio);
      fragmentos.push(segmento.clase
        ? <span className={segmento.clase} key={segmento.inicio}>{parte}</span>
        : parte);
    }
  }
  return fragmentos;
}

export default function SalidaAnimada({ texto, etiqueta, className, ensamblador = false }) {
  const [indice, setIndice] = useState(0);
  const cuadro = useRef(0);
  const panel = useRef(null);
  const seguir = useRef(true);
  const segmentos = useMemo(() => ensamblador ? crearSegmentos(texto) : null, [texto, ensamblador]);

  useEffect(() => {
    const reducido = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    const duracion = ensamblador
      ? Math.min(reducido ? 4600 : 6500, Math.max(1800, texto.length * (reducido ? 1 : 1.25)))
      : Math.min(reducido ? 1300 : 1600, Math.max(480, texto.length * (reducido ? 37 : 45)));
    const inicio = performance.now();

    function avanzar(ahora) {
      const progreso = Math.min(1, (ahora - inicio) / duracion);
      if (progreso === 1) {
        setIndice(texto.length);
        return;
      }

      let siguiente = Math.floor(progreso * texto.length);
      // Mantiene intactos los caracteres Unicode representados por dos unidades UTF-16.
      const final = texto.charCodeAt(siguiente);
      if (final >= 0xdc00 && final <= 0xdfff) siguiente -= 1;
      setIndice(siguiente);
      cuadro.current = requestAnimationFrame(avanzar);
    }

    cuadro.current = requestAnimationFrame(avanzar);
    return () => cancelAnimationFrame(cuadro.current);
  }, [texto, ensamblador]);

  useLayoutEffect(() => {
    if (ensamblador && seguir.current) {
      panel.current.scrollTop = panel.current.scrollHeight;
    }
  }, [ensamblador, indice]);

  function detenerSeguimiento() {
    seguir.current = false;
  }

  function mostrarTodo() {
    cancelAnimationFrame(cuadro.current);
    setIndice(texto.length);
  }

  return (
    <pre
      ref={panel}
      className={className}
      tabIndex={0}
      aria-label={etiqueta}
      onFocus={ensamblador ? detenerSeguimiento : mostrarTodo}
      onPointerDown={ensamblador ? detenerSeguimiento : mostrarTodo}
      onWheel={ensamblador ? detenerSeguimiento : undefined}
      onTouchStart={ensamblador ? detenerSeguimiento : undefined}
    >
      <code className="texto-salida">
        {ensamblador ? fragmentosVisibles(segmentos, indice) : indice >= texto.length ? texto : (
          <>{texto.slice(0, indice)}<span className="texto-pendiente">{texto.slice(indice)}</span></>
        )}
      </code>
    </pre>
  );
}
