import React from 'react';

export default function Encabezado({ pagina, ejemplo, ref }) {
  const base = import.meta.env.BASE_URL;
  const consola = pagina === 'consola';
  const marca = (
    <img src={base + 'logotipo-pupusacode.png'} alt="PupusaCode" width="240" height="80" />
  );

  return (
    <header ref={ref} className="encabezado">
      <div className="fila-encabezado">
        {consola ? <h1>{marca}</h1> : marca}
        <nav className="navegacion" aria-label="Navegación principal">
          <a href={base} aria-current={consola ? 'page' : undefined}>Consola</a>
          <a href={base + 'documentacion/'} aria-current={pagina === 'documentacion' ? 'page' : undefined}>
            Documentación
          </a>
          <a href={base + 'flujo/'} aria-current={pagina === 'flujo' ? 'page' : undefined}>Flujo</a>
        </nav>
      </div>
      {ejemplo ? (
        <p>
          Ejemplo de la guía · {ejemplo}{' '}
          <a className="volver-borrador" href={base}>Volver a mi borrador</a>
        </p>
      ) : consola && <p>Escribe, compila y ejecuta código PupusaCode.</p>}
    </header>
  );
}
