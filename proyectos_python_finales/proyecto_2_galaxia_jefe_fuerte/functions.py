# ============================================================
# functions.py - Herramientas y fábricas (Proyecto 2: Galaxia)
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


def registrar_imagen_chica(pantalla, nombre_archivo, nombre_forma, escala=10):
    carpeta = os.path.dirname(os.path.abspath(__file__))
    ruta = os.path.join(carpeta, nombre_archivo)
    if not os.path.exists(ruta):
        return None
    try:
        imagen_original = tk.PhotoImage(file=ruta, master=pantalla.cv)
        imagen_pequena = imagen_original.subsample(escala, escala)
        pantalla.register_shape(nombre_forma, turtle.Shape("image", imagen_pequena))
        return imagen_pequena
    except Exception:
        return None


def crear_nave(forma, color, x, y):
    nave = turtle.Turtle()
    nave.shape(forma)
    nave.color(color)
    if forma == "square":
        nave.shapesize(1.5, 1.5)
    nave.penup()
    nave.setheading(90)
    nave.goto(x, y)
    return nave


def crear_aura():
    aura = turtle.Turtle()
    aura.shape("square")
    aura.shapesize(2.1, 2.1)
    aura.penup()
    aura.hideturtle()
    return aura


def actualizar_etiqueta_nave(lapiz_nombre, nave, nombre_nave):
    lapiz_nombre.clear()
    lapiz_nombre.goto(nave.xcor(), nave.ycor() - 32)
    lapiz_nombre.color("#80DEEA")
    lapiz_nombre.write(nombre_nave, align="center", font=("Arial", 9, "bold"))


def crear_disparos_triples(nave):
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


def activar_teclas(pantalla, nave, disparos, juego=None, fn_comenzar=None, fn_reiniciar=None, fn_alternar_forma=None):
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

    if fn_alternar_forma:
        pantalla.onkey(fn_alternar_forma, "n")
        pantalla.onkey(fn_alternar_forma, "N")
    if fn_comenzar:
        pantalla.onkey(fn_comenzar, "c")
        pantalla.onkey(fn_comenzar, "C")
    if fn_reiniciar:
        pantalla.onkey(fn_reiniciar, "r")
        pantalla.onkey(fn_reiniciar, "R")


def villano_fuerte(x, y, nivel=1):
    villano = turtle.Turtle()
    villano.shape("turtle")
    villano.color("#FF1744")
    villano.shapesize(2.0, 2.0)
    villano.penup()
    villano.setheading(270)
    villano.goto(x, y)
    villano.velocidad = 1.1 + nivel * 0.2
    villano.valor = 30
    villano.resistencia = 3
    villano.es_villano_fuerte = True
    return villano


def malo_rapido(color, x, y, nivel=1):
    rapido = turtle.Turtle()
    rapido.shape("triangle")
    rapido.color(color)
    rapido.shapesize(1.2, 1.2)
    rapido.penup()
    rapido.setheading(270)
    rapido.goto(x, y)
    rapido.velocidad = 2.7 + nivel * 0.35
    rapido.valor = 20
    rapido.resistencia = 1
    rapido.es_villano_fuerte = False
    return rapido


def malo_normal(color, x, y, nivel=1):
    normal = turtle.Turtle()
    normal.shape("turtle")
    normal.color(color)
    normal.shapesize(1.2, 1.2)
    normal.penup()
    normal.setheading(270)
    normal.goto(x, y)
    normal.velocidad = 1.6 + nivel * 0.3
    normal.valor = 10
    normal.resistencia = 1
    normal.es_villano_fuerte = False
    return normal


def crear_enemigo(nivel=1):
    x = random.randint(-300, 300)
    y = 290
    probabilidad = random.random()
    if probabilidad < 0.22:
        return villano_fuerte(x, y, nivel)
    elif probabilidad < 0.55:
        return malo_rapido("#FF7043", x, y, nivel)
    else:
        return malo_normal("#CE93D8", x, y, nivel)


def crear_bomba(enemigo):
    bomba = turtle.Turtle()
    bomba.shape("circle")
    bomba.color("#FF5252")
    bomba.shapesize(0.55)
    bomba.penup()
    bomba.goto(enemigo.xcor(), enemigo.ycor() - 15)
    return bomba


def nueva_vida(color, x, y):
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
    x = random.randint(-290, 290)
    y = 290
    if random.random() < 0.5:
        return nueva_vida("#FFD700", x, y)
    else:
        return premio_escudo("#00E5FF", x, y)


