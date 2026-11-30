import pygame
import random
import os

anchoPanel = 190
altoBarra = 50
tamañoCelda = 20
fps = 60

#Variables para tickspeed
acumulador_tiempo = 0.0
intervalo_crecimiento = 0.5
probabilidad_crecimiento = 0.30

#Variables para colores
porGrupo = 4 #botones visibles en el panel
yElementos = 98 #donde empiezan los botones de elementos
yMenu = yElementos + porGrupo * 42 #botón que abre el menú emergente

colores = {
    0: (238, 240, 243),  # Aire
    1: (211, 177, 111),  # Arena
    2: (112, 119, 130),  # Piedra
    3: (90, 70, 50),  # Tierra
    4: (55, 133, 220),   # Agua
    5: (200, 120, 40),  # Fuego
    6: (120, 60, 120), # Animal
    7: (160, 100, 160),  # Animal bebé
    8: (220, 200, 170),  # Semilla
    9: (70, 170, 70),  # Planta1
    10: (40, 140, 40),  # Planta2
    11: (10, 110, 10), # Planta3
    12: (170, 210, 40),  # Pasto
    13: (18, 58, 138),  # Agua Profunda
    14: (147, 197, 253),  # Agua Superficial Niv 1
    15: (96, 165, 250),  # Agua Superficial Niv 2
    16: (59, 130, 246),  # Agua Superficial Niv 3
    17: (37, 99, 235),  # Agua Superficial Niv 4
    18: (29, 155, 240),  # Agua Fluye Derecha
    19: (56, 189, 248),  # Agua Fluye Izquierda
    }

elementos = [("Aire", 0), ("Arena", 1), ("Piedra", 2),("Tierra", 3),
             ("Agua", 4), ("Fuego", 5),("Animal", 6), ("Animal bebé", 7),
             ("Semilla", 8), ("Planta1", 9), ("Planta2", 10), ("Planta3", 11)]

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
    ancho = max(anchoPanel + tamaño * tamañoCelda, anchoPanel + 3 * (anchoBoton + 8) + 20)
    alto = max(altoBarra + tamaño * tamañoCelda + 40, 570)
    return ancho, alto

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
    2: "Piedra.png",
    3: "Tierra.png",
    4: ["AguaProfunda1.png","AguaProfunda2.png"],
    5: ["Fuego1.png","Fuego2.png"],
    6: "Zorro.png",
    7: "ZorroCría.png",
    8: "Semilla.png",
    9: "Planta1.png",
    10: "Planta2.png",
    11: "Planta3.png",
    12: "Pasto.png",
    13: ["AguaProfunda1.png","AguaProfunda2.png"],
    14: ["AguaSuperficialNiv1a.png","AguaSuperficialNiv1b.png"],
    15: ["AguaSuperficialNiv2a.png","AguaSuperficialNiv2b.png"],
    16: ["AguaSuperficialNiv3a.png","AguaSuperficialNiv3b.png"],
    17: ["AguaSuperficialNiv4a.png","AguaSuperficialNiv4b.png"],
    18: ["AguaDerecha1.png","AguaDerecha2.png"],
    19: ["AguaIzquierda1.png","AguaIzquierda2.png"],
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

    if isinstance(ruta_o_lista, list):
        return [_una_imagen(arch) for arch in ruta_o_lista]
    return _una_imagen(ruta_o_lista)


def cargar_texturas(tamaño_celda, colores_respaldo, ARCHIVOS_TEXTURA):
    texturas = {}
    for codigo, entrada in ARCHIVOS_TEXTURA.items():
        respaldo = colores_respaldo.get(codigo, (255, 0, 255))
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

