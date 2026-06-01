"""
================================================================================
  MOTO VELOZ  —  Esquiva los carros y sobrevive
================================================================================
Curso  : Programación (2.º semestre)
Objetivo: Mostrar los pilares de la POO usando un videojuego de carreras.

Mueve la moto con  ←  →  (o A / D) para ESQUIVAR carros.
Recoge monedas (bonus +20 pts) y vidas extra (corazones).
Tienes 3 vidas. Cada colisión con un carro te quita una vida.

¿Qué concepto de POO vive en cada parte del código?

    Clase / Objeto ....... cada carro, moneda y la moto son OBJETOS de una CLASE
    Atributos ............ self.x, self.y, self._puntaje  (ESTADO del objeto)
    Métodos .............. mover(), dibujar(), efecto()   (COMPORTAMIENTO)
    Encapsulamiento ...... Jugador esconde _vidas y _puntaje detrás de @property
    Herencia ............. Carro, Moneda y VidaExtra HEREDAN de ObjetoCayendo
    Polimorfismo ......... el bucle llama obj.efecto(jugador) y cada clase
                           responde a su manera, SIN if/else por tipo
    Composición .......... Juego CONTIENE un Jugador y una LISTA de objetos

Ejecutar:   pip install pygame   →   python moto_veloz.py
================================================================================
"""

import os
import random
import runpy
import pygame

# ── CONFIGURACIÓN GLOBAL ─────────────────────────────────────────────────────
ANCHO, ALTO = 800, 600
FPS = 60

# Carriles centrados en la carretera (x=0..800, arcenes en ~0 y ~785)
CARRILES = [110, 260, 410, 560, 690]

CARPETA_IMG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "imagenes")
ARCHIVOS_REQUERIDOS = (
    "moto.png", "fondo.png",
    "carro_rojo.png", "carro_azul.png", "carro_amarillo.png",
    "carro_gris.png", "carro_verde.png",
    "vida.png", "moneda.png",
)

# Paleta
BLANCO   = (240, 244, 248)
GRIS     = (150, 160, 175)
ROJO     = (225,  80,  80)
AMARILLO = (245, 205,  70)
VERDE    = ( 80, 210, 100)
CYAN     = (100, 220, 255)
NEGRO    = ( 10,  10,  20)


# ── UTILIDADES ───────────────────────────────────────────────────────────────
def cargar_imagen(nombre, tam=None):
    """Carga una imagen; devuelve None si el archivo no existe (respaldo visual)."""
    ruta = os.path.join(CARPETA_IMG, nombre)
    if not os.path.exists(ruta):
        return None
    img = pygame.image.load(ruta).convert_alpha()
    if tam:
        img = pygame.transform.smoothscale(img, tam)
    return img


def asegurar_recursos():
    """Regenera sprites faltantes usando generar_imagenes.py."""
    faltantes = [n for n in ARCHIVOS_REQUERIDOS
                 if not os.path.exists(os.path.join(CARPETA_IMG, n))]
    if not faltantes:
        return
    gen = os.path.join(os.path.dirname(os.path.abspath(__file__)), "generar_imagenes.py")
    if not os.path.exists(gen):
        print("Aviso: faltan imágenes y no se encontró generar_imagenes.py.")
        return
    try:
        print("Regenerando imágenes...")
        runpy.run_path(gen, run_name="__main__")
    except ModuleNotFoundError as e:
        if e.name == "PIL":
            print("Instala Pillow para regenerar imágenes: pip install pillow")
        return
    except Exception as e:
        print(f"No se pudieron regenerar las imágenes: {e}")


