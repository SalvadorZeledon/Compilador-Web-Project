import React, { useRef, useState } from 'react';

const vistas = {
  tokens: {
    nombre: 'Tokens',
    descripcion: 'El análisis léxico identifica las palabras, los literales y los símbolos del código.',
    columnas: [['tipo', 'Tipo'], ['lexema', 'Lexema'], ['linea', 'Línea'], ['columna', 'Columna']],
  },
  ast: {
    nombre: 'Árbol sintáctico',
    descripcion: 'El árbol agrupa las instrucciones y expresiones según la estructura del programa. Los tipos aparecen entre corchetes cuando el análisis semántico los ha determinado.',
  },
  simbolos: {
    nombre: 'Tabla de símbolos',
    descripcion: 'La tabla registra las variables, los parámetros y las funciones con sus tipos y ámbitos.',
    columnas: [['nombre', 'Nombre'], ['categoria', 'Categoría'], ['tipo', 'Tipo'], ['ambito', 'Ámbito'], ['linea', 'Línea']],
  },
  cuadruplos: {
    nombre: 'Cuádruplos',
    descripcion: 'Cada fila representa una operación intermedia con hasta dos argumentos y un resultado. El compilador traduce estas operaciones a MIPS32.',
    columnas: [['operacion', 'Operación'], ['argumento1', 'Argumento 1'], ['argumento2', 'Argumento 2'], ['resultado', 'Resultado']],
  },
};
const filasPorPagina = 100;

export default function InspectorFases({ fases }) {
  const dialogo = useRef(null);
  const detalle = useRef(null);
  const [vista, setVista] = useState('tokens');
  const [pagina, setPagina] = useState(0);
  const { nombre, descripcion, columnas } = vistas[vista];
  const contenido = fases[vista];
  const total = columnas ? contenido?.length ?? 0 : 0;
  const inicio = pagina * filasPorPagina;
  const fin = Math.min(inicio + filasPorPagina, total);

  function cambiarVista(evento) {
    setVista(evento.target.value);
    cambiarPagina(0);
  }

  function cambiarPagina(numero) {
    setPagina(numero);
    detalle.current?.scrollTo(0, 0);
  }

  return (
    <>
      <button
        type="button"
        className="boton-accion boton-dialogo"
        aria-haspopup="dialog"
        onClick={() => dialogo.current.showModal()}
      >
        Ver fases
      </button>
      <dialog ref={dialogo} className="dialogo-fases" aria-labelledby="titulo-fases">
        <header className="barra">
          <h2 id="titulo-fases">Fases del compilador</h2>
          <form method="dialog">
            <button className="boton-accion boton-dialogo" type="submit">Cerrar</button>
          </form>
        </header>
        <div className="fases-cuerpo">
          <div className="fases-selector">
            <label htmlFor="vista-fase">Vista</label>
            <select id="vista-fase" value={vista} onChange={cambiarVista}>
              {Object.entries(vistas).map(([id, opcion]) => <option key={id} value={id}>{opcion.nombre}</option>)}
            </select>
          </div>
          <p>{descripcion}</p>
          {contenido == null && <p className="estado-fase">La compilación se detuvo antes de generar esta vista.</p>}
          {columnas && contenido?.length === 0 && <p className="estado-fase">Esta fase no produjo registros.</p>}
          {contenido != null && (!columnas || total > 0) && (
            <div ref={detalle} className="detalle-fase" tabIndex={0} role="region" aria-label={nombre}>
              {columnas ? (
                <table aria-label={nombre}>
                  <thead><tr>
                    {vista === 'cuadruplos' && <th scope="col">#</th>}
                    {columnas.map(([id, titulo]) => <th key={id} scope="col">{titulo}</th>)}
                  </tr></thead>
                  <tbody>
                    {contenido.slice(inicio, fin).map((fila, indice) => (
                      <tr key={inicio + indice}>
                        {vista === 'cuadruplos' && <td>{inicio + indice}</td>}
                        {columnas.map(([id]) => <td key={id}>{fila[id]}</td>)}
                      </tr>
                    ))}
                  </tbody>
                </table>
              ) : <pre><code>{contenido}</code></pre>}
            </div>
          )}
          {total > filasPorPagina && (
            <div className="fases-paginacion">
              <button className="boton-accion boton-dialogo" type="button" disabled={!pagina} onClick={() => cambiarPagina(pagina - 1)}>Anterior</button>
              <span>{inicio + 1}–{fin} de {total}</span>
              <button className="boton-accion boton-dialogo" type="button" disabled={fin === total} onClick={() => cambiarPagina(pagina + 1)}>Siguiente</button>
            </div>
          )}
        </div>
      </dialog>
    </>
  );
}
