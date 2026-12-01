# Proyecto II: Simulador Sandbox de Elementos

Simulador de elementos naturales desarrollado en Python con Pygame. El mundo se representa mediante una matriz cuadrada `N × N`, donde cada celda almacena un código numérico que identifica el elemento presente. El usuario puede crear y modificar escenarios, observar la interacción entre los elementos y guardar o cargar sus mundos.

El tamaño de la matriz se puede elegir entre 20 y 100. La celda gráfica se escala según `N` para mantener el mundo dentro de la ventana.

## 1. Requisitos e instalación

- Python 3.10 o posterior.
- Pygame:
  ```bash
  python -m pip install pygame
  ```
- Tkinter, incluido normalmente con Python, para los diálogos de tamaño, guardado, carga y confirmación de salida.
- La carpeta `assets/texturas` puede contener las imágenes utilizadas por el simulador. Si falta una textura, se dibuja un color de respaldo.

Para ejecutar el programa desde la carpeta del proyecto:

```bash
python "main (2).py"
```

## 2. Controles

- Seleccionar un elemento desde los botones del panel o el menú. El pasto se genera mediante la simulación y no se puede seleccionar directamente.
- Clic izquierdo y arrastre: dibujar con el pincel cuadrado.
- Rueda del mouse o teclas `[` y `]`: reducir o aumentar el tamaño del pincel.
- Botón **Pincel**: incrementar el tamaño del pincel.
- Botón **Borrador**, o clic derecho y arrastre: borrar con el pincel actual.
- **Relleno rectangular**: activar el modo y arrastrar para rellenar un rectángulo.
- Botón **N...**: introducir un tamaño de matriz entre 20 y 100.
- Botones **-10** y **+10**: reducir o aumentar el tamaño, respetando los límites permitidos. Al reducir, se recortan las filas y columnas exteriores; al ampliar, las nuevas celdas quedan como aire.
- **Guardar / Cargar**: seleccionar un archivo JSON. Si el archivo no es válido, se muestra un mensaje y la aplicación continúa abierta.
- **Limpiar mapa**: restablecer todas las casillas a aire y reiniciar los estados internos.
- `P`: pausar o reanudar la simulación.
- `G`: mostrar u ocultar la cuadrícula.
- `Escape`: salir, con confirmación si hay cambios.

La ayuda de las teclas también aparece en la barra superior. El panel se organiza en dos columnas para mantener los controles visibles en ventanas de poca altura.

## 3. Códigos oficiales de la matriz

| Código | Elemento |
|---:|---|
| 0 | Aire / vacío |
| 1 | Arena |
| 2 | Agua (al colocarla) |
| 3 | Piedra |
| 4 | Tierra |
| 5 | Fuego |
| 6 | Semilla |
| 7 | Pasto, generado y no seleccionable |
| 8, 9, 10 | Planta: etapas 1, 2 y 3 |
|12, 220, 21| Planta: etapa 1: fase 2 y 3 y etapa 2: fase 2 |
| 11 | Animal terrestre (zorro) |
| 13 | Agua profunda |
| 14, 15, 16, 17 | Agua superficial: niveles 1 a 4 |
| 18, 19 | Agua que fluye a la derecha o a la izquierda |

Los estados de agua 13–19 y los de la planta 12, 20 y 21 son extensiones internas documentadas y se preservan en la matriz al guardar. Los mapas creados con el formato anterior (versión 1) se convierten al mapeo oficial al cargarlos.

## 4. Reglas de simulación

