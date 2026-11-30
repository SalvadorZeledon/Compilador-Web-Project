function programa(cuerpo) {
  return `#include <stdio.h>

int main(void) {
${cuerpo}
    return 0;
}`;
}

export const ejemplosC = {
  inicio: programa(`    int pupusas = 5;
    printf("Pupusas pedidas: %d\\n", pupusas);`),

  variables: `int cantidad = 3;
double precio = 1.25;
char relleno[] = "Queso";
int disponible = 1;`,

  arreglos: programa(`    int pedidos[3] = {0}, total = 0;
    pedidos[0] = 5;
    pedidos[1] = 3;
    pedidos[2] = 4;

    for (int i = 0; i < 3; i++) {
        total = total + pedidos[i];
    }
    printf("Total de pupusas: %d\\n", total);`),

  'indice-fuera-de-rango': programa(`    int pedidos[3] = {0};
    int indice = 3;
    if (indice < 0 || indice >= 3) {
        puts("[ERROR DE EJECUCION] Indice de arreglo fuera de rango");
        return 1;
    }
    printf("%d\\n", pedidos[indice]);`),

  operadores: `int total = (5 + 3) * 2;
int residuo = total % 3;
int disponible = total >= 12 && residuo != 0;`,

  control: programa(`    int total = 0;
    for (int i = 1; i <= 3; i++) {
        total = total + i * 2;
    }
    if (total >= 10) {
        printf("Pedido aceptado: %d\\n", total);
    } else {
        printf("Pedido pequeno: %d\\n", total);
    }`),

  mientras: `int i = 0;
while (i < 5) {
    i++;
    if (i == 2) continue;
    if (i == 4) break;
    printf("%d\\n", i);
}`,

  funciones: `#include <stdio.h>

int factorial(int n) {
    if (n <= 1) {
        return 1;
    }
    return n * factorial(n - 1);
}

int main(void) {
    printf("Factorial: %d\\n", factorial(5));
    return 0;
}`,

  'entrada-salida': programa(`    int cantidad;
    if (scanf("%d", &cantidad) != 1) {
        return 1;
    }
    printf("Total: %d\\n", cantidad * 2);`),

  'pedido-con-entrada': programa(`    int cantidad;
    double precio;
    puts("Cantidad de pupusas:");
    if (scanf("%d", &cantidad) != 1) return 1;
    puts("Precio por pupusa:");
    if (scanf("%lf", &precio) != 1) return 1;
    printf("Total del pedido: %g\\n", cantidad * precio);`),

  comentarios: `// Calcula el costo de cada pedido.
/*
    El precio se expresa por unidad.
*/`,

  integral: `#include <stdbool.h>
#include <stdio.h>
#include <string.h>

int minimo = 20;

int factorial(int n) {
    if (n <= 1) return 1;
    return n * factorial(n - 1);
}

void mostrar(const char *titulo, int valor) {
    printf("%s %d\\n", titulo, valor);
    return;
}

int main(void) {
    int notas[3] = {0}, base, copia, i = 0, parcial = 0, total = 0;
    if (scanf("%d", &base) != 1) return 1;
    notas[0] = copia = base;
    notas[1] = base + 2;
    notas[2] = (base - 1) * 2;

    while (true) {
        if (i >= 3) break;
        if (i == 1) {
            i++;
            continue;
        }
        parcial = parcial + notas[i];
        i++;
    }
    int anterior = i--;

    for (int j = 0; j < 3; j++) {
        total = total + notas[j];
    }

    char titulo[sizeof "Notas finales"];
    snprintf(titulo, sizeof titulo, "%s%s", "Notas", " finales");
    bool aprobado = (total >= minimo && notas[0] != 0) || false;
    double ajuste = total / 2.0 + 0.5;

    if (aprobado && !false) {
        mostrar(titulo, total);
    } else {
        printf("Total insuficiente: %d\\n", total);
    }
    printf("Texto: %d %d\\n", strcmp(titulo, "Notas finales") == 0,
                              strcmp(titulo, "Borrador") != 0);
    printf("Comparaciones: %d %d\\n", base > 0, base <= 10);
    printf("Cociente y residuo: %d %d\\n", total / 3, total % 3);
    printf("Negativo y decimal: %d %g\\n", -base, ajuste);
    printf("Parcial y postfijo: %d %d %d\\n", parcial, anterior, i);
    printf("Copia y factorial: %d %d\\n", copia, factorial(5));
    return 0;
}`,
};
