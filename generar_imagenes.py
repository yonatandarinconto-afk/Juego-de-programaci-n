"""
generar_imagenes.py — Crea todos los sprites PNG del juego con Pillow.
Ejecutar una sola vez: python generar_imagenes.py
"""

import os
from PIL import Image, ImageDraw, ImageFilter

CARPETA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "imagenes")
os.makedirs(CARPETA, exist_ok=True)


def guardar(img, nombre):
    img.save(os.path.join(CARPETA, nombre), "PNG")
    print(f"  ✓ {nombre}")


# ── FONDO (800×600) ──────────────────────────────────────────────────────────
def hacer_fondo():
    img = Image.new("RGBA", (800, 600), (20, 20, 30))
    d = ImageDraw.Draw(img)

    # Cielo nocturno con degradado
    for y in range(300):
        t = y / 300
        r = int(10 + 30 * t)
        g = int(10 + 20 * t)
        b = int(30 + 40 * t)
        d.line([(0, y), (800, y)], fill=(r, g, b))

    # Estrellas
    import random
    random.seed(42)
    for _ in range(120):
        x, y = random.randint(0, 800), random.randint(0, 200)
        s = random.randint(1, 2)
        d.ellipse([x, y, x+s, y+s], fill=(255, 255, 220, 200))

    # Asfalto (parte inferior)
    for y in range(300, 600):
        t = (y - 300) / 300
        gray = int(35 + 20 * t)
        d.line([(0, y), (800, y)], fill=(gray, gray, gray + 5))

    # Líneas divisorias de carril (blancas discontinuas)
    for lane_x in [200, 400, 600]:
        for y in range(300, 620, 50):
            d.rectangle([lane_x - 3, y, lane_x + 3, y + 25], fill=(220, 220, 200, 160))

    # Bordes de carretera
    d.rectangle([0, 300, 15, 600], fill=(255, 200, 0))   # línea amarilla izq
    d.rectangle([785, 300, 800, 600], fill=(255, 200, 0)) # línea amarilla der

    # Horizonte / edificios al fondo
    for bx in range(0, 800, 80):
        h = random.randint(40, 120)
        d.rectangle([bx + 5, 300 - h, bx + 70, 302], fill=(25, 25, 45))
        # ventanas
        for wx in range(bx + 12, bx + 65, 14):
            for wy in range(300 - h + 8, 300, 16):
                color = (255, 240, 100, 180) if random.random() > 0.4 else (30, 30, 50, 80)
                d.rectangle([wx, wy, wx + 8, wy + 9], fill=color)

    guardar(img, "fondo.png")


# ── MOTO (60×90) ─────────────────────────────────────────────────────────────
def hacer_moto():
    W, H = 60, 90
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Rueda trasera
    d.ellipse([5, 60, 35, 88], fill=(40, 40, 40), outline=(80, 80, 80), width=3)
    d.ellipse([13, 68, 27, 82], fill=(70, 70, 70))

    # Rueda delantera
    d.ellipse([28, 58, 56, 86], fill=(40, 40, 40), outline=(80, 80, 80), width=3)
    d.ellipse([36, 66, 50, 80], fill=(70, 70, 70))

    # Chasis / cuerpo
    d.polygon([(10, 62), (50, 60), (52, 40), (38, 30), (20, 35), (8, 50)],
              fill=(220, 40, 40), outline=(180, 20, 20), width=2)

    # Tanque
    d.ellipse([18, 28, 46, 50], fill=(200, 30, 30), outline=(160, 15, 15), width=2)

    # Manubrio
    d.line([(38, 32), (54, 22)], fill=(160, 160, 160), width=3)
    d.ellipse([50, 18, 58, 26], fill=(100, 100, 100))

    # Escape / silenciador
    d.line([(10, 55), (2, 68)], fill=(180, 180, 60), width=3)

    # Piloto (casco)
    d.ellipse([24, 10, 46, 32], fill=(240, 200, 20), outline=(200, 160, 10), width=2)
    # visor
    d.arc([28, 16, 44, 30], 200, 340, fill=(100, 180, 255), width=3)

    # Cuerpo piloto
    d.polygon([(22, 30), (44, 30), (46, 50), (20, 50)], fill=(50, 50, 180))

    # Brillo
    d.ellipse([22, 30, 30, 40], fill=(255, 255, 255, 60))

    guardar(img, "moto.png")


