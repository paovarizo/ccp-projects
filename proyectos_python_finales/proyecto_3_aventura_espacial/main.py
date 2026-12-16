# ============================================================
# main.py - Programa principal de Aventura Espacial
# ============================================================
import os
import random
import functions as fn

PUNTOS_POR_NIVEL = 100
TOTAL_NIVELES = 3
META = PUNTOS_POR_NIVEL * TOTAL_NIVELES
VIDAS_INICIALES = 3

ARCHIVO_RECORD = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "record.txt"
)

juego = {"estado": "intro"}

puntos = 0
record = fn.cargar_record(ARCHIVO_RECORD)
vidas = VIDAS_INICIALES
nivel = 1

contador = 0
escudo = 0

enemigos = []
disparos = []
bombas = []
premios = []

pantalla = fn.nueva_pantalla(750, 620, "#090B2E", "Aventura Espacial")

img_nave = fn.registrar_imagen_chica(pantalla, "nave.gif", "nave_chica", escala=10)
forma_nave = "nave_chica" if img_nave is not None else "triangle"

fn.dibujar_cielo(-350, -300, 350, 300, ["white", "#80DEEA", "#B39DDB", "#F8BBD0"], 80)

aura_nave = fn.crear_aura()
nave = fn.crear_nave(forma_nave, "#00E5FF", 0, -245)

marcador = fn.nuevo_lapiz()
mensaje = fn.nuevo_lapiz()
lapiz_fuegos = fn.nuevo_lapiz()


def perder_vida():
    global vidas
    if juego["estado"] != "jugando":
        return

    vidas -= 1
    fn.actualizar_marcador(marcador, puntos, record, nivel, TOTAL_NIVELES, vidas, escudo)

    if vidas <= 0:
        terminar_juego("derrota")


def revisar_colisiones():
    global puntos, record, vidas, escudo

    for bala in disparos[:]:
        for enemigo in enemigos[:]:
            if bala.distance(enemigo) < 22:
                bala.hideturtle()
                enemigo.hideturtle()
                disparos.remove(bala)
                enemigos.remove(enemigo)

                puntos += enemigo.valor
                record = fn.guardar_record(ARCHIVO_RECORD, puntos, record)
                fn.actualizar_marcador(marcador, puntos, record, nivel, TOTAL_NIVELES, vidas, escudo)
                break

    for bomba in bombas[:]:
        if bomba.distance(nave) < 23:
            bomba.hideturtle()
            bombas.remove(bomba)
            if escudo > 0:
                escudo = 0
            else:
                perder_vida()

    for premio in premios[:]:
        if premio.distance(nave) < 25:
            if premio.tipo == "vida":
                vidas += 1
            else:
                escudo = 250
            premio.hideturtle()
            premios.remove(premio)
            fn.actualizar_marcador(marcador, puntos, record, nivel, TOTAL_NIVELES, vidas, escudo)


def limpiar_objetos():
    for bala in disparos[:]:
        if bala.ycor() > 300:
            bala.hideturtle()
            disparos.remove(bala)

    for bomba in bombas[:]:
        if bomba.ycor() < -300:
            bomba.hideturtle()
            bombas.remove(bomba)

    for enemigo in enemigos[:]:
        if enemigo.ycor() < -300:
            enemigo.hideturtle()
            enemigos.remove(enemigo)
            perder_vida()

    for premio in premios[:]:
        if premio.ycor() < -300:
            premio.hideturtle()
            premios.remove(premio)


def borrar_mensaje_nivel():
    if juego["estado"] == "jugando":
        mensaje.clear()


