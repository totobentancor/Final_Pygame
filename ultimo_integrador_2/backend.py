import pygame
import os
from funciones_archivos import *
from funciones_configuracion import *
import random

BASE_PATH = os.path.dirname(os.path.abspath(__file__))
PATH_CONFIG = os.path.join(BASE_PATH, "configuracion.json")
config = cargar_configuracion(PATH_CONFIG)
config['rutas']['game_pygame_path'] = BASE_PATH

(PATH_ESTADISTICAS, PATH_PREGUNTAS, PATH_IMAGEN_MENU, PATH_IMAGEN_TIENDA,PATH_IMAGEN_CLASIFICACION, 
  PATH_IMAGEN_INICIO, PATH_IMAGEN_USUARIO, WHITE, BLACK, GRAY, LIGHT_GRAY, 
  COLOR_CORRECTO, COLOR_INCORRECTO, COLOR_TITULO, SCREEN_WIDTH, SCREEN_HEIGHT, 
  FONT_SIZE_NORMAL, FONT_SIZE_GRANDE, FONT_SIZE_PEQUENO, BUTTON_WIDTH_NORMAL, 
  BUTTON_HEIGHT_NORMAL, BUTTON_WIDTH_PREGUNTA, BUTTON_HEIGHT_PREGUNTA, 
  BUTTON_SPACING_NORMAL, BUTTON_SPACING_PREGUNTA, CANTIDAD_PREGUNTAS,
  VIDAS_INICIALES, PUNTAJE_INICIAL, MONEDAS_INICIALES, ACIERTOS_INICIAL, ERRORES_INICIAL, TIEMPOS_RESPUESTA_INICIAL, COSTO_VIDA) = cargar_todas_constantes(config)

def precarga(path):
    try:
        surf = pygame.image.load(path)
        return pygame.transform.scale(surf, (SCREEN_WIDTH, SCREEN_HEIGHT))
    except Exception as e:
        print(f"No se pudo cargar {path}: {e}")
        return None

FONDO_MENU = precarga(PATH_IMAGEN_MENU)
FONDO_TIENDA = precarga(PATH_IMAGEN_TIENDA)
FONDO_INICIO = precarga(PATH_IMAGEN_INICIO)
FONDO_CLASIFICACION = precarga(PATH_IMAGEN_CLASIFICACION)
FONDO_USUARIO = precarga(PATH_IMAGEN_USUARIO)

