# ============================================================
# functions.py - Herramientas básicas para Aventura Espacial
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


def dibujar_cielo(min_x, min_y, max_x, max_y, colores, n_estrellas=80):
    lapiz = nuevo_lapiz()
    for _ in range(n_estrellas):
        lapiz.goto(random.randint(min_x, max_x), random.randint(min_y, max_y))
        lapiz.dot(random.randint(2, 4), random.choice(colores))
    return lapiz


def dibujar_fuegos_artificiales(pantalla, lapiz, colores, n_fuegos=4):
    for _ in range(n_fuegos):
        centro_x = random.randint(-200, 200)
        centro_y = random.randint(-40, 180)
        color_fuego = random.choice(colores)
        for paso in range(1, 20):
            lapiz.clear()
            for rayo in range(16):
                lapiz.goto(centro_x, centro_y)
                lapiz.setheading(rayo * 360 / 16)
                lapiz.forward(paso * 6)
                lapiz.dot(max(1, 12 - paso // 2), color_fuego)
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
    if forma == "triangle":
        nave.shapesize(1.6, 1.6)
    nave.penup()
    nave.setheading(90)
    nave.goto(x, y)
    return nave


def crear_aura():
    aura = turtle.Turtle()
    aura.shape("circle")
    aura.shapesize(2.2, 2.2)
    aura.penup()
    aura.hideturtle()
    return aura


def disparar_nave(nave, disparos):
    if len(disparos) <= 10:
        reproducir_sonido("disparo")
        for desplazamiento in [-12, 12]:
            bala = turtle.Turtle()
            bala.shape("square")
            bala.color("#FACC15")
            bala.shapesize(0.2, 0.8)
            bala.penup()
            bala.goto(nave.xcor() + desplazamiento, nave.ycor() + 20)
            disparos.append(bala)


def activar_teclas(pantalla, nave, disparos, juego, fn_comenzar, fn_reiniciar):
    def izquierda():
        if juego["estado"] == "jugando" and nave.xcor() - 25 >= -320:
            nave.setx(nave.xcor() - 25)

    def derecha():
        if juego["estado"] == "jugando" and nave.xcor() + 25 <= 320:
            nave.setx(nave.xcor() + 25)

    def espacio():
        if juego["estado"] == "jugando":
            disparar_nave(nave, disparos)

    pantalla.listen()
    pantalla.onkey(izquierda, "Left")
    pantalla.onkey(derecha, "Right")
    pantalla.onkey(espacio, "space")
    pantalla.onkey(fn_comenzar, "c")
    pantalla.onkey(fn_comenzar, "C")
    pantalla.onkey(fn_reiniciar, "r")
    pantalla.onkey(fn_reiniciar, "R")


def crear_enemigo(nivel=1):
    enemigo = turtle.Turtle()
    enemigo.shape("turtle")
    enemigo.color(random.choice(["#CE93D8", "#FF8A65", "#81C784"]))
    enemigo.shapesize(1.2, 1.2)
    enemigo.penup()
    enemigo.setheading(270)
    enemigo.goto(random.randint(-300, 300), 290)
    enemigo.velocidad = 1.8 + nivel * 0.4
    enemigo.valor = 10
    return enemigo


def crear_bomba(enemigo):
    bomba = turtle.Turtle()
    bomba.shape("circle")
    bomba.color("#FF5252")
    bomba.shapesize(0.5)
    bomba.penup()
    bomba.goto(enemigo.xcor(), enemigo.ycor() - 15)
    return bomba


def crear_premio():
    premio = turtle.Turtle()
    premio.shape("turtle")
    premio.shapesize(1.1, 1.1)
    premio.penup()
    premio.setheading(270)
    premio.goto(random.randint(-290, 290), 290)

    if random.random() < 0.5:
        premio.color("#FFD700")
        premio.tipo = "vida"
    else:
        premio.color("#00E5FF")
        premio.tipo = "escudo"
    return premio


def actualizar_marcador(marcador, puntos, record, nivel, total_niveles, vidas, escudo):
    marcador.clear()
    marcador.goto(-345, 275)
    marcador.color("#80DEEA")
    marcador.write(
        f"Puntos: {puntos}  |  Récord: {record}  |  Nivel: {nivel}/{total_niveles}",
        font=("Arial", 11, "bold")
    )

    marcador.goto(210, 245)
    marcador.color("#FF69B4")
    marcador.write("Vidas: " + "♥ " * vidas, font=("Arial", 12, "bold"))

    if escudo > 0:
        segundos = round(escudo * 0.03, 1)
        marcador.goto(-345, 245)
        marcador.color("#00E5FF")
        marcador.write(f"ESCUDO ({segundos}s)", font=("Arial", 10, "bold"))


def escribir_mensaje(lapiz, titulo, subtitulo, color):
    lapiz.clear()
    lapiz.goto(0, 55)
    lapiz.color(color)
    lapiz.write(titulo, align="center", font=("Arial", 28, "bold"))

    lapiz.goto(0, 10)
    lapiz.color("white")
    lapiz.write(subtitulo, align="center", font=("Arial", 13, "normal"))


def mostrar_inicio(lapiz):
    lapiz.clear()
    lapiz.goto(0, 180)
    lapiz.color("#80DEEA")
    lapiz.write("AVENTURA ESPACIAL", align="center", font=("Arial", 26, "bold"))

    instrucciones = [
        "Flechas Izquierda / Derecha: mover la nave",
        "Barra espaciadora: disparar láseres",
        "Premio dorado: +1 vida  |  Premio celeste: escudo temporal",
        "Esquiva las bombas rojas y alcanza 300 puntos para ganar"
    ]

    y = 100
    for texto in instrucciones:
        lapiz.goto(0, y)
        lapiz.color("white")
        lapiz.write(texto, align="center", font=("Arial", 12, "normal"))
        y -= 35

    lapiz.goto(0, -110)
    lapiz.color("#FACC15")
    lapiz.write("Presiona C para comenzar", align="center", font=("Arial", 18, "bold"))


def actualizar_aura(aura, nave, escudo):
    aura.goto(nave.xcor(), nave.ycor())
    if escudo > 0:
        aura.color("#00E5FF")
        aura.showturtle()
    else:
        aura.hideturtle()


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
                winsound.Beep(900, 35)
            elif tipo == "victoria":
                for freq, dur in [(523, 120), (659, 120), (784, 300)]:
                    winsound.Beep(freq, dur)
            elif tipo == "derrota":
                for freq, dur in [(400, 180), (300, 300)]:
                    winsound.Beep(freq, dur)
        except RuntimeError:
            pass

    threading.Thread(target=tarea_audio, daemon=True).start()