def dibujar(ventana, fuente, fuentePequena, matriz, tamaño, seleccionado, mensaje, grupo, menuAbierto, texturas, frame):
    ventana.fill((24, 28, 37))
    pygame.draw.rect(ventana, (37, 44, 57), (0, 0, ventana.get_width(), altoBarra))
    ventana.blit(fuente.render("SANDBOX", True, (245, 246, 249)), (14, 14))
    pygame.draw.rect(ventana, (31, 37, 48), (0, altoBarra, anchoPanel, ventana.get_height()))
    ventana.blit(fuente.render("Herramientas", True, (245, 246, 249)), (14, 65))
    # Los 4 elementos del grupo actual
    for i in range(porGrupo):
        if i == 12:
            print("no elegible")
        else:
            nombre, codigo = elementos[grupo * porGrupo + i]
            rect = pygame.Rect(12, yElementos + i * 42, anchoPanel - 24, 34)
            dibujar_elemento(ventana, fuentePequena, nombre, codigo, rect, seleccionado == codigo)
    
    # Botón que abre el menú
    dibujar_boton(ventana, fuentePequena, "Menú  (" + str(grupo + 1) + "/3)",
                  rectBotonMenu, menuAbierto)
    yBase = yMenu + 56
    dibujar_boton(ventana, fuentePequena, "Reducir matriz (-10)",
                  (12, yBase, anchoPanel - 24, 36))
    dibujar_boton(ventana, fuentePequena, "Aumentar matriz (+10)",
                  (12, yBase + 42, anchoPanel - 24, 36))
    dibujar_boton(ventana, fuentePequena, "Limpiar matriz",
                  (12, yBase +84, anchoPanel - 24, 36))

    textoTamaño = "Tamaño: " + str(tamaño) + " x " + str(tamaño)
    ventana.blit(fuentePequena.render(textoTamaño, True, (224, 229, 238)), (15, 440))
    ventana.blit(fuentePequena.render("Clic izquierdo: dibujar", True, (177, 188, 204)), (15, 472))
    ventana.blit(fuentePequena.render("Clic derecho: borrar", True, (177, 188, 204)), (15, 494))

    if mensaje != "":
        imagenMensaje = fuentePequena.render(mensaje, True, (31, 35, 42))
        ventana.blit(imagenMensaje, (anchoPanel + 8, altoBarra + tamaño * tamañoCelda + 8))
    
    #Para las texturas
    for y in range(tamaño):
        for x in range(tamaño):
            codigo = matriz[y][x]
            px = anchoPanel + x * tamañoCelda
            py = altoBarra + y * tamañoCelda

            tex = obtener_textura_celda(texturas, codigo, frame)
            if tex is not None:
                ventana.blit(tex, (px, py))
            else:
                pygame.draw.rect(ventana, colores[codigo], (px, py, tamañoCelda, tamañoCelda))
            if codigo in (14, 15):
                print(f"({x},{y}) codigo={codigo} frame={frame} -> {ARCHIVOS_TEXTURA[codigo][frame % 2]}")
            pygame.draw.rect(ventana, (205, 210, 218), (px, py, tamañoCelda, tamañoCelda), 1)
    
    # Menú emergente: se dibuja de último para quedar encima de todo
    if menuAbierto:
        pygame.draw.rect(ventana, (31, 37, 48), rectFondoMenu, border_radius=8)
        pygame.draw.rect(ventana, (80, 102, 135), rectFondoMenu, 2, border_radius=8)
        for n, rect in enumerate(rectsMenu):
            nombre, codigo = elementos[n]
            dibujar_elemento(ventana, fuentePequena, nombre, codigo, rect, seleccionado == codigo)

def dentro_de_limites(x, y, tamaño):
    return 0 <= x < tamaño and 0 <= y < tamaño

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
nivel_agua = {AguaFluyeDerecha:1, AguaFluyeIzquierda:1, AguaSuperficialNiv1:2, AguaSuperficialNiv2:3,
             AguaSuperficialNiv3:4, AguaSuperficialNiv4:5, AguaProfunda:6}

def es_agua(codigo):
    return codigo in estados_agua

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

    for y in range(tamaño - 1, -1, -1):
        for x in range(tamaño):
            if movida[y][x]:
                continue
            codigo = matriz[y][x]
            #----------------------Acá van los comportamientos de cada bloque que lo necesite-------
            #Arena (código 1, cae si no tiene nada debajo)
            if codigo == 1:
                #Deja caer la arena
                if dentro_de_limites(x, y + 1, tamaño) and nueva[y + 1][x] == 0:
                    debajo = 0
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
            #Tierra (código 3, si está cerca de agua o pasto y debajo de un bloque de aire se convierte en pasto después de un tiempo)
            elif codigo == 3 and permitir_crecimiento:
                tiene_aire_arriba = dentro_de_limites(x, y - 1, tamaño) and matriz[y - 1][x] == 0
                if tiene_aire_arriba:
                    areaagua = [
                        (2, 0), (0, 2), (-2, 0), (0, -2),
                        (1, 0), (0, 1), (-1, 0), (0, -1),
                        (1, 1), (1, -1), (-1, 1), (-1, -1),
                    ]
                    areapasto = [
                        (1, 0), (0, 1), (-1, 0), (0, -1),
                        (1, 1), (1, -1), (-1, 1), (-1, -1),
                    ]
                    for dx, dy in areaagua:
                        nx, ny = x + dx, y + dy
                        if dentro_de_limites(nx, ny, tamaño) and es_agua(matriz[ny][nx]):
                            if random.random() < probabilidad_crecimiento:
                                nueva[y][x] = 12
                                break
                    for dx, dy in areapasto:
                        nx, ny = x + dx, y + dy
                        if dentro_de_limites(nx, ny, tamaño) and matriz[ny][nx] == 12:
                            if random.random() < probabilidad_crecimiento:
                                nueva[y][x] = 12
                                break
            #Agua (código 4: cae; si no puede caer busca una caída a los lados; si no hay, se queda quieta)
            elif codigo == 4 or es_agua(codigo):
                actual = nueva[y][x]
                if actual == 4:
                    actual = AguaSuperficialNiv1
                    nueva[y][x] = actual
                if not es_agua(actual):
                    continue

                # 1. Caer hacia abajo si hay aire (0)
                if dentro_de_limites(x, y + 1, tamaño) and nueva[y + 1][x] == 0:
                    nueva[y + 1][x] = actual
                    nueva[y][x] = 0
                    movida[y + 1][x] = True
                    continue

                # 2. No puede caer: va hacia lo más cercano, sea una caída (aire con aire debajo),
                #    un hueco (aire bajo un techo sólido, se llena de agua y el aire sale)
                #    o un bloque de agua que pueda recibir más (que no sea Nivel 4 ni Profunda).
                #    Solo el agua de 1 unidad puede unirse a otro bloque; los bloques con más nivel
                #    se quedan quietos y reciben (así no se pierde el nivel acumulado).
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

                # 3. Nada alcanzable: se queda quieta
                if actual in (AguaFluyeIzquierda, AguaFluyeDerecha):
                    actual = AguaSuperficialNiv1
                    nueva[y][x] = actual

                # Si tiene agua arriba, acumula nivel (más profunda)
                tiene_agua_arriba = dentro_de_limites(x, y - 1, tamaño) and es_agua(nueva[y - 1][x])
                if tiene_agua_arriba and actual != AguaProfunda:
                    nueva[y][x] = subir_nivel_agua(actual)
                    
    nivelar_agua(nueva, tamaño)
    limitar_profundidad(nueva, tamaño)
    return nueva