# ── CARRO GENÉRICO (helper) ──────────────────────────────────────────────────
def hacer_carro(nombre, color_body, color_techo, color_ventana=(160, 210, 255)):
    W, H = 64, 100
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Sombra
    d.ellipse([8, 88, 56, 100], fill=(0, 0, 0, 60))

    # Ruedas
    for rx, ry in [(5, 70), (5, 20), (42, 70), (42, 20)]:
        d.ellipse([rx, ry, rx+18, ry+18], fill=(30, 30, 30), outline=(60, 60, 60), width=2)
        d.ellipse([rx+4, ry+4, rx+14, ry+14], fill=(80, 80, 80))

    # Cuerpo
    d.rounded_rectangle([10, 15, 54, 92], radius=6, fill=color_body, outline=(0,0,0,80), width=2)

    # Techo / cabina
    d.rounded_rectangle([14, 20, 50, 55], radius=5, fill=color_techo)

    # Parabrisas delantero
    d.rounded_rectangle([16, 22, 48, 40], radius=4, fill=color_ventana, outline=(200,200,200), width=1)

    # Ventanas laterales (pequeñas)
    d.rounded_rectangle([16, 42, 30, 54], radius=3, fill=color_ventana)
    d.rounded_rectangle([34, 42, 48, 54], radius=3, fill=color_ventana)

    # Parachoques
    d.rounded_rectangle([12, 86, 52, 93], radius=3, fill=(80, 80, 80))
    d.rounded_rectangle([12, 12, 52, 18], radius=3, fill=(80, 80, 80))

    # Faros
    d.ellipse([14, 13, 24, 19], fill=(255, 250, 200))
    d.ellipse([40, 13, 50, 19], fill=(255, 250, 200))

    # Calaveras traseras
    d.ellipse([14, 86, 22, 93], fill=(220, 50, 50))
    d.ellipse([42, 86, 50, 93], fill=(220, 50, 50))

    # Brillo carrocería
    d.line([(18, 18), (18, 88)], fill=(255,255,255,40), width=2)

    guardar(img, nombre)


# ── CORAZÓN — vida extra (40×40) ─────────────────────────────────────────────
def hacer_corazon():
    W, H = 40, 40
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Dos círculos + triángulo
    d.ellipse([2, 6, 20, 24], fill=(230, 40, 80))
    d.ellipse([18, 6, 36, 24], fill=(230, 40, 80))
    d.polygon([(2, 16), (36, 16), (19, 38)], fill=(230, 40, 80))
    d.ellipse([8, 10, 16, 18], fill=(255, 120, 150, 160))
    guardar(img, "vida.png")


# ── MONEDA — bonus puntos (36×36) ────────────────────────────────────────────
def hacer_moneda():
    img = Image.new("RGBA", (36, 36), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([2, 2, 34, 34], fill=(255, 210, 20), outline=(200, 160, 0), width=3)
    d.ellipse([6, 6, 30, 30], fill=(255, 225, 80))
    d.text((15,13), "$", fill=(180, 130, 0))
    guardar(img, "moneda.png")

def hacer_escudo():
    img = Image.new("RGBA", (40,40), (0,0,0,0))
    d = ImageDraw.Draw(img)
    d.polygon([(20,38), (38,25), (32,2), (8,2), (2,25)], fill=(38,151,199), outline=(98, 124, 140), width=4)
    guardar(img, "escudo.png")

def hacer_moneda_potenciada():
    img = Image.new("RGBA", (36, 36), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([2, 2, 34, 34], fill=(255, 247, 0), outline=(200, 160, 0), width=2)
    d.ellipse([6, 6, 30, 30], fill=(170, 255, 0))
    d.ellipse([10, 10, 26, 26], fill=(0, 255, 166))
    d.ellipse([14, 14, 22, 22], fill=(0, 111, 255))
    d.text((11,12), "$$", fill=(180, 130, 0))
    guardar(img, "moneda_potenciada.png")

def hacer_inicio():
    img = Image.new("RGBA", (80, 30), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.polygon([(10,6), (10,28), (30,15)], fill=(255, 255, 255), outline=(180,180,180), width=2)
    d.text((38,10), "INICIAR", fill=(255,255,255))
    guardar(img, "inicio.png")

def hacer_pausa():
    img = Image.new("RGBA", (80, 30), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([10,2,18,22], fill=(255, 255, 255), outline=(180,180,180), width=2)
    d.rectangle([26,2,34,22], fill=(255, 255, 255), outline=(180,180,180), width=2)
    d.text((40,5), "PAUSAR", fill=(255,255,255))
    guardar(img, "pausa.png")

def hacer_reductor():
    img = Image.new("RGBA", (45, 45), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([14, 14, 42, 42], fill=(255, 20, 20), outline=(200, 0, 0), width=1)
    d.ellipse([16, 16, 40, 40], fill=(255, 255, 255))
    d.text((13.5,22), "SLOW", fill=(180, 0, 0))
    guardar(img, "reductor.png")


# ── MAIN ─────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("Generando sprites...")
    hacer_fondo()
    hacer_moto()
    hacer_carro("carro_rojo.png",    (200, 40,  40),  (160, 20, 20))
    hacer_carro("carro_azul.png",    (40,  80,  200), (20,  50, 160))
    hacer_carro("carro_amarillo.png",(220, 190, 20),  (180, 150, 10))
    hacer_carro("carro_gris.png",    (130, 130, 140), (90,  90, 100))
    hacer_carro("carro_verde.png",   (40,  160, 80),  (20,  120, 50))
    hacer_corazon()
    hacer_moneda()
    hacer_escudo()
    hacer_moneda_potenciada()
    hacer_inicio()
    hacer_pausa()
    hacer_reductor()
    print("¡Listo! Todos los sprites generados en /imagenes")