def crear_usuario_final_pygame(usuarios_existentes, screen):
    usuario = ""
    fuente = pygame.font.Font(None, FONT_SIZE_NORMAL)
    activo = True
    mensaje_error = False
    while activo:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN and usuario:
                    if usuario in usuarios_existentes:
                        mensaje_error = True
                        usuario = ""
                    else:
                        confirmado = confirmar_usuario_pygame(usuario, screen)
                        if confirmado:
                            activo = False
                        else:
                            usuario = ""
                elif event.key == pygame.K_BACKSPACE:
                    usuario = usuario[:-1]
                else:
                    if len(usuario) < 15 and event.unicode.isprintable():
                        usuario += event.unicode

        if FONDO_USUARIO:
            screen.blit(FONDO_USUARIO, (0,0))
        else:
            screen.fill(WHITE)

        if mensaje_error:
            error = fuente.render("El usuario ya existe. Ingresa otro.", True, COLOR_INCORRECTO)
            screen.blit(error, (SCREEN_WIDTH // 2 - error.get_width() // 2, 350))
        
        texto = fuente.render("Ingresa tu nombre y presiona Enter:", True, WHITE)
        nombre = fuente.render(usuario, True, COLOR_TITULO)
        screen.blit(texto, (SCREEN_WIDTH // 2 - texto.get_width() // 2, 200))
        screen.blit(nombre, (SCREEN_WIDTH // 2 - nombre.get_width() // 2, 300))

        pygame.display.flip()

    return usuario


def mostrar_feedback(screen, es_correcta, puntaje, vidas, aciertos, errores, monedas, respuesta_correcta):
    running = True
    fuente = pygame.font.Font(None, FONT_SIZE_GRANDE)
    if es_correcta:
        mensaje = "¡Correcto!"
        color = COLOR_CORRECTO
    else:
        mensaje = "Incorrecto, respuesta correcta: " + respuesta_correcta
        color = COLOR_INCORRECTO
        
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            elif event.type == pygame.KEYDOWN or event.type == pygame.MOUSEBUTTONDOWN:
                running = False
        if FONDO_MENU:
            screen.blit(FONDO_MENU, (0,0))
        else:
            screen.fill(WHITE)
        texto = fuente.render(mensaje, True, color)
        rect = texto.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 100))
        screen.blit(texto, rect)
        fuente_info = pygame.font.Font(None, FONT_SIZE_NORMAL)
        info1 = fuente_info.render(f"Vidas: {vidas}  Puntaje: {puntaje}", True, BLACK)
        info2 = fuente_info.render(f"Aciertos: {aciertos}  Errores: {errores}", True, BLACK)
        info3 = fuente_info.render(f"Monedas: {monedas}", True, BLACK)
        info1_rect = info1.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        info2_rect = info2.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
        info3_rect = info3.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 100))
        screen.blit(info1, info1_rect)
        screen.blit(info2, info2_rect)
        screen.blit(info3, info3_rect)
        pygame.display.flip()


def confirmar_usuario_pygame(nombre_usuario, screen):
    fuente = pygame.font.Font(None, FONT_SIZE_NORMAL)
    activo = True
    respuesta = None
    while activo:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_s:
                    respuesta = True
                    activo = False
                elif event.key == pygame.K_n:
                    respuesta = False
                    activo = False
        if FONDO_USUARIO:
            screen.blit(FONDO_USUARIO, (0,0))
        else:
            screen.fill(WHITE)
        texto = fuente.render(f"¿Seguro que '{nombre_usuario}' será tu usuario? (S/N)", True, BLACK)
        screen.blit(texto, (SCREEN_WIDTH // 2 - texto.get_width() // 2, 250))
        pygame.display.flip()
    return respuesta


def limitar_preguntas(lista_preguntas, cantidad_config):
    try:
        cantidad = int(cantidad_config)
    except (TypeError, ValueError):
        print("cuidado: CANTIDAD_PREGUNTAS inválida en configuración por tipo de dato; usando todas las preguntas.")
        return lista_preguntas

    if cantidad <= 0:
        print("INFO: CANTIDAD_PREGUNTAS <= 0; 0 preguntas serán jugadas.")
        return lista_preguntas[:0]

    cantidad = min(cantidad, len(lista_preguntas))
    return lista_preguntas[:cantidad]

def seleccionar_categoria(categorias):
    """Selecciona una categoría al azar y mezcla sus preguntas."""
    if not categorias:
        return []
    
    categoria_seleccionada = random.choice(list(categorias.keys()))
    preguntas = categorias[categoria_seleccionada][:]
    random.shuffle(preguntas)
    
    preguntas = limitar_preguntas(preguntas, CANTIDAD_PREGUNTAS)

    return categoria_seleccionada, preguntas


def mostrar_pregunta_pygame(screen, pregunta_categoria, categoria):
    running = True
    seleccion = None

    enunciado = pregunta_categoria["enunciado"]
    opciones = pregunta_categoria["opciones"]
    categoria = pregunta_categoria["categoria"]

    ancho_boton = BUTTON_WIDTH_PREGUNTA
    alto_boton = BUTTON_HEIGHT_PREGUNTA
    pos_x_boton = (SCREEN_WIDTH - ancho_boton) // 2
    espaciado_boton = BUTTON_SPACING_PREGUNTA

    fuente = pygame.font.Font(None, FONT_SIZE_NORMAL)
    fuente_boton = pygame.font.Font(None, 30)

    rect_opcion0 = pygame.Rect(pos_x_boton, 200 + 0 * espaciado_boton, ancho_boton, alto_boton)
    rect_opcion1 = pygame.Rect(pos_x_boton, 200 + 1 * espaciado_boton, ancho_boton, alto_boton)
    rect_opcion2 = pygame.Rect(pos_x_boton, 200 + 2 * espaciado_boton, ancho_boton, alto_boton)
    rect_opcion3 = pygame.Rect(pos_x_boton, 200 + 3 * espaciado_boton, ancho_boton, alto_boton)

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if rect_opcion0.collidepoint(event.pos):
                    seleccion = 0
                    running = False
                elif rect_opcion1.collidepoint(event.pos):
                    seleccion = 1
                    running = False
                elif rect_opcion2.collidepoint(event.pos):
                    seleccion = 2
                    running = False
                elif rect_opcion3.collidepoint(event.pos):
                    seleccion = 3
                    running = False

        if FONDO_MENU:
            screen.blit(FONDO_MENU, (0, 0))
        else:
            screen.fill(WHITE)

        texto_pregunta = fuente.render(enunciado, True, BLACK)
        texto_categoria = fuente.render(f"la categoria selecionada es: {categoria}", True, BLACK)
        screen.blit(texto_pregunta, (SCREEN_WIDTH // 2 - texto_pregunta.get_width() // 2, 100))
        screen.blit(texto_categoria, (SCREEN_WIDTH // 2 - texto_categoria.get_width() // 2, 130))

        pos_mouse = pygame.mouse.get_pos()

        dibujar_boton(screen, rect_opcion0, opciones[0], fuente_boton, pos_mouse)
        dibujar_boton(screen, rect_opcion1, opciones[1], fuente_boton, pos_mouse)
        dibujar_boton(screen, rect_opcion2, opciones[2], fuente_boton, pos_mouse)
        dibujar_boton(screen, rect_opcion3, opciones[3], fuente_boton, pos_mouse)

        pygame.display.flip()

    return seleccion


def tienda_de_vidas_pygame(screen, monedas, vidas, costo_vida, aciertos, errores, puntaje, respuesta_correcta):
    running = True

    fuente_texto = pygame.font.Font(None, FONT_SIZE_NORMAL)
    fuente_boton = pygame.font.Font(None, 28)
    
    ancho_boton = BUTTON_WIDTH_NORMAL
    alto_boton = BUTTON_HEIGHT_NORMAL
    pos_x_boton = (SCREEN_WIDTH - ancho_boton) // 2
    espaciado_boton = BUTTON_SPACING_NORMAL
    base_y = 240

    rect_comprar = pygame.Rect(pos_x_boton, base_y, ancho_boton, alto_boton)
    rect_seguir = pygame.Rect(pos_x_boton, base_y + espaciado_boton, ancho_boton, alto_boton)

    mensaje_error = ""

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if rect_comprar.collidepoint(event.pos):
                    if monedas >= costo_vida:
                        vidas += 1
                        monedas -= costo_vida
                        mostrar_feedback(screen, True, puntaje=puntaje, vidas=vidas,
                                         aciertos=aciertos, errores=errores, monedas=monedas,
                                         respuesta_correcta=respuesta_correcta)
                    else:
                        mensaje_error = "No tienes suficientes monedas para comprar una vida."
                elif rect_seguir.collidepoint(event.pos):
                    running = False

        if FONDO_TIENDA:
            screen.blit(FONDO_TIENDA, (0, 0))
        else:
            screen.fill(WHITE)

        if mensaje_error:
            texto_error = fuente_texto.render(mensaje_error, True, COLOR_INCORRECTO)
            screen.blit(texto_error, (SCREEN_WIDTH // 2 - texto_error.get_width() // 2, (base_y - 20) + 2 * espaciado_boton))

        texto = fuente_texto.render(f"Tienda de vidas - Monedas: {monedas} - Vidas: {vidas}", True, BLACK)
        screen.blit(texto, (SCREEN_WIDTH // 2 - texto.get_width() // 2, 200))

        pos_mouse = pygame.mouse.get_pos()

        dibujar_boton(screen, rect_comprar, "Comprar vida por 3 monedas", fuente_boton, pos_mouse)
        dibujar_boton(screen, rect_seguir, "Seguir sin comprar", fuente_boton, pos_mouse)

        pygame.display.flip()

    return monedas, vidas


def dibujar_boton(screen, rect, texto, fuente, pos_mouse):
    if rect.collidepoint(pos_mouse):
        color = LIGHT_GRAY
    else:
        color = GRAY
    pygame.draw.rect(screen, color, rect)
    texto_render = fuente.render(texto, True, BLACK)
    screen.blit(texto_render, texto_render.get_rect(center=rect.center))