#-----------------------------------ESTE CÓDIGO CORRE EL JUEGO-------------------------------------
def ejecutar():
    global acumulador_tiempo
    pygame.init()
    pygame.display.set_caption("Proyecto II")
    tamaño = 20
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
    mensaje = "El mundo comienza lleno de aire."
    abierto = True
    contador = 0
    tiempo_anim = 0.0
    intervalo_anim = 0.35
    frame = 0
    
    while abierto:
        dt = reloj.tick(fps) / 1000.0

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                abierto = False
            elif evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
                abierto = False
            elif evento.type == pygame.MOUSEBUTTONDOWN and menuAbierto:
                if evento.button == 1:
                    for n, rect in enumerate(rectsMenu):
                        if rect.collidepoint(evento.pos):
                            nombre, codigo = elementos[n]
                            if nombre == "Pasto" or codigo == 12:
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
                        nombre, codigo = elementos[grupo * porGrupo + (y - yElementos) // 42]
                        if nombre == "Pasto" or codigo == 12:
                            mensaje = "No se puede elegir Pasto."
                        else:
                            seleccionado = codigo

                    elif rectBotonMenu.collidepoint(evento.pos):
                        menuAbierto = True
                    elif yBase <= y < yBase + 36 and tamaño > 20:
                        tamaño -= 10
                        matriz = crear_matriz(tamaño)
                        ventana = pygame.display.set_mode(tamaño_ventana(tamaño))
                        mensaje = "Matriz nueva creada."

                    elif yBase + 44 <= y < yBase + 80 and tamaño < 100:
                        tamaño += 10
                        matriz = crear_matriz(tamaño)
                        ventana = pygame.display.set_mode(tamaño_ventana(tamaño))
                        mensaje = "Matriz nueva creada."

                    elif yBase + 88 <= y < yBase + 124:
                        matriz = crear_matriz(tamaño)
                        mensaje = "Matriz limpiada."

                elif evento.button == 1:
                    celda = obtener_celda(evento.pos, tamaño)
                    if celda is not None:
                        matriz[celda[1]][celda[0]] = seleccionado
                        dibujando = True

                elif evento.button == 3:
                    celda = obtener_celda(evento.pos, tamaño)
                    if celda is not None:
                        matriz[celda[1]][celda[0]] = 0

            elif evento.type == pygame.MOUSEMOTION and dibujando:
                celda = obtener_celda(evento.pos, tamaño)
                if celda is not None:
                    matriz[celda[1]][celda[0]] = seleccionado

            elif evento.type == pygame.MOUSEBUTTONUP and evento.button == 1:
                dibujando = False

        if not menuAbierto:
            acumulador_tiempo += dt
            toca_crecer = False

            if acumulador_tiempo >= intervalo_crecimiento:
                acumulador_tiempo -= intervalo_crecimiento
                toca_crecer = True
                
            matriz = actualizar_matriz(matriz, tamaño, permitir_crecimiento=toca_crecer)

        tiempo_anim += dt
        if tiempo_anim >= intervalo_anim:
            tiempo_anim -= intervalo_anim
            frame = 1 - frame
            
        dibujar(
            ventana, fuente, fuentePequena, matriz, tamaño,
            seleccionado, mensaje, grupo, menuAbierto, texturas, frame
        )
        pygame.display.flip()
        
    pygame.quit()

if __name__ == "__main__":
    ejecutar()
