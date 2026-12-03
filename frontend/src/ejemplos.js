export const ejemplos = {
  flujo: {
    titulo: 'Cuenta de pupusas · Flujo',
    codigo: `comal {
    queso cantidad;
    servir("Cantidad:");
    pedir(cantidad);
    queso total = cantidad * 2;
    servir("Total:", total);
}`,
  },
  inicio: {
    titulo: 'Primer programa',
    codigo: `comal {
    queso pupusas = 5;
    servir("Pupusas pedidas:", pupusas);
}`,
  },
  arreglos: {
    titulo: 'Arreglos',
    codigo: `comal {
    queso pedidos[3], total = 0;
    pedidos[0] = 5;
    pedidos[1] = 3;
    pedidos[2] = 4;

    voltear (queso i = 0; i < 3; i++) {
        total = total + pedidos[i];
    }
    servir("Total de pupusas:", total);
}`,
  },
  'indice-fuera-de-rango': {
    titulo: 'Índice fuera de rango',
    codigo: `comal {
    queso pedidos[3];
    queso indice = 3;
    servir(pedidos[indice]);
}`,
  },
  control: {
    titulo: 'Condicionales y ciclos',
    codigo: `comal {
    queso total = 0;
    voltear (queso i = 1; i <= 3; i++) {
        total = total + i * 2;
    }
    probar (total >= 10) {
        servir("Pedido aceptado:", total);
    } sino {
        servir("Pedido pequeno:", total);
    }
}`,
  },
  funciones: {
    titulo: 'Funciones',
    codigo: `receta queso factorial(queso n) {
    probar (n <= 1) {
        entregar 1;
    }
    entregar n * factorial(n - 1);
}

comal {
    servir("Factorial:", factorial(5));
}`,
  },
  'entrada-salida': {
    titulo: 'Entrada y salida',
    entrada: '5',
    codigo: `comal {
    queso cantidad;
    pedir(cantidad);
    servir("Total:", cantidad * 2);
}`,
  },
  'pedido-con-entrada': {
    titulo: 'Pedido con dos entradas',
    codigo: `comal {
    queso cantidad;
    loroco precio;
    servir("Cantidad de pupusas:");
    pedir(cantidad);
    servir("Precio por pupusa:");
    pedir(precio);
    servir("Total del pedido:", cantidad * precio);
}`,
  },
  integral: {
    titulo: 'Ejemplo completo',
    entrada: '5',
    codigo: `anotar: Registro de notas con las expresiones de PupusaCode.
queso minimo = 20;

receta queso factorial(queso n) {
    probar (n <= 1) {
        entregar 1;
    }
    entregar n * factorial(n - 1);
}

receta sinrelleno mostrar(ayote titulo, queso valor) {
    servir(titulo, valor);
    entregar;
}

comal {
    queso notas[3], base, copia, i = 0, parcial = 0, total = 0;
    pedir(base);
    notas[0] = copia = base;
    notas[1] = base + 2;
    notas[2] = (base - 1) * 2;

    anotar{
        El parcial omite la segunda nota.
        El total incluye las tres.
    }
    cocinar (verdadero) {
        probar (i >= 3) sacar;
        probar (i == 1) {
            i++;
            seguir;
        }
        parcial = parcial + notas[i];
        i++;
    }
    queso anterior = i--;

    voltear (queso j = 0; j < 3; j++) {
        total = total + notas[j];
    }

    ayote titulo = "Notas" + " finales";
    frijol aprobado = (total >= minimo && notas[0] != 0) || falso;
    loroco ajuste = total / 2.0 + 0.5;

    probar (aprobado && !falso) {
        mostrar(titulo, total);
    } sino {
        servir("Total insuficiente:", total);
    }
    servir("Texto:", titulo == "Notas finales", titulo != "Borrador");
    servir("Comparaciones:", base > 0, base <= 10);
    servir("Cociente y residuo:", total / 3, total % 3);
    servir("Negativo y decimal:", -base, ajuste);
    servir("Parcial y postfijo:", parcial, anterior, i);
    servir("Copia y factorial:", copia, factorial(5));
}`,
  },
};

export function buscarEjemplo(id) {
  return Object.hasOwn(ejemplos, id) ? ejemplos[id] : null;
}
