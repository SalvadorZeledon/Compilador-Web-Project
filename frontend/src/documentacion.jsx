import React, { useEffect, useLayoutEffect, useRef } from 'react';
import { createRoot } from 'react-dom/client';
import Encabezado from './Encabezado';
import CodigoDocumentado from './CodigoDocumentado';
import { ejemplos } from './ejemplos';
import { ejemplosC } from './ejemplosC';
import './styles.css';
import './documentacion.css';

const secciones = [
  ['origen', 'Origen del lenguaje'],
  ['inicio', 'Primer programa'],
  ['tipos', 'Tipos y variables'],
  ['arreglos', 'Arreglos'],
  ['operadores', 'Operadores'],
  ['control', 'Condicionales y ciclos'],
  ['funciones', 'Funciones'],
  ['entrada-salida', 'Entrada y salida'],
  ['comentarios', 'Comentarios'],
  ['integral', 'Ejemplo completo'],
];

function Comparacion({ codigoC, codigoPupusa, children }) {
  return (
    <div className="comparacion">
      <figure>
        <figcaption>PupusaCode</figcaption>
        <CodigoDocumentado codigo={codigoPupusa} lenguaje="PupusaCode" />
        {children}
      </figure>
      <figure>
        <figcaption>Equivalente en C</figcaption>
        <CodigoDocumentado codigo={codigoC} lenguaje="C" />
      </figure>
    </div>
  );
}

function Ejemplo({ id }) {
  const ejemplo = ejemplos[id];
  return (
    <Comparacion codigoC={ejemplosC[id]} codigoPupusa={ejemplo.codigo}>
      <a
        className="probar-ejemplo"
        href={import.meta.env.BASE_URL + '?ejemplo=' + encodeURIComponent(id)}
        aria-label={`Probar en la consola, ${ejemplo.titulo}`}
      >
        Probar en la consola
      </a>
    </Comparacion>
  );
}