- **Arena:** cae por gravedad y puede deslizarse en diagonal.
- **Piedra:** permanece fija y actúa como obstáculo.
- **Agua:** cae, avanza lateralmente y se acumula en recipientes. Sus estados de nivel y flujo se representan con los códigos 13–19. El agua sobre otra celda no aumenta el nivel por sí sola; la profundidad se obtiene mediante la combinación de unidades vecinas y se busca conservar el volumen.
- **Tierra y pasto:** la tierra se transforma gradualmente en pasto al entrar en contacto con agua. El fuego convierte el pasto consumido en tierra.
- **Fuego:** se propaga con probabilidad entre semillas, plantas y pasto; se extingue al tocar agua y tiene duración limitada. El pasto quemado se convierte en tierra, mientras que las semillas y plantas quemadas desaparecen. El estado de una celda de pasto incendiada se conserva al guardar y cargar.
- **Semillas y plantas:** las semillas caen y germinan sobre pasto, incluso en la fila superior si tienen pasto debajo. La planta crece hacia arriba a través de tres etapas; cada etapa crece gradualmente y requiere espacio libre.
- **Zorro:** ocupa una casilla, empieza moviéndose a la derecha y rebota al encontrar un límite u obstáculo. Cae cuando pierde el suelo, puede subir escalones de una casilla, evita el agua, come plantas y muere al tocar fuego.

## 5. Diseño e implementación

### 5.1 Representación del mundo

La matriz bidimensional es la única fuente de verdad del estado del mundo. Cada celda contiene un entero, en lugar de una instancia de objeto. Este enfoque simplifica el acceso a las celdas, la depuración y el guardado, además de reducir el uso de memoria.

El programa tiene una estructura procedural y modular: organiza el comportamiento en funciones que operan sobre la matriz y sobre estructuras auxiliares. No utiliza clases de Python para representar los elementos.

### 5.2 Actualización de los elementos

Las reglas locales funcionan como un autómata celular: el comportamiento de una celda depende de su código y del estado de sus vecinas. La actualización se realiza leyendo el estado anterior y escribiendo los cambios en una matriz auxiliar. El recorrido de abajo hacia arriba ayuda a controlar los movimientos por gravedad, y una estructura de celdas ya movidas evita que un elemento se desplace más de una vez durante el mismo paso.

Algunos estados que no caben directamente en el código de la matriz se mantienen en estructuras auxiliares, como diccionarios y conjuntos. Entre ellos están la edad del fuego, la dirección de movimiento de los animales y las posiciones de fuego sobre vegetación.

### 5.3 Tiempo y rendimiento

La simulación utiliza pasos fijos de 1/25 de segundo, equivalentes a 25 actualizaciones por segundo, y el dibujo de la ventana se realiza a 60 FPS. Así, la velocidad de la simulación no depende directamente de la potencia del equipo ni de la frecuencia de dibujo.

Un acumulador de tiempo controla los pasos de simulación y un intervalo de 0,5 segundos gobierna procesos graduales como el crecimiento, el fuego y el movimiento del animal. Las texturas se cargan una sola vez. Además, no se realizan cálculos de simulación cuando está pausada o cuando el menú está abierto, no se dibujan las celdas de aire y la cuadrícula se representa con líneas en lugar de dibujar un rectángulo por celda.

En una medición realizada en un equipo de pruebas, un paso de simulación en un mundo de 100 × 100 muy poblado tomó entre 3 y 8 ms, frente a los 40 ms disponibles por paso.

## 6. Guardado y carga de mundos

Los mundos se guardan en archivos JSON. El archivo contiene:

- La versión del formato.
- La dimensión de la matriz.
- La tabla de códigos de elementos.
- La matriz del mundo.
- Las posiciones de fuego sobre vegetación, necesarias para preservar ese estado al cargar.

Cada fila de la matriz se escribe en una sola línea. Al cargar, el programa valida que la dimensión esté entre 20 y 100, que la matriz sea cuadrada y que los códigos utilizados sean válidos. Los mapas de la versión 1 se convierten al mapeo oficial actual.

Si el archivo es inválido, se informa del problema sin cerrar la aplicación.

## 7. Estructura principal del programa

