export const limiteCodigo = 50_000;

export async function leerArchivoFuente(archivo) {
  if (!/\.(pup|txt)$/i.test(archivo.name)) {
    throw new Error('Selecciona un archivo .pup o .txt.');
  }
  const mensajeLimite = 'El archivo supera el límite de 50 000 caracteres del editor.';
  if (archivo.size > limiteCodigo * 4 + 3) throw new Error(mensajeLimite);

  const datos = await archivo.arrayBuffer();
  let codigo;
  try {
    codigo = new TextDecoder('utf-8', { fatal: true }).decode(datos);
  } catch {
    throw new Error('Guarda el archivo como texto UTF-8 e inténtalo de nuevo.');
  }
  codigo = codigo.replace(/\r\n?/g, '\n');
  if (codigo.length > limiteCodigo) throw new Error(mensajeLimite);
  return codigo;
}
