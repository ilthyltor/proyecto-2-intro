import pygame
import random
import os
import json

anchoPanel = 190
altoBarra = 50
tamañoCelda = 20
fps = 60

#Variables para tickspeed
intervalo_crecimiento = 0.5
probabilidad_crecimiento = 0.30
edad_fuego = {}
direccion_animales = {}
fuego_sobre_tierra = set()

#Variables para colores
porGrupo = 4 #botones visibles en el panel
yElementos = 98 #donde empiezan los botones de elementos
yMenu = yElementos + porGrupo * 42 #botón que abre el menú emergente

colores = {
    0: (170, 200, 220),  # Aire
    1: (211, 177, 111),  # Arena
    2: (55, 133, 220),   # Agua
    3: (112, 119, 130),  # Piedra
    4: (90, 70, 50),  # Tierra
    5: (200, 120, 40),  # Fuego
    6: (220, 200, 170),  # Semilla
    7: (170, 210, 40),  # Pasto
    8: (70, 170, 70),  # Planta1
    9: (40, 140, 40),  # Planta2
    10: (10, 110, 10), # Planta3
    11: (120, 60, 120), # Animal
    12: (60, 20, 50),  # Planta1fase2
    13: (18, 58, 138),  # Agua Profunda
    14: (147, 197, 253),  # Agua Superficial Niv 1
    15: (96, 165, 250),  # Agua Superficial Niv 2
    16: (59, 130, 246),  # Agua Superficial Niv 3
    17: (37, 99, 235),  # Agua Superficial Niv 4
    18: (29, 155, 240),  # Agua Fluye Derecha
    19: (56, 189, 248),  # Agua Fluye Izquierda
    20: (70, 120, 60), #Planta1fase3
    21: (50, 120, 40), #Planta2fase2
    }

elementos = [("Aire", 0), ("Arena", 1), ("Agua", 2), ("Piedra", 3),
             ("Tierra", 4), ("Fuego", 5), ("Semilla", 6),
             ("Planta1", 8), ("Planta2", 9), ("Planta3", 10), ("Animal", 11)]

anchoBoton = 130
rectsMenu = []
for n in range(len(elementos)):
    columna, fila = divmod(n, porGrupo)
    rectsMenu.append(pygame.Rect(anchoPanel + 14 + columna * (anchoBoton + 8),
                                 yElementos + fila * 42,
                                 anchoBoton, 34))
rectFondoMenu = rectsMenu[0].unionall(rectsMenu).inflate(16, 16)
rectBotonMenu = pygame.Rect(12, yMenu, anchoPanel - 24, 34)

def crear_matriz(tamaño):

    matriz = []

    for y in range(tamaño):

        fila = []
        
        for x in range(tamaño):

            fila.append(0)

        matriz.append(fila)
        
    return matriz

def tamaño_ventana(tamaño):
    celda = celda_para_tamaño(tamaño)
    ancho = max(anchoPanel + tamaño * celda, anchoPanel + 3 * (anchoBoton + 8) + 20)
    alto = max(altoBarra + tamaño * celda + 40, 660)
    return ancho, alto

