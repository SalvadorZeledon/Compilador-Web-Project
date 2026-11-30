const claveBorrador = 'pupusacode:borrador:v1';

export function leerBorrador(ejemplo) {
  try {
    return window.localStorage.getItem(claveBorrador) ?? ejemplo;
  } catch {
    return ejemplo;
  }
}

export function guardarBorrador(codigo) {
  try {
    window.localStorage.setItem(claveBorrador, codigo);
  } catch {
    // El editor sigue disponible si el navegador bloquea el almacenamiento.
  }
}
