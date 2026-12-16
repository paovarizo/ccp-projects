# ============================================================
# main.py - Programa principal (Proyecto 2: Galaxia)
# ============================================================
import os
import random
import functions as fn

INVASORES_POR_NIVEL = 11
TOTAL_NIVELES = 5
META_DERROTADOS = INVASORES_POR_NIVEL * TOTAL_NIVELES
VIDAS_INICIALES = 5

ARCHIVO_RECORD = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "record.txt"
)

juego = {"estado": "intro"}

nombre_nave = ""
puntos = 0
derrotados = 0
record = fn.cargar_record(ARCHIVO_RECORD)
vidas = VIDAS_INICIALES
nivel = 1

contador = 0
escudo = 0
alerta_dano = 0
brillo_vida = 0

enemigos = []
disparos = []
bombas = []
premios = []

pantalla = fn.nueva_pantalla(750, 620, "#090B2E", "Guardianes de la Galaxia")

entrada_nombre = pantalla.textinput("Personaliza tu Nave", "Escribe el nombre de tu nave:")
nombre_nave = entrada_nombre.strip()[:15] if (entrada_nombre and entrada_nombre.strip()) else "Halcón Estelar"

img_nave = fn.registrar_imagen_chica(pantalla, "nave.gif", "nave_chica", escala=10)
tiene_gif = img_nave is not None
usando_imagen = tiene_gif

fn.dibujar_cielo(-350, -300, 350, 300, 2, 4, ["white", "#80DEEA", "#B39DDB", "#F8BBD0"], 100)

aura_nave = fn.crear_aura()
forma_inicial = "nave_chica" if usando_imagen else "square"
nave = fn.crear_nave(forma_inicial, "#80DEEA", 0, -245)

marcador = fn.nuevo_lapiz()
mensaje = fn.nuevo_lapiz()
lapiz_nombre_nave = fn.nuevo_lapiz()
lapiz_fuegos = fn.nuevo_lapiz()


def alternar_forma_nave():
    global usando_imagen
    if juego["estado"] == "intro":
        if tiene_gif:
            usando_imagen = not usando_imagen
        else:
            usando_imagen = False
        nave.shape("nave_chica" if usando_imagen else "square")
        if not usando_imagen:
            nave.color("#80DEEA")
            nave.shapesize(1.5, 1.5)
        fn.mostrar_inicio(mensaje, nombre_nave, usando_imagen)


def perder_vida():
    global vidas, alerta_dano
    if juego["estado"] != "jugando":
        return

    vidas -= 1
    alerta_dano = 14
    fn.reproducir_sonido("dano")
    fn.actualizar_marcador(marcador, puntos, derrotados, record, nivel, TOTAL_NIVELES, vidas, escudo, nombre_nave)

    if vidas <= 0:
        terminar_juego("derrota")