def celda_para_tamaño(tamaño):
    return max(4, min(20, 680 // tamaño))

def dibujar_boton(ventana, fuente, texto, rectangulo, activo=False):

    if activo:

        colorFondo = (80, 102, 135)

    else:

        colorFondo = (48, 57, 72)

    pygame.draw.rect(ventana, colorFondo, rectangulo, border_radius=5)

    imagen = fuente.render(texto, True, (245, 246, 249))

    x, y, ancho, alto = rectangulo

    ventana.blit(imagen, (x + 10, y + (alto - imagen.get_height()) // 2))

def dibujar_elemento(ventana, fuentePequena, nombre, codigo, rect, activo):

    #Botón con icono de color + nombre (se usa en el panel y en el menú).

    pygame.draw.rect(ventana, (80, 102, 135) if activo else (48, 57, 72),
                     
                     rect, border_radius=5)
    
    pygame.draw.rect(ventana, colores[codigo], (rect.x + 9, rect.y + 8, 18, 18))

    imagen = fuentePequena.render(nombre, True, (245, 246, 249))

    ventana.blit(imagen, (rect.x + 38, rect.y + (rect.height - imagen.get_height()) // 2))
    
#Texturas de celdas
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEXTURAS_DIR = os.path.join(BASE_DIR, "assets", "texturas")
ARCHIVOS_TEXTURA = {0: "aire.png",
    1: "Arena.png",
    2: ["AguaProfunda1.png","AguaProfunda2.png"],
    3: "Piedra.png",
    4: "Tierra.png",
    5: ["Fuego1.png","Fuego2.png"],
    6: "Semilla.png",
    7: "Pasto.png",
    8: "Planta1.png",
    9: "Planta2.png",
    10: "Planta3.png",
    11: ["Zorro.png", "ZorroIzquierda.png"],
    12: "Planta1fase2.png",
    13: ["AguaProfunda1.png","AguaProfunda2.png"],
    14: ["AguaSuperficialNiv1a.png","AguaSuperficialNiv1b.png"],
    15: ["AguaSuperficialNiv2a.png","AguaSuperficialNiv2b.png"],
    16: ["AguaSuperficialNiv3a.png","AguaSuperficialNiv3b.png"],
    17: ["AguaSuperficialNiv4a.png","AguaSuperficialNiv4b.png"],
    18: ["AguaDerecha1.png","AguaDerecha2.png"],
    19: ["AguaIzquierda1.png","AguaIzquierda2.png"],
    20: "Planta1fase3.png",
    21: "Planta2fase2.png",
    }

def _cargar_o_color(ruta_o_lista, tamaño_celda, color_respaldo):
    def _una_imagen(nombre_archivo):
        ruta = os.path.join(TEXTURAS_DIR, nombre_archivo)
        if os.path.exists(ruta):
            img = pygame.image.load(ruta).convert_alpha()
            return pygame.transform.scale(img, (tamaño_celda, tamaño_celda))
        print("NO ENCONTRADA:", ruta)
        surf = pygame.Surface((tamaño_celda, tamaño_celda))
        surf.fill(color_respaldo)
        return surf

    if isinstance(ruta_o_lista, list):
        return [_una_imagen(arch) for arch in ruta_o_lista]
    return _una_imagen(ruta_o_lista)

def cargar_texturas(tamaño_celda, colores_respaldo, ARCHIVOS_TEXTURA):
    texturas = {}
    for codigo, entrada in ARCHIVOS_TEXTURA.items():
        if codigo == 0:
            continue  # El aire se pinta como fondo y no requiere textura por celda.
        respaldo = colores_respaldo.get(codigo, (255, 255, 255))
        texturas[codigo] = _cargar_o_color(entrada, tamaño_celda, respaldo)
    return texturas

def obtener_textura_celda(texturas, codigo, frame=0):
    entrada = texturas.get(codigo)
    if isinstance(entrada, list):
        return entrada[frame % len(entrada)]
    return entrada

def obtener_celda(posicion, tamaño):
    x = (posicion[0] - anchoPanel) // tamañoCelda
    y = (posicion[1] - altoBarra) // tamañoCelda
    if posicion[0] < anchoPanel or posicion[1] < altoBarra:
        return None
    if x < 0 or y < 0 or x >= tamaño or y >= tamaño:
        return None
    return x, y

def dibujar(ventana, fuente, fuentePequena, matriz, tamaño, seleccionado, mensaje, grupo, menuAbierto, texturas, frame, pincel, modo_rectangulo, seleccion_rect, pausado, dibujar_rejilla):
    ventana.fill((24, 28, 37))
    pygame.draw.rect(ventana, (37, 44, 57), (0, 0, ventana.get_width(), altoBarra))
    ventana.blit(fuente.render("SANDBOX", True, (245, 246, 249)), (14, 14))
    ventana.blit(fuentePequena.render("P pausa  G cuadrícula  [ ] / rueda: pincel", True, (177, 188, 204)), (120, 18))
    pygame.draw.rect(ventana, (31, 37, 48), (0, altoBarra, anchoPanel, ventana.get_height()))
    ventana.blit(fuente.render("Herramientas", True, (245, 246, 249)), (14, 65))
    # Los 4 elementos del grupo actual
    for i in range(porGrupo):
        indice_elemento = grupo * porGrupo + i
        if indice_elemento >= len(elementos):
            continue
        nombre, codigo = elementos[indice_elemento]
        rect = pygame.Rect(12, yElementos + i * 42, anchoPanel - 24, 34)
        dibujar_elemento(ventana, fuentePequena, nombre, codigo, rect, seleccionado == codigo)
    
    # Botón que abre el menú
    dibujar_boton(ventana, fuentePequena, "Menú  (" + str(grupo + 1) + "/3)",
                  rectBotonMenu, menuAbierto)
    yBase = yMenu + 56
    dibujar_boton(ventana, fuentePequena, "-10",
                  (12, yBase, 80, 36))
    dibujar_boton(ventana, fuentePequena, "+10",
                  (98, yBase, 80, 36))
    dibujar_boton(ventana, fuentePequena, "Limpiar mapa",
                  (12, yBase + 42, anchoPanel - 24, 36))

    dibujar_boton(ventana, fuentePequena, "Pincel: " + str(pincel) + " celda(s)",
                  (12, yBase + 84, anchoPanel - 24, 36))
    dibujar_boton(ventana, fuentePequena, "Relleno rectangular",
                  (12, yBase + 126, anchoPanel - 24, 36), modo_rectangulo)
    dibujar_boton(ventana, fuentePequena, "Guardar",
                  (12, yBase + 168, 80, 36))
    dibujar_boton(ventana, fuentePequena, "Cargar",
                  (98, yBase + 168, 80, 36))
    dibujar_boton(ventana, fuentePequena, "N...",
                  (12, yBase + 210, 80, 36))
    dibujar_boton(ventana, fuentePequena, "Pausa" if not pausado else "Seguir", 
                  (98, yBase + 210, 80, 36), pausado)
    dibujar_boton(ventana, fuentePequena, "Borrador (aire)",
                  (12, yBase + 252, anchoPanel - 24, 36), seleccionado == 0)

    textoTamaño = "Tamaño: " + str(tamaño) + " x " + str(tamaño)
    ventana.blit(fuentePequena.render(textoTamaño, True, (224, 229, 238)), (15, 620))

    if mensaje != "":
        imagenMensaje = fuentePequena.render(mensaje, True, (245, 246, 249))
        ventana.blit(imagenMensaje, (anchoPanel + 8, altoBarra + tamaño * tamañoCelda + 8))
    
    #El color del aire es una capa de fondo propia; las texturas transparentes se dibujan encima.
    lado = tamaño * tamañoCelda
    pygame.draw.rect(ventana, colores[0], (anchoPanel, altoBarra, lado, lado))
    for y in range(tamaño):
        for x in range(tamaño):
            codigo = matriz[y][x]
            if codigo == 0:
                continue
            px = anchoPanel + x * tamañoCelda
            py = altoBarra + y * tamañoCelda

            if codigo == 11:
                indice_direccion = 0 if direccion_animales.get((x, y), 1) >= 0 else 1
                tex = texturas[11][indice_direccion]
            else:
                tex = obtener_textura_celda(texturas, codigo, frame)
            if tex is not None:
                ventana.blit(tex, (px, py))
            else:
                pygame.draw.rect(ventana, colores[codigo], (px, py, tamañoCelda, tamañoCelda))
    if dibujar_rejilla:
        for i in range(tamaño + 1):
            d = i * tamañoCelda
            pygame.draw.line(ventana, (205, 210, 218), (anchoPanel + d, altoBarra), (anchoPanel + d, altoBarra + lado))
            pygame.draw.line(ventana, (205, 210, 218), (anchoPanel, altoBarra + d), (anchoPanel + lado, altoBarra + d))

    if seleccion_rect is not None:
        x1, y1, x2, y2 = seleccion_rect
        rect = pygame.Rect(anchoPanel + min(x1, x2) * tamañoCelda,
                           altoBarra + min(y1, y2) * tamañoCelda,
                           (abs(x2 - x1) + 1) * tamañoCelda,
                           (abs(y2 - y1) + 1) * tamañoCelda)
        pygame.draw.rect(ventana, (255, 255, 255), rect, 2)
    
    # Menú emergente: se dibuja de último para quedar encima de todo
    if menuAbierto:
        pygame.draw.rect(ventana, (31, 37, 48), rectFondoMenu, border_radius=8)
        pygame.draw.rect(ventana, (80, 102, 135), rectFondoMenu, 2, border_radius=8)
        for n, rect in enumerate(rectsMenu):
            nombre, codigo = elementos[n]
            dibujar_elemento(ventana, fuentePequena, nombre, codigo, rect, seleccionado == codigo)

def dentro_de_limites(x, y, tamaño):
    return 0 <= x < tamaño and 0 <= y < tamaño

def aplicar_pincel(matriz, tamaño, x, y, codigo, pincel):
    inicio = -(pincel // 2)
    for dy in range(inicio, inicio + pincel):
        for dx in range(inicio, inicio + pincel):
            nx, ny = x + dx, y + dy
            if dentro_de_limites(nx, ny, tamaño):
                anterior = matriz[ny][nx]
                if codigo == 5 and anterior == 7:
                    fuego_sobre_tierra.add((nx, ny))
                elif anterior == 5:
                    fuego_sobre_tierra.discard((nx, ny))
                    edad_fuego.pop((nx, ny), None)
                if codigo == 5:
                    edad_fuego.setdefault((nx, ny), 0)
                matriz[ny][nx] = codigo

def redimensionar_matriz(matriz, nuevo_tamaño):
    nueva = crear_matriz(nuevo_tamaño)
    filas = min(len(matriz), nuevo_tamaño)
    columnas = min(len(matriz[0]), nuevo_tamaño) if matriz else 0
    for y in range(filas):
        nueva[y][:columnas] = matriz[y][:columnas]
    return nueva

def recortar_estados(matriz, tamaño):
    for diccionario, codigo in ((edad_fuego, 5), (direccion_animales, 11)):
        for x, y in list(diccionario):
            if not dentro_de_limites(x, y, tamaño) or matriz[y][x] != codigo:
                diccionario.pop((x, y), None)
    for x, y in list(fuego_sobre_tierra):
        if not dentro_de_limites(x, y, tamaño) or matriz[y][x] != 5:
            fuego_sobre_tierra.discard((x, y))

def confirmar_salida(cambios_pendientes):
    if not cambios_pendientes:
        return True
    raiz = None
    try:
        import tkinter as tk
        from tkinter import messagebox
        raiz = tk.Tk()
        raiz.withdraw()
        return messagebox.askyesno("Salir", "Hay cambios sin guardar. ¿Quieres salir?", parent=raiz)
    except Exception:
        return True
    finally:
        if raiz is not None:
            try:
                raiz.destroy()
            except Exception:
                pass

def cambiar_tamaño_ventana(tamaño):
    global tamañoCelda
    tamañoCelda = celda_para_tamaño(tamaño)
    ventana = pygame.display.set_mode(tamaño_ventana(tamaño))
    texturas = cargar_texturas(tamañoCelda, colores, ARCHIVOS_TEXTURA)
    return ventana, texturas

def guardar_mapa(matriz, tamaño):
    import tkinter as tk
    from tkinter import filedialog
    raiz = tk.Tk()
    raiz.withdraw()
    ruta = filedialog.asksaveasfilename(defaultextension=".json",
        filetypes=[("Mapas Sandbox", "*.json")], title="Guardar mapa")
    raiz.destroy()
    if not ruta:
        return None
    datos = {"version": 2, "tamaño": tamaño,
             "codigos": {str(k): v for k, v in {
                 0: "Aire", 1: "Arena", 2: "Agua", 3: "Piedra", 4: "Tierra",
                 5: "Fuego", 6: "Semilla", 7: "Pasto", 8: "Planta etapa 1",
                 9: "Planta etapa 2", 10: "Planta etapa 3", 11: "Animal terrestre",
                 12: "Planta etapa 1 fase 2", 13: "Agua profunda", 14: "Agua superficial 1",
                 15: "Agua superficial 2", 16: "Agua superficial 3",
                 17: "Agua superficial 4", 18: "Agua fluye derecha",
                 19: "Agua fluye izquierda", 20:"Planta etapa 1 fase 3", 21:"Planta etapa 2 fase 2"}.items()},
             "fuego_sobre_tierra": [list(p) for p in sorted(fuego_sobre_tierra)]}
    with open(ruta, "w", encoding="utf-8") as archivo:
        archivo.write('{"version": 2, "tamaño": ' + str(tamaño) + ', "codigos": ')
        json.dump(datos["codigos"], archivo, ensure_ascii=False)
        archivo.write(', "fuego_sobre_tierra": ')
        json.dump(datos["fuego_sobre_tierra"], archivo)
        archivo.write(', "matriz": [\n')
        for y, fila in enumerate(matriz):
            if y:
                archivo.write(',\n')
            json.dump(fila, archivo, separators=(",", ":"))
        archivo.write('\n]}')
    return ruta

def cargar_mapa():
    import tkinter as tk
    from tkinter import filedialog
    raiz = tk.Tk()
    raiz.withdraw()
    ruta = filedialog.askopenfilename(filetypes=[("Mapas Sandbox", "*.json")],
        title="Cargar mapa")
    raiz.destroy()
    if not ruta:
        return None
    with open(ruta, "r", encoding="utf-8") as archivo:
        datos = json.load(archivo)
    tamaño = datos.get("tamaño")
    matriz = datos.get("matriz")
    if not isinstance(tamaño, int) or not 20 <= tamaño <= 100:
        raise ValueError("El tamaño del mapa debe estar entre 20 y 100.")
    if not isinstance(matriz, list) or len(matriz) != tamaño:
        raise ValueError("La matriz no coincide con el tamaño indicado.")
    if datos.get("version") == 1:
        conversion = {2: 3, 3: 4, 4: 2, 6: 11, 7: 11, 8: 6,
                      9: 8, 10: 9, 11: 10, 12: 7}
        matriz = [[conversion.get(c, c) for c in fila] for fila in matriz]
    codigos_validos = set(colores)
    if any(not isinstance(fila, list) or len(fila) != tamaño or
           any(type(c) is not int or c not in codigos_validos for c in fila)
           for fila in matriz):
        raise ValueError("La matriz contiene filas o códigos inválidos.")
    fuegos_guardados = datos.get("fuego_sobre_tierra", [])
    if not isinstance(fuegos_guardados, list) or any(
        not isinstance(p, list) or len(p) != 2 or
        any(type(v) is not int or not 0 <= v < tamaño for v in p) or
        matriz[p[1]][p[0]] != 5 for p in fuegos_guardados
    ):
        fuegos_guardados = []
    return tamaño, matriz, {tuple(p) for p in fuegos_guardados}

def celda_mojada(matriz, tamaño, x, y):
    return any(dentro_de_limites(x + dx, y + dy, tamaño) and
               es_agua(matriz[y + dy][x + dx])
               for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)))

#Todos los códigos para actualizar el agua
AguaProfunda=13
AguaSuperficialNiv1=14
AguaSuperficialNiv2=15
AguaSuperficialNiv3=16
AguaSuperficialNiv4=17
AguaFluyeDerecha=18
AguaFluyeIzquierda=19

estados_agua = {AguaProfunda, AguaSuperficialNiv1, AguaSuperficialNiv2,
             AguaSuperficialNiv3, AguaSuperficialNiv4, AguaFluyeDerecha,
             AguaFluyeIzquierda}
def es_agua(codigo):
    return codigo == 2 or codigo in estados_agua

def subir_nivel_agua(estado):
    orden = [
        AguaSuperficialNiv1,
        AguaSuperficialNiv2,
        AguaSuperficialNiv3,
        AguaSuperficialNiv4,
        AguaProfunda,
    ]
    if estado in orden:
        idx = orden.index(estado)
        return orden[min(idx + 1, len(orden) - 1)]
    return AguaSuperficialNiv3

def bajar_nivel_agua(estado):
    orden = [
        AguaSuperficialNiv1,
        AguaSuperficialNiv2,
        AguaSuperficialNiv3,
        AguaSuperficialNiv4,
        AguaProfunda,
    ]
    if estado in (AguaFluyeIzquierda, AguaFluyeDerecha):
        return AguaSuperficialNiv2
    if estado in orden:
        idx = orden.index(estado)
        return orden[max(idx - 1, 0)]
    return AguaSuperficialNiv1

def puede_recibir_agua(codigo):
    #Agua con espacio para subir de nivel: ni Nivel 4 ni Profunda (ni agua que va fluyendo)
    return codigo in (AguaSuperficialNiv1, AguaSuperficialNiv2, AguaSuperficialNiv3)

def buscar_destino(nueva, x, y, tamaño, puede_unirse, direcciones=(-1, 1), puede_hueco=True):
    #Busca a los lados (direcciones), en la fila y, lo más cercano entre:
    #  - una caída: celda de aire que tiene aire debajo
    #  - un hueco: aire bajo un techo sólido, al que el agua entra por el lado
    #  - un bloque de agua que pueda recibir más
    #El camino hasta ahí debe estar libre.
    #Devuelve (dirección, distancia, tipo) con tipo "caida", "hueco" o "agua",
    #o (0, 0, None) si no hay nada alcanzable.
    encontrados = {}
    for dx in direcciones:
        k = 1
        while True:
            nx = x + dx * k
            if not dentro_de_limites(nx, y, tamaño):
                break
            celda = nueva[y][nx]
            if celda != 0:
                #Un bloque corta el camino; si es agua con espacio, es un destino
                if puede_unirse and puede_recibir_agua(celda):
                    encontrados[dx] = (k, "agua")
                break
            if dentro_de_limites(nx, y + 1, tamaño) and nueva[y + 1][nx] == 0:
                encontrados[dx] = (k, "caida")
                break
            if puede_hueco and es_hueco(nueva, tamaño, nx, y):
                encontrados[dx] = (k, "hueco")
                break
            k += 1
    if not encontrados:
        return 0, 0, None
    minimo = min(k for k, tipo in encontrados.values())
    opciones = [(dx, tipo) for dx, (k, tipo) in encontrados.items() if k == minimo]
    dx, tipo = random.choice(opciones)
    return dx, minimo, tipo

unidades_agua = {AguaSuperficialNiv1: 1, AguaSuperficialNiv2: 2, AguaSuperficialNiv3: 3,
                 AguaSuperficialNiv4: 4, AguaProfunda: 5}
estado_por_unidades = {u: e for e, u in unidades_agua.items()}

def maximo_unidades(nueva, x, y):
    #Con agua encima el bloque puede llegar a Profunda (5); con aire (o cualquier otra cosa) encima,
    #el máximo es Nivel 4
    if y > 0 and es_agua(nueva[y - 1][x]):
        return 5
    return 4

def unir_agua(nueva, tamaño):
    # Vertical: de abajo hacia arriba
    for y in range(tamaño - 2, -1, -1):
        for x in range(tamaño):
            arriba, abajo = nueva[y][x], nueva[y + 1][x]
            if arriba not in unidades_agua or abajo not in unidades_agua:
                continue
            ua, ub = unidades_agua[arriba], unidades_agua[abajo]
            if ub < 4:                       # el de abajo absorbe
                mover = min(4 - ub, ua)
                ub += mover
                ua -= mover
                nueva[y + 1][x] = estado_por_unidades[ub]
                nueva[y][x] = estado_por_unidades[ua] if ua > 0 else 0
            elif ub == 4 and nueva[y][x] != 0:   # agua encima: Profunda
                nueva[y + 1][x] = AguaProfunda

    # Horizontal: dos bloques apoyados cuya suma cabe en Nivel 4 se funden
    for y in range(tamaño):
        for x in range(tamaño - 1):
            a, b = nueva[y][x], nueva[y][x + 1]
            if a in unidades_agua and b in unidades_agua:
                if not (esta_apoyada(nueva, tamaño, x, y) and
                        esta_apoyada(nueva, tamaño, x + 1, y)):
                    continue
                total = unidades_agua[a] + unidades_agua[b]
                if total <= 4 and a != AguaProfunda and b != AguaProfunda:
                    nueva[y][x + 1] = estado_por_unidades[total]
                    nueva[y][x] = 0
                    
def limitar_profundidad(nueva, tamaño):
    #Un bloque Profunda sin agua encima se devuelve a Nivel 4
    for y in range(tamaño):
        for x in range(tamaño):
            if nueva[y][x] == AguaProfunda and not (y > 0 and es_agua(nueva[y - 1][x])):
                nueva[y][x] = AguaSuperficialNiv4

def esta_apoyada(nueva, tamaño, x, y):
    #Hay algo debajo (o es el piso de la matriz)
    return y == tamaño - 1 or nueva[y + 1][x] != 0

def es_hueco(nueva, tamaño, x, y):
    #Hueco: celda de aire con un bloque sólido encima (techo, que no sea agua) y apoyada abajo.
    #El agua puede meterse en él por un lado.
    if nueva[y][x] != 0 or y == 0:
        return False
    techo = nueva[y - 1][x]
    return techo != 0 and not es_agua(techo) and esta_apoyada(nueva, tamaño, x, y)

def nivelar_agua(nueva, tamaño):
    #Nivela el agua quieta: si dos bloques de agua vecinos (misma fila) se diferencian
    #en 2 o más niveles, el más alto le pasa 1 unidad al más bajo.
    #Solo cuenta el agua apoyada (sin aire debajo) y que no va fluyendo.
    for y in range(tamaño):
        for x in range(tamaño - 1):
            a, b = nueva[y][x], nueva[y][x + 1]

            if a not in unidades_agua or b not in unidades_agua:
                continue
            if y + 1 < tamaño and (nueva[y + 1][x] == 0 or nueva[y + 1][x + 1] == 0):
                continue
            ua, ub = unidades_agua[a], unidades_agua[b]
            if abs(ua - ub) >= 2:
                if ua > ub:
                    if ub + 1 > maximo_unidades(nueva, x + 1, y):
                        continue
                    ua, ub = ua - 1, ub + 1
                else:
                    if ua + 1 > maximo_unidades(nueva, x, y):
                        continue
                    ua, ub = ua + 1, ub - 1
                nueva[y][x] = estado_por_unidades[ua]
                nueva[y][x + 1] = estado_por_unidades[ub]

def actualizar_matriz(matriz, tamaño, permitir_crecimiento=False):
    nueva = [fila[:] for fila in matriz]
    movida = [[False] * tamaño for _ in range(tamaño)]
    for posicion in list(edad_fuego):
        x, y = posicion
        if not dentro_de_limites(x, y, tamaño) or matriz[y][x] != 5:
            del edad_fuego[posicion]
    for posicion in list(direccion_animales):
        x, y = posicion
        if not dentro_de_limites(x, y, tamaño) or matriz[y][x] != 11:
            del direccion_animales[posicion]
    for x, y in list(fuego_sobre_tierra):
        if not dentro_de_limites(x, y, tamaño) or matriz[y][x] != 5:
            fuego_sobre_tierra.discard((x, y))

    for y in range(tamaño - 1, -1, -1):
        for x in range(tamaño):
            if movida[y][x]:
                continue
            codigo = matriz[y][x]
            #----------------------Acá van los comportamientos de cada bloque que lo necesite-------
            #Fuego: se extingue con agua, consume plantas/pasto y dura un tiempo limitado.
            if codigo == 0:
                continue
            if codigo == 5:
                if celda_mojada(nueva, tamaño, x, y):
                    nueva[y][x] = 4 if (x, y) in fuego_sobre_tierra else 0
                    edad_fuego.pop((x, y), None)
                    fuego_sobre_tierra.discard((x, y))
                    continue
                if permitir_crecimiento:
                    edad_fuego[(x, y)] = edad_fuego.get((x, y), 0) + 1
                    if edad_fuego[(x, y)] >= 8:
                        nueva[y][x] = 4 if (x, y) in fuego_sobre_tierra else 0
                        edad_fuego.pop((x, y), None)
                        fuego_sobre_tierra.discard((x, y))
                        continue
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        nx, ny = x + dx, y + dy
                        if not dentro_de_limites(nx, ny, tamaño):
                            continue
                        victima = nueva[ny][nx]
                        if victima in (6, 7, 8, 9, 10, 12, 20, 21) and random.random() < 0.35:
                            nueva[ny][nx] = 5
                            edad_fuego[(nx, ny)] = 0
                            if victima == 7:
                                fuego_sobre_tierra.add((nx, ny))
                continue
            #El animal cae, patrulla, puede subir un escalón y come plantas; fuego lo elimina.
            if codigo == 11:
                if any(dentro_de_limites(x + dx, y + dy, tamaño) and
                       nueva[y + dy][x + dx] == 5
                       for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))):
                    nueva[y][x] = 0
                    direccion_animales.pop((x, y), None)
                    continue
                if dentro_de_limites(x, y + 1, tamaño) and nueva[y + 1][x] == 0:
                    nueva[y + 1][x] = 11
                    nueva[y][x] = 0
                    movida[y + 1][x] = True
                    if (x, y) in direccion_animales:
                        direccion_animales[(x, y + 1)] = direccion_animales.pop((x, y))
                    continue
                if permitir_crecimiento:
                    dx = direccion_animales.get((x, y), 1)
                    nx = x + dx
                    if dentro_de_limites(nx, y, tamaño):
                        destino = nueva[y][nx]
                        if destino == 5:
                            nueva[y][x] = 0
                            direccion_animales.pop((x, y), None)
                            continue
                        sube_escalon = destino not in (0, 5, 8, 9, 10, 11) and y > 0 and nueva[y - 1][nx] == 0
                        ny = y - 1 if sube_escalon else y
                        destino_valido = destino == 0 or destino in (8, 9, 10) or sube_escalon
                        puede_avanzar = (destino_valido and
                            (ny == tamaño - 1 or (nueva[ny + 1][nx] != 0 and not es_agua(nueva[ny + 1][nx]))))
                        if puede_avanzar and not es_agua(nueva[ny][nx]):
                            nueva[ny][nx] = 11
                            nueva[y][x] = 0
                            direccion_animales.pop((x, y), None)
                            direccion_animales[(nx, ny)] = dx
                            movida[ny][nx] = True
                        else:
                            direccion_animales[(x, y)] = -dx
                    else:
                        direccion_animales[(x, y)] = -dx
                continue
            #Semillas caen y germinan únicamente sobre pasto.
            if codigo == 6:
                if dentro_de_limites(x, y + 1, tamaño) and nueva[y + 1][x] == 0:
                    nueva[y + 1][x] = 6
                    nueva[y][x] = 0
                    movida[y + 1][x] = True
                elif permitir_crecimiento and y + 1 < tamaño and nueva[y + 1][x] == 7 and (y == 0 or nueva[y - 1][x] == 0):
                    nueva[y][x] = 8
                continue
            #Plantas: las etapas caen si pierden apoyo y las nuevas crecen hacia arriba.
            if codigo in (8, 9, 10, 12, 20, 21):
                if dentro_de_limites(x, y + 1, tamaño) and nueva[y + 1][x] == 0:
                    nueva[y + 1][x] = codigo
                    nueva[y][x] = 0
                    movida[y + 1][x] = True
                elif codigo in (8, 9) and permitir_crecimiento and y > 0 and nueva[y - 1][x] == 0 and random.random() < probabilidad_crecimiento:
                    if codigo == 8:
                        nueva[y - 1][x] = codigo + 1
                        movida[y - 1][x] = True
                        nueva[y][x] = 12
                    if codigo == 9:
                        nueva[y - 1][x] = codigo + 1
                        movida[y - 1][x] = True
                        nueva[y][x] = 21
                        nueva[y+1][x] = 20
                continue
            #La tierra se transforma en pasto al recibir agua.
            if codigo == 4 and permitir_crecimiento and celda_mojada(nueva, tamaño, x, y) and random.random()> probabilidad_crecimiento:
                nueva[y][x] = 7
                continue
            #Arena (código 1, cae si no tiene nada debajo)
            if codigo == 1:
                #Deja caer la arena
                if dentro_de_limites(x, y + 1, tamaño) and nueva[y + 1][x] == 0:
                    nueva[y + 1][x] = 1
                    nueva[y][x] = 0
                #Deja que la arena se rezbale por los bordes (hace como un reloj de arena)
                else:
                    direccion = [-1, 1]
                    random.shuffle(direccion)
                    for dx in direccion:
                        nx, ny = x + dx, y + 1
                        if dentro_de_limites(nx, ny, tamaño) and nueva[ny][nx] == 0:
                            nueva[ny][nx] = 1
                            nueva[y][x] = 0
                            break
            #La tierra sin contacto directo con agua permanece fija.
            elif codigo == 4:
                continue
            #Agua (código 4: cae; si no puede caer busca una caída a los lados; si no hay, se queda quieta)
            elif codigo == 2 or es_agua(codigo):
                actual = nueva[y][x]
                if actual == 2:
                    actual = AguaSuperficialNiv1
                    nueva[y][x] = actual
                if not es_agua(actual):
                    continue

                #Caer hacia abajo si hay aire (0)
                if dentro_de_limites(x, y + 1, tamaño) and nueva[y + 1][x] == 0:
                    nueva[y + 1][x] = actual
                    nueva[y][x] = 0
                    movida[y + 1][x] = True
                    continue

                #No puede caer: va hacia lo más cercano, sea una caída (aire con aire debajo),
                #un hueco (aire bajo un techo sólido, se llena de agua y el aire sale)
                #o un bloque de agua que pueda recibir más (que no sea Nivel 4 ni Profunda).
                #Solo el agua de 1 unidad puede unirse a otro bloque; los bloques con más nivel
                #se quedan quietos y reciben (así no se pierde el nivel acumulado).
                se_une = actual in (AguaSuperficialNiv1, AguaFluyeIzquierda, AguaFluyeDerecha)
                #El agua que está en un hueco (bajo un techo sólido) se queda ahí
                if se_une and y > 0 and nueva[y - 1][x] != 0 and not es_agua(nueva[y - 1][x]):
                    se_une = False
                #El agua que ya va fluyendo sigue hacia adelante (no se devuelve)
                if actual == AguaFluyeIzquierda:
                    direcciones = (-1,)
                elif actual == AguaFluyeDerecha:
                    direcciones = (1,)
                else:
                    direcciones = (-1, 1)
                en_hueco = y > 0 and nueva[y - 1][x] != 0 and not es_agua(nueva[y - 1][x])
                puede_hueco = (not en_hueco) or actual in (AguaFluyeIzquierda, AguaFluyeDerecha)
                dx, distancia, tipo = buscar_destino(nueva, x, y, tamaño, se_une, direcciones, puede_hueco)
                if dx != 0:
                    nx = x + dx
                    if tipo == "agua" and distancia == 1:
                        #Ya está al lado: se une a ese bloque y lo sube de nivel
                        nueva[y][nx] = subir_nivel_agua(nueva[y][nx])
                        nueva[y][x] = 0
                        continue
                    estado_flujo = AguaFluyeIzquierda if dx == -1 else AguaFluyeDerecha
                    nueva[y][nx] = estado_flujo
                    movida[y][nx] = True
                    if actual in (AguaSuperficialNiv1, AguaFluyeIzquierda, AguaFluyeDerecha):
                        nueva[y][x] = 0   #era 1 sola unidad: se mueve completa
                    else:
                        nueva[y][x] = bajar_nivel_agua(actual)   #suelta 1 unidad y conserva el resto
                    continue

                #Nada alcanzable: se queda quieta
                if actual in (AguaFluyeIzquierda, AguaFluyeDerecha):
                    actual = AguaSuperficialNiv1
                    nueva[y][x] = actual

                # La profundidad se obtiene al combinar unidades vecinas; una columna superior
                # no aumenta el nivel por sí sola para evitar crear agua en cada ciclo.
                    
    nivelar_agua(nueva, tamaño)
    unir_agua(nueva, tamaño)
    limitar_profundidad(nueva, tamaño)
    return nueva

#-----------------------------------ESTE CÓDIGO CORRE EL JUEGO-------------------------------------
def ejecutar():
    global tamañoCelda, edad_fuego, direccion_animales
    pygame.init()
    pygame.display.set_caption("Proyecto II")
    tamaño = 20
    tamañoCelda = celda_para_tamaño(tamaño)
    matriz = crear_matriz(tamaño)
    ventana = pygame.display.set_mode(tamaño_ventana(tamaño))
    texturas = cargar_texturas(tamañoCelda, colores, ARCHIVOS_TEXTURA)
    reloj = pygame.time.Clock()
    fuente = pygame.font.SysFont("Arial", 18)
    fuentePequena = pygame.font.SysFont("Arial", 15)
    seleccionado = 1
    grupo = 0 #0 = 0-3, 1 = 4-7, 2 = 8-11
    menuAbierto = False
    dibujando = False
    borrando = False
    pincel = 1
    modo_rectangulo = False
    inicio_rect = None
    seleccion_rect = None
    mensaje = "El mundo comienza lleno de aire."
    abierto = True
    cambios_pendientes = False
    simulacion_pausada = False
    dibujar_rejilla = True
    acumulador_simulacion = 0.0
    acumulador_crecimiento = 0.0
    tiempo_anim = 0.0
    intervalo_anim = 0.35
    frame = 0
    
    while abierto:
        dt = reloj.tick(fps) / 1000.0

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                abierto = not confirmar_salida(cambios_pendientes)
            elif evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
                abierto = not confirmar_salida(cambios_pendientes)
            elif evento.type == pygame.KEYDOWN and evento.key == pygame.K_p:
                simulacion_pausada = not simulacion_pausada
            elif evento.type == pygame.KEYDOWN and evento.key == pygame.K_g:
                dibujar_rejilla = not dibujar_rejilla
            elif evento.type == pygame.KEYDOWN and evento.key in (pygame.K_EQUALS, pygame.K_PLUS, pygame.K_RIGHTBRACKET):
                pincel = min(15, pincel + 1)
            elif evento.type == pygame.KEYDOWN and evento.key in (pygame.K_MINUS, pygame.K_LEFTBRACKET):
                pincel = max(1, pincel - 1)
            elif evento.type == pygame.MOUSEWHEEL and obtener_celda(pygame.mouse.get_pos(), tamaño) is not None:
                pincel = max(1, min(15, pincel + evento.y))
            elif evento.type == pygame.MOUSEBUTTONDOWN and menuAbierto:
                if evento.button == 1:
                    for n, rect in enumerate(rectsMenu):
                        if rect.collidepoint(evento.pos):
                            nombre, codigo = elementos[n]
                            if nombre == "Pasto" or codigo == 7:
                                mensaje = "No se puede elegir Pasto."
                            else:
                                grupo = n // porGrupo
                                seleccionado = codigo
                            break
                menuAbierto = False

            elif evento.type == pygame.MOUSEBUTTONDOWN:
                if evento.button == 1 and evento.pos[0] < anchoPanel:
                    y = evento.pos[1]
                    yBase = yMenu + 56

                    if yElementos <= y < yElementos + porGrupo * 42:
                        indice = (y - yElementos) // 42
                        rect_elemento = pygame.Rect(12, yElementos + indice * 42, anchoPanel - 24, 34)
                        if rect_elemento.collidepoint(evento.pos):
                            indice_elemento = grupo * porGrupo + indice
                            if indice_elemento >= len(elementos):
                                continue
                            nombre, codigo = elementos[indice_elemento]
                            if nombre == "Pasto" or codigo == 7:
                                mensaje = "No se puede elegir Pasto."
                            else:
                                seleccionado = codigo

                    elif rectBotonMenu.collidepoint(evento.pos):
                        menuAbierto = True
                    elif pygame.Rect(12, yBase, 80, 36).collidepoint(evento.pos) and tamaño > 20:
                        tamaño = max(20, tamaño - 10)
                        matriz = redimensionar_matriz(matriz, tamaño)
                        recortar_estados(matriz, tamaño)
                        ventana, texturas = cambiar_tamaño_ventana(tamaño)
                        mensaje = "Matriz reducida; contenido exterior recortado."
                        cambios_pendientes = True
                    elif pygame.Rect(98, yBase, 80, 36).collidepoint(evento.pos) and tamaño < 100:
                        tamaño = min(100, tamaño + 10)
                        matriz = redimensionar_matriz(matriz, tamaño)
                        recortar_estados(matriz, tamaño)
                        ventana, texturas = cambiar_tamaño_ventana(tamaño)
                        mensaje = "Matriz ampliada conservando el contenido."
                        cambios_pendientes = True
                    elif pygame.Rect(12, yBase + 42, anchoPanel - 24, 36).collidepoint(evento.pos):
                        matriz = crear_matriz(tamaño)
                        edad_fuego.clear()
                        direccion_animales.clear()
                        fuego_sobre_tierra.clear()
                        mensaje = "Mapa limpiado."
                        cambios_pendientes = True
                    elif pygame.Rect(12, yBase + 84, anchoPanel - 24, 36).collidepoint(evento.pos):
                        pincel = pincel % 15 + 1
                    elif pygame.Rect(12, yBase + 126, anchoPanel - 24, 36).collidepoint(evento.pos):
                        modo_rectangulo = not modo_rectangulo
                        seleccion_rect = None
                        mensaje = "Arrastra sobre la matriz para rellenar un rectángulo." if modo_rectangulo else "Modo de dibujo libre activado."
                    elif pygame.Rect(12, yBase + 168, 80, 36).collidepoint(evento.pos):
                        try:
                            ruta = guardar_mapa(matriz, tamaño)
                            if ruta:
                                mensaje = "Mapa guardado."
                                cambios_pendientes = False
                        except Exception as error:
                            mensaje = "No se pudo guardar: " + str(error)[:35]
                    elif pygame.Rect(98, yBase + 168, 80, 36).collidepoint(evento.pos):
                        try:
                            cargado = cargar_mapa()
                            if cargado:
                                tamaño, matriz, fuego_guardado = cargado
                                ventana, texturas = cambiar_tamaño_ventana(tamaño)
                                edad_fuego.clear()
                                direccion_animales.clear()
                                fuego_sobre_tierra.clear()
                                fuego_sobre_tierra.update(fuego_guardado)
                                for yy in range(tamaño):
                                    for xx in range(tamaño):
                                        if matriz[yy][xx] == 5:
                                            edad_fuego[(xx, yy)] = 0
                                cambios_pendientes = False
                                mensaje = "Mapa cargado correctamente."
                        except Exception as error:
                            mensaje = "Mapa inválido: " + str(error)[:35]
                    elif pygame.Rect(12, yBase + 210, 80, 36).collidepoint(evento.pos):
                        import tkinter as tk
                        from tkinter import simpledialog
                        raiz = tk.Tk()
                        raiz.withdraw()
                        nuevo = simpledialog.askinteger("Tamaño", "Indica N (20 a 100):", initialvalue=tamaño, minvalue=20, maxvalue=100, parent=raiz)
                        raiz.destroy()
                        if nuevo is not None:
                            tamaño_anterior = tamaño
                            tamaño = nuevo
                            matriz = redimensionar_matriz(matriz, tamaño)
                            recortar_estados(matriz, tamaño)
                            ventana, texturas = cambiar_tamaño_ventana(tamaño)
                            mensaje = ("Tamaño actualizado; contenido exterior recortado." if tamaño < tamaño_anterior
                                       else "Tamaño actualizado; contenido conservado.")
                            cambios_pendientes = True
                    elif pygame.Rect(98, yBase + 210, 80, 36).collidepoint(evento.pos):
                        simulacion_pausada = not simulacion_pausada
                    elif pygame.Rect(12, yBase + 252, anchoPanel - 24, 36).collidepoint(evento.pos):
                        seleccionado = 0

                elif evento.button == 1:
                    celda = obtener_celda(evento.pos, tamaño)
                    if celda is not None:
                        if modo_rectangulo:
                            inicio_rect = celda
                            seleccion_rect = (celda[0], celda[1], celda[0], celda[1])
                        else:
                            aplicar_pincel(matriz, tamaño, celda[0], celda[1], seleccionado, pincel)
                            dibujando = True
                            cambios_pendientes = True

                elif evento.button == 3:
                    celda = obtener_celda(evento.pos, tamaño)
                    if celda is not None:
                        aplicar_pincel(matriz, tamaño, celda[0], celda[1], 0, pincel)
                        borrando = True
                        cambios_pendientes = True

            elif evento.type == pygame.MOUSEMOTION and inicio_rect is not None:
                celda = obtener_celda(evento.pos, tamaño)
                if celda is not None:
                    seleccion_rect = (inicio_rect[0], inicio_rect[1], celda[0], celda[1])
            elif evento.type == pygame.MOUSEMOTION and dibujando:
                celda = obtener_celda(evento.pos, tamaño)
                if celda is not None:
                    aplicar_pincel(matriz, tamaño, celda[0], celda[1], seleccionado, pincel)
                    cambios_pendientes = True
            elif evento.type == pygame.MOUSEMOTION and borrando:
                celda = obtener_celda(evento.pos, tamaño)
                if celda is not None:
                    aplicar_pincel(matriz, tamaño, celda[0], celda[1], 0, pincel)
                    cambios_pendientes = True

            elif evento.type == pygame.MOUSEBUTTONUP:
                if evento.button == 1:
                    dibujando = False
                if inicio_rect is not None and seleccion_rect is not None:
                    x1, y1, x2, y2 = seleccion_rect
                    for yy in range(min(y1, y2), max(y1, y2) + 1):
                        for xx in range(min(x1, x2), max(x1, x2) + 1):
                            aplicar_pincel(matriz, tamaño, xx, yy, seleccionado, 1)
                    inicio_rect = None
                    seleccion_rect = None
                    cambios_pendientes = True
                if evento.button == 3:
                    borrando = False

        if not menuAbierto and not simulacion_pausada:
            acumulador_simulacion += dt
            paso_simulacion = 1.0 / 25.0
            while acumulador_simulacion >= paso_simulacion:
                acumulador_simulacion -= paso_simulacion
                acumulador_crecimiento += paso_simulacion
                toca_crecer = acumulador_crecimiento >= intervalo_crecimiento
                if toca_crecer:
                    acumulador_crecimiento -= intervalo_crecimiento
                nueva = actualizar_matriz(matriz, tamaño, permitir_crecimiento=toca_crecer)
                if nueva != matriz:
                    cambios_pendientes = True
                matriz = nueva

        tiempo_anim += dt
        if tiempo_anim >= intervalo_anim:
            tiempo_anim -= intervalo_anim
            frame = 1 - frame
            
        dibujar(
            ventana, fuente, fuentePequena, matriz, tamaño,
            seleccionado, mensaje, grupo, menuAbierto, texturas, frame,
            pincel, modo_rectangulo, seleccion_rect, simulacion_pausada, dibujar_rejilla
        )
        pygame.display.flip()
        
    pygame.quit()

if __name__ == "__main__":
    ejecutar()
