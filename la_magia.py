import pygame
from funciones_archivos import *
from funciones_configuracion import *
from backend import *
import time


def mostrar_clasificacion_pygame(screen):
    running = True
    font_local = pygame.font.Font(None, FONT_SIZE_PEQUENO)
    matriz = convertir_json_a_matriz(PATH_ESTADISTICAS)

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            elif event.type == pygame.KEYDOWN or event.type == pygame.MOUSEBUTTONDOWN:
                running = False

        if FONDO_CLASIFICACION:
            screen.blit(FONDO_CLASIFICACION, (0,0))
        else:
            screen.fill(WHITE)

        titulo = font_local.render("Clasificación", True, COLOR_TITULO)
        screen.blit(titulo, (SCREEN_WIDTH // 2 - titulo.get_width() // 2, 50))

        y = 100
        for fila_idx in range(min(len(matriz), 11)):
            x = 70
            for col_idx in range(len(matriz[fila_idx])):
                celda_surf = font_local.render(str(matriz[fila_idx][col_idx]), True, WHITE)
                screen.blit(celda_surf, (x, y))
                x += 150
            y += 35

        pygame.display.flip()

def mostrar_imagen_inicio(screen):
    """Muestra pantalla de inicio. Se cierra al hacer clic o pulsar una tecla."""
    font_local = pygame.font.Font(None, FONT_SIZE_GRANDE)
    mostrando = True
    while mostrando:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            elif event.type == pygame.MOUSEBUTTONDOWN or event.type == pygame.KEYDOWN:
                mostrando = False

        if FONDO_INICIO:
            screen.blit(FONDO_INICIO, (0,0))
        else:
            screen.fill(BLACK)
        texto = font_local.render("Responde Preguntas y ¡ROBALE AL PIRATA!", True, WHITE)
        screen.blit(texto, (100,290))
                        
        pygame.display.flip()


def jugar_preguntados_pirata(screen):
    
    usuarios_existentes = cargar_nombre_usuarios(PATH_ESTADISTICAS)
    mostrar_imagen_inicio(screen)
    usuario = crear_usuario_final_pygame(usuarios_existentes, screen)
    
    todas_preguntas = cargar_preguntas_csv(PATH_PREGUNTAS)
    if not todas_preguntas:
        print("No hay preguntas disponibles.")
        return
    
    categoria, preguntas = seleccionar_categoria(todas_preguntas)
    if not preguntas:
        print(f"No hay preguntas para la categoría {categoria}")
        return
    
    vidas = VIDAS_INICIALES
    puntaje = PUNTAJE_INICIAL
    aciertos = ACIERTOS_INICIAL
    errores = ERRORES_INICIAL
    monedas = MONEDAS_INICIALES
    tiempos_respuesta = TIEMPOS_RESPUESTA_INICIAL
    
    for pregunta in preguntas:
        if vidas <= 0:
            break
        tiempo_inicio = time.time()
        respuesta_usuario = mostrar_pregunta_pygame(screen, pregunta, categoria)
        tiempo_fin = time.time()
        tiempos_respuesta.append(round(tiempo_fin - tiempo_inicio, 2))
        
        respuesta_correcta = pregunta.get('respuesta_correcta')
        es_correcta = pregunta['opciones'][respuesta_usuario] == pregunta['respuesta_correcta']
        if es_correcta:
            aciertos += 1
            puntaje += pregunta.get("puntaje", 0)
            monedas += 1
        else:
            errores += 1
            vidas -= 1
        
        mostrar_feedback(screen, es_correcta, puntaje, vidas, aciertos, errores, monedas, respuesta_correcta)
        
        if pregunta != preguntas[-1]:
            monedas, vidas = tienda_de_vidas_pygame(screen, monedas, vidas, costo_vida=COSTO_VIDA,
                                                    aciertos=aciertos, errores=errores, puntaje=puntaje,
                                                    respuesta_correcta=pregunta.get('respuesta_correcta'))
    
    guardar_estadisticas_json(usuario, puntaje, monedas, vidas, aciertos, errores, tiempos_respuesta, PATH_ESTADISTICAS)
    mostrar_clasificacion_pygame(screen)

def menu_principal(screen):
    ancho_boton = BUTTON_WIDTH_NORMAL
    alto_boton = BUTTON_HEIGHT_NORMAL
    pos_x_boton = (SCREEN_WIDTH - ancho_boton) // 2
    espaciado_boton = BUTTON_SPACING_NORMAL
    
    fuente = pygame.font.Font(None, FONT_SIZE_NORMAL)
    fuente_boton = pygame.font.Font(None, 20)

    rect_jugar = pygame.Rect(pos_x_boton, SCREEN_HEIGHT // 2 - espaciado_boton, ancho_boton, alto_boton)
    rect_clasificacion = pygame.Rect(pos_x_boton, SCREEN_HEIGHT // 2, ancho_boton, alto_boton)
    rect_salir = pygame.Rect(pos_x_boton, SCREEN_HEIGHT // 2 + espaciado_boton, ancho_boton, alto_boton)

    seleccion = ""
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if rect_jugar.collidepoint(event.pos):
                    seleccion = "jugar"
                    running = False
                elif rect_clasificacion.collidepoint(event.pos):
                    seleccion = "clasificacion"
                    running = False
                elif rect_salir.collidepoint(event.pos):
                    seleccion = "salir"
                    running = False

        if FONDO_MENU:
            screen.blit(FONDO_MENU, (0, 0))
        else:
            screen.fill(BLACK)

        titulo_texto = fuente.render("¡ROBALE AL PIRATA! (Menu Principal)", True, WHITE)
        screen.blit(titulo_texto, (220, 150))

        pos_mouse = pygame.mouse.get_pos()
        dibujar_boton(screen, rect_jugar, "Roba monedas piratas por preguntas", fuente_boton, pos_mouse)
        dibujar_boton(screen, rect_clasificacion, "Ver quien robo mas monedas (Clasificaciones)", fuente_boton, pos_mouse)
        dibujar_boton(screen, rect_salir, "Huir del Pirata (Salir)", fuente_boton, pos_mouse)

        pygame.display.flip()

    return seleccion