- `crear_matriz`, `redimensionar_matriz` y `obtener_celda`: crean y gestionan la matriz y convierten coordenadas de pantalla en coordenadas de celda.
- `dibujar` y `dibujar_elemento`: presentan el panel, el fondo, las texturas con transparencia y la cuadrícula opcional.
- `guardar_mapa` y `cargar_mapa`: escriben y validan archivos JSON.
- `actualizar_matriz`: aplica gravedad, movimiento, crecimiento, fuego e interacciones del agua.
- `ejecutar`: gestiona eventos, controles, temporizadores de simulación y ventana.

## 8. Verificación y pruebas

Durante el desarrollo se realizaron pruebas manuales para comprobar las interacciones principales y la persistencia de los mundos. Los casos considerados incluyen:

1. Arena sobre un obstáculo.
2. Agua dentro de un recipiente de piedra.
3. Fuego sobre pasto y fuego cerca del agua.
4. Semilla colocada sobre pasto.
5. Animal en presencia de plantas y fuego.
6. Guardar y cargar un mapa.
7. Intentar cargar un archivo inválido.
8. Cambiar el tamaño de la matriz de 20 a 100.

También se ajustaron reglas y decisiones de implementación a partir de los problemas encontrados:

- Se corrigió la correspondencia de los códigos de elementos con la tabla oficial; los estados de agua se mantuvieron como una extensión interna.
- Se eliminó el aumento de nivel del agua causado únicamente por tener otra celda de agua encima, para evitar crear agua y conservar el volumen.
- Se escaló el tamaño gráfico de las celdas para que una matriz de 100 × 100 cupiera en la ventana.
- Se separó la simulación del dibujo para evitar que la velocidad dependiera de los FPS.
- Se ajustó el movimiento del zorro para incorporar gravedad, rebote, subida de escalones de una celda y movimiento inicial hacia la derecha.
- Se mejoró el cambio de tamaño para conservar el contenido posible del mundo o recortar las filas y columnas exteriores al reducirlo.

## 9. Sostenibilidad y decisiones de diseño

El proyecto busca funcionar en equipos modestos sin necesitar servidores ni conexión a internet. Se utilizan herramientas gratuitas y de uso extendido, y se aplican medidas para reducir cálculos innecesarios y el consumo de procesador.

Entre las decisiones principales están:

| Decisión | Ventaja | Limitación |
|---|---|---|
| Pygame | Reúne dibujo, eventos y reloj; admite PNG con transparencia y es gratuita. | El dibujo utiliza el procesador; el panel y los botones se construyen manualmente y la biblioteca debe instalarse. |
| Matriz `N × N` como fuente de verdad | Facilita guardar, cargar y depurar; el acceso a una celda es directo. | Cada paso recorre las `N²` celdas, aunque haya pocos elementos activos; cada celda almacena un solo elemento. |
| Reglas locales tipo autómata celular | Permiten agregar o modificar comportamientos y generan interacciones complejas a partir de reglas simples. | El orden de recorrido influye y la aleatoriedad puede dificultar reproducir errores. |
| Estados internos del agua | Permiten representar niveles, acumulación y flujo. | Requieren varios códigos y una lógica de nivelación más compleja. |
| Paso fijo de 25 actualizaciones por segundo | La velocidad no depende de los FPS y se limita el cálculo de la simulación. | El dibujo continúa a 60 FPS durante la pausa y en equipos lentos pueden acumularse pasos. |
| JSON y diálogos de Tkinter | El formato es legible, estándar y fácil de validar; Tkinter suele venir con Python. | JSON ocupa más espacio que un formato binario y la validación debe programarse. |

Como mejoras futuras se podrían reducir los FPS durante la pausa, actualizar únicamente las zonas que cambian y utilizar estructuras más compactas. La principal compensación de diseño fue equilibrar realismo y rendimiento: por ejemplo, los niveles del agua hacen más convincente su comportamiento, pero aumentan el costo de cálculo y mantenimiento.

## 10. Autores

**Diego Aguilar Solórzano**  
**Luis Villalobos Fernández**

Grupo 2 — Introducción a la Programación  
Instituto Tecnológico de Costa Rica

Fecha de entrega: 30 de noviembre de 2026.