def revisar_colisiones():
    global puntos, derrotados, record, vidas, escudo, brillo_vida

    for bala in disparos[:]:
        for enemigo in enemigos[:]:
            if bala.distance(enemigo) < 24:
                bala.hideturtle()
                disparos.remove(bala)

                enemigo.resistencia -= 1
                if enemigo.resistencia <= 0:
                    enemigo.hideturtle()
                    enemigos.remove(enemigo)

                    derrotados += 1
                    puntos += enemigo.valor
                    record = fn.guardar_record(ARCHIVO_RECORD, puntos, record)
                    fn.actualizar_marcador(marcador, puntos, derrotados, record, nivel, TOTAL_NIVELES, vidas, escudo, nombre_nave)
                else:
                    enemigo.color("#FF80AB")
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
            fn.reproducir_sonido("poder")
            if premio.tipo == "vida":
                vidas += 1
                brillo_vida = 25
            else:
                escudo = 333
            premio.hideturtle()
            premios.remove(premio)
            fn.actualizar_marcador(marcador, puntos, derrotados, record, nivel, TOTAL_NIVELES, vidas, escudo, nombre_nave)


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
    nivel_objetivo = min(derrotados // INVASORES_POR_NIVEL + 1, TOTAL_NIVELES)

    if nivel_objetivo > nivel:
        nivel = nivel_objetivo
        fn.reproducir_sonido("nivel")
        subtitulo = "¡Cuidado con los villanos fuertes!" if nivel < TOTAL_NIVELES else "¡Último tramo de la galaxia!"
        titulo = f"¡NIVEL {nivel}!" if nivel < TOTAL_NIVELES else "¡NIVEL FINAL!"
        fn.escribir_mensaje(mensaje, titulo, subtitulo, "#FACC15")
        fn.actualizar_marcador(marcador, puntos, derrotados, record, nivel, TOTAL_NIVELES, vidas, escudo, nombre_nave)
        pantalla.ontimer(borrar_mensaje_nivel, 1500)


def terminar_juego(resultado):
    if juego["estado"] != "jugando":
        return

    juego["estado"] = resultado
    aura_nave.hideturtle()
    lapiz_nombre_nave.clear()

    if resultado == "victoria":
        fn.reproducir_sonido("victoria")
        fn.escribir_mensaje(mensaje, "¡VICTORIA!", f"¡La nave {nombre_nave} salvó la galaxia! Puntos: {puntos}", "#FFD700")
        fn.dibujar_fuegos_artificiales(pantalla, lapiz_fuegos, ["#FFD700", "#00E5FF", "#FF69B4", "#FACC15"])
    else:
        fn.reproducir_sonido("derrota")
        fn.escribir_mensaje(mensaje, "¡FIN DEL JUEGO!", f"{nombre_nave} consiguió {puntos} puntos ({derrotados} bajas)", "#FF5252")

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

    fn.actualizar_marcador(marcador, puntos, derrotados, record, nivel, TOTAL_NIVELES, vidas, escudo, nombre_nave)


def reiniciar():
    global puntos, derrotados, vidas, nivel, escudo, alerta_dano, brillo_vida, contador
    if juego["estado"] not in ["derrota", "victoria"]:
        return

    for lista in [enemigos, disparos, bombas, premios]:
        for objeto in lista:
            objeto.hideturtle()
        lista.clear()

    puntos = 0
    derrotados = 0
    vidas = VIDAS_INICIALES
    nivel = 1
    escudo = 0
    alerta_dano = 0
    brillo_vida = 0
    contador = 0
    juego["estado"] = "jugando"

    nave.goto(0, -245)
    mensaje.clear()

    for _ in range(3):
        enemigos.append(fn.crear_enemigo(nivel))

    fn.actualizar_marcador(marcador, puntos, derrotados, record, nivel, TOTAL_NIVELES, vidas, escudo, nombre_nave)


def actualizar_juego():
    global contador, escudo, alerta_dano, brillo_vida

    if juego["estado"] == "jugando":
        contador += 1

        frecuencia = max(45, 100 - nivel * 10)
        if contador % frecuencia == 0 and len(enemigos) < 8:
            enemigos.append(fn.crear_enemigo(nivel))

        if random.randint(1, 280) == 1 and len(premios) < 2:
            premios.append(fn.crear_premio())

        for enemigo in enemigos:
            enemigo.sety(enemigo.ycor() - enemigo.velocidad)
            prob_disparo = 55 if enemigo.es_villano_fuerte else 185
            if random.randint(1, prob_disparo) == 1 and len(bombas) < 14:
                bombas.append(fn.crear_bomba(enemigo))

        for bala in disparos:
            bala.sety(bala.ycor() + 12)

        for bomba in bombas:
            bomba.sety(bomba.ycor() - 4 - nivel * 0.5)

        for premio in premios:
            premio.sety(premio.ycor() - 2.2)

        if escudo > 0:
            escudo -= 1
        if alerta_dano > 0:
            alerta_dano -= 1
        if brillo_vida > 0:
            brillo_vida -= 1

        fn.actualizar_apariencia_poderes(aura_nave, nave, escudo, alerta_dano, brillo_vida, usando_imagen)
        fn.actualizar_etiqueta_nave(lapiz_nombre_nave, nave, nombre_nave)

        revisar_colisiones()
        limpiar_objetos()

        if juego["estado"] == "jugando":
            subir_nivel()
            if derrotados >= META_DERROTADOS:
                terminar_juego("victoria")

        if contador % 5 == 0:
            fn.actualizar_marcador(marcador, puntos, derrotados, record, nivel, TOTAL_NIVELES, vidas, escudo, nombre_nave)

    pantalla.update()
    pantalla.ontimer(actualizar_juego, 30)


fn.activar_teclas(pantalla, nave, disparos, juego, comenzar, reiniciar, alternar_forma_nave)

fn.actualizar_marcador(marcador, puntos, derrotados, record, nivel, TOTAL_NIVELES, vidas, escudo, nombre_nave)
fn.mostrar_inicio(mensaje, nombre_nave, usando_imagen)
fn.actualizar_etiqueta_nave(lapiz_nombre_nave, nave, nombre_nave)
actualizar_juego()

pantalla.mainloop()
