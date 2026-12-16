# ============================================================
# main.py - Programa principal de Guardianes de la Galaxia
# ============================================================
import os
import random
import functions as fn

# ============================================================
# 1. CONSTANTES Y ESTADO DEL JUEGO
# ============================================================
PUNTOS_POR_NIVEL = 100
TOTAL_NIVELES = 5
META = PUNTOS_POR_NIVEL * TOTAL_NIVELES
VIDAS_INICIALES = 5

ARCHIVO_RECORD = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "record.txt"
)

juego = {"estado": "intro"}

nickname = ""
puntos = 0
record = fn.cargar_record(ARCHIVO_RECORD)
vidas = VIDAS_INICIALES
nivel = 1
nave_elegida = 1

contador = 0
escudo = 0
alerta_dano = 0
aviso_vidas_mostrado = False

enemigos = []
disparos = []
bombas = []
premios = []


# ============================================================
# 2. CONFIGURACIÓN DE ESCENARIO Y PERSONAJES
# ============================================================
pantalla = fn.nueva_pantalla(750, 620, "#090B2E", "Guardianes de la Galaxia")

nombre = pantalla.textinput("Guardianes de la Galaxia", "Escribe tu nickname:")
nickname = nombre.strip()[:15] if (nombre and nombre.strip()) else "Piloto"

img_nave = fn.registrar_imagen_chica(pantalla, "nave.gif", "nave_chica", escala=10)
tiene_gif = img_nave is not None

fn.dibujar_cielo(-350, -300, 350, 300, 2, 4, ["white", "#80DEEA", "#B39DDB", "#F8BBD0"], 100)

aura_nave = fn.crear_aura()
forma_inicial = "nave_chica" if tiene_gif else "triangle"
nave = fn.crear_nave(forma_inicial, "#00E5FF", 0, -250)

marcador = fn.nuevo_lapiz()
mensaje = fn.nuevo_lapiz()
lapiz_fuegos = fn.nuevo_lapiz()


# ============================================================
# 3. LÓGICA DE COLISIONES, VIDAS Y NIVELES
# ============================================================
def elegir_nave(opcion):
    global nave_elegida
    if juego["estado"] == "intro":
        nave_elegida = opcion
        fn.cambiar_aspecto_nave(nave, opcion, tiene_gif)
        fn.mostrar_inicio(mensaje, nickname, nave_elegida)