def subir_nivel():
    global nivel
    nivel_objetivo = min(puntos // PUNTOS_POR_NIVEL + 1, TOTAL_NIVELES)

    if nivel_objetivo > nivel:
        nivel = nivel_objetivo
        fn.escribir_mensaje(mensaje, f"¡NIVEL {nivel}!", "Los enemigos van más rápido", "#FACC15")
        fn.actualizar_marcador(marcador, puntos, record, nivel, TOTAL_NIVELES, vidas, escudo)
        pantalla.ontimer(borrar_mensaje_nivel, 1400)


def terminar_juego(resultado):
    if juego["estado"] != "jugando":
        return

    juego["estado"] = resultado
    aura_nave.hideturtle()

    if resultado == "victoria":
        fn.reproducir_sonido("victoria")
        fn.escribir_mensaje(mensaje, "¡GANASTE!", f"Puntuación final: {puntos}", "#FFD700")
        fn.dibujar_fuegos_artificiales(pantalla, lapiz_fuegos, ["#FFD700", "#00E5FF", "#FF69B4"])
    else:
        fn.reproducir_sonido("derrota")
        fn.escribir_mensaje(mensaje, "FIN DEL JUEGO", f"Conseguiste {puntos} puntos", "#FF5252")

    mensaje.goto(0, -45)
    mensaje.color("white")
    mensaje.write(
        f"Récord: {record} | Presiona R para volver a jugar",
        align="center",
        font=("Arial", 13, "bold")
    )


def comenzar():
    if juego["estado"] != "intro":
        return

    juego["estado"] = "jugando"
    mensaje.clear()
    nave.goto(0, -245)

    for _ in range(3):
        enemigos.append(fn.crear_enemigo(nivel))

    fn.actualizar_marcador(marcador, puntos, record, nivel, TOTAL_NIVELES, vidas, escudo)


def reiniciar():
    global puntos, vidas, nivel, escudo, contador
    if juego["estado"] not in ["derrota", "victoria"]:
        return

    for lista in [enemigos, disparos, bombas, premios]:
        for objeto in lista:
            objeto.hideturtle()
        lista.clear()

    puntos = 0
    vidas = VIDAS_INICIALES
    nivel = 1
    escudo = 0
    contador = 0
    juego["estado"] = "jugando"

    nave.goto(0, -245)
    mensaje.clear()

    for _ in range(3):
        enemigos.append(fn.crear_enemigo(nivel))

    fn.actualizar_marcador(marcador, puntos, record, nivel, TOTAL_NIVELES, vidas, escudo)


def actualizar_juego():
    global contador, escudo

    if juego["estado"] == "jugando":
        contador += 1

        if contador % 60 == 0 and len(enemigos) < 7:
            enemigos.append(fn.crear_enemigo(nivel))

        if random.randint(1, 300) == 1 and len(premios) < 2:
            premios.append(fn.crear_premio())

        for enemigo in enemigos:
            enemigo.sety(enemigo.ycor() - enemigo.velocidad)
            if random.randint(1, 200) == 1 and len(bombas) < 10:
                bombas.append(fn.crear_bomba(enemigo))

        for bala in disparos:
            bala.sety(bala.ycor() + 12)

        for bomba in bombas:
            bomba.sety(bomba.ycor() - 4)

        for premio in premios:
            premio.sety(premio.ycor() - 2)

        if escudo > 0:
            escudo -= 1
        fn.actualizar_aura(aura_nave, nave, escudo)

        revisar_colisiones()
        limpiar_objetos()

        if juego["estado"] == "jugando":
            subir_nivel()
            if puntos >= META:
                terminar_juego("victoria")

        if contador % 5 == 0:
            fn.actualizar_marcador(marcador, puntos, record, nivel, TOTAL_NIVELES, vidas, escudo)

    pantalla.update()
    pantalla.ontimer(actualizar_juego, 30)


fn.activar_teclas(pantalla, nave, disparos, juego, comenzar, reiniciar)

fn.actualizar_marcador(marcador, puntos, record, nivel, TOTAL_NIVELES, vidas, escudo)
fn.mostrar_inicio(mensaje)
actualizar_juego()

pantalla.mainloop()