def actualizar_marcador(marcador, puntos, derrotados, record, nivel, total_niveles, vidas, escudo, nombre_nave=""):
    marcador.clear()
    prefijo = f"Nave: {nombre_nave}  |  " if nombre_nave else ""

    marcador.goto(-345, 275)
    marcador.color("#80DEEA")
    marcador.write(
        f"{prefijo}Puntos: {puntos} ({derrotados} bajas)  |  Récord: {record}  |  Nivel: {nivel}/{total_niveles}",
        font=("Arial", 10, "bold")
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
        marcador.write(f"PODER ESCUDO ACTIVO ({segundos}s)", font=("Arial", 10, "bold"))


def escribir_mensaje(lapiz, titulo, subtitulo, color):
    lapiz.clear()
    lapiz.goto(0, 60)
    lapiz.color(color)
    lapiz.write(titulo, align="center", font=("Arial", 28, "bold"))

    lapiz.goto(0, 10)
    lapiz.color("white")
    lapiz.write(subtitulo, align="center", font=("Arial", 13, "normal"))


def mostrar_inicio(lapiz, nombre_nave="", usando_imagen=True):
    lapiz.clear()
    lapiz.goto(0, 205)
    lapiz.color("#80DEEA")
    lapiz.write("GUARDIANES DE LA GALAXIA", align="center", font=("Arial", 24, "bold"))

    modo = "Imagen (nave.gif)" if usando_imagen else "Cuadrado Espacial"
    lapiz.goto(0, 173)
    lapiz.color("#F8BBD0")
    lapiz.write(f"Nave: {nombre_nave}  |  Aspecto: {modo} (Presiona N para cambiar)", align="center", font=("Arial", 12, "bold"))

    reglas = [
        ("REGLAS EN ESPECÍFICO DEL JUEGO:", "#FACC15", "bold"),
        ("• Subes de nivel cada 11 invasores derrotados (5 niveles en total)", "white", "normal"),
        ("• Villano Fuerte (rojo grande): resiste 3 disparos y dispara más bombas", "white", "normal"),
        ("• Invasor Rápido (naranja): +20 pts  |  Invasor Normal (morado): +10 pts", "white", "normal"),
        ("• Premio Dorado: +1 Vida (Corazón)  |  Premio Celeste: Escudo y cambio de color", "#B39DDB", "normal"),
        ("• Bomba roja: te quita 1 vida  |  Flechas Izq/Der y Espacio para disparar", "#B39DDB", "normal"),
    ]

    y = 132
    for texto, color, estilo in reglas:
        lapiz.goto(0, y)
        lapiz.color(color)
        lapiz.write(texto, align="center", font=("Arial", 11, estilo))
        y -= 28

    lapiz.goto(0, -145)
    lapiz.color("#FACC15")
    lapiz.write("Presiona C para comenzar", align="center", font=("Arial", 18, "bold"))


def actualizar_apariencia_poderes(aura, nave, escudo, alerta_dano, brillo_vida, usando_imagen):
    aura.goto(nave.xcor(), nave.ycor())

    if alerta_dano > 0:
        aura.color("#FF1744")
        aura.showturtle()
        if not usando_imagen:
            nave.color("#FF1744")
    elif escudo > 0:
        aura.color("#00E5FF")
        aura.showturtle()
        if not usando_imagen:
            nave.color("#00E5FF")
    elif brillo_vida > 0:
        aura.color("#FFD700")
        aura.showturtle()
        if not usando_imagen:
            nave.color("#FFD700")
    else:
        aura.hideturtle()
        if not usando_imagen:
            nave.color("#80DEEA")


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


def reproducir_sonido(contexto):
    if not SONIDO_DISPONIBLE:
        return

    def tarea_audio():
        try:
            if contexto == "disparo":
                winsound.Beep(980, 35)
            elif contexto == "poder":
                winsound.Beep(660, 70)
                winsound.Beep(880, 70)
                winsound.Beep(1175, 110)
            elif contexto == "nivel":
                winsound.Beep(523, 90)
                winsound.Beep(659, 90)
                winsound.Beep(784, 150)
            elif contexto == "dano":
                winsound.Beep(210, 160)
            elif contexto == "victoria":
                for freq, dur in [(523, 120), (659, 120), (784, 120), (1046, 350)]:
                    winsound.Beep(freq, dur)
            elif contexto == "derrota":
                for freq, dur in [(440, 180), (392, 180), (349, 180), (261, 400)]:
                    winsound.Beep(freq, dur)
        except RuntimeError:
            pass

    threading.Thread(target=tarea_audio, daemon=True).start()