function Documentacion() {
  const desplazamiento = useRef(null);
  const pagina = useRef(null);
  const encabezado = useRef(null);

  useEffect(() => () => desplazamiento.current?.abort(), []);

  useLayoutEffect(() => {
    const contenedor = pagina.current;
    const cabecera = encabezado.current;
    function ajustarMargen() {
      const alto = Math.ceil(cabecera.getBoundingClientRect().height);
      contenedor.style.setProperty('--alto-encabezado-guia', alto + 'px');
    }
    ajustarMargen();
    const observador = new ResizeObserver(ajustarMargen);
    observador.observe(cabecera);
    return () => observador.disconnect();
  }, []);

  function irASeccion(evento) {
    if (evento.button !== 0 || evento.ctrlKey || evento.metaKey || evento.shiftKey || evento.altKey) return;
    if (!window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;

    const hash = evento.currentTarget.hash;
    const destino = document.getElementById(hash.slice(1));
    if (!destino) return;

    evento.preventDefault();
    desplazamiento.current?.abort();
    const movimiento = new AbortController();
    desplazamiento.current = movimiento;
    const margen = Number.parseFloat(getComputedStyle(destino).scrollMarginTop) || 0;
    const limite = document.scrollingElement.scrollHeight - window.innerHeight;
    const final = Math.max(0, Math.min(limite, window.scrollY + destino.getBoundingClientRect().top - margen));
    const distancia = final - window.scrollY;
    const inicio = final - Math.sign(distancia) * Math.min(Math.abs(distancia), 72);

    if (window.location.hash !== hash) window.history.pushState(null, '', hash);
    destino.tabIndex = -1;
    destino.focus({ preventScroll: true });
    if (distancia === 0) return;
    window.scrollTo({ top: inicio, behavior: 'instant' });

    const cancelar = () => movimiento.abort();
    for (const tipo of ['wheel', 'touchstart', 'keydown', 'popstate']) {
      window.addEventListener(tipo, cancelar, { signal: movimiento.signal, passive: true });
    }
    const tiempoInicial = performance.now();
    function avanzar(ahora) {
      if (movimiento.signal.aborted) return;
      const avance = Math.min(1, Math.max(0, (ahora - tiempoInicial) / 220));
      const suavizado = 1 - (1 - avance) ** 3;
      window.scrollTo({ top: inicio + (final - inicio) * suavizado, behavior: 'instant' });
      if (avance < 1) requestAnimationFrame(avanzar);
      else movimiento.abort();
    }
    requestAnimationFrame(avanzar);
  }

  return (
    <main ref={pagina} className="pagina-documentacion">
      <Encabezado ref={encabezado} pagina="documentacion" />
      <h1>Documentación de PupusaCode</h1>
      <p className="introduccion">
        Compara la sintaxis con C y prueba los ejemplos de PupusaCode en la consola.
      </p>

      <div className="guia">
        <nav className="indice" aria-labelledby="titulo-indice">
          <h2 id="titulo-indice">En esta página</h2>
          <ul>
            {secciones.map(([id, titulo]) => (
              <li key={id}><a href={'#' + id} onClick={irASeccion}>{titulo}</a></li>
            ))}
          </ul>
        </nav>

        <article className="referencia">
          <section id="origen">
            <h2>Origen del lenguaje</h2>
            <p>PupusaCode nació como un proyecto académico de compiladores. Partió de las plantillas del curso y tomó su nombre y su vocabulario de la cocina salvadoreña. El proyecto comenzó con un analizador léxico y creció hasta generar ensamblador MIPS32 que se puede ejecutar en la consola web.</p>
            <p>Es un lenguaje propio con sintaxis de estilo <strong>C</strong>. Comparte convenciones como las llaves para agrupar bloques, el punto y coma al final de muchas instrucciones, las variables con tipo y los ciclos con una estructura similar a <code>for</code> y <code>while</code>. Si ya conoces C, esas convenciones te ayudan a reconocer la estructura de un programa.</p>
            <p>Por ejemplo, la declaración <code>int cantidad = 3;</code> en C se puede escribir como <code>queso cantidad = 3;</code> en PupusaCode. También usamos <code>probar</code> para un condicional y <code>voltear</code> para un ciclo con inicio, condición y actualización. El compilador conserva palabras como <code>int</code>, <code>if</code> y <code>for</code> como alias de compatibilidad con los ejemplos del curso.</p>
          </section>

          <section id="inicio">
            <h2>Primer programa</h2>
            <p>En C, el punto de entrada se declara como <code>int main(void)</code>. En PupusaCode, el bloque principal se llama <code>comal</code>. Ambos ejemplos usan llaves para delimitar el bloque y punto y coma al final de las declaraciones y las llamadas.</p>
            <Ejemplo id="inicio" />
            <p>Pulsa <strong>Ejecutar</strong> para ver <code>Pupusas pedidas: 5</code> y el MIPS32 generado. <strong>Compilar</strong> muestra el ensamblador o los errores con línea y columna.</p>
            <p>Después de compilar, abre <strong>Ver fases</strong> para inspeccionar los tokens, el árbol sintáctico, la tabla de símbolos y los cuádruplos.</p>
          </section>

          <section id="tipos">
            <h2>Tipos y variables</h2>
            <p>En ambos lenguajes puedes escribir el tipo, el nombre y un valor inicial. El <code>int</code> de C se llama <code>queso</code> en PupusaCode.</p>
            <table>
              <thead><tr><th scope="col">C</th><th scope="col">PupusaCode</th><th scope="col">Uso</th></tr></thead>
              <tbody>
                <tr><td><code>int</code></td><th scope="row"><code>queso</code></th><td>Enteros, como <code>5</code> o <code>-2</code>.</td></tr>
                <tr><td><code>double</code></td><th scope="row"><code>loroco</code></th><td>Decimales de doble precisión, como <code>1.25</code>.</td></tr>
                <tr><td><code>char[]</code></td><th scope="row"><code>ayote</code></th><td>Texto. C lo representa con caracteres y PupusaCode lo declara como cadena.</td></tr>
                <tr><td><code>int</code> con <code>0</code> o <code>1</code></td><th scope="row"><code>frijol</code></th><td>Valores lógicos. En PupusaCode, <code>verdadero</code> vale <code>1</code> y <code>falso</code> vale <code>0</code>. C99 también ofrece <code>bool</code> mediante <code>&lt;stdbool.h&gt;</code>.</td></tr>
                <tr><td><code>void</code></td><th scope="row"><code>sinrelleno</code></th><td>Tipo de retorno de una función que no devuelve un valor.</td></tr>
              </tbody>
            </table>
            <Comparacion codigoC={ejemplosC.variables} codigoPupusa={`queso cantidad = 3;
loroco precio = 1.25;
ayote relleno = "Queso";
frijol disponible = verdadero;`} />
            <p>Declara las variables antes de usarlas. Sus nombres admiten letras ASCII, dígitos y guion bajo, y empiezan con una letra o guion bajo. <code>total</code> y <code>Total</code> son nombres distintos.</p>
          </section>

          <section id="arreglos">
            <h2>Arreglos</h2>
            <p>En C, <code>int pedidos[3] = {'{0}'};</code> crea tres enteros y los inicializa en cero. En PupusaCode, <code>queso pedidos[3];</code> los inicializa en cero automáticamente. PupusaCode admite tamaños literales de 1 a 4096. En ambos lenguajes los índices válidos para este arreglo son <code>0</code>, <code>1</code> y <code>2</code>.</p>
            <ul>
              <li><code>pedidos[0] = 5;</code> guarda un entero en la primera posición.</li>
              <li><code>servir(pedidos[0]);</code> lee e imprime ese elemento.</li>
              <li><code>pedidos[i]</code> permite calcular el índice con una variable o expresión entera, como <code>pedidos[i + 1]</code>.</li>
              <li>Un arreglo puede declararse en el ámbito global o dentro de un bloque. Cada vez que se ejecuta la declaración, sus elementos empiezan en cero.</li>
            </ul>
            <Ejemplo id="arreglos" />
            <p>Salida esperada <code>Total de pupusas: 12</code>.</p>
            <h3>Índice fuera de rango</h3>
            <p>En C, el ejemplo valida el índice antes de acceder al arreglo, porque acceder fuera de rango tiene comportamiento indefinido. PupusaCode comprueba los límites al leer o escribir y detiene la ejecución si el acceso es inválido.</p>
            <Ejemplo id="indice-fuera-de-rango" />
            <p>Salida esperada <code>[ERROR DE EJECUCION] Indice de arreglo fuera de rango</code>.</p>
          </section>

          <section id="operadores">
            <h2>Operadores</h2>
            <p>PupusaCode comparte con C los operadores de esta lista y el uso de paréntesis para agrupar expresiones.</p>
            <ul>
              <li>Aritmética <code>+ - * / %</code>. La división entre enteros trunca hacia cero.</li>
              <li>Comparación <code>== != &lt; &lt;= &gt; &gt;=</code>.</li>
              <li>Lógica <code>&amp;&amp; || !</code>.</li>
              <li>Asignación <code>=</code> e incremento o decremento de una variable con <code>++</code> o <code>--</code>.</li>
            </ul>
            <Comparacion codigoC={ejemplosC.operadores} codigoPupusa={`queso total = (5 + 3) * 2;
queso residuo = total % 3;
frijol disponible = total >= 12 && residuo != 0;`} />
          </section>

          <section id="control">
            <h2>Condicionales y ciclos</h2>
            <h3><code>if</code>, <code>else</code> y <code>for</code></h3>
            <p>El <code>if</code> de C se llama <code>probar</code> en PupusaCode y <code>else</code> se llama <code>sino</code>. El ciclo <code>for</code> se llama <code>voltear</code> y tiene las mismas tres partes: inicio, condición y actualización.</p>
            <Ejemplo id="control" />
            <p>Salida esperada <code>Pedido aceptado: 12</code>.</p>
            <h3><code>while</code>, <code>break</code> y <code>continue</code></h3>
            <p>El <code>while</code> de C se llama <code>cocinar</code>. En ambos lenguajes se evalúa la condición antes de cada vuelta. <code>break</code> se llama <code>sacar</code> y sale del ciclo. <code>continue</code> se llama <code>seguir</code> y pasa a la siguiente vuelta.</p>
            <Comparacion codigoC={ejemplosC.mientras} codigoPupusa={`queso i = 0;
cocinar (i < 5) {
    i++;
    probar (i == 2) seguir;
    probar (i == 4) sacar;
    servir(i);
}`} />
            <p>Los dos fragmentos imprimen <code>1</code> y <code>3</code>.</p>
          </section>

          <section id="funciones">
            <h2>Funciones</h2>
            <p>En C declaras una función con su tipo de retorno, nombre y parámetros. En PupusaCode puedes empezar esa declaración con <code>receta</code>. El <code>return</code> de C se llama <code>entregar</code>. En ambos lenguajes una función puede llamarse a sí misma, como en este factorial.</p>
            <Ejemplo id="funciones" />
            <p>Salida esperada <code>Factorial: 120</code>.</p>
          </section>

          <section id="entrada-salida">
            <h2>Entrada y salida</h2>
            <p>Este ejemplo usa <code>printf</code> para imprimir y <code>scanf</code> para leer un entero en C. En PupusaCode, <code>servir</code> imprime los valores que recibe y <code>pedir</code> guarda el número leído en una variable ya declarada. En la consola, abre <strong>Entrada para pedir</strong> y escribe un valor por línea antes de ejecutar.</p>
            <Ejemplo id="entrada-salida" />
            <p>Con una entrada de <code>5</code>, la salida será <code>Total: 10</code>.</p>
            <h3>Leer dos valores</h3>
            <p>Pulsa <strong>Ejecutar</strong> y espera el mensaje <code>Cantidad de pupusas:</code>. Escribe <code>3</code> y pulsa <strong>Enter</strong>. El mismo programa mostrará <code>Precio por pupusa:</code>. Escribe <code>1.25</code> y pulsa <strong>Enter</strong> de nuevo. En C, <code>scanf</code> usa <code>%d</code> para el entero y <code>%lf</code> para el decimal.</p>
            <Ejemplo id="pedido-con-entrada" />
            <p>Con esos valores, la última línea es <code>Total del pedido: 3.75</code>.</p>
          </section>

          <section id="comentarios">
            <h2>Comentarios</h2>
            <p>En C, <code>//</code> comenta una línea y <code>/* ... */</code> comenta un bloque. En PupusaCode puedes usar <code>anotar:</code> y <code>anotar{'{ ... }'}</code>. Las formas de C también se aceptan.</p>
            <Comparacion codigoC={ejemplosC.comentarios} codigoPupusa={`anotar: Calcula el costo de cada pedido.
anotar{
    El precio se expresa por unidad.
}`} />
          </section>

          <section id="integral">
            <h2>Ejemplo completo</h2>
            <p>Este registro de notas reúne literales enteros, decimales, cadenas y booleanos. Usa asignaciones encadenadas, lectura y escritura por índice, llamadas a funciones y todos los operadores aritméticos, lógicos, de comparación y postfijos. También combina <code>pedir</code>, <code>servir</code>, condicionales, ambos tipos de ciclo y una función recursiva.</p>
            <p>PupusaCode usa <code>+</code> para unir cadenas y <code>==</code> o <code>!=</code> para comparar su contenido. La versión en C usa <code>snprintf</code> para unirlas y <code>strcmp</code> para compararlas.</p>
            <Ejemplo id="integral" />
            <p>Con la entrada <code>5</code>, el programa imprime:</p>
            <pre tabIndex={0}><code>{`Notas finales 20
Texto: 1 1
Comparaciones: 1 1
Cociente y residuo: 6 2
Negativo y decimal: -5 10.5
Parcial y postfijo: 13 3 2
Copia y factorial: 5 120`}</code></pre>
          </section>
        </article>
      </div>
    </main>
  );
}

createRoot(document.getElementById('root')).render(<Documentacion />);
