# ============================================================
# functions.py - Herramientas y fábricas para Guardianes de la Galaxia
# ============================================================
import turtle
import random
import os
import time
import tkinter as tk
import threading

try:
    import winsound
    SONIDO_DISPONIBLE = True
except ImportError:
    SONIDO_DISPONIBLE = False


# ============================================================
# 1. PANTALLA, LÁPICES Y ESCENARIO
# ============================================================
def nueva_pantalla(ancho, alto, color_fondo, titulo):
    pantalla = turtle.Screen()
    pantalla.setup(ancho, alto)
    pantalla.bgcolor(color_fondo)
    pantalla.title(titulo)
    pantalla.tracer(0)
    return pantalla


def nuevo_lapiz():
    lapiz = turtle.Turtle()
    lapiz.hideturtle()
    lapiz.penup()
    return lapiz


def dibujar_cielo(min_x, min_y, max_x, max_y, min_tamano, max_tamano, colores, n_estrellas=100):
    lapiz = nuevo_lapiz()
    for _ in range(n_estrellas):
        lapiz.goto(random.randint(min_x, max_x), random.randint(min_y, max_y))
        lapiz.dot(random.randint(min_tamano, max_tamano), random.choice(colores))
    return lapiz


# ============================================================
# 2. EFECTOS ESPECIALES DE VICTORIA
# ============================================================
def dibujar_chispas(lapiz, centro_x, centro_y, paso, color, n_rayos=18, distancia=6, gravedad=0.2, tamano=14):
    for rayo in range(n_rayos):
        lapiz.goto(centro_x, centro_y)
        lapiz.setheading(rayo * 360 / n_rayos)
        lapiz.forward(paso * distancia)
        lapiz.sety(lapiz.ycor() - paso * paso * gravedad)
        lapiz.dot(max(1, tamano - paso // 2), color)


def dibujar_fuegos_artificiales(pantalla, lapiz, colores, n_fuegos=5):
    for _ in range(n_fuegos):
        centro_x = random.randint(-220, 220)
        centro_y = random.randint(-50, 200)
        color_fuego = random.choice(colores)
        for paso in range(1, 22):
            lapiz.clear()
            dibujar_chispas(lapiz, centro_x, centro_y, paso, color_fuego)
            pantalla.update()
            time.sleep(0.02)
    lapiz.clear()


# ============================================================
# 3. IMÁGENES, PERSONAJES Y CONTROLES
# ============================================================
def registrar_imagen_chica(pantalla, nombre_archivo, nombre_forma, escala=10):
    """Carga y registra nave.gif como shape en turtle."""
    carpeta = os.path.dirname(os.path.abspath(__file__))
    ruta = os.path.join(carpeta, nombre_archivo)

    print("Buscando imagen en:", ruta)
    if not os.path.exists(ruta):
        print(f"ERROR: No se encontró '{nombre_archivo}' en esa carpeta.")
        return None

    try:
        imagen_original = tk.PhotoImage(file=ruta, master=pantalla.cv)
        # Evita que la imagen quede invisible si es pequeña
        if escala > 1 and imagen_original.width() > 100:
            imagen_pequena = imagen_original.subsample(escala, escala)
        else:
            imagen_pequena = imagen_original

        pantalla.register_shape(nombre_forma, turtle.Shape("image", imagen_pequena))
        print(f"OK: Imagen '{nombre_archivo}' registrada como '{nombre_forma}'.")
        return imagen_pequena
    except Exception as e:
        print(f"ERROR al cargar '{nombre_archivo}':", e)
        return None


def crear_nave(forma, color, x, y):
    nave = turtle.Turtle()
    nave.shape(forma)
    nave.color(color)
    if forma in ["triangle", "classic", "arrow"]:
        nave.shapesize(1.6, 1.6)
    nave.penup()
    nave.setheading(90)
    nave.goto(x, y)
    return nave


def cambiar_aspecto_nave(nave, opcion, tiene_gif=False):
    """Permite escoger entre la nave personalizada (nave.gif) y naves geométricas."""
    if opcion == 1:
        if tiene_gif:
            nave.shape("nave_chica")
        else:
            nave.shape("triangle")
            nave.color("#00E5FF")
            nave.shapesize(1.7, 1.7)
    elif opcion == 2:
        nave.shape("triangle")
        nave.color("#00E5FF")
        nave.shapesize(1.7, 1.7)
    elif opcion == 3:
        nave.shape("classic")
        nave.color("#FF69B4")
        nave.shapesize(2.2, 2.2)
    elif opcion == 4:
        nave.shape("arrow")
        nave.color("#B39DDB")
        nave.shapesize(1.8, 1.8)


def crear_aura():
    aura = turtle.Turtle()
    aura.shape("circle")
    aura.shapesize(2.3, 2.3)
    aura.penup()
    aura.hideturtle()
    return aura


def crear_disparos_triples(nave):
    """Crea 3 láseres amarillos desde izquierda, centro y derecha de la nave."""
    nuevas_balas = []
    posiciones_x = [nave.xcor() - 16, nave.xcor(), nave.xcor() + 16]
    for pos_x in posiciones_x:
        bala = turtle.Turtle()
        bala.shape("square")
        bala.color("yellow")
        bala.shapesize(0.2, 0.8)
        bala.penup()
        bala.goto(pos_x, nave.ycor() + 20)
        nuevas_balas.append(bala)
    return nuevas_balas


def mover_nave(nave, pasos, limite_x=320):
    nueva_x = nave.xcor() + pasos
    if -limite_x <= nueva_x <= limite_x:
        nave.setx(nueva_x)


def disparar_nave(nave, disparos):
    if len(disparos) <= 12:
        reproducir_sonido("disparo")
        nuevas_balas = crear_disparos_triples(nave)
        disparos.extend(nuevas_balas)


def activar_teclas(pantalla, nave, disparos, juego=None, fn_comenzar=None, fn_reiniciar=None, fn_elegir_nave=None):
    """Conecta las teclas de movimiento, disparo, selección de nave, inicio y reinicio."""
    def izquierda():
        if juego is None or juego["estado"] == "jugando":
            mover_nave(nave, -25)

    def derecha():
        if juego is None or juego["estado"] == "jugando":
            mover_nave(nave, 25)

    def espacio():
        if juego is None or juego["estado"] == "jugando":
            disparar_nave(nave, disparos)

    pantalla.listen()
    pantalla.onkey(izquierda, "Left")
    pantalla.onkey(derecha, "Right")
    pantalla.onkey(espacio, "space")

    if fn_elegir_nave:
        pantalla.onkey(lambda: fn_elegir_nave(1), "1")
        pantalla.onkey(lambda: fn_elegir_nave(2), "2")
        pantalla.onkey(lambda: fn_elegir_nave(3), "3")
        pantalla.onkey(lambda: fn_elegir_nave(4), "4")

    if fn_comenzar:
        pantalla.onkey(fn_comenzar, "c")
        pantalla.onkey(fn_comenzar, "C")
    if fn_reiniciar:
        pantalla.onkey(fn_reiniciar, "r")
        pantalla.onkey(fn_reiniciar, "R")


# ============================================================
# 4. ENEMIGOS Y PREMIOS
# ============================================================
def malo_rapido(color, x, y, nivel=1):
    """Triángulo invertido rápido (+20 pts)."""
    rapido = turtle.Turtle()
    rapido.shape("triangle")
    rapido.color(color)
    rapido.shapesize(1.2, 1.2)
    rapido.penup()
    rapido.setheading(270)
    rapido.goto(x, y)
    rapido.velocidad = 2.6 + nivel * 0.35
    rapido.valor = 20
    return rapido


def malo_normal(color, x, y, nivel=1):
    """Invasor estándar (+10 pts)."""
    normal = turtle.Turtle()
    normal.shape("turtle")
    normal.color(color)
    normal.shapesize(1.2, 1.2)
    normal.penup()
    normal.setheading(270)
    normal.goto(x, y)
    normal.velocidad = 1.6 + nivel * 0.30
    normal.valor = 10
    return normal


def crear_enemigo(nivel=1):
    """Elige al azar entre invasor normal e invasor rápido."""
    x = random.randint(-300, 300)
    y = 290
    if random.random() < 0.35:
        return malo_rapido("#FF7043", x, y, nivel)
    else:
        return malo_normal("#CE93D8", x, y, nivel)


def crear_bomba(enemigo):
    """Bomba roja que quita 1 vida."""
    bomba = turtle.Turtle()
    bomba.shape("circle")
    bomba.color("#FF5252")
    bomba.shapesize(0.55)
    bomba.penup()
    bomba.goto(enemigo.xcor(), enemigo.ycor() - 15)
    return bomba


def nueva_vida(color, x, y):
    """Power-up dorado: recupera o gana +1 vida."""
    vida = turtle.Turtle()
    vida.shape("turtle")
    vida.color(color)
    vida.shapesize(1.2, 1.2)
    vida.penup()
    vida.setheading(270)
    vida.goto(x, y)
    vida.tipo = "vida"
    return vida


def premio_escudo(color, x, y):
    """Power-up celeste: escudo protector por 10 segundos."""
    escudo = turtle.Turtle()
    escudo.shape("turtle")
    escudo.color(color)
    escudo.shapesize(1.2, 1.2)
    escudo.penup()
    escudo.setheading(270)
    escudo.goto(x, y)
    escudo.tipo = "escudo"
    return escudo


def crear_premio():
    """Elige al azar entre premio dorado (vida) o celeste (escudo)."""
    x = random.randint(-290, 290)
    y = 290
    if random.random() < 0.5:
        return nueva_vida("#FFD700", x, y)
    else:
        return premio_escudo("#00E5FF", x, y)


# ============================================================
# 5. INTERFAZ Y TEXTOS EN PANTALLA
# ============================================================
def actualizar_marcador(marcador, puntos, record, nivel, total_niveles, vidas, escudo, nickname=""):
    marcador.clear()
    prefijo_piloto = f"Piloto: {nickname}  |  " if nickname else ""

    marcador.goto(-345, 275)
    marcador.color("#80DEEA")
    marcador.write(
        f"{prefijo_piloto}Puntos: {puntos}  |  Récord: {record}  |  Nivel: {nivel}/{total_niveles}",
        font=("Arial", 11, "bold")
    )

    marcador.goto(190, 245)
    marcador.color("#FF69B4")
    if vidas <= 8:
        marcador.write("Vidas: " + "♥ " * vidas, font=("Arial", 12, "bold"))
    else:
        marcador.write(f"Vidas: ♥ x{vidas}", font=("Arial", 12, "bold"))

    if escudo > 0:
        segundos = round(escudo * 0.03, 1)
        marcador.goto(-345, 245)
        marcador.color("#00E5FF")
        marcador.write(f"ESCUDO ACTIVO ({segundos}s)", font=("Arial", 10, "bold"))


def escribir_mensaje(lapiz, titulo, subtitulo, color):
    lapiz.clear()
    lapiz.goto(0, 60)
    lapiz.color(color)
    lapiz.write(titulo, align="center", font=("Arial", 28, "bold"))

    lapiz.goto(0, 10)
    lapiz.color("white")
    lapiz.write(subtitulo, align="center", font=("Arial", 13, "normal"))


def mostrar_inicio(lapiz, nickname="", nave_elegida=1):
    lapiz.clear()
    lapiz.goto(0, 200)
    lapiz.color("#80DEEA")
    lapiz.write("GUARDIANES DE LA GALAXIA", align="center", font=("Arial", 24, "bold"))

    saludo = f"¡Bienvenida, {nickname}! Protege la galaxia" if nickname else "¡Protege la galaxia de los invasores!"
    lapiz.goto(0, 168)
    lapiz.color("#F8BBD0")
    lapiz.write(saludo, align="center", font=("Arial", 14, "bold"))

    reglas = [
        ("¿QUIÉN ES QUIÉN? Y REGLAS:", "#FACC15", "bold"),
        ("• Triángulo naranja: Invasor rápido (+20 pts)  |  Morado: Invasor (+10 pts)", "white", "normal"),
        ("• Círculo rojo: Bomba (-1 vida)  |  Dorado: +1 Vida  |  Celeste: Escudo (10s)", "white", "normal"),
        ("• Controles: Flechas Izq/Der para moverte  |  Espacio para disparo triple", "#B39DDB", "normal"),
        ("• Niveles: 5 niveles (necesitas al menos 3 vidas para subir de nivel)", "#B39DDB", "normal"),
        (f"• Elige tu nave: [1] nave.gif | [2] Triángulo | [3] Clásica | [4] Flecha (Actual: #{nave_elegida})", "#80DEEA", "bold"),
    ]

    y = 128
    for texto, color, estilo in reglas:
        lapiz.goto(0, y)
        lapiz.color(color)
        lapiz.write(texto, align="center", font=("Arial", 11, estilo))
        y -= 28

    lapiz.goto(0, -145)
    lapiz.color("#FACC15")
    lapiz.write("Presiona C para comenzar", align="center", font=("Arial", 18, "bold"))


def actualizar_aura(aura, nave, escudo, alerta_dano):
    aura.goto(nave.xcor(), nave.ycor())
    if alerta_dano > 0:
        aura.color("#FF1744")
        aura.showturtle()
    elif escudo > 0:
        aura.color("#00E5FF")
        aura.showturtle()
    else:
        aura.hideturtle()


# ============================================================
# 6. ARCHIVO DE RÉCORD Y SONIDOS
# ============================================================
def cargar_record(ruta_archivo):
    if os.path.exists(ruta_archivo):
        try:
            with open(ruta_archivo, "r") as archivo:
                return int(archivo.read())
        except (ValueError, OSError):
            return 0
    return 0


def guardar_record(ruta_archivo, puntos, record_actual):
    if puntos > record_actual:
        try:
            with open(ruta_archivo, "w") as archivo:
                archivo.write(str(puntos))
        except OSError:
            pass
        return puntos
    return record_actual


def reproducir_sonido(tipo):
    if not SONIDO_DISPONIBLE:
        return

    def tarea_audio():
        try:
            if tipo == "disparo":
                winsound.Beep(950, 40)
            elif tipo == "premio":
                winsound.Beep(784, 80)
                winsound.Beep(1046, 120)
            elif tipo == "dano":
                winsound.Beep(220, 150)
            elif tipo == "victoria":
                for freq, dur in [(523, 120), (659, 120), (784, 120), (1046, 350)]:
                    winsound.Beep(freq, dur)
            elif tipo == "derrota":
                for freq, dur in [(440, 180), (392, 180), (349, 180), (261, 400)]:
                    winsound.Beep(freq, dur)
        except RuntimeError:
            pass

    threading.Thread(target=tarea_audio, daemon=True).start()