# =============================================================================
#  CLASE BASE  ──  ObjetoCayendo
#  Define lo COMÚN a todo lo que aparece en la carretera: posición, caída,
#  dibujo y colisión. efecto() es "abstracto": cada hijo lo implementa.
# =============================================================================
class ObjetoCayendo:
    def __init__(self, x, velocidad, imagen, color_respaldo, ancho, alto):
        self.x          = x
        self.y          = -alto           # nace justo arriba de la pantalla
        self.velocidad  = velocidad
        self.ancho      = ancho
        self.alto       = alto
        self.imagen     = imagen
        self.color_respaldo = color_respaldo

    # ── Comportamiento compartido ─────────────────────────────────────────
    def mover(self):
        self.y += self.velocidad

    def dibujar(self, pantalla):
        if self.imagen:
            pantalla.blit(self.imagen, (int(self.x - self.ancho // 2), int(self.y)))
        else:
            r = self.rect()
            pygame.draw.rect(pantalla, self.color_respaldo, r, border_radius=6)

    def fuera_de_pantalla(self):
        return self.y > ALTO + self.alto

    def rect(self):
        return pygame.Rect(int(self.x - self.ancho // 2), int(self.y),
                           self.ancho, self.alto)

    def colisiona_con(self, jugador):
        # Hitbox reducida al 60 % para ser más justa con el jugador
        jr = jugador.rect()
        jr = jr.inflate(-jr.width * 0.4, -jr.height * 0.3)
        mr = self.rect().inflate(-self.ancho * 0.3, -self.alto * 0.2)
        return jr.colliderect(mr)

    def efecto(self, jugador):
        """Método abstracto: cada subclase define qué hace al tocar al jugador."""
        raise NotImplementedError("Implementar efecto() en la subclase.")


# =============================================================================
#  SUBCLASES  ──  HERENCIA + POLIMORFISMO
# =============================================================================
SPRITES_CARROS = [
    "carro_rojo.png", "carro_azul.png", "carro_amarillo.png",
    "carro_gris.png", "carro_verde.png",
]

class Carro(ObjetoCayendo):
    """Obstáculo principal. Colisionar con él quita una vida."""
    def __init__(self, velocidad_base):
        x   = random.choice(CARRILES)
        vel = velocidad_base + random.uniform(-1, 2)
        img = cargar_imagen(random.choice(SPRITES_CARROS), (64, 100))
        super().__init__(x, vel, img, (180, 60, 60), 64, 100)

    def efecto(self, jugador):              # ← POLIMORFISMO
        jugador.perder_vida()


class Moneda(ObjetoCayendo):
    """Bonus. Recogerla suma +20 puntos."""
    def __init__(self, velocidad_base):
        x   = random.choice(CARRILES)
        vel = velocidad_base * 0.8
        img = cargar_imagen("moneda.png", (36, 36))
        super().__init__(x, vel, img, AMARILLO, 36, 36)

    def efecto(self, jugador):              # ← POLIMORFISMO
        jugador.sumar_puntos(20)


class VidaExtra(ObjetoCayendo):
    """Aparece raramente. Recogerla otorga +1 vida (máx. 5)."""
    def __init__(self, velocidad_base):
        x   = random.choice(CARRILES)
        vel = velocidad_base * 0.7
        img = cargar_imagen("vida.png", (36, 36))
        super().__init__(x, vel, img, ROJO, 36, 36)

    
    def efecto(self, jugador):              # ← POLIMORFISMO
        jugador.ganar_vida()

class Escudo(ObjetoCayendo):
    """Bonus de suerte. Recogerlo otorga invulnerabilidad por 4 segundos."""
    def __init__(self, velocidad_base):
        x = random.choice(CARRILES)
        vel = velocidad_base * 0.9
        img = cargar_imagen("escudo.png", (36, 36,))
        super(). __init__(x, vel, img, CYAN, 36,36)

    def efecto(self, jugador): 
        jugador._invulnerable = FPS * 5  # 5 segundos de protección

class MonedaPotenciada(ObjetoCayendo):
    """Bonus especial. Recogerla otorga +100 puntos."""
    def __init__(self, velocidad_base):
        x = random.choice(CARRILES)
        vel = velocidad_base * 0.6
        img = cargar_imagen("moneda_potenciada.png", (36, 36,))
        super(). __init__(x, vel, img, AMARILLO, 36,36)

    def efecto(self, jugador):
        jugador.sumar_puntos(100)

class Reductor(ObjetoCayendo):
    """Bonus de mala suerte. Recogerlo reduce la velocidad por 5 segundos."""
    def __init__(self, velocidad_base):
        x = random.choice(CARRILES)
        vel = velocidad_base * 0.5
        img = cargar_imagen("reductor.png", (36, 36,))
        super(). __init__(x, vel, img, ROJO, 36,36)

    def efecto(self, jugador):
        jugador.mod_velocidad = 0.5
        jugador.timer_velocidad = FPS * 5  # 5 segundos de efecto

# =============================================================================
#  JUGADOR  ──  ENCAPSULAMIENTO
#  _vidas y _puntaje son privados. Solo se modifican por métodos seguros.
# =============================================================================
class Jugador:
    ANCHO, ALTO = 60, 90

    def __init__(self):
        self.imagen    = cargar_imagen("moto.png", (self.ANCHO, self.ALTO))
        self.x         = ANCHO / 2
        self.y         = ALTO - self.ALTO - 30
        self.velocidad = 7
        self.mod_velocidad = 1.0
        self.timer_velocidad = 0
        self._puntaje  = 0
        self._vidas    = 3
        self._invulnerable = 0    # frames de invulnerabilidad tras un golpe

    # ── Propiedades de solo lectura ───────────────────────────────────────
    @property
    def puntaje(self):   return self._puntaje
    @property
    def vidas(self):     return self._vidas
    @property
    def vivo(self):      return self._vidas > 0
    @property
    def invulnerable(self): return self._invulnerable > 0

    # ── Métodos que modifican el estado ──────────────────────────────────
    def sumar_puntos(self, n):
        self._puntaje += n

    def perder_vida(self):
        if self._invulnerable > 0:
            return                # todavía protegido
        self._vidas -= 1
        self._invulnerable = FPS * 2   # 2 segundos de protección

    def ganar_vida(self):
        if self._vidas < 5:
            self._vidas += 1

    # ── Movimiento ────────────────────────────────────────────────────────
    def mover(self, teclas):
        # 1. Calculamos la velocidad actual aplicando el modificador (reductor/potenciador)
        vel = self.velocidad * self.mod_velocidad

        # 2. Movimiento a la izquierda (independiente)
        if teclas[pygame.K_LEFT] or teclas[pygame.K_a]:
            self.x -= vel
            
        # 3. Movimiento a la derecha (independiente y usa la misma velocidad 'vel')
        if teclas[pygame.K_RIGHT] or teclas[pygame.K_d]:
            self.x += vel
        # Mantener dentro de la carretera
        self.x = max(self.ANCHO // 2 + 5,
                     min(self.x, ANCHO - self.ANCHO // 2 - 5))

        if self._invulnerable > 0:
            self._invulnerable -= 1

    def rect(self):
        return pygame.Rect(int(self.x - self.ANCHO // 2),
                           int(self.y),
                           self.ANCHO, self.ALTO)

    def dibujar(self, pantalla):
        # Parpadeo durante invulnerabilidad
        if self._invulnerable > 0 and (self._invulnerable // 5) % 2 == 0:
            return
        if self.imagen:
            pantalla.blit(self.imagen,
                          (int(self.x - self.ANCHO // 2), int(self.y)))
        else:
            pygame.draw.rect(pantalla, CYAN, self.rect(), border_radius=8)


# =============================================================================
#  JUEGO  ──  COMPOSICIÓN  +  BUCLE PRINCIPAL
# =============================================================================
class Juego:
    def __init__(self):
        pygame.init()
        self.pantalla     = pygame.display.set_mode((ANCHO, ALTO))
        pygame.display.set_caption("Moto Veloz — Esquiva los carros")
        self.reloj        = pygame.time.Clock()
        self.fuente       = pygame.font.SysFont("Arial", 26, bold=True)
        self.fuente_med   = pygame.font.SysFont("Arial", 34, bold=True)
        self.fuente_grande= pygame.font.SysFont("Arial", 64, bold=True)

        # Fondo desplazable (scroll)
        self.fondo        = cargar_imagen("fondo.png", (ANCHO, ALTO))
        self.scroll_y     = 0
        self.scroll_vel   = 4

        self._icono_vida  = cargar_imagen("vida.png", (22, 22))

        self.img_pausa = cargar_imagen("pausa.png", (80, 30))
        self.img_inicio = cargar_imagen("inicio.png", (80, 30))
        self.boton_pausa = pygame.Rect(720, 560, 799, 699)
        self.mod_velocidad = 1.0
        self.timer_velocidad = 0
        self.reiniciar()

    # ── Reinicio ──────────────────────────────────────────────────────────
    def reiniciar(self):
        self.jugador          = Jugador()      # COMPOSICIÓN
        self.objetos          = []             # lista polimórfica
        self.timer_carro      = 0
        self.timer_moneda     = 0
        self.timer_vida       = 0
        self.timer_escudo     = 0
        self.timer_moneda_potenciada = 0
        self.timer_reductor = 0
        self.velocidad_base   = 4             # aumenta con el tiempo
        self.tiempo_juego     = 0
        self.terminado        = False
        self.puntaje_final    = 0
        self.pausado = False

    # ── Generadores ───────────────────────────────────────────────────────
    def _generar_carro(self):
        # Evitar que dos carros compartan el mismo carril y altura
        nuevos_x = {c.x for c in self.objetos
                    if isinstance(c, Carro) and c.y < 120}
        for _ in range(5):
            c = Carro(self.velocidad_base)
            if c.x not in nuevos_x:
                self.objetos.append(c)
                return
        self.objetos.append(Carro(self.velocidad_base))

    # ── Actualización ─────────────────────────────────────────────────────
    def actualizar(self, dt):
        teclas = pygame.key.get_pressed()
        self.jugador.mover(teclas)

        # Incrementar dificultad y puntaje con el tiempo
        self.tiempo_juego += dt
        self.velocidad_base = 4 + self.tiempo_juego / 8000   # ~+1 cada 8 s
        self.scroll_vel     = self.velocidad_base * 1.1 * self.jugador.mod_velocidad
        self.jugador.sumar_puntos(1) if self.tiempo_juego % 3 == 0 else None

        # Scroll del fondo
        self.scroll_y = (self.scroll_y + self.scroll_vel) % ALTO

        # Aparición de carros
        self.timer_carro += dt
        intervalo_carro = max(700, 1600 - self.tiempo_juego // 20)
        if self.timer_carro > intervalo_carro:
            self._generar_carro()
            self.timer_carro = 0

        # Aparición de monedas
        self.timer_moneda += dt
        if self.timer_moneda > 2200:
            self.objetos.append(Moneda(self.velocidad_base))
            self.timer_moneda = 0

        # Aparición de vidas extra (muy rara)
        self.timer_vida += dt
        if self.timer_vida > 18000 and random.random() < 0.3:
            self.objetos.append(VidaExtra(self.velocidad_base))
            self.timer_vida = 0

        # Aparición de escudos (demasiado rara)
        self.timer_escudo += dt 
        if self.timer_escudo > 22500 and random.random() < 0.05:
            self.objetos.append(Escudo(self.velocidad_base))
            self.timer_escudo = 0 

        # Aparición de monedas potenciadas (rara)
        self.timer_moneda_potenciada += dt
        if self.timer_moneda_potenciada > 15000 and random.random() < 0.4:
            self.objetos.append(MonedaPotenciada(self.velocidad_base))
            self.timer_moneda_potenciada = 0 

        # Aparición de reductores (rara)
        self.timer_reductor += dt
        if self.timer_reductor > 10000 and random.random() < 0.2:
            self.objetos.append(Reductor(self.velocidad_base))
            self.timer_reductor = 0

        if self.jugador.timer_velocidad > 0:
            self.jugador.timer_velocidad -= 1

            if self.jugador.timer_velocidad <= 0:
                self.jugador.timer_velocidad = 0
                self.jugador.mod_velocidad = 1.0
      


        # ── MAGIA POLIMÓRFICA ─────────────────────────────────────────────
        # No preguntamos qué tipo es cada objeto; simplemente pedimos efecto().
        for obj in self.objetos[:]:
            obj.mover()
            if obj.colisiona_con(self.jugador):
                obj.efecto(self.jugador)         # cada clase responde distinto
                self.objetos.remove(obj)
            elif obj.fuera_de_pantalla():
                self.objetos.remove(obj)

        if not self.jugador.vivo:
            self.puntaje_final = self.jugador.puntaje
            self.terminado = True

    # ── Dibujo ────────────────────────────────────────────────────────────
    def dibujar_fondo(self):
        if self.fondo:
            # Desplazamiento vertical continuo
            self.pantalla.blit(self.fondo, (0, int(self.scroll_y) - ALTO))
            self.pantalla.blit(self.fondo, (0, int(self.scroll_y)))
        else:
            self.pantalla.fill((30, 30, 40))

    def dibujar_hud(self):
        # Puntaje
        txt_p = self.fuente.render(f"Puntaje: {self.jugador.puntaje}", True, BLANCO)
        self.pantalla.blit(txt_p, (16, 12))

        # Vidas con iconos
        for i in range(self.jugador.vidas):
            if self._icono_vida:
                self.pantalla.blit(self._icono_vida, (ANCHO - 30 - i * 28, 12))
            else:
                txt_v = self.fuente.render("♥", True, ROJO)
                self.pantalla.blit(txt_v, (ANCHO - 30 - i * 28, 12))

        # Velocidad / nivel
        nivel = int(self.velocidad_base - 3)
        txt_n = self.fuente.render(f"Nivel: {nivel}", True, AMARILLO)
        self.pantalla.blit(txt_n, (ANCHO // 2 - txt_n.get_width() // 2, 12))

        # Aviso invulnerabilidad
        if self.jugador.invulnerable:
            av = self.fuente.render("¡TEN CUIDADO!", True, AMARILLO)
            self.pantalla.blit(av, (ANCHO // 2 - av.get_width() // 2, ALTO - 50))
     
        
        if self.pausado:
            self.pantalla.blit(
                self.img_inicio,
                self.boton_pausa.topleft
            )
        else:
            self.pantalla.blit(
                self.img_pausa,
                self.boton_pausa.topleft
            )

    def dibujar_game_over(self):
        velo = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
        velo.fill((0, 0, 0, 180))
        self.pantalla.blit(velo, (0, 0))

        t1 = self.fuente_grande.render("GAME OVER", True, ROJO)
        t2 = self.fuente_med.render(f"Puntaje final: {self.puntaje_final}", True, AMARILLO)
        t3 = self.fuente.render("¡Gracias por jugar!", True, CYAN)
        t4 = self.fuente.render("R — Reiniciar     ESC — Salir", True, GRIS)


        cx = ANCHO // 2
        self.pantalla.blit(t1, (cx - t1.get_width() // 2, 200))
        self.pantalla.blit(t2, (cx - t2.get_width() // 2, 295))
        self.pantalla.blit(t3, (cx - t3.get_width() // 2, 355))
        self.pantalla.blit(t4, (cx - t4.get_width() // 2, 410))

    def dibujar(self):
        self.dibujar_fondo()
        for obj in self.objetos:
            obj.dibujar(self.pantalla)    # POLIMORFISMO: cada obj sabe dibujarse
        self.jugador.dibujar(self.pantalla)
        self.dibujar_hud()
        if self.terminado:
            self.dibujar_game_over()
        pygame.display.flip()
        
        if self.pausado:
            texto = self.fuente_grande.render("PAUSA", True, AMARILLO)
            self.pantalla.blit(
                texto,
                (
                ANCHO // 2 - texto.get_width() // 2,
                ALTO // 2 - texto.get_height() // 2
                )
            )

    # ── Bucle principal ───────────────────────────────────────────────────
    def ejecutar(self):
        corriendo = True
        while corriendo:
            dt = self.reloj.tick(FPS)
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    corriendo = False
                elif evento.type == pygame.KEYDOWN:

                    if evento.key == pygame.K_p:
                        self.pausado = not self.pausado 
                    elif evento.key == pygame.K_ESCAPE:
                        corriendo = False
                    elif evento.key == pygame.K_r and self.terminado:
                        self.reiniciar()
                elif evento.type == pygame.MOUSEBUTTONDOWN:
                    if self.boton_pausa.collidepoint(evento.pos):
                        self.pausado = not self.pausado
            if not self.terminado and not self.pausado:
                self.actualizar(dt)
            self.dibujar()
        pygame.quit()


# ── PUNTO DE ENTRADA ─────────────────────────────────────────────────────────
if __name__ == "__main__":
    asegurar_recursos()
    Juego().ejecutar()