def perder_vida():
    global vidas, alerta_dano
    if juego["estado"] != "jugando":
        return

    vidas -= 1
    alerta_dano = 12
    fn.reproducir_sonido("dano")
    fn.actualizar_marcador(marcador, puntos, record, nivel, TOTAL_NIVELES, vidas, escudo, nickname)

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
                fn.actualizar_marcador(marcador, puntos, record, nivel, TOTAL_NIVELES, vidas, escudo, nickname)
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
            fn.reproducir_sonido("premio")
            if premio.tipo == "vida":
                vidas += 1
            else:
                escudo = 333
            premio.hideturtle()
            premios.remove(premio)
            fn.actualizar_marcador(marcador, puntos, record, nivel, TOTAL_NIVELES, vidas, escudo, nickname)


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
    global nivel, aviso_vidas_mostrado
    nivel_objetivo = min(puntos // PUNTOS_POR_NIVEL + 1, TOTAL_NIVELES)

    if nivel_objetivo > nivel:
        if vidas >= 3:
            nivel = nivel_objetivo
            aviso_vidas_mostrado = False
            subtitulo = "Los invasores se acercan más rápido" if nivel < TOTAL_NIVELES else "¡Resiste para salvar la galaxia!"
            titulo = f"¡NIVEL {nivel}!" if nivel < TOTAL_NIVELES else "¡NIVEL FINAL!"
            fn.escribir_mensaje(mensaje, titulo, subtitulo, "#FACC15")
            fn.actualizar_marcador(marcador, puntos, record, nivel, TOTAL_NIVELES, vidas, escudo, nickname)
            pantalla.ontimer(borrar_mensaje_nivel, 1500)
        else:
            if not aviso_vidas_mostrado:
                aviso_vidas_mostrado = True
                fn.escribir_mensaje(
                    mensaje,
                    "¡FALTAN VIDAS!",
                    "Necesitas al menos 3 vidas para subir de nivel (atrapa premios dorados)",
                    "#FF7043"
                )
                pantalla.ontimer(borrar_mensaje_nivel, 1800)


def terminar_juego(resultado):
    if juego["estado"] != "jugando":
        return

    juego["estado"] = resultado
    aura_nave.hideturtle()
    prefijo = f"{nickname}, " if nickname else ""

    if resultado == "victoria":
        fn.reproducir_sonido("victoria")
        fn.escribir_mensaje(mensaje, "¡VICTORIA!", f"¡{prefijo}salvaste la galaxia! Puntos: {puntos}", "#FFD700")
        fn.dibujar_fuegos_artificiales(pantalla, lapiz_fuegos, ["#FFD700", "#00E5FF", "#FF69B4", "#FACC15"])
    else:
        fn.reproducir_sonido("derrota")
        fn.escribir_mensaje(mensaje, "¡FIN DEL JUEGO!", f"{prefijo}conseguiste {puntos} puntos", "#FF5252")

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
    nave.goto(0, -250)

    for _ in range(3):
        enemigos.append(fn.crear_enemigo(nivel))

    fn.actualizar_marcador(marcador, puntos, record, nivel, TOTAL_NIVELES, vidas, escudo, nickname)


def reiniciar():
    global puntos, vidas, nivel, escudo, alerta_dano, contador, aviso_vidas_mostrado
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
    alerta_dano = 0
    contador = 0
    aviso_vidas_mostrado = False
    juego["estado"] = "jugando"

    nave.goto(0, -250)
    mensaje.clear()

    for _ in range(3):
        enemigos.append(fn.crear_enemigo(nivel))

    fn.actualizar_marcador(marcador, puntos, record, nivel, TOTAL_NIVELES, vidas, escudo, nickname)


# ============================================================
# 4. MOTOR PRINCIPAL DEL JUEGO
# ============================================================
def actualizar_juego():
    global contador, escudo, alerta_dano

    if juego["estado"] == "jugando":
        contador += 1

        frecuencia = max(45, 100 - nivel * 10)
        if contador % frecuencia == 0 and len(enemigos) < 8:
            enemigos.append(fn.crear_enemigo(nivel))

        if random.randint(1, 280) == 1 and len(premios) < 2:
            premios.append(fn.crear_premio())

        for enemigo in enemigos:
            enemigo.sety(enemigo.ycor() - enemigo.velocidad)
            if random.randint(1, 180) == 1 and len(bombas) < 12:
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
        fn.actualizar_aura(aura_nave, nave, escudo, alerta_dano)

        revisar_colisiones()
        limpiar_objetos()

        if juego["estado"] == "jugando":
            subir_nivel()
            if puntos >= META and vidas >= 3:
                terminar_juego("victoria")

        if contador % 5 == 0:
            fn.actualizar_marcador(marcador, puntos, record, nivel, TOTAL_NIVELES, vidas, escudo, nickname)

    pantalla.update()
    pantalla.ontimer(actualizar_juego, 30)


# ============================================================
# 5. CONECTAR TECLADO Y ARRANCAR
# ============================================================
fn.activar_teclas(pantalla, nave, disparos, juego, comenzar, reiniciar, elegir_nave)

fn.actualizar_marcador(marcador, puntos, record, nivel, TOTAL_NIVELES, vidas, escudo, nickname)
fn.mostrar_inicio(mensaje, nickname, nave_elegida)
actualizar_juego()

pantalla.mainloop()
